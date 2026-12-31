"""perfmon 상시 수집기 + 대시보드 (표준 라이브러리만).
실행: systemctl --user start perfmon   (직접: python3 monitor.py)
내보내기: python3 monitor.py export runs/폴더 시작epoch 끝epoch   (./perfmon stop 이 부른다)"""
import glob, http.server, json, os, re, signal, socket, sqlite3, subprocess, sys, threading, time, urllib.request
from datetime import datetime, timezone
from urllib.parse import urlsplit, parse_qs
HERE = os.path.dirname(os.path.abspath(__file__))
WEB, DB, PORT, STEP, HSTEP, KEEP_DAYS = "chagok-web-1", "chagok-db-1", 9099, 5, 30, 14
DBFILE = os.path.join(HERE, "live", "metrics.db"); TESTFILE = os.path.join(HERE, "test.json")
API_HEALTH = "http://127.0.0.1:8080/health?src=perfmon"; NET_PROBE = [("1.1.1.1", 443), ("8.8.8.8", 53)]
F2B_LOG = "/var/log/fail2ban.log"; SMART_GLOB = "/var/lib/smartmontools/attrlog.*.csv"
SCHEMA = """
create table if not exists host(t real,cpu real,core_max real,iowait real,mem_used real,mem_pct real,swap real,load1 real,rx real,tx real,disk_w real);
create table if not exists cont(t real,name text,cpu real,mem real);
create table if not exists pg(t real,conn int,active int,idle_tx int,lockwait int,commits real,reads real,deadlocks int);
create table if not exists slowq(t real,ms real,wait text,q text);
create table if not exists req(t real,kind text,route text,status int,rt real,up real,bytes int,ip text);
create table if not exists page(t real,page text,kind text,ms real,n int,slow_api text,slow_ms real,err int,state text,uid text,ip text);
create table if not exists health(t real,temp_cpu real,temp_gpu real,temp_board real,disk_pct real,disk_free real,bat real,ac int,bat_state text,api_ms real,api_ok int,net_ms real,uptime real,failed int);
create table if not exists cstate(t real,name text,state text,health text,restarts int,started real);
create table if not exists hw(t real,power_h int,wear_left int,bad int,crc int,ssd_temp int,bat_wear real,bat_cycles int);
create table if not exists sec(t real,kind text,jail text,ip text);
create table if not exists meta(k text primary key,v text);
create index if not exists i1 on req(t); create index if not exists i2 on page(t);
create index if not exists i3 on cont(t); create index if not exists i4 on host(t);
create index if not exists i5 on pg(t); create index if not exists i6 on slowq(t); create index if not exists i7 on health(t);
create index if not exists i8 on cstate(t); create index if not exists i9 on hw(t); create index if not exists i10 on sec(t);
"""
TABLES = ("host", "cont", "pg", "slowq", "req", "page", "health", "cstate", "hw", "sec")
lock = threading.Lock(); con = None; stop = threading.Event(); procs = []
def open_db(path):
    c = sqlite3.connect(path, check_same_thread=False); c.executescript("pragma auto_vacuum=incremental; pragma journal_mode=wal;" + SCHEMA); return c
def put(table, *rows):
    if rows:
        with lock:
            con.executemany(f"insert into {table} values({','.join('?' * len(rows[0]))})", rows); con.commit()
def log(*a): print(time.strftime("%m-%d %H:%M:%S"), *a, flush=True)
def norm(path): return re.sub(r"/\d+(?=/|$)", "/{id}", path.split("?")[0])
def rd(p):
    with open(p) as f: return f.read()
def run(*cmd, timeout=10):
    try: return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout
    except Exception: return ""
def testing():
    try: return json.load(open(TESTFILE))
    except (OSError, ValueError): return None

