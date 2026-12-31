"""기록을 엑셀 보고서로 정리: python3 report.py runs/폴더"""
import sys, os, sqlite3, time
from datetime import datetime
from xl import *
from openpyxl.chart import LineChart, Reference
import monitor as M
D = sys.argv[1]; c = sqlite3.connect(f"file:{os.path.join(D,'metrics.db')}?mode=ro", uri=True)
t0, t1 = c.execute("select min(t),max(t) from host").fetchone()
if t0 is None: raise SystemExit("기록이 없습니다")
s = M.summary(c, t0, t1); m = M.summary(c, t0, t1 + .001, points=max(1, (t1 - t0) / 60)); dt = datetime.fromtimestamp
wb = Workbook(); ws = wb.active; ws.title = "요약"; r1 = lambda v, n=0: None if v is None else round(v, n)
title(ws, "성능 테스트 결과", f"{dt(t0):%Y-%m-%d %H:%M:%S} ~ {dt(t1):%H:%M:%S} (한국 시간, {(t1-t0)/60:.1f}분)")
ct = lambda n: s["cont"].get(n, {}); mb = lambda v: r1(v / 2**20) if v else None
pk = lambda k, i, u: (f"{s[k][i]:.0f}{u} ({dt(s[k][0]):%H:%M:%S})" if s[k] else "-")
table(ws, 4, ["항목", "값"], [["서버 CPU 최고", pk("peak_cpu", 1, "%")], ["서버 RAM 최고", pk("peak_mem", 5, "%")],
    ["API 컨테이너 CPU 최고 (100% = 1코어)", f'{ct("chagok-api-1").get("cpu_max",0):.0f}%'], ["DB 컨테이너 CPU 최고 (100% = 1코어)", f'{ct("chagok-db-1").get("cpu_max",0):.0f}%'],
    ["API 컨테이너 메모리 최고 (MB)", mb(ct("chagok-api-1").get("mem_max"))], ["DB 컨테이너 메모리 최고 (MB)", mb(ct("chagok-db-1").get("mem_max"))],
    ["API 요청 수", s["reqs"]], ["API 중앙값 (ms)", r1(s["p50"])], ["API p95 (ms)", r1(s["p95"])], ["화면 로딩 p95 (ms)", r1(s["page95"])], ["4xx 응답", s["err4"]], ["5xx 응답", s["err5"]], ["활동한 계정 (브라우저 기준)", s["users"]], ["접속 IP 수", s["ips"]]], [42, 100])
ws.auto_filter.ref = None; r = 21; ws.cell(r - 1, 1, "병목 후보").font = Font(name=F, bold=True, size=12)
for a, b in s["findings"] or [("없음", "기준을 넘은 항목이 없습니다.")]:
    ws.cell(r, 1, a).font = Font(name=F, bold=True); x = ws.cell(r, 2, b); x.font = Font(name=F); x.alignment = Alignment(wrap_text=True); r += 1
