/* perfmon: 화면(해시 라우트)별 로딩 시간 측정. 화면 전환 ~ 마지막 화면 변화까지. 내용·토큰은 보내지 않는다 */
(function () {
  var of = window.fetch.bind(window), inflight = 0, uid = '', cur = null, timer, CAP = 30000
  var now = function () { return performance.now() }
  function send(c, state) {
    var s = c.api.slice().sort(function (a, b) { return b[1] - a[1] })[0] || ['', 0]
    var q = new URLSearchParams({ p: c.p, k: c.k, ms: Math.round(c.last - c.t0), n: c.api.length, sa: s[0], sm: Math.round(s[1]), e: c.err, st: state, uid: uid, r: Math.random().toString(36).slice(2) })
    of('/__perf.gif?' + q, { keepalive: true, cache: 'no-store' }).catch(function () {})
  }
  function busy() {
    var root = document.getElementById('root')
    return inflight > 0 || document.readyState === 'loading' || (root && !root.childElementCount) || document.querySelector('[role="progressbar"]')
  }
  function check() {
    if (!cur) return
    if (busy()) {
      cur.last = now()
      if (cur.last - cur.t0 > CAP) { send(cur, 'timeout'); cur = null; return }
      timer = setTimeout(check, 100); return
    }
    if (now() - cur.last >= 500) { send(cur, 'ok'); cur = null; return }
    timer = setTimeout(check, 100)
  }
  function start(t0, kind) {
    clearTimeout(timer)
    if (cur) { cur.last = now(); send(cur, 'left') } // 다 뜨기 전에 다른 화면으로 이동
    cur = { p: (location.hash.replace('#', '').split('?')[0]) || 'welcome', k: kind, t0: t0, last: now(), api: [], err: 0 }
    check()
  }
  window.fetch = function (input, init) {
    var url = typeof input === 'string' ? input : (input && (input.url || input.href)) || '', c = cur, t = now()
    try {
      var a = new Headers((init && init.headers) || (input && input.headers) || {}).get('Authorization')
      if (a) uid = String(JSON.parse(atob(a.split('.')[1].replace(/-/g, '+').replace(/_/g, '/'))).sub)
    } catch (e) { /* 측정 실패는 무시 */ }
    inflight++
    var end = function (bad) {
      inflight--
      if (c) { c.api.push([((init && init.method) || 'GET') + ' ' + new URL(url, location.href).pathname, now() - t]); if (bad) c.err++ }
      if (cur) cur.last = now()
    }
    return of(input, init).then(function (r) { end(r.status >= 500); return r }, function (e) { end(true); throw e })
  }
  new MutationObserver(function () { if (cur) cur.last = now() }).observe(document, { childList: true, subtree: true })
  window.addEventListener('hashchange', function () { start(now(), 'nav') })
  start(0, 'load')
})()
