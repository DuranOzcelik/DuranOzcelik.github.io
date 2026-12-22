# yuru.py çıktılarını siteye hazırlar: durak kareleri, ışık katmanları, kısa filmler (ileri ve geri), src/sokak/yer.json
#   python hazirla_sokak.py <render klasörü> [durak,isik,yol]     sistem Python'u: Pillow, numpy, ffmpeg
import json, os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = Path(sys.argv[1]); NE = (sys.argv[2] if len(sys.argv) > 2 else 'durak,isik,yol').split(','); W = Path(__file__).resolve().parents[2]; H = W / 'public/sokak'
FF = os.environ.get('FFMPEG', 'ffmpeg')
for k in ('isik', 'yol'): (H / k).mkdir(parents=True, exist_ok=True)
ac = lambda p: Image.open(p).convert('RGB')


def durak(ad):      # duran resim. Kızılötesi tabelasının kenarı küçük film karelerinde kırmızı parlar, büyük resimde sönük kalır; film bitince tabela değişmesin diye aynı parlama verilir
    im = ac(R / f'durak/{ad}.png')
    if not ad.startswith('infrared'): return im
    k = im.width / 1800; b = tuple(round(v * k) for v in (700, 570, 1110, 660)); d = np.asarray(im.crop(b), np.float32) / 255; r, g = d[..., 0], d[..., 1]; harf = np.clip((r - .8) / .15, 0, 1) * np.clip((r - g) / .12, 0, 1)
    y = np.asarray(Image.fromarray((harf * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(k)), np.float32)[..., None] / 255; o = 1 - (1 - d) * (1 - (1 - np.exp(-y * np.array([4, 1, .8], np.float32))) * (1 - harf)[..., None])
    im.paste(Image.fromarray((o.clip(0, 1) * 255).round().astype(np.uint8)), b[:2]); return im


if 'durak' in NE:
    for f in sorted((R / 'durak').glob('*.png')):
        im = durak(f.stem)
        for b in (900, 1800): im.resize((b, b), Image.LANCZOS).save(H / f'{f.stem}-{b}.webp', quality=80 if b == 900 else 76, method=6)
        print(f.stem, (H / f'{f.stem}-900.webp').stat().st_size // 1024, (H / f'{f.stem}-1800.webp').stat().st_size // 1024, 'KB')

if 'isik' in NE:       # her adımın bir öncekine göre eklediği ışık, ekran değerleriyle; üst üste toplanınca kare tamamlanır
    ids = json.loads((R / 'grup/sira.json').read_text()); d = [np.asarray(ac(R / f'grup/durum-{i:02}.png').resize((1200, 1200), Image.LANCZOS), np.int16) for i in range(len(ids))]
    Image.fromarray(d[0].astype(np.uint8)).save(H / 'isik/kapali.webp', quality=80, method=6); L = []
    for i, a in enumerate(ids[1:], 1):
        f = np.clip(d[i] - d[i - 1], 0, 255).astype(np.uint8); y, x = np.nonzero(f.max(2) > 3); x0, x1, y0, y1 = x.min() // 12 * 12, min(1200, -(-(x.max() + 1) // 12) * 12), y.min() // 12 * 12, min(1200, -(-(y.max() + 1) // 12) * 12)
        Image.fromarray(f[y0:y1, x0:x1]).save(H / f'isik/{a}.webp', quality=78, method=6); L.append([a] + [int(v) / 12 for v in (x0, y0, x1 - x0, y1 - y0)]); print(a, L[-1][1:], (H / f'isik/{a}.webp').stat().st_size // 1024, 'KB')
    top = d[0] + sum(np.clip(d[i] - d[i - 1], 0, 255) for i in range(1, len(ids))); print('toplam farkı (ortalama, en çok)', np.abs(np.clip(top, 0, 255) - d[-1]).mean().round(3), np.abs(np.clip(top, 0, 255) - d[-1]).max())
    y = json.loads((R / 'yerler.json').read_text()); (W / 'src/sokak/yer.json').write_text(json.dumps({'isik': L, **y}), encoding='utf-8')


def film(kareler, cik):
    g = kareler[0].width; p = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{g}x{g}', '-r', '30', '-i', '-', '-an', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-g', '30', '-bf', '2',
                                             '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', str(cik)], stdin=subprocess.PIPE)
    for k in kareler: p.stdin.write(k.tobytes())
    p.stdin.close(); assert p.wait() == 0; print(cik.name, len(kareler), 'kare', cik.stat().st_size // 1024, 'KB')


if 'yol' in NE:
    from concurrent.futures import ThreadPoolExecutor
    bolge = json.loads((R / 'yol/bolge.json').read_text()) if (R / 'yol/bolge.json').exists() else {}; isler = []
    def yap(ad, tr):
        F = sorted((R / 'yol' / ad).glob('*.png')); K = [ac(f) for f in F]; g = K[0].width; bas = durak(ad + ('-tr' if tr and ad == 'infrared' else '')).resize((g, g), Image.LANCZOS)
        if tr:
            for i, f in enumerate(F):      # Türkçe tabela yalnızca kendi bölgesinde değişir, kenarı yumuşatılır
                r = bolge.get(f'{ad}/{f.stem}'); t = R / f'yol/{ad}-tr/{f.name}'
                if not r or not t.exists(): continue
                a, b, c, d = r[0] * g, r[1] * g, (1 - r[3]) * g, (1 - r[2]) * g; m = Image.new('L', (g, g)); ImageDraw.Draw(m).rectangle((a + 7, c + 7, b - 7, d - 7), fill=255); K[i].paste(ac(t), (0, 0), m.filter(ImageFilter.GaussianBlur(3)))
        ek = '-tr' if tr else ''; film(K, H / f'yol/{ad}{ek}.mp4'); film(K[-2::-1] + [bas], H / f'yol/{ad}{ek}-geri.mp4')
    for k in sorted((R / 'yol').iterdir()):
        n = {'genis': 40, 'mini-redis': 54, 'ben': 44}.get(k.name, 28)      # yuru.py'deki UZUN; yarım kalan yürüyüş atlanır
        if k.is_dir() and not k.name.endswith('-tr') and len(list(k.glob('*.png'))) < n: print(k.name, 'yarım, atlandı'); continue
        if k.is_dir() and not k.name.endswith('-tr'): isler.append((k.name, False))
        if k.is_dir() and k.name.endswith('-tr'): isler.append((k.name[:-3], True))
    with ThreadPoolExecutor(3) as h: list(h.map(lambda q: yap(*q), isler))
