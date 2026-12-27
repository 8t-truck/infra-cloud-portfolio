// 사용법: node perf.mjs [출력폴더] [단계=1,5,15,30] [단계초=180] [휴식초=30] [로그인분산초=20]
import { chromium } from 'playwright'
import fs from 'fs'
import os from 'os'
import { execFile } from 'child_process'
import { promisify } from 'util'
const run = promisify(execFile)
const BASE = 'http://localhost:18080'
const OUT = process.argv[2] || '.'
const STAGES = (process.argv[3] || '1,5,15,30').split(',').map(Number)
const [DUR, REST, RAMP] = [process.argv[4] || 180, process.argv[5] || 30, process.argv[6] || 20].map(x => x * 1000)
const SCREENS = ['home', 'share', 'notifications', 'vehicles', 'profile', 'parking-register']
// 맥북 한계 기준: 10초 연속 CPU 90% 이상, 여유 메모리 10% 미만, 스왑 1GB 이상 증가
const LIM = { cpu: 90, free: 10, swapMB: 1024, samples: 5 }
fs.mkdirSync(OUT, { recursive: true })

const sleep = ms => new Promise(r => setTimeout(r, Math.max(0, ms)))
const kst = (t = Date.now()) => new Date(t + 9 * 3600e3).toISOString().slice(0, 19).replace('T', ' ')
const q = v => /[",\n]/.test(String(v ?? '')) ? `"${String(v).replace(/"/g, '""')}"` : String(v ?? '')
const line = a => a.map(q).join(',') + '\n'
const pct = (a, p) => { if (!a.length) return ''; const s = [...a].sort((x, y) => x - y), i = (s.length - 1) * p, l = Math.floor(i); return Math.round(s[l] + ((s[l + 1] ?? s[l]) - s[l]) * (i - l)) }
function parseCsv(t) {
  const rows = [[]]; let f = '', inq = false
  for (let i = 0; i < t.length; i++) {
    const c = t[i]
    if (inq) { if (c === '"') { if (t[i + 1] === '"') { f += '"'; i++ } else inq = false } else f += c }
    else if (c === '"') inq = true
    else if (c === ',') { rows.at(-1).push(f); f = '' }
    else if (c === '\n') { rows.at(-1).push(f.replace(/\r$/, '')); f = ''; rows.push([]) }
    else f += c
  }
  if (f || rows.at(-1).length) rows.at(-1).push(f)
  return rows.filter(r => r.length > 3)
}
const rows = parseCsv(fs.readFileSync('chagok_perf_accounts_40.csv', 'utf8').replace(/^\uFEFF/, ''))
const [hNo, hId, hPw] = ['번호', '이메일', '비밀번호'].map(h => rows[0].indexOf(h))
const accounts = rows.slice(1).map(r => ({ no: +r[hNo], id: r[hId], pw: r[hPw] })).filter(a => a.no >= 1 && a.no <= 30)
if (accounts.length !== 30) throw new Error('계정 1~30번을 모두 찾지 못함: ' + accounts.length)
const clean = (m, a) => String(m).split('\n')[0].replaceAll(a.pw, '***').replaceAll(a.id, `계정${a.no}`).slice(0, 200)

const files = { raw: 'raw.csv', err: 'errors.csv', sys: 'system.csv', api: 'api.csv' }
const add = (k, a) => fs.appendFileSync(`${OUT}/${files[k]}`, line(a))
const head = (k, a) => fs.writeFileSync(`${OUT}/${files[k]}`, '\uFEFF' + line(a))
head('raw', ['시각', '단계', '계정번호', '화면', '로딩ms', '상태', '가장느린API', 'API_ms'])
head('err', ['시각', '단계', '계정번호', '화면', '종류', '내용'])
head('sys', ['시각', '단계', 'CPU%', '여유메모리%', '스왑MB', '터널ssh_CPU%', '빈페이지응답ms', '스크립트지연ms'])
head('api', ['단계', 'API', '횟수', '중앙값ms', 'p95ms', '5xx'])

let stop = '', stage = null
const swap0 = await swapMB()
async function swapMB() { return +((await run('sysctl', ['-n', 'vm.swapusage'])).stdout.match(/used = ([\d.]+)M/)?.[1] || 0) }
const sshPid = (await run('lsof', ['-nP', '-t', '-iTCP:18080', '-sTCP:LISTEN']).catch(() => ({ stdout: '' }))).stdout.split('\n')[0]
const cpuT = () => os.cpus().reduce((s, c) => { const t = c.times; s.i += t.idle; s.t += t.user + t.nice + t.sys + t.idle + t.irq; return s }, { i: 0, t: 0 })
let monOn = true
async function monitor() {
  let prev = cpuT(), hi = 0, n = 0, rtt = ''
  while (monOn) {
    const t0 = Date.now(); await sleep(2000); const lag = Date.now() - t0 - 2000
    const c = cpuT(), cpu = 100 * (1 - (c.i - prev.i) / (c.t - prev.t)); prev = c
    try {
      const [mp, sw, ps] = await Promise.all([run('memory_pressure', ['-Q']), swapMB(), sshPid ? run('ps', ['-o', '%cpu=', '-p', sshPid]).catch(() => ({ stdout: '' })) : { stdout: '' }])
      const free = +(mp.stdout.match(/percentage: (\d+)/)?.[1] ?? NaN)
      if (n++ % 3 === 0) { const s = performance.now(); rtt = await fetch(BASE + '/', { signal: AbortSignal.timeout(10000) }).then(r => r.text()).then(() => Math.round(performance.now() - s), () => 'fail') }
      add('sys', [kst(), stage?.n ?? '휴식', cpu.toFixed(1), free, sw, ps.stdout.trim(), rtt, lag])
      if (stage) { stage.cpu.push(cpu); stage.free.push(free) }
      hi = cpu >= LIM.cpu ? hi + 1 : 0
      if (hi >= LIM.samples) stop ||= `맥북 한계: CPU ${LIM.cpu}% 이상 10초 지속`
      if (free < LIM.free) stop ||= `맥북 한계: 여유 메모리 ${free}%`
      if (sw - swap0 > LIM.swapMB) stop ||= `맥북 한계: 스왑 ${Math.round(sw - swap0)}MB 증가`
    } catch (e) { add('err', [kst(), stage?.n, '', '', '모니터', String(e.message).slice(0, 150)]) }
  }
}

async function user(browser, st, acc, delay, end) {
  await sleep(delay)
  if (stop) return
  let screen = 'login', closing = false, waiter = null
  const err = (kind, msg) => { if (closing) return; st.errors.push({ screen, kind }); add('err', [kst(), st.n, acc.no, screen, kind, clean(msg, acc)]) }
  const ctx = await browser.newContext({ locale: 'ko-KR', timezoneId: 'Asia/Seoul' })
  try {
    const page = await ctx.newPage()
    page.on('request', r => {
      const u = new URL(r.url())
      if (u.pathname === '/__perf.gif') {
        const s = u.searchParams
        if (waiter && s.get('p') === waiter.p && s.get('k') === 'nav' && s.get('st') !== 'left') { waiter.done({ ms: +s.get('ms'), st: s.get('st'), sa: s.get('sa'), sm: s.get('sm') }) }
      } else if (r.method() !== 'GET' && u.pathname !== '/api/v1/auth/login') err('예상밖쓰기요청', `${r.method()} ${u.pathname}`)
    })
    page.on('response', r => {
      const u = new URL(r.url()); if (u.pathname.startsWith('/__perf') || u.origin !== BASE) return
      const s = r.status(), path = u.pathname.replace(/\/\d+(?=\/|$)/g, '/:id'), isApi = path.startsWith('/api/')
      if (isApi) {
        st.api++
        const k = `${r.request().method()} ${path}`, a = (st.apis[k] ||= { ms: [], bad: 0 })
        if (s >= 500) a.bad++
        r.finished().then(() => { const t = r.request().timing(); if (t.responseEnd > 0) a.ms.push(t.responseEnd) }).catch(() => {})
      }
      if (s >= 500) { if (isApi) st.s5++; err('5xx', `${s} ${path}`) }
      else if (s >= 400 && !(s === 404 && path.endsWith('/recurring-schedule'))) err('4xx', `${s} ${path}`) // 정기주차 미설정 404는 정상 동작
      if (st.api >= 20 && st.s5 / st.api > 0.1) stop ||= `5xx 비율 ${(100 * st.s5 / st.api).toFixed(1)}% (${st.s5}/${st.api})`
    })
    page.on('requestfailed', r => { const u = new URL(r.url()); if (!u.pathname.startsWith('/__perf') && r.failure()?.errorText !== 'net::ERR_ABORTED') err('네트워크실패', `${r.failure()?.errorText} ${u.pathname}`) })
    page.on('pageerror', e => err('JS오류', e.message))
    const loaded = p => new Promise(res => {
      const t = setTimeout(() => waiter?.done({ ms: 35000, st: 'timeout' }), 35000)
      waiter = { p, done: v => { clearTimeout(t); waiter = null; res(v) } }
    })
    const record = (name, v) => {
      st.loads.push({ name, ms: v.ms }); add('raw', [kst(), st.n, acc.no, name, v.ms, v.st, v.sa, v.sm])
      if (v.st !== 'ok') err('시간초과', `${v.ms}ms`)
    }
    await page.goto(BASE + '/#login', { timeout: 30000 })
    await page.locator('input[name=email]').fill(acc.id)
    await page.locator('input[name=password]').fill(acc.pw)
    let w = loaded('home'), t = Date.now()
    await page.locator('button[type=submit]').click()
    let v = await w
    if (!page.url().includes('#home')) { err('로그인실패', '#home 으로 이동하지 않음'); return }
    record('login(로그인→홈)', { ...v, ms: v.st === 'ok' ? Date.now() - t - 500 : v.ms }) // 500ms = __perf.js의 안정 대기
    st.logins++
    let cur = 'home', queue = []
    const pause = async () => { const until = Math.min(end, Date.now() + 2000 + Math.random() * 3000); while (Date.now() < until && !stop) await sleep(Math.min(250, until - Date.now())) }
    await pause()
    while (Date.now() < end && !stop) {
      if (!queue.length) { queue = [...SCREENS].map(s => [Math.random(), s]).sort((a, b) => a[0] - b[0]).map(x => x[1]); if (queue[0] === cur) queue.push(queue.shift()) }
      screen = cur = queue.shift()
      w = loaded(cur)
      await page.evaluate(h => { location.hash = h }, cur)
      record(cur, await w)
      if (!page.url().includes('#' + cur)) { err('화면이탈', new URL(page.url()).hash); if (page.url().includes('#login')) return }
      await pause()
    }
  } catch (e) { err('스크립트오류', e.message) } finally { closing = true; await ctx.close().catch(() => {}) }
}

const avg = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : NaN
const done = []
function writeResults() {
  let s = '\uFEFF' + line(['단계(명)', '시작(KST)', '종료(KST)', '화면', '측정횟수', '중앙값ms', 'p95ms', '최대ms', '오류수', '오류종류', 'API요청수', '5xx수', '5xx비율%', 'CPU평균%', 'CPU최대%', '여유메모리최소%', '로그인성공', '중단사유'])
  for (const st of done) for (const name of ['전체화면', ...SCREENS, 'login(로그인→홈)']) {
    const isLogin = name.startsWith('login'), ms = st.loads.filter(l => name === '전체화면' ? !l.name.startsWith('login') : l.name === name).map(l => l.ms)
    const er = st.errors.filter(e => name === '전체화면' || e.screen === (isLogin ? 'login' : name)), kinds = {}
    er.forEach(e => kinds[e.kind] = (kinds[e.kind] || 0) + 1)
    s += line([st.n, kst(st.start), kst(st.end), name, ms.length, pct(ms, .5), pct(ms, .95), ms.length ? Math.max(...ms) : '', er.length, Object.entries(kinds).map(x => x.join(':')).join(' '), st.api, st.s5, st.api ? (100 * st.s5 / st.api).toFixed(2) : '', avg(st.cpu).toFixed(1), Math.max(...st.cpu).toFixed(1), Math.min(...st.free), st.logins, st.stop || ''])
  }
  fs.writeFileSync(`${OUT}/results.csv`, s)
}
const mon = monitor()
const browser = await chromium.launch({ headless: true })
for (const [i, n] of STAGES.entries()) {
  if (i) { console.log(`휴식 ${REST / 1000}초`); await sleep(REST); if (stop) break }
  const start = Date.now(), st = stage = { n, start, loads: [], errors: [], api: 0, s5: 0, apis: {}, cpu: [], free: [], logins: 0 }
  console.log(`${n}명 시작 ${kst(start)}`)
  await Promise.all(accounts.slice(0, n).map((a, k) => user(browser, st, a, n > 1 ? RAMP * k / (n - 1) : 0, start + DUR)))
  st.end = Date.now(); st.stop = stop; stage = null; done.push(st); writeResults()
  for (const [k, a] of Object.entries(st.apis)) add('api', [n, k, a.ms.length, pct(a.ms, .5), pct(a.ms, .95), a.bad])
  const ms = st.loads.filter(l => !l.name.startsWith('login')).map(l => l.ms)
  console.log(`${n}명 종료 ${kst(st.end)} 로그인 ${st.logins}/${n} 화면 ${ms.length}회 중앙값 ${pct(ms, .5)}ms p95 ${pct(ms, .95)}ms 오류 ${st.errors.length} 5xx ${st.s5}/${st.api} CPU평균 ${avg(st.cpu).toFixed(0)}% 최대 ${Math.max(...st.cpu).toFixed(0)}% 여유메모리최소 ${Math.min(...st.free)}%`)
  if (n === 1 && SCREENS.some(s => !st.loads.some(l => l.name === s))) stop ||= '1명 확인 단계에서 일부 화면을 열지 못함'
  if (stop) break
}
await browser.close(); monOn = false; await mon
console.log(stop ? '중단: ' + stop : '완료')
