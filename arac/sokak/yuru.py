# Sokakta yürüyüş: durak kareleri, aradaki kısa yürüyüşler, ışık grupları, derinlik ve Türkçe tabela.
#   python yuru.py dene <kare,...> <boy> <örnek>    küçük deneme (ör. ben,mini-redis:26)
#   python yuru.py durak,grup,yol                   hepsi; çıktı $CIKTI altına, var olan kare atlanır
# Sonra: python hazirla_sokak.py (web boyları, kısa filmler, src/sokak/yer.json)
from sokak import *
from topla import topla

SIRA = ['genis', 'hookguard', 'land-change', 'kerf', 'pano', 'docfiller', 'mini-redis', 'load-balancer', 'git-from-scratch', 'dns-resolver', 'infrared', 'fiat-shamir', 'ben', 'son']
SAAT = {a: round(.04 + .96 * i / (len(SIRA) - 1), 3) for i, a in enumerate(SIRA)}
UZUN = {'genis': 40, 'mini-redis': 54, 'ben': 44}          # bu duraktan sonraki yürüyüşün kare sayısı; diğerleri 28
B_SIRASI = ('load-balancer', 'git-from-scratch', 'dns-resolver', 'infrared', 'fiat-shamir', 'ben')


def yum(u): u = min(1., max(0., u)); return u * u * u * (u * (u * 6 - 15) + 10)
def yum1(u): u = min(1., max(0., u)); return u * u * (3 - 2 * u)


def yol(yer, a, b):
    """a durağından b durağına kamera kareleri; son kare tam b'dir"""
    A, B = durak(yer, a), durak(yer, b); n = UZUN.get(a, 28); ya, yb = A[3], B[3]; L = []
    if ya < -40: ya += 360
    if yb < -40: yb += 360
    if a == 'ben': yb += 360
    for i in range(n):
        u = (i + 1) / n; s = yum(u); d = s; k = 0.; y_ = s
        if a == 'genis': s = yum1(u * .97 + .03 * u); d = yum((u - .22) / .78); y_ = yum1(u)
        elif a == 'mini-redis': s = d = y_ = yum1(u)
        elif a == 'ben': d = yum(u * 1.0); s = yum1(u)
        else: k = 20. * math.sin(math.pi * s) ** 1.4 * (-1 if a in B_SIRASI or yb > 200 else -1)
        x, y, z = A[0] + (B[0] - A[0]) * s, A[1] + (B[1] - A[1]) * y_, A[2] + (B[2] - A[2]) * s
        if k: y += (.30 if y > 0 else -.30) * math.sin(math.pi * s) * -1        # yürürken cepheye biraz yaklaşır
        L.append(((x, y, z, ya + (yb - ya) * d + k, A[4] + (B[4] - A[4]) * d, A[5] + (B[5] - A[5]) * d), SAAT[a] + (SAAT[b] - SAAT[a]) * s))
    return L


def kare(ad, k, t, w, h, spp, kab=.02, bulanik=None):
    """tek kare; bulanik: (önceki, sonraki) kamera, hareket bulanıklığı için"""
    sc = bpy.context.scene; o = sc.camera; o.animation_data_clear(); o.data.animation_data_clear(); saat_ayari(t); sc.render.use_motion_blur = bool(bulanik)
    sc.frame_set(1)
    if bulanik:
        for f, q in zip((0, 1, 2), (bulanik[0], k, bulanik[1])): kamera(o, q); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.data.keyframe_insert('lens', frame=f); o.data.keyframe_insert('shift_y', frame=f)
        sc.render.motion_blur_shutter = .5; sc.frame_set(1)
    else: kamera(o, k)
    sc.render.filepath = str(CIKTI / ad); bpy.ops.render.render(write_still=True)


def ac(dil='en'):
    t = time.time(); yer, xs = kurulum(dil); topla(); kamera_kur(); print('sahne', round(time.time() - t, 1), 'sn', flush=True); return yer


PROJE = [a for a in SIRA if a not in ('genis', 'ben', 'son')]


def eksik(ad): return not (CIKTI / ad).exists()


def duraklar(yer, W=1800, spp=56):
    ayar(W, W, spp, .012)
    for dil, L in (('en', SIRA), ('tr', ['infrared'])):       # Türkçede yalnızca Infrared tabelası değişir
        dil_sec(dil)
        for a in L:
            ad = f'durak/{a}{"-tr" if dil == "tr" else ""}.png'; t = time.time()
            if eksik(ad): kare(ad, durak(yer, a), SAAT[a], W, W, spp); print(ad, round(time.time() - t, 1), 'sn', flush=True)
    dil_sec('en')


def izdus(P):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; bpy.context.view_layer.update(); return [world_to_camera_view(sc, sc.camera, Vector(q)) for q in P]


def tabela_bolgesi(yer, W):
    """Infrared tabelasının karedeki yeri, kenar payıyla (0-1, y aşağıdan)"""
    x, w, s, _ = yer['infrared']; q = [v for v in izdus([(X, Y, Z) for X in (x + .25, x + w - .25) for Y in (-G - .1, -G + .4) for Z in (ZT0 - .15, ZT1 + .3)]) if v.z > .1]
    if not q: return None
    a, b, c, d = min(v.x for v in q), max(v.x for v in q), min(v.y for v in q), max(v.y for v in q); a, b, c, d = max(0, a - .01), min(1, b + .01), max(0, c - .01), min(1, d + .01)
    return (a, b, c, d) if b - a > .01 and d - c > .01 else None


