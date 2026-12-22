# Vitrinlerde kullanılan iki doku: yazısız form ve yapay termal görüntü. python doku.py
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
B = Path(__file__).parent
W, H = 1040, 1470
im = Image.new('RGB', (W, H), '#f2efe6'); d = ImageDraw.Draw(im); k = '#2b2f33'; g = '#a9a69c'; s = '#f3c94b'
d.rounded_rectangle((90, 230, 560, 268), 6, fill=k); d.rounded_rectangle((90, 292, 330, 308), 4, fill=g); d.line((90, 345, W - 90, 345), fill=k, width=4)
r = np.random.default_rng(4)
for i in range(8):
    y = 392 + i * 66; d.rounded_rectangle((90, y, 90 + int(r.integers(110, 190)), y + 17), 4, fill=g)
    if i in (1, 3, 4, 6): d.rounded_rectangle((330, y - 12, 330 + int(r.integers(230, 430)), y + 30), 6, fill=s)
    else: d.rounded_rectangle((330, y, 330 + int(r.integers(180, 420)), y + 17), 4, fill='#6f716f')
    d.line((90, y + 44, W - 90, y + 44), fill='#d8d4c8', width=2)
y = 960; d.rectangle((90, y, W - 90, y + 46), fill='#dcd8cc')
for x, w in ((110, 180), (560, 90), (760, 130)): d.rounded_rectangle((x, y + 15, x + w, y + 31), 4, fill=k)
for i in range(5):
    y = 1030 + i * 54
    for x, a, b in ((110, 160, 360), (560, 40, 80), (760, 90, 170)): d.rounded_rectangle((x, y, x + int(r.integers(a, b)), y + 14), 4, fill='#7b7c78')
    d.line((90, y + 34, W - 90, y + 34), fill='#d8d4c8', width=2)
im.save(B / 'form_notr.png')
# termal: dört ayrı kare, 2x2. Isı, uzuvların uzaklık alanından gelir; kamera gibi düşük çözünürlükte
N = 512; X, Y = np.meshgrid(np.linspace(-1, 1, N), np.linspace(1, -1, N))
def kap(a, b, ra, rb, isi, yum=.02):
    (x0, y0), (x1, y1) = a, b; dx, dy = x1 - x0, y1 - y0; t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
    d = np.hypot(X - x0 - t * dx, Y - y0 - t * dy) - (ra + (rb - ra) * t); return isi * np.clip(.5 - d / yum, 0, 1) * (1 - .18 * np.clip(d / .05 + 1, 0, 1))
def insan(cx, taban, b, faz, yon=1):
    P = lambda x, y: (cx + yon * x * b, taban + y * b); s_ = np.sin(faz); c_ = np.cos(faz); r_ = []
    kal, om = (0, .92), (.03, 1.42)
    for q in (s_, -s_):
        diz = (.30 * q + .04, .50); ayak = (.42 * q - .10 * max(0, -q), .04 + .12 * max(0, -q)); r_ += [kap(P(*kal), P(*diz), .095 * b, .070 * b, .60), kap(P(*diz), P(*ayak), .066 * b, .042 * b, .55), kap(P(*ayak), P(ayak[0] + .12, ayak[1] - .01), .035 * b, .03 * b, .42)]
        dir_ = (-.24 * q, 1.12); el = (-.36 * q + .10, .90); r_ += [kap(P(*om), P(*dir_), .058 * b, .046 * b, .62), kap(P(*dir_), P(*el), .044 * b, .034 * b, .70), kap(P(*el), P(el[0] + .02, el[1] - .03), .036 * b, .03 * b, .95)]
    r_ += [kap(P(0, .95), P(.02, 1.36), .125 * b, .155 * b, .66), kap(P(.03, 1.44), P(.04, 1.56), .05 * b, .05 * b, .92), kap(P(.05, 1.63), P(.055, 1.70), .088 * b, .092 * b, 1.0)]
    return np.maximum.reduce(r_)
