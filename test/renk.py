# 60-30-10, karşıtlık ve üst üste binme: python test/renk.py <GxY> <en|tr> [kök]. Yazı panelindeki renk payları (ekran kayıtları hariç; telefonda bölümün tamamı ve üst çubuk), 4,5 altı karşıtlık, çakışan öğeler, kutusundan taşan yazı.
import io, sys
from playwright.sync_api import sync_playwright
from PIL import Image
g, dil = sys.argv[1:3]; K = sys.argv[3] if len(sys.argv) > 3 else 'http://127.0.0.1:8766/'; w, h = map(int, g.split('x')); O = __file__.replace('\\', '/').rpartition('/')[0] + '/cikti/'
OLC = """(kok) => { const D = document.querySelector(kok), kot = [], tuval = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const rgb = (c) => { tuval.clearRect(0, 0, 1, 1); tuval.fillStyle = c; tuval.fillRect(0, 0, 1, 1); const p = tuval.getImageData(0, 0, 1, 1).data; return [p[0], p[1], p[2], p[3] / 255] };
  const L = (c) => { const f = c.slice(0, 3).map((v) => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4 }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2] };
  const zemin = (e) => { const k = []; for (; e; e = e.parentElement) { const c = rgb(getComputedStyle(e).backgroundColor); if (c[3] > 0) k.push(c); if (c[3] >= .99) break } let r = [255, 255, 255]; for (const c of k.reverse()) r = r.map((v, i) => v * (1 - c[3]) + c[i] * c[3]); return r };
  const y = document.createTreeWalker(D, NodeFilter.SHOW_TEXT), kutu = [];
  while (y.nextNode()) { const t = y.currentNode, e = t.parentElement; if (!t.data.trim() || e.closest('script, style, noscript, option, .kiyas, .atla, [hidden]') || !e.checkVisibility({ opacityProperty: true, visibilityProperty: true }) || e.closest(':disabled')) continue;
    const r = document.createRange(); r.selectNodeContents(t); const b = r.getBoundingClientRect(), S = [...r.getClientRects()]; if (b.width < 2) continue; const a = L(rgb(getComputedStyle(e).color)), z = L(zemin(e)), k = (Math.max(a, z) + .05) / (Math.min(a, z) + .05);
    if (k < 4.5) kot.push('karşıtlık ' + k.toFixed(1) + ' ' + t.data.trim().slice(0, 40)); for (const q of S) kutu.push([e, q, t.data.trim().slice(0, 30)]);
    const p = e.closest('button, a, .pano, .kart, td, dd') ; if (p) { const q = p.getBoundingClientRect(); if (b.right > q.right + 2 && getComputedStyle(p).overflow === 'visible') kot.push('taşma ' + t.data.trim().slice(0, 40)) } }
  const sabit = (e) => e.closest('.ust') ? 1 : e.closest('.liste') ? 2 : 0;
  for (let i = 0; i < kutu.length; i++) for (let j = i + 1; j < kutu.length; j++) { const [e, a, m] = kutu[i], [f, b, n] = kutu[j]; if (e === f || (sabit(e) !== sabit(f) && innerWidth < 1100)) continue; if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 2 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 5) kot.push('üst üste ' + m + ' (' + e.className + ') | ' + n + ' (' + f.className + ') ' + [a.left, a.top, b.left, b.top].map(Math.round)) }
  if (document.documentElement.scrollWidth > innerWidth) kot.push('yana taşma'); return kot }"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu']); c = b.new_context(viewport=dict(width=w, height=h), reduced_motion='reduce'); c.add_init_script(f"localStorage.setItem('dil', '{dil}')"); s = c.new_page(); H = []; s.on('pageerror', lambda e: H.append(str(e)[:200])); s.goto(K); s.wait_for_timeout(1800); s.add_style_tag(content='.olc .ekran { background: #f0f !important; border-color: #f0f !important } .olc .ekran * { visibility: hidden }'); L = []; A = []
    renk = lambda ad: s.evaluate("(a) => { const x = document.createElement('i'); x.style.color = `var(${a})`; document.querySelector('.sokak').append(x); const r = getComputedStyle(x).color; x.remove(); return r.match(/[\\d.]+/g).slice(0, 3).map((v) => r.startsWith('color') ? v * 255 : +v) }", ad)
    def pay(im):
        R = dict(ana=renk('--boya'), beyaz=(255, 255, 255), vurgu=renk('--vurgu')); T = dict.fromkeys(R, 0); im = im.resize((im.width // 4, im.height // 4), Image.NEAREST)
        for q in im.getdata():
            a, u = min(((k, sum((x - y) ** 2 for x, y in zip(q, R[k]))) for k in R), key=lambda v: v[1])
            if u < 900: T[a] += 1
        t = sum(T.values()) or 1; return ' '.join(f'{k} {100 * v / t:.0f}' for k, v in T.items())
    for i in s.evaluate("[...document.querySelectorAll('main section[id]')].map((e) => e.id)"):
        s.evaluate("(i) => document.getElementById(i).scrollIntoView({ behavior: 'instant' })", i); s.wait_for_timeout(450); im = Image.open(io.BytesIO(s.screenshot())).convert('RGB'); L.append(im); s.evaluate("document.documentElement.classList.add('olc')"); im = Image.open(io.BytesIO(s.screenshot())).convert('RGB'); x = s.evaluate("document.querySelector('.resim').getBoundingClientRect().left"); y = 0
        if x < 5: us = im.crop((0, 0, w, 56)); s.evaluate("document.querySelector('.resim').style.visibility = document.querySelector('.ust').style.visibility = 'hidden'"); alt = Image.open(io.BytesIO(s.screenshot(full_page=True, clip=s.evaluate("(i) => { const r = document.getElementById(i).getBoundingClientRect(); return { x: 0, y: r.top + scrollY, width: r.width, height: r.height } }", i)))).convert('RGB'); alt.save(f'{O}bolum-{w}-{i}.png'); s.evaluate("document.querySelector('.resim').style.visibility = document.querySelector('.ust').style.visibility = ''"); im = Image.new('RGB', (w, alt.height + 56)); im.paste(us, (0, 0)); im.paste(alt, (0, 56))
        else: im = im.crop((0, 0, int(x), h))
        print(f'{i:17}', pay(im)); s.evaluate("document.documentElement.classList.remove('olc')")
    kot = s.evaluate(OLC, '.sokak'); print('sayfa:', list(dict.fromkeys(kot))[:15] or 'temiz')
    for i in s.evaluate("[...document.querySelectorAll('main .tus-ana')].map((e) => e.closest('section').id).filter((i) => !['giris', 'iletisim'].includes(i))"):
        s.evaluate("(i) => document.querySelector(`#${i} .tus-ana`).click()", i); s.wait_for_timeout(900); A.append(Image.open(io.BytesIO(s.screenshot())).convert('RGB')); kot = s.evaluate(OLC, 'dialog.ayrinti'); print('ayrıntı', i, list(dict.fromkeys(kot))[:8] or 'temiz'); s.keyboard.press('Escape'); s.wait_for_timeout(200)
    for ad, M in (('sayfa', L), ('ayrinti', A)):
        n = 4 if w > 800 else 7; r = -(-len(M) // n); t = Image.new('RGB', (w * n, h * r)); [t.paste(im, (k % n * w, k // n * h)) for k, im in enumerate(M)]; t.thumbnail((2400, 2400)); t.save(f'{O}renk-{w}-{ad}.jpg', quality=88)
    print(H or 'hata yok'); b.close()