# ── 웹 로그 (API 시간 + 성능 테스트 중에는 화면 측정 비콘) ──
def parse(line):
    d = json.loads(line); u = urlsplit(d["u"])
    if u.path == "/__perf.gif":
        q = {k: v[0][:200] for k, v in parse_qs(u.query).items()}
        num = lambda k: float(q.get(k) or 0)
        put("page", (d["t"], re.sub(r"[^\w-]", "", q.get("p", "?"))[:40], q.get("k"), num("ms"), int(num("n")), norm(q.get("sa", "")), num("sm"), int(num("e")), q.get("st"), q.get("uid", ""), d["ip"]))
        return
    if u.path == "/__perf.js" or "src=perfmon" in u.query: return
    kind = "api" if u.path.startswith("/api/") else "static"
    route = f'{d["m"]} {norm(u.path)}' if kind == "api" else ("/assets/*" if u.path.startswith("/assets/") else u.path[:80])
    ups = [float(x) for x in re.findall(r"[\d.]+", d["up"])]
    put("req", (d["t"], kind, route, d["s"], d["rt"] * 1000, sum(ups) * 1000 if ups else None, d["b"], d["ip"]))
def web_tail():
    last = time.time()
    while not stop.is_set():
        # 웹 컨테이너가 다시 만들어지면 넣어 둔 로그 설정이 사라지므로 연결할 때마다 확인한다
        run(os.path.join(HERE, "perfmon"), "_inject" if testing() else "_inject_log", timeout=30)
        p = subprocess.Popen(["docker", "logs", "-f", "--since", f"{last:.3f}", WEB], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, errors="replace")
        procs.append(p); resume = last
        for line in p.stdout:
            if line.startswith('{"t":'):
                try:
                    t = json.loads(line)["t"]
                    if t <= resume: continue
                    parse(line); last = max(last, t)
                except Exception as e: log("로그 해석 실패", repr(e))
        if not stop.is_set(): log("웹 로그 연결 끊김, 재연결"); stop.wait(3)

# ── DB ──
PGQ = ("select json_build_object('conn',count(*),'active',count(*) filter(where state='active'),'idle_tx',count(*) filter(where state like 'idle in tr%'),"
 "'lockw',count(*) filter(where wait_event_type='Lock'),'c',(select xact_commit+xact_rollback from pg_stat_database where datname='chagok'),"
 "'r',(select blks_read from pg_stat_database where datname='chagok'),'d',(select deadlocks from pg_stat_database where datname='chagok'),"
 "'slow',coalesce(json_agg(json_build_array(extract(epoch from now()-query_start)*1000,coalesce(wait_event_type||':'||wait_event,''),left(regexp_replace(query,'\\s+',' ','g'),400))) filter(where state='active' and now()-query_start>interval '200 ms'),'[]'))"
 " from pg_stat_activity where datname='chagok' and backend_type='client backend' and application_name<>'perfmon';\n")
class Pg:
    p = None; fail = 0
    def poll(self):
        if self.fail and time.time() < self.fail: return None  # DB가 꺼져 있으면 30초마다만 다시 시도
        try:
            if self.p is None or self.p.poll() is not None:
                self.p = subprocess.Popen(["docker", "exec", "-i", "-e", "PGAPPNAME=perfmon", DB, "psql", "-XqAt", "-U", "chagok", "-d", "chagok"],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True); procs.append(self.p)
            self.p.stdin.write(PGQ); self.p.stdin.flush(); r = json.loads(self.p.stdout.readline()); self.fail = 0; return r
        except Exception as e:
            if not self.fail: log("DB 조회 실패", repr(e))
            self.fail = time.time() + 30
            if self.p: self.p.kill()
            self.p = None

# ── 호스트·컨테이너 (5초) ──
def cpu():
    return [list(map(int, l.split()[1:9])) for l in rd("/proc/stat").splitlines() if l.startswith("cpu")]
def net():
    r = t = 0
    for l in rd("/proc/net/dev").splitlines()[2:]:
        n, v = l.split(":"); v = v.split()
        if n.strip().startswith(("en", "wl", "eth")): r += int(v[0]); t += int(v[8])
    return r, t
def disk():
    return sum(int(l.split()[9]) * 512 for l in rd("/proc/diskstats").splitlines() if re.fullmatch(r"sd[a-z]|nvme\d+n\d+|vd[a-z]", l.split()[2]))
def containers():
    o = run("docker", "ps", "--no-trunc", "--format", "{{.ID}} {{.Names}}")
    return {n: f"/sys/fs/cgroup/system.slice/docker-{i}.scope/" for i, n in (l.split() for l in o.splitlines())}
def cstat(p):
    u = int(re.search(r"usage_usec (\d+)", rd(p + "cpu.stat"))[1])
    return u, int(rd(p + "memory.current")) - int(re.search(r"^inactive_file (\d+)", rd(p + "memory.stat"), re.M)[1])