def araba(cx, y, b): return np.maximum.reduce([kap((cx - .5 * b, y + .16 * b), (cx + .5 * b, y + .16 * b), .15 * b, .13 * b, .34), kap((cx - .22 * b, y + .34 * b), (cx + .2 * b, y + .34 * b), .12 * b, .11 * b, .26), kap((cx + .42 * b, y + .19 * b), (cx + .55 * b, y + .17 * b), .10 * b, .08 * b, .82, .12), kap((cx - .34 * b, y), (cx - .33 * b, y), .10 * b, .10 * b, .74), kap((cx + .34 * b, y), (cx + .35 * b, y), .10 * b, .10 * b, .78)])
sahne = [np.maximum(insan(-.38, -.82, .74, .9), insan(.36, -.74, .66, 2.3, -1)), np.maximum(insan(.02, -.88, .86, 1.25), .8 * insan(-.70, -.5, .36, .5)),
         np.maximum(araba(-.18, -.42, .9), insan(.62, -.62, .55, .8, -1)), np.maximum.reduce([insan(-.5, -.66, .56, .4), insan(-.08, -.7, .6, 1.9), insan(.46, -.74, .66, 1.2, -1)])]
M = np.array([(0, 0, 4), (28, 16, 68), (79, 18, 123), (129, 37, 129), (181, 54, 122), (229, 80, 100), (251, 135, 97), (254, 194, 135), (252, 253, 191)], float) / 255
tam = np.zeros((N * 2, N * 2, 3), np.uint8)
for i, a in enumerate(sahne):
    yer = np.clip((-.1 - Y) * 3, 0, 1); bina = .07 * ((np.sin(X * (3 + i) + i * 2) > .1) & (Y > -.05) & (Y < .5 + .2 * np.sin(i)))
    z = .10 + .09 * yer + bina + .03 * np.sin(X * 5 + i * 1.7) * yer + .86 * a; yans = np.roll(a[::-1], int(N * .30), 0) * .10 * yer
    z = np.maximum(z, z * 0 + .10 + .09 * yer + yans); im = Image.fromarray((np.clip(z, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3.2)).resize((128, 128), Image.BOX)
    z = np.asarray(im, float) / 255 + r.normal(0, .012, (128, 128)); z = np.asarray(Image.fromarray((np.clip(z, 0, 1) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC), float) / 255
    u = np.clip(z, 0, 1) * 8; j = np.minimum(u.astype(int), 7); f = (u - j)[..., None]; tam[(i // 2) * N:(i // 2 + 1) * N, (i % 2) * N:(i % 2 + 1) * N] = ((M[j] * (1 - f) + M[j + 1] * f) * 255).astype(np.uint8)
Image.fromarray(tam).save(B / 'termal.png'); print('tamam')

# ekran: evdeki monitörde duran gerçek bir kod parçası (HookGuard, backend/model.py)
import re, sys
from PIL import ImageFont
KOD = Path(sys.argv[1]) if len(sys.argv) > 1 else None
if KOD and KOD.exists():
    f = ImageFont.truetype('consola.ttf', 27); im = Image.new('RGB', (1280, 760), '#10161c'); d = ImageDraw.Draw(im); d.rectangle((0, 0, 210, 760), fill='#0b1015'); d.rectangle((0, 0, 1280, 40), fill='#0b1015')
    for i in range(13): d.rounded_rectangle((26 + 18 * (i % 3 > 0), 70 + i * 42, 26 + 18 * (i % 3 > 0) + 60 + (i * 37) % 80, 82 + i * 42), 4, fill='#35505c' if i != 4 else '#7fb7b0')
    for i, l in enumerate(KOD.read_text(encoding='utf-8').splitlines()[44:66]):
        x = 236
        for q in re.findall(r"#.*|'[^']*'|\"[^\"]*\"|\w+|\s+|[^\w\s]", l.replace('\t', '    ')):
            c = '#5f7a80' if q[0] == '#' else '#c9b36b' if q[0] in '\'"' else '#79b8d8' if q in ('def', 'return', 'for', 'in', 'if', 'else', 'import', 'from', 'with', 'as', 'not', 'None', 'True', 'False') else '#d98f6a' if q.isdigit() else '#cfdadb'
            d.text((x, 58 + i * 31), q, font=f, fill=c); x += d.textlength(q, font=f)
    im.save(B / 'ekran.png')

# evin duvarındaki üç çerçeve: Land Change'in kullandığı uydu görüntüleri
for i, ad in enumerate(('cairo-2025', 'istanbul-airport-2025', 'beijing-2025')):
    Image.open(B.parents[1] / f'public/gorsel/lc/{ad}.webp').convert('RGB').resize((640, 640), Image.LANCZOS).save(B / f'uydu-{i}.png')
