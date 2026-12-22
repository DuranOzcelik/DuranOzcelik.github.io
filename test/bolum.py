# Bölümleri gezip çeker: python bolum.py <sayfa> <önek> <GxY> <dil> <id[+kayma],...> [bekleme] [kök]
import sys
from playwright.sync_api import sync_playwright
y, onek, g, dil, ids = sys.argv[1:6]; ara = float(sys.argv[6]) if len(sys.argv) > 6 else 1.6; kok = sys.argv[7] if len(sys.argv) > 7 else 'http://127.0.0.1:5199/'; w, h = map(int, g.split('x')); OUT = __file__.replace('\\', '/').rpartition('/')[0] + '/cikti/'
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu']); c = b.new_context(viewport=dict(width=w, height=h), device_scale_factor=1 if w > 700 else 2, has_touch=w < 700, is_mobile=w < 700); c.add_init_script(f"localStorage.setItem('dil', '{dil}')")
    s = c.new_page(); hata = []; s.on('console', lambda m: hata.append(f'{m.type}: {m.text[:500]}') if m.type in ('error', 'warning') else None); s.on('pageerror', lambda e: hata.append('HATA ' + str(e)[:500])); s.goto(kok + y); s.wait_for_timeout(3500)
    for q in ids.split(','):
        ad, _, ek = q.partition('+'); s.evaluate("([i, e]) => { const r = document.getElementById(i).getBoundingClientRect(); scrollTo({ top: r.top + scrollY + e * innerHeight, behavior: 'instant' }) }", [ad, float(ek or 0)]); s.wait_for_timeout(int(ara * 1000)); s.screenshot(path=f'{OUT}{onek}-{q}.png')
    kare = s.evaluate("() => new Promise((r) => { let n = 0, t = performance.now(); const f = () => { n++; performance.now() - t > 1500 ? r((n / 1.5).toFixed(0)) : requestAnimationFrame(f) }; f() })")
    print(onek, 'kare/sn', kare, 'taşma', s.evaluate('document.documentElement.scrollWidth - innerWidth')); print('\n'.join(x for x in dict.fromkeys(hata) if 'X3595' not in x and 'Clock' not in x) or 'hata yok'); b.close()