def yuruyusler(yer, W=900, spp=16):
    sc = bpy.context.scene; ayar(W, W, spp, .05); bolge = {}
    for dil, L in (('en', SIRA[:-1]), ('tr', ['dns-resolver', 'infrared'])):
        dil_sec(dil)
        for a in L:
            K_ = yol(yer, a, SIRA[SIRA.index(a) + 1]); kl = a + ('-tr' if dil == 'tr' else ''); t = time.time(); n = 0
            for i, (k, h) in enumerate(K_):
                ad = f'yol/{kl}/{i:03}.png'
                if not eksik(ad) and dil == 'en': continue
                if dil == 'tr':
                    kamera(sc.camera, k); r = tabela_bolgesi(yer, W); bolge[f'{a}/{i:03}'] = r
                    if not r or not eksik(ad): continue
                    sc.render.use_border = True; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = r
                kare(ad, k, h, W, W, spp, bulanik=(K_[max(0, i - 1)][0], K_[min(len(K_) - 1, i + 1)][0])); n += 1
            print(kl, n, 'kare', round(time.time() - t), 'sn', flush=True)
    sc.render.use_border = False; dil_sec('en'); (CIKTI / 'yol/bolge.json').write_text(json.dumps(bolge))


def isik_gruplari(yer, W=1400, spp=128):
    """genis karesi, her dükkânın ışığı ayrı; sonra sırayla yanmış hâlleri: grup/durum-00.png (karanlık) ... durum-12.png (hepsi)"""
    if not eksik('grup/durum-12.png'): return
    import numpy as np
    from topla import kok
    sc = bpy.context.scene; vl = bpy.context.view_layer; ids = ['gok', 'sokak'] + PROJE; ayar(W, W, spp, .01); sc.cycles.use_denoising = False; vl.cycles.denoising_store_passes = True
    for a in ids: vl.lightgroups.add(name=a)
    sc.world.lightgroup = 'gok'
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE', 'FONT', 'LIGHT'): a = o.get('no') or (o.get('kok') or kok(o))[1:]; o.lightgroup = a if a in PROJE else 'sokak'
    sc.use_nodes = True; t = sc.node_tree; t.nodes.clear(); rl = t.nodes.new('CompositorNodeRLayers'); fo = t.nodes.new('CompositorNodeOutputFile'); fo.base_path = str(CIKTI / 'grup'); fo.format.file_format = 'OPEN_EXR'; fo.format.color_mode = 'RGB'; fo.file_slots.clear()
    t.links.new(rl.outputs['Image'], t.nodes.new('CompositorNodeComposite').inputs[0])
    for a in ids:
        d = t.nodes.new('CompositorNodeDenoise'); t.links.new(rl.outputs[f'Combined_{a}'], d.inputs['Image']); t.links.new(rl.outputs['Denoising Normal'], d.inputs['Normal']); t.links.new(rl.outputs['Denoising Albedo'], d.inputs['Albedo'])
        fo.file_slots.new(a + '_'); t.links.new(d.outputs[0], fo.inputs[-1])
    kare('grup/tam.png', durak(yer, 'genis'), SAAT['genis'], W, W, spp); sc.use_nodes = False; sc.cycles.use_denoising = True
    top = np.zeros(W * W * 4, np.float32); im = bpy.data.images.new('durum', W, W, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'
    for i, a in enumerate(ids):
        e = bpy.data.images.load(str(next((CIKTI / 'grup').glob(f'{a}_*.exr')))); v = np.empty(W * W * 4, np.float32); e.pixels.foreach_get(v); bpy.data.images.remove(e)
        top += np.maximum(v, 0); top[3::4] = 1; im.pixels.foreach_set(top); im.update(); im.save_render(str(CIKTI / f'grup/durum-{i:02}.png'), scene=sc)
    (CIKTI / 'grup/sira.json').write_text(json.dumps(ids)); print('gruplar tamam', flush=True)


def yerler(yer):
    """tıklanan yerler: genis karesinde dükkân cepheleri, son karesinde posta kutusu (0-1000, y yukarıdan)"""
    o = bpy.context.scene.camera; ayar(1000, 1000, 1); f = lambda P: [[round(v.x * 1000), round(1000 - v.y * 1000)] for v in izdus(P)]; r = {'genis': {}}
    kamera(o, durak(yer, 'genis'))
    for a in PROJE: x, w, s, _ = yer[a]; y = s * (G - .1); r['genis'][a] = f([(x, y, 0), (x + w, y, 0), (x + w, y, 3.75), (x, y, 3.75)])
    kamera(o, durak(yer, 'son')); q = f([(X, Y, Z) for X in (-2.52, -2.08) for Y in (-3.0, -2.6) for Z in (0, 1.42)]); xs, ys = [v[0] for v in q], [v[1] for v in q]
    r['posta'] = [[min(xs), min(ys)], [max(xs), min(ys)], [max(xs), max(ys)], [min(xs), max(ys)]]; (CIKTI / 'yerler.json').write_text(json.dumps(r))


if __name__ == '__main__':
    ne = sys.argv[1]; CIKTI.mkdir(parents=True, exist_ok=True); yer = ac()
    if ne == 'dene':
        W, spp = int(sys.argv[3]), int(sys.argv[4]); ayar(W, W, spp)
        for q in sys.argv[2].split(','):
            t = time.time()
            if ':' in q: a, i = q.split(':'); i = int(i); L = yol(yer, a, SIRA[SIRA.index(a) + 1]); kare(f'dene-{a}-{i}.png', *L[i], W, W, spp, bulanik=(L[max(0, i - 1)][0], L[min(len(L) - 1, i + 1)][0]))
            else: kare(f'dene-{q}.png', durak(yer, q), SAAT[q], W, W, spp)
            print(q, round(time.time() - t, 1), 'sn', flush=True)
    else:
        yerler(yer)
        for a in ne.split(','): {'durak': duraklar, 'grup': isik_gruplari, 'yol': yuruyusler}[a](yer); print(a, 'bitti', flush=True)