def sampler():
    pg = Pg(); pc, pn, pd, pt = cpu(), net(), disk(), time.time(); prev = {}; pp = None; cs = {}; n = 0
    while not stop.wait(max(0.1, STEP - time.time() % STEP)):
        try:
            t = time.time(); dt = t - pt; c, ne, di = cpu(), net(), disk()
            pct = []
            for a, b in zip(c, pc):
                d = [x - y for x, y in zip(a, b)]; tot = sum(d) or 1; pct.append((100 * (tot - d[3] - d[4]) / tot, 100 * d[4] / tot))
            m = {l.split(":")[0]: int(l.split()[1]) * 1024 for l in rd("/proc/meminfo").splitlines()}
            used = m["MemTotal"] - m["MemAvailable"]
            put("host", (t, pct[0][0], max(x[0] for x in pct[1:]), pct[0][1], used, 100 * used / m["MemTotal"], m["SwapTotal"] - m["SwapFree"], float(rd("/proc/loadavg").split()[0]), (ne[0] - pn[0]) / dt, (ne[1] - pn[1]) / dt, (di - pd) / dt))
            if n % 3 == 0: cs = containers()
            rows = []
            for name, p in cs.items():
                try: u, mem = cstat(p)
                except OSError: continue
                if name in prev and u >= prev[name][0]: rows.append((t, name, (u - prev[name][0]) / 1e4 / (t - prev[name][1]), mem))
                prev[name] = (u, t)
            put("cont", *rows)
            q = pg.poll()
            if q:
                if pp: put("pg", (t, q["conn"], q["active"], q["idle_tx"], q["lockw"], max(0, q["c"] - pp["c"]) / dt, max(0, q["r"] - pp["r"]) / dt, max(0, q["d"] - pp["d"])))
                put("slowq", *[(t, *s) for s in q["slow"]]); pp = q
            pc, pn, pd, pt = c, ne, di, t; n += 1
        except Exception as e: log("수집 실패", repr(e))

# ── 서버 건강 (30초) ──
def temps():
    by = {}
    for d in glob.glob("/sys/class/hwmon/hwmon*"):
        try: name = rd(d + "/name").strip(); v = [int(rd(f)) / 1000 for f in glob.glob(d + "/temp*_input")]
        except (OSError, ValueError): continue
        if v: by[name] = max(by.get(name, -1e9), *v)
    pick = lambda *ns: next((by[n] for n in ns if n in by), None)
    return pick("k10temp", "coretemp", "zenpower", "cpu_thermal"), pick("radeon", "amdgpu", "nouveau", "i915"), pick("acpitz")
def power():
    bat = ac = state = None
    for d in glob.glob("/sys/class/power_supply/*"):
        try: typ = rd(d + "/type").strip()
        except OSError: continue
        try:
            if typ == "Battery": bat = float(rd(d + "/capacity")); state = rd(d + "/status").strip()
            elif typ == "Mains": ac = int(rd(d + "/online"))
        except (OSError, ValueError): pass
    return bat, ac, state
def battery_wear():
    for d in glob.glob("/sys/class/power_supply/*"):
        try:
            if rd(d + "/type").strip() != "Battery": continue
            for a, b in (("charge_full", "charge_full_design"), ("energy_full", "energy_full_design")):
                if os.path.exists(f"{d}/{a}"):
                    cyc = int(rd(d + "/cycle_count")) if os.path.exists(d + "/cycle_count") else None
                    return 100 * int(rd(f"{d}/{a}")) / int(rd(f"{d}/{b}")), cyc
        except (OSError, ValueError, ZeroDivisionError): pass
    return None, None
def api_check():
    t = time.time()
    try:
        with urllib.request.urlopen(API_HEALTH, timeout=5) as r: ok = int(r.status == 200)
    except Exception: ok = 0
    return (time.time() - t) * 1000, ok
def net_check():
    for host, port in NET_PROBE:
        t = time.time()
        try:
            socket.create_connection((host, port), timeout=3).close(); return (time.time() - t) * 1000
        except OSError: continue
    return None
def failed_units():
    n = 0
    for scope in ([], ["--user"]):
        n += len([l for l in run("systemctl", *scope, "--failed", "--no-legend", "--plain").splitlines() if l.strip()])
    return n