T = "hh:mm:ss"; N = "#,##0"
ws = wb.create_sheet("화면별"); title(ws, "화면별 로딩 시간", "화면 전환부터 마지막 화면 변화까지. 브라우저로 접속한 경우만 잡힙니다. 시간은 ms.")
table(ws, 4, ["화면", "주소", "횟수", "중앙값", "p95", "최대", "최대 시 가장 느린 API", "그 API 시간", "평균 API 호출 수", "다 뜨기 전 이동", "30초 초과", "서버 오류", "최악 시각"], [[p["title"], "#" + p["page"], p["n"], r1(p["p50"]), r1(p["p95"]), r1(p["max"]), p["api"], r1(p["api_ms"]), r1(p["calls"], 1), p["left"], p["to"], p["err"], dt(p["worst"])] for p in s["pages"]], [20, 20, 9, 10, 10, 10, 46, 13, 13, 13, 11, 11, 12], {4: N, 5: N, 6: N, 8: N, 13: T})
ws = wb.create_sheet("API별"); title(ws, "API별 응답 시간", "nginx가 잰 시간(ms). 총 소요가 큰 API부터 고치면 효과가 큽니다.")
table(ws, 4, ["API", "횟수", "중앙값", "p95", "최대", "총 소요", "4xx", "5xx", "최악 시각"], [[a["route"], a["n"], r1(a["p50"]), r1(a["p95"]), r1(a["max"]), r1(a["total"]), a["e4"], a["e5"], dt(a["worst"])] for a in s["apis"]], [54, 9, 10, 10, 10, 12, 8, 8, 12], {3: N, 4: N, 5: N, 6: N, 9: T})
ws = wb.create_sheet("분 단위 기록"); title(ws, "분 단위 자원과 응답 시간", "CPU·RAM은 구간 평균, 컨테이너 CPU는 100% = 1코어. 5초 단위 원본은 metrics.db에 있습니다.")
pg = {}
for t, p, v in c.execute("select t,page,ms from page"):
    k = int((t - t0) // m["step"]); 
    if v > pg.get(k, ("", -1))[1]: pg[k] = (p, v)
S = m["s"]; g = lambda n, k, i: m["cont"].get(n, {}).get(k, [None] * len(m["ts"]))[i]
rows = [[dt(t), r1(S["cpu"][i], 1), r1(S["mem"][i], 1), r1(g("chagok-api-1", "cpu", i), 1), r1(g("chagok-db-1", "cpu", i), 1), mb(g("chagok-api-1", "mem", i)), mb(g("chagok-db-1", "mem", i)), S["conn"][i], r1(S["rps"][i], 2), r1(S["p50"][i]), r1(S["p95"][i]), r1(S["page95"][i]), pg.get(i, ("",))[0]] for i, t in enumerate(m["ts"])]
table(ws, 4, ["시각", "서버 CPU %", "RAM %", "API CPU %", "DB CPU %", "API 메모리 MB", "DB 메모리 MB", "DB 연결 최대", "API 요청/초", "API 중앙값 ms", "API p95 ms", "화면 p95 ms", "가장 느린 화면"], rows, [11] + [12] * 11 + [20], {1: T, 10: N, 11: N, 12: N})
for ttl, cols, at in (("CPU 사용률 (%)", (2, 4, 5), "O4"), ("RAM 사용률 (%)", (3, 3), "O21"), ("응답 시간 p95 (ms)", (11, 12), "O38")):
    ch = LineChart(); ch.title = ttl; ch.height = 7.5; ch.width = 18; ch.roundedCorners = False
    for k in dict.fromkeys(cols): ch.add_data(Reference(ws, min_col=k, min_row=4, max_row=4 + len(rows)), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=5, max_row=4 + len(rows))); ch.x_axis.number_format = "hh:mm"; ch.x_axis.delete = ch.y_axis.delete = False; ch.title.overlay = False; ch.legend.overlay = False; ch.legend.position = "b"
    for se, co in zip(ch.series, ("257DE0", "F47230", "00B894")): se.graphicalProperties.line.solidFill = co; se.smooth = False
    ws.add_chart(ch, at)
ws = wb.create_sheet("느린 요청"); title(ws, "가장 느린 API 요청 200건")
table(ws, 4, ["시각", "API", "상태", "전체 ms", "서버 처리 ms", "IP"], [[dt(a), b, d, r1(e), r1(f), i] for a, b, d, e, f, i in c.execute("select t,route,status,rt,up,ip from req where kind='api' order by rt desc limit 200")], [12, 54, 8, 11, 13, 18], {1: T, 4: N, 5: N})
ws = wb.create_sheet("느린 쿼리"); title(ws, "200ms 넘게 실행된 DB 쿼리", "5초 간격 표본이라 짧은 쿼리는 빠질 수 있습니다.")
table(ws, 4, ["시각", "최대 ms", "대기", "쿼리"], [[dt(q["t"]), r1(q["ms"]), q["wait"], q["q"]] for q in s["slowq"]], [12, 11, 22, 120], {1: T, 2: N}, (4,))
ws = wb.create_sheet("계정별"); title(ws, "계정별 활동 (브라우저 기준)")
table(ws, 4, ["계정", "화면 수", "화면 p95 ms", "서버 오류", "마지막 활동"], [[a["name"], a["n"], r1(a["p95"]), a["err"], dt(a["last"])] for a in s["agents"]], [16, 11, 14, 11, 13], {3: N, 5: T})
O = os.path.join(D, "report.xlsx"); wb.save(O); print("보고서:", os.path.abspath(O))
