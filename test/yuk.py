# Açılış yükü, derlenmiş sürümde: python yuk.py <sayfa> <kök> [mbit gecikme_ms işlemci_yavaşlatma]. İlk boyama, en büyük boyama, inen boyut (GitHub Pages gibi gzip'li sayılır), uzun işler
import gzip, sys, urllib.request
from playwright.sync_api import sync_playwright
y, kok = sys.argv[1:3]; Q = list(map(float, sys.argv[3:6])) or None; onb = {}
def boy(u):
    if u not in onb:
        try: v = urllib.request.urlopen(u).read()
        except Exception: v = b''; print('  bulunamadı', u.replace(kok, ''))
        onb[u] = len(gzip.compress(v, 6)) if u.split('?')[0].rsplit('.', 1)[-1] in ('js', 'css', 'json', 'svg', 'html') or u.endswith('/') else len(v)
    return onb[u]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu'])
    for ad, w, h, d in (('masa', 1440, 900, 1), ('tel', 390, 844, 3)):
        c = b.new_context(viewport=dict(width=w, height=h), device_scale_factor=d, is_mobile=ad == 'tel', has_touch=ad == 'tel'); s = c.new_page(); R = []; s.on('requestfinished', lambda r: R.append(r.url)); k = c.new_cdp_session(s)
        if Q: k.send('Network.enable'); k.send('Network.emulateNetworkConditions', dict(offline=False, latency=Q[1], downloadThroughput=Q[0] * 125000, uploadThroughput=Q[0] * 40000)); k.send('Emulation.setCPUThrottlingRate', dict(rate=Q[2]))
        s.add_init_script("window.__o = { lcp: 0, cls: 0, uzun: 0 }; new PerformanceObserver((l) => l.getEntries().forEach((e) => { __o.lcp = e.startTime; __o.ne = e.url?.split('/').pop() || e.element?.tagName })).observe({ type: 'largest-contentful-paint', buffered: true }); new PerformanceObserver((l) => l.getEntries().forEach((e) => { if (!e.hadRecentInput) __o.cls += e.value })).observe({ type: 'layout-shift', buffered: true }); new PerformanceObserver((l) => l.getEntries().forEach((e) => { __o.uzun = Math.max(__o.uzun, e.duration) })).observe({ type: 'longtask', buffered: true }); addEventListener('DOMContentLoaded', () => { const z = setInterval(() => { if (document.querySelector(\"main[data-tuval='true']\")) { __o.sahne = performance.now() | 0; clearInterval(z) } }, 50) })")
        s.goto(kok + y, wait_until='commit'); s.wait_for_timeout(14000 if Q else 7000); o = s.evaluate("({ ...__o, fcp: performance.getEntriesByName('first-contentful-paint')[0]?.startTime | 0 })"); T = {}
        for u in set(R):
            if u.startswith('http'): t = u.split('?')[0].rsplit('.', 1)[-1] if '.' in u.rsplit('/', 1)[-1] else 'html'; T[t] = T.get(t, 0) + boy(u)
        print(f"{y:7}{ad:5}{'yavaş' if Q else 'hızlı'} ilk boyama {o['fcp']} ms, en büyük {round(o['lcp'])} ms ({o.get('ne')}), 3B sahne {o.get('sahne', '-')}, kayma {o['cls']:.3f}, en uzun iş {round(o['uzun'])} ms, inen {sum(T.values()) / 1e6:.2f} MB", {a: f'{v / 1e3:.0f} KB' for a, v in sorted(T.items(), key=lambda x: -x[1])}, flush=True); c.close()
    b.close()
