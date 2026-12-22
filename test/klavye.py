# Sekme tuşuyla gezinme: python klavye.py <sayfa> <GxY> <adım> [kök]. Odaklanan her öğe görünür mü, halkası var mı, üstü örtülü mü?
import sys
from playwright.sync_api import sync_playwright
y, g, n = sys.argv[1:4]; kok = sys.argv[4] if len(sys.argv) > 4 else 'http://127.0.0.1:5199/'; w, h = map(int, g.split('x'))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu']); s = b.new_page(viewport=dict(width=w, height=h)); s.goto(kok + y); s.wait_for_timeout(2500); L = []; kusur = []
    for i in range(int(n)):
        s.keyboard.press('Tab'); s.wait_for_timeout(120); once = -1
        for _ in range(14):      # yumuşak kaydırma bitsin
            simdi = s.evaluate('scrollY')
            if simdi == once: break
            once = simdi; s.wait_for_timeout(70)
        o = s.evaluate("""() => { const e = document.activeElement; if (!e || e === document.body) return null; const halkali = (q) => { const k = getComputedStyle(q); return (k.outlineStyle !== 'none' && parseFloat(k.outlineWidth) > 0) || k.boxShadow !== 'none' }, h = [e, ...e.querySelectorAll('*')].find(halkali), r = (h || e).getBoundingClientRect(), c = getComputedStyle(e), x = Math.min(innerWidth - 2, Math.max(1, r.left + r.width / 2)), y = Math.min(innerHeight - 2, Math.max(1, r.top + r.height / 2)), u = document.elementFromPoint(x, y)
            return { ad: (e.getAttribute('aria-label') || e.innerText || e.getAttribute('href') || e.tagName).trim().replace(/\\s+/g, ' ').slice(0, 26), et: e.tagName, gor: r.width > 2 && r.height > 2 && r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth && c.visibility !== 'hidden' && +c.opacity > .05, halka: !!h, ort: !!u && !(e.contains(u) || u.contains(e)), ust: u && (u.className?.baseVal ?? u.className) } }""")
        if not o: L.append('(sayfa dışı)'); continue
        L.append(o['ad']); q = [k for k, v in (('görünmüyor', not o['gor']), ('halka yok', not o['halka']), ('üstü örtülü: ' + str(o['ust']), o['ort'])) if v]
        if q: kusur.append((i + 1, o['ad'], o['et'], q))
    print(y, g, '|', ' > '.join(L)); print('  kusur:', kusur or 'yok')
    if len(sys.argv) > 5: s.screenshot(path=__file__.replace('\\', '/').rpartition('/')[0] + f'/cikti/{sys.argv[5]}.png')
    b.close()