def iso(s):
    try: return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
    except ValueError: return None
def docker_state(t):
    ids = run("docker", "ps", "-aq").split()
    if not ids: return []
    o = run("docker", "inspect", "--format", "{{.Name}}|{{.State.Status}}|{{if .State.Health}}{{.State.Health.Status}}{{end}}|{{.RestartCount}}|{{.State.StartedAt}}", *ids)
    rows = []
    for l in o.splitlines():
        p = l.split("|")
        if len(p) == 5: rows.append((t, p[0].lstrip("/"), p[1], p[2], int(p[3] or 0), iso(p[4])))
    return rows
def smart():
    """smartd가 30분마다 남기는 속성 기록의 마지막 줄 (sudo 없이 읽힌다)"""
    for f in glob.glob(SMART_GLOB):
        try:
            with open(f, "rb") as fh:
                fh.seek(max(0, os.path.getsize(f) - 4096)); last = fh.read().decode(errors="replace").strip().splitlines()[-1]
        except (OSError, IndexError): continue
        a = {int(i): (int(v), int(r)) for i, v, r in re.findall(r"(\d+);(\d+);(\d+);", last)}
        g = lambda i, k=1: a[i][k] if i in a else None
        bad = sum(a[i][1] for i in (5, 179, 181, 182, 183, 187, 196) if i in a)
        return g(9), g(177, 0) or g(202, 0) or g(231, 0), bad, g(199), g(190) or g(194)
    return None, None, None, None, None
F2B = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d),\d+ fail2ban\.\w+\s+\[\d+\]: \w+\s+\[([\w-]+)\] (Found|Ban|Unban) (\S+)")
class Sec:
    """fail2ban 로그를 이어서 읽어 SSH 공격 시도(Found)·차단(Ban)을 기록"""
    ino = pos = None
    def __init__(self):
        with lock: self.since = con.execute("select coalesce(max(t),0) from sec").fetchone()[0]
    def poll(self):
        try: st = os.stat(F2B_LOG)
        except OSError: return
        if st.st_ino != self.ino or st.st_size < (self.pos or 0): self.ino, self.pos = st.st_ino, 0
        rows = []
        try:
            with open(F2B_LOG, errors="replace") as f:
                f.seek(self.pos)
                for line in f:
                    m = F2B.match(line)
                    if not m: continue
                    t = time.mktime(time.strptime(m[1], "%Y-%m-%d %H:%M:%S"))
                    if t > self.since: rows.append((t, m[3].lower(), m[2], m[4]))
                self.pos = f.tell()
        except OSError: return
        put("sec", *rows)
def prune():
    cut = time.time() - KEEP_DAYS * 86400
    with lock:
        for tb in TABLES: con.execute(f"delete from {tb} where t < ?", (cut,))
        con.commit(); con.execute("pragma incremental_vacuum"); con.execute("pragma wal_checkpoint(truncate)")
def health_loop():
    sec = Sec(); last_hw = last_prune = 0; first = True
    while first or not stop.wait(max(0.1, HSTEP - time.time() % HSTEP)):
        first = False; t = time.time()
        for name, fn in (("건강", lambda: put("health", (t, *temps(), *disk_usage(), *power(), *api_check(), net_check(), float(rd("/proc/uptime").split()[0]), failed_units()))),
                         ("컨테이너 상태", lambda: put("cstate", *docker_state(t))), ("fail2ban", sec.poll)):
            try: fn()
            except Exception as e: log(name, "수집 실패", repr(e))
        if t - last_hw >= 600:
            try: put("hw", (t, *smart(), *battery_wear())); last_hw = t
            except Exception as e: log("SMART 수집 실패", repr(e))
        if t - last_prune >= 3600:
            try: prune(); last_prune = t
            except Exception as e: log("정리 실패", repr(e))
def disk_usage():
    s = os.statvfs("/"); used = (s.f_blocks - s.f_bfree) * s.f_frsize; free = s.f_bavail * s.f_frsize
    return 100 * used / (used + free), free  # df 와 같은 계산 (root 예약 공간 제외)

