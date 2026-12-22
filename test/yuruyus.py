# Duraklar arası yürüyüş: python yuruyus.py <önek> <GxY> <en|tr> <durak,durak,...> [kök]. Sırayla o bölümlere kaydırır; hangi film oynadı, ne kadar sürdü, filmin son karesi duran resimle örtüşüyor mu
import base64, io, sys, time
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops, ImageStat
on, g, dil, L = sys.argv[1:5]; kok = sys.argv[5] if len(sys.argv) > 5 else 'http://127.0.0.1:5199/'; w, h = map(int, g.split('x')); L = L.split(','); O = __file__.replace('\\', '/').rpartition('/')[0] + '/cikti/'; H = []; SERIT = []
def bos(m): r = m.crop((m.width // 2, 1, m.width - 4, 3)); e = r.getextrema(); return all(b - a < 6 for a, b in e)      # üstteki ince şerit dümdüzse resmin yerinde zemin var
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu']); c = b.new_context(viewport=dict(width=w, height=h)); c.add_init_script(f"localStorage.setItem('dil', '{dil}')"); s = c.new_page()
    s.on('pageerror', lambda e: H.append('HATA ' + str(e)[:300])); s.on('response', lambda r: H.append(f'{r.status} {r.url[-60:]}') if r.status >= 400 else None)
    s.goto(kok + '#' + L[0] if L[0] != 'giris' else kok); s.wait_for_timeout(6500 if L[0] == 'giris' else 3000)
    s.evaluate("""() => { window.__k = []; const o = new MutationObserver((M) => M.forEach((m) => { const v = m.target; if (v.tagName === 'VIDEO') window.__k.push([performance.now() | 0, v.src.split('/').pop(), v.classList.contains('acik')]) })); o.observe(document.querySelector('.kareler'), { subtree: true, attributes: true, attributeFilter: ['class'] }) }""")
    kutu = s.evaluate("(() => { const r = document.querySelector('.kareler').parentElement.getBoundingClientRect(); return { x: Math.max(0, r.x), y: Math.max(0, r.y), width: Math.min(innerWidth - Math.max(0, r.x), r.width), height: Math.min(innerHeight - Math.max(0, r.y), r.height) } })()")
    A = []; cdp = c.new_cdp_session(s)      # tarayıcının çizdiği kareler; kaydırırken alınan ekran görüntüsü kayık çıkıyor
    def al(o): A.append(o['data']); cdp.send('Page.screencastFrameAck', {'sessionId': o['sessionId']})
    cdp.on('Page.screencastFrame', al); q = (int(kutu['x']), int(kutu['y']), int(kutu['x'] + kutu['width']), int(kutu['y'] + kutu['height']))
    for a in L[1:]:
        A.clear(); cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 70}); s.evaluate("(i) => { window.__k.length = 0; document.getElementById(i).scrollIntoView({ behavior: 'smooth' }) }", a); t = time.time()
        while time.time() - t < 4.2:
            s.wait_for_timeout(120); k = s.evaluate('window.__k')
            if k and not k[-1][2] and time.time() - t > 1.6: s.wait_for_timeout(250); break          # film kapandı
        cdp.send('Page.stopScreencast'); K = [Image.open(io.BytesIO(base64.b64decode(x))).convert('RGB').resize((w, h)).crop(q) for x in A]
        k = s.evaluate('window.__k'); film = [x[1] for x in k if x[2]]; sure = (k[-1][0] - k[0][0]) if k else 0
        s.wait_for_timeout(500); d = Image.open(io.BytesIO(s.screenshot(clip=kutu))).convert('RGB'); fark = ImageStat.Stat(ImageChops.difference(K[-1], d)).mean
        print(f"{a:18} film {film or 'yok'} {sure} ms, {len(K)} görüntü, duran resimle ortalama fark {max(fark):.2f}, üst kenarda zemin görünen kare {sum(bos(m) for m in K)}"); SERIT.append([K[round(i * (len(K) - 1) / 6)] for i in range(7)] + [d])
    print(H or 'hata yok'); b.close()
e = 236; y = round(e * SERIT[0][0].height / SERIT[0][0].width); P = Image.new('RGB', (8 * e, len(SERIT) * y))
for j, R in enumerate(SERIT):
    for i, m in enumerate(R): P.paste(m.resize((e, y)), (i * e, j * y))
P.save(f'{O}{on}.jpg', quality=88)