# ── 집계 (대시보드·보고서 공용) ──
def pctl(v, p):
    if not v: return None
    v = sorted(v); return v[min(len(v) - 1, max(0, -(-len(v) * p // 100) - 1))]
def titles():
    try: return dict(re.findall(r"id:\s*'([\w-]+)',\s*title:\s*'([^']+)'", rd(os.path.join(HERE, "../32_Wolgye-debugging/frontend/src/types/navigation.ts"))))
    except OSError: return {}
def accounts():
    try: return {str(a["id"]): a["email"].split("@")[0] for a in json.load(open(os.path.join(HERE, "accounts.json")))}
    except OSError: return {}
def summary(c, t0, t1, points=180):
    q = lambda s, *a: c.execute(s, a).fetchall(); R = (t0, t1); T = titles(); A = accounts()
    have = {r[0] for r in q("select name from sqlite_master where type='table'")}
    step = max(1, -(-(t1 - t0) / points // STEP)) * STEP; t0 = t0 // STEP * STEP - STEP / 2; b = lambda t: int((t - t0) // step)
    N = b(t1) + 1; ts = [t0 + i * step for i in range(N)]
    def series(rows, fn):
        g = [[] for _ in range(N)]
        for t, v in rows:
            if v is not None and 0 <= b(t) < N: g[b(t)].append(v)
        return [fn(x) if x else None for x in g]
    def agg(table, exprs, where="", *args):
        """구간별 집계를 SQL에서 끝낸다 (7일 범위도 가볍게)"""
        out = [[None] * N for _ in exprs]
        if table not in have: return out
        for row in q(f"select cast((t-?)/? as int) k,{','.join(exprs)} from {table} where t between ? and ? {where} group by k", t0, step, *R, *args):
            if 0 <= row[0] < N:
                for i, v in enumerate(row[1:]): out[i][row[0]] = v
        return out
    memo = {}
    def share(table, cond, where="", *a):
        k = (table, cond, where, a)
        if k not in memo: memo[k] = q(f"select avg({cond}) from {table} where t between ? and ? {where}", *R, *a)[0][0] or 0
        return memo[k]
    avg = lambda x: sum(x) / len(x)
    HC = "t,cpu,core_max,iowait,mem_used,mem_pct,swap,load1,rx,tx"
    last = q(f"select {HC} from host where t between ? and ? order by t desc limit 1", *R)
    peak = lambda col: (q(f"select {HC} from host where t between ? and ? order by {col} desc limit 1", *R) or [None])[0]
    hcpu, hcore, hmem, hswap, hio = agg("host", ["avg(cpu)", "avg(core_max)", "avg(mem_pct)", "avg(swap)", "avg(iowait)"])
    reqs = q("select t,kind,route,status,rt,up,ip from req where t between ? and ?", *R); api = [r for r in reqs if r[1] == "api"]
    cont = {}  # 컨테이너 전체를 한 번만 훑는다
    for n, k, ca, ma, cm, mm, lt in q("select name,cast((t-?)/? as int) k,avg(cpu),avg(mem),max(cpu),max(mem),max(t) from cont where t between ? and ? group by name,k", t0, step, *R):
        d = cont.setdefault(n, dict(cpu=[None] * N, mem=[None] * N, cpu_max=0, mem_max=0, last=None, lt=0))
        if 0 <= k < N: d["cpu"][k] = ca; d["mem"][k] = ma
        d["cpu_max"] = max(d["cpu_max"], cm); d["mem_max"] = max(d["mem_max"], mm)
        if lt > d["lt"]: d["lt"] = lt
    for n, d in cont.items(): d["last"] = q("select t,cpu,mem from cont where name=? and t=?", n, d.pop("lt"))[0]
    pconn, pact = agg("pg", ["max(conn)", "max(active)"])
    g = {}
    for r in api: g.setdefault(r[2], []).append(r)
    apis = [dict(route=k, n=len(v), p50=pctl([x[4] for x in v], 50), p95=pctl([x[4] for x in v], 95), max=max(x[4] for x in v), total=sum(x[4] for x in v), e4=sum(400 <= x[3] < 500 for x in v), e5=sum(x[3] >= 500 or x[3] == 0 for x in v), worst=max(v, key=lambda x: x[4])[0]) for k, v in g.items()]
    g = {}
    for r in q("select t,page,kind,ms,n,slow_api,slow_ms,err,state,uid,ip from page where t between ? and ?", *R): g.setdefault(r[1], []).append(r)
    pages = []
    for k, v in g.items():
        w = max(v, key=lambda x: x[3]); ms = [x[3] for x in v if x[8] != "left"] or [x[3] for x in v]
        pages.append(dict(page=k, title=T.get(k, k), n=len(v), p50=pctl(ms, 50), p95=pctl(ms, 95), max=w[3], api=w[5], api_ms=w[6], calls=avg([x[4] for x in v]), left=sum(x[8] == "left" for x in v), to=sum(x[8] == "timeout" for x in v), err=sum(x[7] for x in v), worst=w[0]))
    apis.sort(key=lambda x: -x["p95"]); pages.sort(key=lambda x: -x["p95"])
    users = {}
    for v in g.values():
        for r in v:
            if r[9]: users.setdefault(A.get(r[9], "id " + r[9]), []).append(r)
    recent = {r[9] for v in g.values() for r in v if r[9] and r[0] > t1 - 120}
    out = dict(t0=t0, t1=t1, step=step, ts=ts, now=dict(zip(HC.split(","), last[0])) if last else None,
        s=dict(cpu=hcpu, core=hcore, mem=hmem, swap=hswap, iowait=hio, rps=[(x or 0) / step for x in series([(r[0], 1) for r in api], len)], p50=series([(r[0], r[4]) for r in api], lambda x: pctl(x, 50)), p95=series([(r[0], r[4]) for r in api], lambda x: pctl(x, 95)),
            page95=series([(r[0], r[3]) for v in g.values() for r in v], lambda x: pctl(x, 95)), active=pact, conn=pconn),
        cont=cont, apis=apis, pages=pages, reqs=len(api), err5=sum(a["e5"] for a in apis), err4=sum(a["e4"] for a in apis), p95=pctl([r[4] for r in api], 95), p50=pctl([r[4] for r in api], 50),
        page95=pctl([r[3] for v in g.values() for r in v if r[8] != "left"], 95), peak_cpu=peak("cpu"), peak_mem=peak("mem_pct"), users=len(users), active_users=len(recent), ips=len({r[6] for r in reqs}),
        agents=[dict(name=k, n=len(v), p95=pctl([x[3] for x in v], 95), last=max(x[0] for x in v), err=sum(x[7] for x in v)) for k, v in sorted(users.items())],
        slowq=[dict(t=r[0], ms=r[1], wait=r[2], q=r[3]) for r in q("select max(t),max(ms),wait,q from slowq where t between ? and ? group by q order by 2 desc limit 15", *R)])
    # 규칙 기반 병목 후보 (측정값만 근거로)
    f = []; api_name = "chagok-api-1"
    if share("cont", "cpu>=85", "and name=?", api_name) >= .1: f.append(("API 서버 CPU 포화", f"API 컨테이너가 1코어의 85% 이상을 쓴 시간이 {share('cont','cpu>=85','and name=?',api_name):.0%}. uvicorn 워커가 1개라 일반 요청은 코어 하나가 한계다 (로그인 암호 해시만 여러 코어를 쓴다)."))
    for cond, v in zip(("cpu>=85", "mem_pct>=90", "iowait>=20"), q("select avg(cpu>=85),avg(mem_pct>=90),avg(iowait>=20) from host where t between ? and ?", *R)[0]): memo[("host", cond, "", ())] = v or 0
    if share("host", "cpu>=85") >= .1: f.append(("서버 전체 CPU 부족", f"전체 CPU 85% 이상인 시간이 {share('host','cpu>=85'):.0%}."))
    if share("host", "mem_pct>=90") >= .1: f.append(("메모리 부족", f"RAM 90% 이상인 시간이 {share('host','mem_pct>=90'):.0%}."))
    if share("host", "iowait>=20") >= .1: f.append(("디스크 대기", f"iowait 20% 이상인 시간이 {share('host','iowait>=20'):.0%}."))
    if share("pg", "conn>=15") >= .05: f.append(("DB 커넥션 풀 고갈", f"DB 연결이 15개(SQLAlchemy 기본 최대치) 이상인 시간이 {share('pg','conn>=15'):.0%}."))
    if share("pg", "lockwait>=1") >= .05: f.append(("DB 잠금 대기", f"잠금을 기다린 시간이 {share('pg','lockwait>=1'):.0%}."))
    for a in apis[:3]:
        if a["n"] >= 5 and a["p95"] >= 1000: f.append(("느린 API", f'{a["route"]} p95 {a["p95"]:.0f}ms ({a["n"]}회)'))
    for p in pages[:3]:
        if p["n"] >= 3 and p["p95"] >= 3000: f.append(("느린 화면", f'{p["title"]} (#{p["page"]}) p95 {p["p95"]/1000:.1f}초, 가장 느린 API {p["api"] or "-"}'))
    if out["err5"]: f.append(("서버 오류", f'5xx 응답 {out["err5"]}건.'))
    other = {n for n, v in cont.items() if n not in ("chagok-api-1", "chagok-web-1", "chagok-db-1") and (v["cpu_max"] or 0) > 20}
    if other: f.append(("다른 작업의 영향", f"이 구간에 {', '.join(sorted(other))} 컨테이너도 CPU를 썼다. 성능 측정 결과가 실제보다 나쁘게 나올 수 있다."))
    out["findings"] = f
    out["health"] = health_summary(c, q, agg, have, R, t1, out["now"]) if "health" in have else None
    return out
def health_summary(c, q, agg, have, R, t1, now):
    def one(table, sql, *a):
        if table not in have: return None
        r = c.execute(f"select * from {table} " + sql, a); v = r.fetchone()
        return dict(zip([x[0] for x in r.description], v)) if v else None
    hn = one("health", "where t<=? order by t desc limit 1", t1)
    hwn = one("hw", "where t<=? order by t desc limit 1", t1)
    if not hn: return None
    tc, tg, tb, am, nm, dp, bt, aok = agg("health", ["avg(temp_cpu)", "avg(temp_gpu)", "avg(temp_board)", "avg(api_ms)", "avg(net_ms)", "avg(disk_pct)", "avg(bat)", "min(api_ok)"])
    found, ban = agg("sec", ["sum(kind='found')", "sum(kind='ban')"])
    lt = q("select max(t) from cstate where t<=?", t1)[0][0]
    rs = dict(q("select name,max(restarts)-min(restarts) from cstate where t between ? and ? group by name", *R))
    cst = [dict(name=n, state=s, health=h, restarts=r, started=st, delta=rs.get(n, 0)) for n, s, h, r, st in q("select name,state,health,restarts,started from cstate where t=? order by name", lt)] if lt else []
    up, down = q("select avg(api_ok),sum(api_ok=0) from health where t between ? and ?", *R)[0]
    sec24 = dict(q("select kind,count(*) from sec where t>? group by kind", t1 - 86400))
    top = q("select ip,count(*) n,max(t) from sec where kind='found' and t>? group by ip order by n desc limit 5", t1 - 86400)
    a = []  # (등급, 제목, 설명) — bad: 바로 봐야 함, warn: 주의
    if t1 - hn["t"] > 3 * HSTEP: a.append(("bad", "수집 지연", f"마지막 건강 기록이 {int((t1-hn['t'])//60)}분 전입니다."))
    if not hn["api_ok"]: a.append(("bad", "API 응답 없음", "/health 가 200을 돌려주지 않습니다."))
    for c in cst:
        if c["name"].startswith("chagok-") and c["state"] != "running": a.append(("bad", "컨테이너 멈춤", f'{c["name"]} 상태 {c["state"]}'))
        elif c["health"] == "unhealthy": a.append(("bad", "컨테이너 이상", f'{c["name"]} 헬스체크 실패'))
        elif c["delta"]: a.append(("warn", "컨테이너 재시작", f'{c["name"]}가 이 구간에 {c["delta"]}번 재시작했습니다.'))
    if hn["net_ms"] is None: a.append(("bad", "인터넷 끊김", "외부 서버(1.1.1.1, 8.8.8.8)에 연결되지 않습니다."))
    if (hn["temp_cpu"] or 0) >= 80: a.append(("bad", "CPU 과열", f'{hn["temp_cpu"]:.0f}°C'))
    elif (hn["temp_cpu"] or 0) >= 70: a.append(("warn", "CPU 온도 높음", f'{hn["temp_cpu"]:.0f}°C'))
    if hn["disk_pct"] >= 90: a.append(("bad", "디스크 부족", f'{hn["disk_pct"]:.0f}% 사용'))
    elif hn["disk_pct"] >= 80: a.append(("warn", "디스크 여유 적음", f'{hn["disk_pct"]:.0f}% 사용'))
    if hn["ac"] == 0: a.append(("bad" if (hn["bat"] or 0) < 30 else "warn", "전원 분리", f'배터리로 동작 중 ({hn["bat"]:.0f}%). 정전이나 어댑터 빠짐을 확인하세요.'))
    if now and now["mem_pct"] >= 90: a.append(("warn", "메모리 부족", f'RAM {now["mem_pct"]:.0f}% 사용'))
    if hn["failed"]: a.append(("warn", "실패한 서비스", f'systemd 서비스 {hn["failed"]}개 실패 (systemctl --failed)'))
    if hwn and hwn["bad"]: a.append(("warn", "SSD 불량 블록", f'불량·오류 카운트 {hwn["bad"]}'))
    if hwn and hwn["wear_left"] is not None and hwn["wear_left"] <= 10: a.append(("warn", "SSD 수명", f'남은 수명 {hwn["wear_left"]}%'))
    return dict(now=hn, hw=hwn, containers=cst, api_up=up, api_down_s=(down or 0) * HSTEP, sec=dict(found=sec24.get("found", 0), ban=sec24.get("ban", 0)),
        top=[dict(ip=i, n=n, last=l) for i, n, l in top], alerts=a,
        s=dict(temp_cpu=tc, temp_gpu=tg, temp_board=tb, api_ms=am, net_ms=nm, disk=dp, bat=bt, api_ok=aok, found=[x or 0 for x in found], ban=[x or 0 for x in ban]))
def snapshot(minutes):
    t1 = time.time(); c = sqlite3.connect(f"file:{DBFILE}?mode=ro", uri=True)
    try:
        s, e = c.execute("select min(t),max(t) from host").fetchone(); s = s or t1 - 60
        if not minutes and e: t1 = e + STEP  # "전체"는 마지막 기록까지 (지난 테스트 기록을 열 때 그래프가 눌리지 않게)
        d = summary(c, max(s, t1 - minutes * 60) if minutes else s, t1); d["started"] = s; d["test"] = testing(); d["keep_days"] = KEEP_DAYS
        return d
    finally: c.close()
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        u = urlsplit(self.path)
        try:
            if u.path == "/": body, ct = open(os.path.join(HERE, "dashboard.html"), "rb").read(), "text/html; charset=utf-8"
            elif u.path == "/api":
                with SNAP: body, ct = json.dumps(snapshot(float(parse_qs(u.query).get("min", ["15"])[0])), ensure_ascii=False).encode(), "application/json"
            else: self.send_error(404); return
        except Exception as e: log("화면 오류", repr(e)); self.send_error(500); return
        self.send_response(200); self.send_header("Content-Type", ct); self.send_header("Content-Length", str(len(body))); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)
SNAP = threading.Lock()
def export(dst, t0, t1):
    """상시 기록에서 성능 테스트 구간만 runs/폴더/metrics.db 로 복사 (보고서용, 14일 뒤에도 남는다)"""
    os.makedirs(dst, exist_ok=True); out = os.path.join(dst, "metrics.db")
    c = sqlite3.connect(out); c.executescript(SCHEMA); c.execute("attach database ? as L", (f"file:{DBFILE}?mode=ro",))
    for tb in TABLES: c.execute(f"insert into main.{tb} select * from L.{tb} where t between ? and ?", (t0, t1))
    c.commit(); c.execute("detach L"); c.close(); print("구간 기록:", out)
if __name__ == "__main__":
    if sys.argv[1:2] == ["export"]:
        export(sys.argv[2], float(sys.argv[3]), float(sys.argv[4])); sys.exit()
    os.makedirs(os.path.dirname(DBFILE), exist_ok=True); con = open_db(DBFILE)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H); srv.daemon_threads = True
    signal.signal(signal.SIGTERM, lambda *a: stop.set()); signal.signal(signal.SIGINT, lambda *a: stop.set())
    for fn in (web_tail, sampler, health_loop, srv.serve_forever): threading.Thread(target=fn, daemon=True).start()
    log("수집 시작", DBFILE); stop.wait(); time.sleep(.3)
    for p in procs:
        if p.poll() is None: p.terminate()
    with lock: con.commit(); con.execute("pragma wal_checkpoint(truncate)"); con.close()
    log("수집 종료")
