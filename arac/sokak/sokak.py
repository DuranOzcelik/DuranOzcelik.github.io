# Sokak: on bir proje, on bir dükkân. Sahneyi kurar, durak karelerini ve yürüyüşü çizer.
#   python sokak.py dene <durak> <gen> <yuk> <ornek> [cikti.png]
from dukkan import *
import json, time

G = 3.5                     # cephelerin orta çizgiye uzaklığı
YAZI_KL = os.environ.get('YAZI_KL', str(Path(__file__).parent / 'yazi'))
CIKTI = Path(os.environ.get('CIKTI', '.'))
UST = (tau / 4, 0, 0)       # masada yatan nesneyi ayağa kaldırır, yüzü sokağa bakar


# ---------- tabela harfleri ----------
def altin(s, f, boy, ara=1.): return lambda g, x, z, w: yazi(s, f, boy, pirinc(.18), g, (x, -.025, z), h=.004, b=0, ara=ara, gen=w)
def emaye(s, f, boy, col='#f2efe6', ara=1., h=.012): return lambda g, x, z, w: yazi(s, f, boy, boya(col, .2, 0, .8), g, (x, -.03, z), h=h, b=.002, ara=ara, gen=w)


def celik(s, f, boy, ara=1.):
    def c(g, x, z, w):
        o = yazi(s, f, boy, metal('#d6d8da', .24, .12, .0004), g, (x, -.062, z), h=.016, b=.002, ara=ara, gen=w)
        for k in range(-3, 4): lathe([(0, 0), (.004, 0), (.004, .05), (0, .05)], demir(), g, (x + k * w * .1, -.02, z), UST, n=10)
    return c


def neon(s, f, boy, col, guc=9., ara=1.):
    def c(g, x, z, w):
        o = yazi(s, f, boy, isik_(col, guc), g, (x, -.075, z), h=0, b=.0085, ara=ara, gen=w); o.data.fill_mode = 'NONE'; o.data.bevel_resolution = 3
    return c


def hale(s, f, boy, col, guc=7., ara=1.):
    """arkadan aydınlanan harf: ışık harfin çevresinden duvara vurur"""
    def c(g, x, z, w):
        a = yazi(s, f, boy, demir('#0c0d0f', .3), g, (x, -.050, z), h=.018, b=.003, ara=ara, gen=w)
        b = yazi(s, f, boy, isik_(col, guc), g, (x, -.071, z), h=.002, b=0, ara=ara, gen=w); b.data.size = a.data.size
    return c


def ampullu(s, f, boy, ara=1.):
    def c(g, x, z, w):
        yazi(s, f, boy, pirinc(.18), g, (x, -.04, z), h=.014, b=.002, ara=ara, gen=w - .3)
        m = isik_('#ffcf8f', 22.); W, H = w + .30, .43; n = 26
        P = [(x - W / 2 + W * i / n, z + s_ * H / 2) for s_ in (-1, 1) for i in range(n + 1)] + [(x + s_ * W / 2, z - H / 2 + H * i / 4) for s_ in (-1, 1) for i in range(1, 4)]
        me = None
        for a, b in P:
            if me is None: me = lathe([(0, .016), (.009, .012), (.0125, 0), (.009, -.010), (0, -.012)], m, g, (a, -.036, b), UST, n=14).data
            else: add('ampul', me, None, g, (a, -.036, b), UST)
    return c


# ---------- vitrin nesneleri ----------
def olcek_mat(m, s):
    c = m.copy()
    for n in c.node_tree.nodes:
        if n.type == 'BUMP': n.inputs['Distance'].default_value *= s
    return c


NES = {}
def nes(ad, f):
    if ad not in NES:
        g = f(); pisir(g); NES[ad] = olcekle(g, .001); g.location = (0, 0, -40)
    return NES[ad]


def pisir(g):
    """boolean kesimleri ağa işler, kopyalar kesiciye bağlı kalmasın"""
    dg = bpy.context.evaluated_depsgraph_get()
    for o in list(agac(g)):
        if any(m.type == 'BOOLEAN' for m in o.modifiers):
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me


def koy(ad, f, p, loc, rot, s): return ikiz(nes(ad, f), p, loc, rot, s)


def V_olta(p, x0, x1, S, no):
    cx = (x0 + x1) / 2; sahne(x0, x1, p, S, no, (cx, 1.5), (boya('#0b2f33', .5, .1, 0), 2.35), 150)
    koy('olta', olta, p, (cx, .66, 1.50), (tau / 4, .10, -.22), .150); wire([(cx - .06, .66, 2.32), (cx - .06, .66, 3.0)], .003, duz('#dfe6e6'), p, smooth_=False)
    for i, (dx, z, s, a) in enumerate(((-1.05, 1.95, .055, .5), (-.78, 1.22, .045, -.3), (.86, 2.02, .05, -.6), (1.12, 1.35, .058, .35), (.72, .98, .036, .1))):
        if x0 + .2 < cx + dx < x1 - .2:
            koy('olta', olta, p, (cx + dx, .72, z), (tau / 4, a * .5, a), s); wire([(cx + dx, .72, z + s * 5.2), (cx + dx, .72, 3.0)], .0018, duz('#dfe6e6'), p, smooth_=False)
    for i in range(4):          # oltalar
        x = x1 - .22 - i * .085; wire([(x, .95 + i * .03, .53), (x - .03, 1.0, 1.4), (x - .05 - i * .02, 1.02, 2.2), (x - .12 - i * .05, 1.02, 2.78)], .011, boya(('#3a1d12', '#1b2b22', '#40200f', '#22201e')[i], .2, 0, .8), p, taper=[1.5, 1.1, .7, .25])
        lathe(rnd([(0, 0), (.019, 0), (.021, .12), (.017, .30), (0, .30)], .006), ahsap('#d2b07c', '#a27c48', 2, .6, 0), p, (x, .95 + i * .03, .53), n=24)
    for i in range(5):          # mantar şamandıralar
        lathe(rnd([(0, 0), (.05, .015), (.075, .07), (.05, .125), (0, .14)], .02), boya(('#b3261c', '#e8e2d2', '#d99a1f', '#b3261c', '#e8e2d2')[i], .25, 0, .6), p, (x0 + .30 + i * .17, .45 + .07 * (i % 2), ZE + .02), n=36)


def V_harita(p, x0, x1, S, no):
    cx = (x0 + x1) / 2 - .12; sahne(x0, x1, p, S, no, (cx, 1.35), (boya('#cfc8b4', .6, .1, 0), 2.45), 125)
    koy('kabartma', kabartma, p, (cx, .74, 1.42), (tau / 4 - .17, 0, .06), .073)
    a = ahsap('#a9794a', '#6b4526', 2)
    for s in (-.52, .52): wire([(cx + s, .62, .53), (cx + s * .62, .96, 2.32)], .022, a, p, smooth_=False)
    K(cx - .75, cx + .75, .52, .62, .585, .63, a, p, .006)
    st = lathe(rnd([(0, 0), (.15, 0), (.15, .42), (.142, .42), (.142, .02), (0, .02)], .006), pirinc(.28), p, (x1 - .32, .62, ZE + .02), n=48)
    r = random.Random(4)
    for i in range(8):
        a_ = tau * i / 8; k = lathe([(.012, 0), (.030, 0), (.030, .95 + .22 * r.random()), (.012, .95)], duz(('#ded6c2', '#cfd6cf', '#e6dfcf')[i % 3], .85), p, (x1 - .32 + .08 * math.cos(a_), .62 + .08 * math.sin(a_), ZE + .05), (r.uniform(-.09, .09), r.uniform(-.09, .09), 0), n=28)


def bicak(R=5.6, N_=40):
    """daire testere bıçağı: 40 diş, sert metal uçlar, genleşme yarıkları; ölçüler cm"""
    g = empty('bicak'); P = tau / N_; al = lambda r, a: (r * math.cos(a), r * math.sin(a)); L = []
    dis = [(0, 0), (.36, -.05), (.50, -.01), (.58, .08), (.61, .20), (.58, .32), (.50, .43), (.38, .55), (.22, .72), (.10, .87), (.03, .97)]
    for i in range(N_):
        for q, (d, u) in enumerate(dis):
            a = P * (i + u)
            if q == 4 and i % 10 == 5:      # yarık ve ucundaki delik
                w, rk = .028, R - 1.95; L += [al(R - d, a - w / (R - d)), al(rk + .14, a - w / rk)]
                cx, cy = al(rk, a); L += [(cx + .15 * math.cos(a + t), cy + .15 * math.sin(a + t)) for t in [-.2 - (tau - .4) * k / 26 for k in range(27)]]
                L += [al(rk + .14, a + w / rk), al(R - d, a + w / (R - d))]
            else: L.append(al(R - d, a))
    delik = [circ(.30, 48)] + [circ(.13, 28, *al(1.35, tau * k / 4 + .4)) for k in range(4)]
    for k in range(4):                      # titreşim kesikleri
        a0, a1, r_, w = tau * k / 4 - .30, tau * k / 4 + .30, 3.55, .035
        delik.append([al(r_ + w, a0 + (a1 - a0) * j / 24) for j in range(25)] + [al(r_ - w, a1 - (a1 - a0) * j / 24) for j in range(25)])
    m = turned('#d3d6da', .27, 30., .0005); b = m.node_tree.nodes['Principled BSDF']; t = m.node_tree.nodes.new('ShaderNodeTangent'); t.direction_type, t.axis = 'RADIAL', 'Z'
    m.node_tree.links.new(t.outputs[0], b.inputs['Tangent']); b.inputs['Anisotropic'].default_value = .75
    plate([L] + delik, -.06, .06, m, g, b=.008, bres=1)
    uc = metal('#6c6f74', .34, .1, 0)
    for i in range(N_): a = P * i; box((.34, .10, .20), uc, g, (*al(R - .15, a - .010), 0), (0, 0, a - .06), b=.012, seg=1)
    k_ = boya('#9c1f16', .3, 0, .5); plate([circ(2.95, 120), circ(1.62, 90)], .060, .066, k_, g, b=.001, bres=0); y_ = boya('#f3ecdc', .4, 0, .2)
    for r_ in (2.84, 1.73): plate([circ(r_ + .018, 120), circ(r_ - .018, 120)], .066, .069, y_, g, b=.0005, bres=0)
    for s_, orta, yon in (('KERF 3.2 mm', tau / 4, -1), ('300 x 30  Z40', -tau / 4, 1)):      # bıçağın üstündeki yazı, çembere dizili
        n = len(s_)
        for j, h in enumerate(s_):
            if h != ' ': a = orta + yon * (j - (n - 1) / 2) * .185; yazi(h, 'archivo-black', .50, y_, g, (*al(2.29, a), .068), (0, 0, a + yon * tau / 4), h=.001, b=0)
    pr = metal('#b97f33', .2, .08, 0); lathe(rnd([(0, .06), (1.02, .06), (1.02, .17), (.94, .20), (0, .20)], .02), pr, g, n=90); lathe([(0, .20), (.50, .20), (.50, .44), (.45, .47), (0, .47)], pr, g, n=6, ang=20)
    return g


def V_testere(p, x0, x1, S, no):
    cx = (x0 + x1) / 2 - .05; sahne(x0, x1, p, S, no, (cx, 1.40), (boya('#d9cfb8', .6, .1, 0), 2.5), 120)
    koy('bicak', bicak, p, (cx, .60, 1.44), (tau / 4, 0, -.12), .152)
    wire([(cx, .66, .6), (cx, .66, 1.44)], .03, demir('#1b1d1f'), p, smooth_=False); lathe(rnd([(0, 0), (.26, 0), (.26, .025), (.05, .05), (0, .05)], .008), demir('#1b1d1f'), p, (cx, .66, ZE + .02), n=60)
    k = wood('#d8b98a', '#b08a58', 0, 12., .5); r = random.Random(2)
    for i in range(7):
        w, h = r.uniform(.42, .95), r.uniform(.9, 1.75); x = x0 + .35 + i * .06 if i < 4 else x1 - .55 + (i - 4) * .05
        K(x - w / 2 + .1, x + w / 2 + .1, 1.02 - i * .021, 1.038 - i * .021, ZE + .02, ZE + .02 + h, ahsap(('#cfa66c', '#b98a54', '#dcc08c', '#8a5a34')[i % 4], ('#a57842', '#8a5d30', '#b8945a', '#5a3820')[i % 4], 2, .5, .1), p, .002, 1)
    for i in range(5): K(x1 - .78 + .02 * i, x1 - .22 - .03 * i, .34, .52, ZE + .02 + i * .034, ZE + .052 + i * .034, ahsap('#cfa66c', '#a57842', 0, .5, .1), p, .003)


def ampul(p, loc, s=1., guc=5., no=None):
    g = empty('ampul', loc, (0, 0, 0), p); g.scale = (s, s, s)
    lathe(rnd([(0, 0), (.075, 0), (.075, .02), (.05, .035), (.045, .09), (0, .09)], .006), plastic('#e9e6dc', .18, 0, coat=.6), g, n=40)
    lathe([(.030, .09), (.032, .125), (.030, .13)], pirinc(.25), g, n=32)
    lathe([(.029, .13), (.034, .16), (.062, .21), (.074, .255), (.066, .305), (.036, .338), (0, .348)], pencere_cami(.0002), g, n=48)
    pts = [(.018 * math.sin(i * .9), .018 * math.cos(i * .9), .17 + .0032 * i) for i in range(34)]
    wire(pts, .0016, isik_('#ffb45e', 240.), g, smooth_=False)
    nokta((0, 0, .25), guc, '#ffb869', .02, g, etiket=no)
    return g


def V_pano(p, x0, x1, S, no):
    cx = (x0 + x1) / 2; sahne(x0, x1, p, S, no, (cx, 1.9), (boya('#d5d8d6', .5, .1, 0), 2.62, 0), 90)
    def telsiz():
        g = pano()
        for o in [o for o in agac(g) if o.name.startswith('tel')]: bpy.data.objects.remove(o)
        return g
    k_, zc = .112, 1.88; koy('pano', telsiz, p, (cx - .02, 1.16, zc), UST, k_)
    xs = [(-(5 * 1.77 + 3.54) / 2 + 3.54 + .885 + i * 1.77) * k_ + cx - .02 for i in range(5)]
    for i, x in enumerate(xs):       # her sigortadan bir lambaya kablo
        y = .60 + .12 * (i % 2); ampul(p, (x, y, ZE + .02), 1.25 + .12 * ((i * 2) % 3), 9., no); zt = zc - 3.9 * k_
        wire([(x, 1.16 - 2.3 * k_, zt + .03), (x, 1.16 - 2.3 * k_, zt - .10), (x, 1.10, zt - .30), (x + .015, 1.12, 1.0), (x, 1.10, .70), (x, 1.0, .56), (x, y + .20, ZE + .045), (x, y + .06, ZE + .055)], .0155, plastic(('#5b3a22', '#1f5f93')[i % 2], .32, 0), p)
    for i in range(3): lathe([(.09, 0), (.17, 0), (.17, .10), (.09, .10)], plastic(('#1f5f93', '#5b3a22', '#c9b23a')[i], .35, 0), p, (x0 + .33, .55, ZE + .02 + i * .105), n=60)


def V_form(p, x0, x1, S, no):
    cx = (x0 + x1) / 2 - .08; sahne(x0, x1, p, S, no, (cx, 1.4), (boya('#3a121b', .5, .1, 0), 2.45), 120)
    f = koy('form', form, p, (cx, .78, 1.44), (tau / 4 - .10, 0, .05), .115)
    kr = bpy.data.images.load(str(BURA / 'form_notr.png'))
    for o in agac(f):
        for sl in getattr(o, 'material_slots', []):
            for n in (sl.material.node_tree.nodes if sl.material else []):
                if n.type == 'TEX_IMAGE': n.image = kr
    koy('kalem', kalem, p, (cx + .98, .62, 1.22), (0, -tau / 4 + .22, .3), .105)
    r = random.Random(8)
    for q in range(2):
        for i in range(9 - q * 3): K(x0 + .16 + r.uniform(0, .03), x0 + .60 + r.uniform(0, .03), .38 + q * .30, .66 + q * .30, ZE + .02 + i * .038, ZE + .055 + i * .038, boya(('#7a2230', '#c9b896', '#2c3c3c', '#e2dccb')[(i + q) % 4], .5, 0, .1), p, .004)
    for i in range(3): lathe(rnd([(0, 0), (.045, 0), (.05, .05), (.028, .075), (.028, .10), (.034, .10), (.034, .115), (0, .115)], .006), boya(('#101418', '#5b1f2b', '#1d2f57')[i], .15, 0, .9), p, (cx - .42 + i * .16, .40, ZE + .02), n=36)


def anahtarcik():
    V, F = [], []; n = 18
    for k in range(n):
        a = tau * k / n
        for r_, z in ((.017, -.0011), (.017, .0011), (.008, .0011), (.008, -.0011)): V.append((r_ * math.cos(a), r_ * math.sin(a), z))
    for k in range(n):
        q, w = k * 4, ((k + 1) % n) * 4; F += [(q + j, w + j, w + (j + 1) % 4, q + (j + 1) % 4) for j in range(4)]
    for x0, x1, y0, y1 in ((-.0045, .0045, -.072, -.015), (.0045, .011, -.070, -.062), (.0045, .013, -.057, -.050), (.0045, .009, -.046, -.040)):
        q = len(V); V += [(x0, y0, -.001), (x1, y0, -.001), (x1, y1, -.001), (x0, y1, -.001), (x0, y0, .001), (x1, y0, .001), (x1, y1, .001), (x0, y1, .001)]
        F += [(q, q + 1, q + 5, q + 4), (q + 4, q + 5, q + 6, q + 7), (q + 1, q + 2, q + 6, q + 5), (q + 3, q, q + 4, q + 7)]
    me = bpy.data.meshes.new('anahtarcik'); me.from_pydata(V, [], F); return me


def V_anahtar(p, x0, x1, S, no):
    cx = (x0 + x1) / 2; sahne(x0, x1, p, S, no, (cx, 1.5), (boya('#d6cbb4', .6, .1, 0), 2.62, 0), 135)
    b_ = koy('anahtar', anahtar, p, (cx - .05, .58, 1.06), (tau / 4, .05, -.10), .104)
    for o in agac(b_):
        for sl in getattr(o, 'material_slots', []):
            if o.parent and o.parent.name.startswith('dis') and sl.material and sl.material.name.startswith('metal'): sl.material = metal('#8a5a22', .2, .08, 0)
    wire([(cx + .05, .56, 2.36), (cx + .05, .56, 3.0)], .004, demir(), p, smooth_=False)
    me = anahtarcik(); mt = [metal('#cdbb8f', .24, .16, .0002), metal('#c7c9cc', .22, .16, .0002), metal('#b98a4a', .28, .16, .0002)]; r = random.Random(5); d = pirinc()
    nx = int((x1 - x0 - .3) / .19)
    for i in range(nx):
        for j in range(9):
            x, z = x0 + .24 + i * .19, 2.46 - j * .215
            o = add('anahtarcik', me.copy() if False else me, None, p, (x, 1.168, z), (tau / 4, r.uniform(-.09, .09), 0)); o.scale = (1.9,) * 3
            if not me.materials: me.materials.append(mt[0])
            o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = r.choice(mt)
            if i % 1 == 0: lathe([(0, 0), (.004, 0), (.004, .03), (0, .03)], d, p, (x, 1.18, z + .018), UST, n=8) if j == 0 else None


def terazi(p, loc, s=1.):
    g = empty('terazi', loc, (0, 0, 0), p); g.scale = (s, s, s); b = metal('#b97f33', .17, .08, 0)
    lathe(rnd([(0, 0), (.30, 0), (.30, .03), (.24, .05), (.22, .09), (.10, .13), (.06, .18), (.045, .30), (.035, .32), (.035, .92), (.05, .95), (.05, .98), (.03, 1.0), (.03, 1.12), (.045, 1.15), (.02, 1.22), (0, 1.24)], .012), b, g, n=80)
    e = empty('kol', (0, 0, 1.06), (0, 0, 0), g)
    plate([[(-.74, .012), (-.4, .045), (-.08, .075), (.08, .075), (.4, .045), (.74, .012), (.74, -.012), (.4, -.028), (.08, -.05), (-.08, -.05), (-.4, -.028), (-.74, -.012)]], -.012, .012, b, e, rot=UST, b=.004)
    lathe(rnd([(0, -.03), (.03, -.03), (.03, .03), (0, .03)], .006), b, e, (0, 0, 0), UST, n=32)
    for sg in (-1, 1):
        k = empty('kefe', (sg * .72, 0, -.005), (0, 0, 0), e)
        for i in range(3):
            a = tau * i / 3 + .5; wire([(0, 0, 0), (.21 * math.cos(a), .21 * math.sin(a), -.60)], .0035, b, k, smooth_=False)
        lathe(rnd([(0, -.665), (.10, -.655), (.20, -.62), (.225, -.60), (.218, -.598), (.19, -.612), (.10, -.645), (0, -.655)], .004), b, k, n=72)
        for j, (dx, r_) in enumerate(((-.07, .062), (.075, .05)) if sg < 0 else ((0, .045), (.10, .038), (-.09, .052))):
            lathe(rnd([(0, 0), (r_, 0), (r_, 1.5 * r_), (.5 * r_, 1.62 * r_), (.33 * r_, 1.9 * r_), (.55 * r_, 2.3 * r_), (.4 * r_, 2.75 * r_), (0, 2.85 * r_)], .006), b, k, (dx, .02 * j, -.645), n=48)
    return g


def V_terazi(p, x0, x1, S, no):
    cx = (x0 + x1) / 2; sahne(x0, x1, p, S, no, (cx, 1.35), (boya('#131f3b', .5, .1, 0), 2.45), 135)
    K(cx - .45, cx + .45, .66, 1.10, ZE + .02, ZE + .24, ahsap('#7d5332', '#3d2415', 0, .35, .5), p, .012); terazi(p, (cx, .86, ZE + .24), 1.18)
    koy('agirlik', agirlik, p, (cx + .02, .40, ZE + .02), (0, 0, 0), .082)


def saat(p, loc, r_, sa, dk, kasa, yuz='#efeadb', ton='#16181b', tip=0):
    g = empty('saat', loc, (0, 0, 0), p); u = empty('u', (0, 0, 0), UST, g)
    lathe(rnd([(0, 0), (r_ * 1.10, 0), (r_ * 1.13, r_ * .10), (r_ * 1.10, r_ * .24), (r_ * 1.02, r_ * .27), (r_ * .98, r_ * .20), (r_ * .98, r_ * .12), (0, r_ * .12)], r_ * .03), kasa, u, n=120)
    zf = r_ * .125; lathe([(0, zf), (r_ * .975, zf)], duz(yuz, .55), u, n=80); m = duz(ton, .4)
    for i in range(60):
        a = tau * i / 60; b5 = i % 5 == 0; L, W = (r_ * .15, r_ * .034) if b5 else (r_ * .05, r_ * .010)
        if tip == 1 and not b5: continue
        rr = r_ * .92 - L / 2; box((W, L, r_ * .006), m, u, (rr * math.sin(a), rr * math.cos(a), zf), (0, 0, -a), b=0)
    for a, L, W, z in ((tau * ((sa % 12) + dk / 60) / 12, r_ * .52, r_ * .055, .018), (tau * dk / 60, r_ * .80, r_ * .036, .034)):
        h = empty('ibre', (0, 0, zf + r_ * z), (0, 0, -a), u); plate([[(-W / 2, -r_ * .14), (-W / 2 * .8, L * .8), (0, L), (W / 2 * .8, L * .8), (W / 2, -r_ * .14)]], 0, r_ * .012, m, h, b=r_ * .002, bres=1)
    lathe([(0, zf + r_ * .06), (r_ * .035, zf + r_ * .055), (r_ * .04, zf)], pirinc(), u, n=24)
    lathe([(0, r_ * .30), (r_ * .5, r_ * .285), (r_ * .99, r_ * .235)], pencere_cami(.0002), u, n=80)
    return g


def V_saat(p, x0, x1, S, no):
    cx = (x0 + x1) / 2 - .05; sahne(x0, x1, p, S, no, (cx, 1.5), (boya('#3b3f3c', .55, .1, 0), 2.66, 0), 120)
    pr, ce, wa, si = pirinc(.18), metal('#cfd2d4', .16, .1, .0002), ahsap('#7d5332', '#3d2415', 0, .35, .5), boya('#111315', .2, 0, .8)
    saat(p, (cx, 1.02, 1.62), .62, 10, 9, pr)
    r = random.Random(6)
    for i, (dx, z, q, k, y_) in enumerate(((-1.08, 2.22, .24, ce, 0), (-1.02, 1.62, .20, si, 0), (-1.16, 1.08, .27, wa, 0), (-.62, .84, .15, pr, 1), (1.02, 2.20, .27, wa, 0), (1.18, 1.60, .19, pr, 0), (1.02, 1.06, .23, si, 1), (.56, .82, .14, ce, 0), (-.66, 2.42, .13, si, 1), (.64, 2.42, .12, ce, 0), (-1.5, 1.9, .16, pr, 0), (1.52, 1.98, .15, ce, 1))):
        if x0 + q + .1 < cx + dx < x1 - q - .1: saat(p, (cx + dx, 1.15, z), q, r.randint(1, 12), r.randint(0, 59), k, ('#efeadb', '#14171b')[y_], ('#16181b', '#f1ede0')[y_], i % 2)
    for i in range(3):          # masa saatleri
        x = cx - .55 + i * .55; lathe(rnd([(0, 0), (.12, 0), (.12, .02), (.03, .03), (.03, .07), (0, .07)], .006), pr, p, (x, .48, ZE + .02), n=40); saat(p, (x, .52, ZE + .02 + .19), .125, r.randint(1, 12), r.randint(0, 59), (pr, ce, pr)[i])


def V_kadran(p, x0, x1, S, no):
    cx = (x0 + x1) / 2; sahne(x0, x1, p, S, no, (cx, 1.42), (boya('#16302b', .5, .1, 0), 2.5), 130)
    koy('kadran', kadran, p, (cx, .92, 1.44), (tau / 4 - .06, 0, -.12), .128)
    b = plastic('#121314', .2, .0, 20, coat=.5, var=0)      # ahize ve kıvırcık kordon
    a = empty('ahize', (cx + 1.12, .52, ZE + .05), (0, 0, .5), p)
    wire([(-.26, 0, .12), (-.22, 0, .17), (0, 0, .20), (.22, 0, .17), (.26, 0, .12)], .034, b, a)
    for s in (-1, 1): lathe(rnd([(0, 0), (.072, 0), (.078, .03), (.05, .09), (.03, .11), (0, .11)], .01), b, a, (s * .26, 0, .0), n=48)
    wire([(cx + 1.0 + .0045 * i - .024 * math.cos(i * .9), .46 + .024 * math.sin(i * .9), ZE + .05 + .0002 * i) for i in range(-190, 0)], .006, b, p, smooth_=False)
    for i in range(6): K(x0 + .18, x0 + .46, .42, .80, ZE + .02 + i * .052, ZE + .068 + i * .052, boya(('#c9b046', '#e2dccb', '#c9b046', '#9db3a8')[i % 4], .5, 0, .1), p, .004)


def V_mercek(p, x0, x1, S, no):
    cx = (x0 + x1) / 2; S['on_guc'] = 260; sahne(x0, x1, p, S, no, (cx, 1.35), (boya('#241433', .4, .1, 0), 2.62, 0), 160)
    k = koy('mercek', mercek, p, (cx, 1.08, 1.36), (tau / 4, 0, -.16), .158)
    kor = N('kor'); se = kor.n('SeparateXYZ'); kor.l(kor.co.outputs['Object'], se.inputs[0]); ra = kor.math('SQRT', kor.math('ADD', kor.math('POWER', se.outputs[0], 2.), kor.math('POWER', se.outputs[1], 2.)))
    kor.set(Base_Color='#000000', Emission_Color=kor.ramp(kor.math('MULTIPLY', ra, 1 / 2.6), [(0, '#fff0b8'), (.25, '#ff9a4a'), (.55, '#c2306e'), (.9, '#2a0c4a')]), Emission_Strength=5.)
    for o in agac(k):
        for sl in getattr(o, 'material_slots', []):
            if sl.material and sl.material.name.startswith('flat') and max(sl.material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:3]) < .001: sl.material = kor.m
    for s in (-.42, .42): K(cx + s - .04, cx + s + .04, .55, 1.0, ZE + .02, ZE + .24, demir('#17181b'), p, .008)
    im = bpy.data.images.load(str(BURA / 'termal.png')); m = N('ekran'); t = m.n('TexImage', image=im); m.l(m.co.outputs['UV'], t.inputs[0])
    m.set(Base_Color='#000000', Roughness=.12, Emission_Color=t.outputs[0], Emission_Strength=2.4)
    for q, (a, b, c, d) in enumerate(((x0 + .16, x0 + .16 + .92, 1.62, 2.40), (x1 - .16 - .92, x1 - .16, 1.62, 2.40), (x0 + .16, x0 + .92, .86, 1.50), (x1 - .92, x1 - .16, .86, 1.50))):
        K(a - .02, b + .02, 1.13, 1.18, c - .02, d + .02, demir('#0a0a0c', .3), p, .006); o = ag([(a, 1.128, c), (b, 1.128, c), (b, 1.128, d), (a, 1.128, d)], [(0, 1, 2, 3)], m.m, p, ad='ekran')
        uv = o.data.uv_layers.new(); u0, v0 = (q % 2) * .5, (q // 2) * .5
        for i, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = (u0 + u * .5, v0 + v * .5)
    alan((cx, .95, 2.3), (cx, .3, .6), 1.6, .4, 14, '#ff6a3c', p, no)


def perde_kivrim(p, x0, x1, y, z0, z1, mat, kat=.085, der=.035):
    n = int((x1 - x0) / .008); V = []
    for z, k in ((z0, 1.), (z0 + (z1 - z0) * .5, .85), (z1, .6)):
        for i in range(n + 1): x = x0 + (x1 - x0) * i / n; V.append((x, y + der * k * math.sin(x / kat * tau + .6 * math.sin(x * 5)) + .012 * math.sin(x * 23), z))
    ag(V, [(r_ * (n + 1) + i, r_ * (n + 1) + i + 1, (r_ + 1) * (n + 1) + i + 1, (r_ + 1) * (n + 1) + i) for r_ in range(2) for i in range(n)], mat, p, yumusak=True, ang=80, ad='perde')


def V_para(p, x0, x1, S, no):
    cx = (x0 + x1) / 2; kd = kumas('#8a0f1e'); sahne(x0, x1, p, S, no, (cx, 1.35), None, 150)
    perde_kivrim(p, x0 + .06, x1 - .06, 1.18, ZE, 2.85, kd); perde_kivrim(p, x0 + .06, x0 + .50, .50, ZE, 2.85, kd, .07, .045); perde_kivrim(p, x1 - .50, x1 - .06, .50, ZE, 2.85, kd, .07, .045)
    n = 90; V = []                                            # üst volan
    for z in (2.86, 2.62):
        for i in range(n + 1): u = i / n; x = x0 + .06 + (x1 - x0 - .12) * u; V.append((x, .42 + .02 * math.sin(x * 60), z if z > 2.7 else z - .10 * abs(math.sin(u * math.pi * 4))))
    ag(V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], kd, p, yumusak=True, ang=80)
    koy('para0', lambda: para('0'), p, (cx - .52, .86, 1.36), (tau / 4, 0, .16), .315); koy('para1', lambda: para('1'), p, (cx + .54, .74, 1.20), (tau / 4 - .05, -.16, -.24), .315)
    for x, z in ((cx - .52, ZE + .02), (cx + .54, ZE + .02)): lathe(rnd([(0, 0), (.24, 0), (.24, .03), (.10, .05), (.08, .14), (0, .14)], .01), boya('#0e0c0b', .15, 0, .9), p, (x, .80, z), n=60)
    k = empty('sapka', (cx + 1.18, .56, ZE + .02), (0, 0, 0), p)     # silindir şapka
    lathe(rnd([(.0, .0), (.17, .0), (.175, .24), (.165, .26), (.135, .26), (.135, .02)], .008), kumas('#0b0b0d', .5), k, n=80); lathe(rnd([(.13, .25), (.24, .262), (.245, .270), (.13, .262)], .004), kumas('#0b0b0d', .5), k, n=80)


def V_ev(p, x0, x1, S, no):
    pass


# ---------- dükkânlar: x sırasıyla ----------
def tanim():
    A, B = [], []
    dk = lambda c, **k: boya(c, .27, .5, .35, .0006)
    A.append(dict(id='hookguard', w=5.4, m=dk('#0c4245'), kapi='sag', taban='pano', V=V_olta, tabela_yaz=altin('HookGuard', 'abril-fatface', .47), cephe=('tugla', '#5d3226', '#8a5240', '#7f786c'), panjur=None, ic='#8fa09a', raf_tip='kutu', isaret=('olta', olta, .062, 0), dograma='#d9d5c8', ust_en=.40, sutun=0, bolme=3))
    A.append(dict(id='land-change', w=5.2, m=dk('#2d4a2b'), kapi='sol', V=V_harita, tabela_yaz=emaye('Land Change', 'marcellus', .44, ara=1.04), cephe=('siva', '#b9b29d'), panjur='#35523a', ic='#b7b39c', raf_tip='kitap', isaret=('kabartma', kabartma, .030, 0), stil=1, ust_en=.5, sutun=2, bolme=1))
    A.append(dict(id='kerf', w=5.6, m=ahsap('#6e4526', '#2f1b0f', 2, .34, .5), kapi='sag', V=V_testere, tabela_yaz=emaye('Kerf', 'archivo-black', .50, '#f3e9d6', 1.03, .02), cephe=('tugla', '#4a3a33', '#75604f', '#6d675d'), ic='#c4b08c', raf_tip='kutu', raf_renk=('#cfa66c', '#8a5a34', '#dcc08c', '#6b4526', '#b98a54'), isaret=('bicak', bicak, .056, 0), balkon=1, sutun=1, bolme=1, ust=False))
    A.append(dict(id='pano', w=5.2, m=boya('#2a3946', .34, .5, .2), kapi='sol', taban='pano', V=V_pano, tabela_yaz=hale('PANO', 'big-shoulders-display', .52, '#ffe6bf', 2.6, 1.3), cephe=('kesme',), ic='#b8bfc2', raf_tip='kucuk', raf_renk=('#d9d9d2', '#2b3135', '#1f5f93', '#c98b2c', '#8d9499'), isaret=('ampul', None, 1., 0), dograma='#2f3a40', stil=1, sutun=2, bolme=1, lamba_renk='#23272a'))
    A.append(dict(id='docfiller', w=5.0, m=dk('#541a27'), kapi='sag', V=V_form, tabela_yaz=altin('DocFiller', 'rokkitt', .52), cephe=('siva', '#8fa19c'), panjur='#7c2a38', ic='#c9b8a0', raf_tip='klasor', raf_renk=('#7a2230', '#2c3c3c', '#d5c9ac', '#3b2a1e', '#8f8a7c'), isaret=('kalem', kalem, .058, 1), ust_en=.36, sutun=0, tente=('#6a2230', '#ddd5c0')))
    A.append(dict(id='mini-redis', w=5.2, m=dk('#8a1614'), kapi='sol', V=V_anahtar, tabela_yaz=emaye('mini-redis', 'josefin-sans', .50, '#f6e7c4', 1.05), cephe=('siva', '#cfc9ba'), ic='#a3907c', raf_tip='kucuk', raf_renk=('#cdbb8f', '#8a1614', '#3a3532', '#b98a4a', '#d9d2c0'), isaret=('anahtar', anahtar, .040, 0), balkon=2, dograma='#dedace', sutun=1, ust=False))
    B.append(dict(id='fiat-shamir', w=5.4, m=dk('#0b4a35'), kapi='sol', V=V_para, tabela_yaz=ampullu('Fiat-Shamir', 'limelight', .35, 1.03), cephe=('kesme', '#9c978b', '#b7b2a5'), ic='#3b1118', raf=False, ic_guc=40, isaret=('para1', lambda: para('1'), .165, 0), sutun=1, lamba=0, stil=0, dograma='#1f2a26', bolme=1))
    B.append(dict(id='infrared', w=5.2, m=dk('#35204a'), kapi='sag', V=V_mercek, tabela_yaz=None, cephe=('siva', '#a8a3b0'), ic='#1b1226', raf=False, ic_guc=18, isaret=('mercek', mercek, .072, 0), sutun=2, lamba=0, panjur='#3a2c4e', bolme=1, ust=False, isik='#ffb8a0'))
    B.append(dict(id='dns-resolver', w=5.4, m=dk('#1d4a42'), kapi='sol', taban='cini', cini=('#0f3b34', '#1d5a4e'), V=V_kadran, tabela_yaz=neon('dns-resolver', 'yellowtail', .52, '#ffcf9e', 7.), tabela=boya('#0c2420', .25, .1, .5), cephe=('tugla', '#6e3a2a', '#9a5a41', '#8b8478'), ic='#7f9a90', raf_tip='klasor', raf_renk=('#c9b046', '#e2dccb', '#9db3a8', '#c9b046', '#54706a'), isaret=('kadran', kadran, .054, 0), sutun=0, lamba=0, balkon=1))
    B.append(dict(id='git-from-scratch', w=5.2, m=boya('#17191b', .2, .5, .6), kapi='sag', V=V_saat, tabela_yaz=altin('git-from-scratch', 'libre-caslon-display', .50), cephe=('siva', '#c2b7a2'), ic='#a99f8a', raf_tip='kutu', isaret=('saat', None, .34, 0), stil=1, sutun=1, bolme=1))
    B.append(dict(id='load-balancer', w=5.4, m=dk('#182a50'), kapi='sol', V=V_terazi, tabela_yaz=emaye('load-balancer', 'bodoni-moda', .46), cephe=('tugla', '#54403a', '#806657', '#746d62'), ic='#a7a08c', raf_tip='kucuk', isaret=('terazi', None, .46, 0), sutun=0, bolme=1, ust_en=.44, tente=('#1f3566', '#d9d6cc')))
    return A, B


def infrared_yazi():
    def c(g, x, z, w):
        for d, s_ in (('en', 'Infrared'), ('tr', 'Kızılötesi')):
            once_ = set(bpy.data.objects); hale(s_, 'michroma', .34, '#ff4a1e', 5., 1.04)(g, x, z, w)
            for o in set(bpy.data.objects) - once_: o['dil'] = d
    return c


def dil_sec(d):
    for o in bpy.data.objects:
        if 'dil' in o: o.hide_render = o['dil'] != d


def isaret(p, S, x, yon):
    """kola asılı zanaat işareti; yüzü sokağın girişine bakar"""
    ad, f, s, tip = S['isaret']; z = 4.36; g = aski(p, x, z, 1.02); rz = -tau / 4 * yon; yy = -.60; d = demir()
    if ad == 'ampul':
        a = ampul(p, (x, yy, z - .02), 1.5, 16., S['no']); a.rotation_euler = (math.pi, 0, 0); zincir(p, (x, yy, z + .10), (x, yy, z - .02)); return
    if ad == 'saat':
        saat(p, (x, yy, z - .36), .30, 7, 25, pirinc()).rotation_euler = (0, 0, rz); saat(p, (x, yy, z - .36), .30, 7, 25, pirinc()).rotation_euler = (0, 0, rz + math.pi); zincir(p, (x, yy, z + .11), (x, yy, z - .03)); return
    if ad == 'terazi':
        a = terazi(p, (x, yy, z - .62), .55); a.rotation_euler = (0, 0, rz); zincir(p, (x, yy, z + .11), (x, yy, z + .06)); return
    ust = {'olta': 5.35, 'kabartma': 11.1, 'bicak': 6.2, 'kalem': 1.0, 'anahtar': 13.4, 'para1': 1.95, 'mercek': 4.5, 'kadran': 6.6}[ad]; zc = z - .06 - ust * s
    rot = (tau / 4, 0, rz) if not tip else (0, 0, rz)
    o = koy(ad, f, p, (x, yy, zc), rot, s); zincir(p, (x, yy, z + .11), (x, yy, z - .05))
    if ad == 'kalem': zincir(p, (x, yy - .3, z + .11), (x, yy - .3, zc + .03)); zincir(p, (x, yy + .3, z + .11), (x, yy + .3, zc + .03))


def dukkan(S, p, tohum, yon):
    w, m, no = S['w'], S['m'], S['no']; a, b = .33, w - .33; kg = 1.02
    sutun(.04, .29, m, p, S.get('sutun', 0)); sutun(w - .33, .29, m, p, S.get('sutun', 0))
    if S['kapi'] == 'sag': vx, kx = (a, b - kg), (b - kg, b)
    else: vx, kx = (a + kg, b), (a, a + kg)
    vitrin(*vx, m, p, S); kapi(*kx, .30, m, p, S, S['kapi'] == 'sag')
    ky = kx[0] if S['kapi'] == 'sag' else kx[1]                       # girintinin yan yüzü
    K(ky - .02, ky + .02, .0, .32, 0, ZE, m, p, .003); cam_levha_yan(ky, .05, .30, ZE + .06, ZW - .05, p); K(kx[0], kx[1], .0, .32, ZW + .05, ZW + .09, m, p, .003)
    tabela(w, S, p, no); govde(w, S, p, no); S['V'](p, vx[0] + .06, vx[1] - .06, S, no)
    if S.get('tente'): tente(vx[0] - .1, vx[1] + .05, ZW + .02, p, S['tente'][0], 1.0, .40, S['tente'][1])
    T = ust(w, S, p, tohum); isaret(p, S, .20 if yon > 0 else w - .20, yon)
    if w - kg > 3 and S.get('saksi', True):
        for x in ((kx[0] - .28,) if S['kapi'] == 'sag' else (kx[1] + .28,)): saksi(p, x, -.34)
    return T


def cam_levha_yan(x, y0, y1, z0, z1, p): return ag([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], [(0, 1, 2, 3)], pencere_cami(), p, ad='cam')


def ev(p, w, tohum):
    """dükkânsız bina: taş kapı, iki pencere, bank"""
    S = dict(cephe=('siva', ('#b7a48c', '#a9b0a4', '#b99a86')[tohum % 3]), panjur=('#3c4c50', '#4a3b30', '#35503f')[tohum % 3], pen=3 if w > 6 else 2, isikli=.7, kat=3.15); z0 = 3.5; m = kesme('#8d887c', '#aaa598', .7, .36)
    delik = [(w / 2 - .95, w / 2 + .95, 0, 2.95)]; duvar(w, 0, z0, delik, m, p, .3); pv = tas('#b5afa1', .7)
    k = boya('#3d2417', .3, .5, .4)
    for a, b in ((w / 2 - 1.12, w / 2 - .95), (w / 2 + .95, w / 2 + 1.12)): K(a, b, -.06, .05, 0, 3.0, pv, p, .015)
    K(w / 2 - 1.18, w / 2 + 1.18, -.08, .05, 2.95, 3.22, pv, p, .015); silme(w / 2 - 1.25, w / 2 + 1.25, 3.22, pv, p, .22, .14, 0)
    for s in (-1, 1):
        x0, x1 = (w / 2 - .94, w / 2 - .01) if s < 0 else (w / 2 + .01, w / 2 + .94); K(x0, x1, .20, .26, .02, 2.38, k, p, .006)
        for za, zb in ((.12, .85), (.98, 2.26)): cerceve(x0 + .10, x1 - .10, za, zb, .20, k, p, .04, .02)
        lathe(rnd([(0, 0), (.03, 0), (.035, .03), (.02, .05), (0, .055)], .006), pirinc(), p, (w / 2 + s * .12, .20, 1.08), UST, n=32)
    K(w / 2 - .95, w / 2 + .95, .18, .28, 2.38, 2.48, k, p, .008); cam_levha(w / 2 - .93, w / 2 + .93, 2.48, 2.94, .24, p)
    ag([(w / 2 - .95, .7, 2.4), (w / 2 + .95, .7, 2.4), (w / 2 + .95, .7, 3.0), (w / 2 - .95, .7, 3.0)], [(0, 1, 2, 3)], oda('#ffc07c', 1.6), p)
    K(w / 2 - 1.2, w / 2 + 1.2, -.42, .3, -.01, .13, pv, p, .015); ust(w, S, p, tohum)


def evim(p, w):
    """sokağın başındaki ev: kapı, isim levhası, ışığı yanan çalışma odası"""
    m = kesme('#8d887c', '#aaa598', .7, .36); pv = tas('#b5afa1', .7); k = boya('#1d3a52', .26, .5, .6); pr = pirinc(); a, b = .70, 1.74; x0, x1, z0, z1 = 2.72, 5.86, .84, 2.88
    duvar(w, 0, 3.5, [(a, b, 0, 2.95), (x0, x1, z0, z1)], m, p, .3)
    for u, v in ((a - .17, a), (b, b + .17)): K(u, v, -.06, .05, 0, 3.0, pv, p, .015)
    K(a - .23, b + .23, -.08, .05, 2.95, 3.20, pv, p, .015); silme(a - .30, b + .30, 3.20, pv, p, .22, .14, 0); K(a - .25, b + .25, -.42, .3, -.01, .13, pv, p, .015)
    K(a + .01, b - .01, .20, .26, .14, 2.38, k, p, .006); K(a, b, .18, .28, 2.38, 2.48, k, p, .008); cam_levha(a, b, 2.48, 2.94, .24, p)
    for u, v in ((a + .09, (a + b) / 2 - .04), ((a + b) / 2 + .04, b - .09)):
        for c, d in ((.24, .92), (1.10, 1.52), (1.62, 2.28)): cerceve(u, v, c, d, .20, k, p, .032, .018)
    lathe(rnd([(0, 0), (.032, 0), (.038, .03), (.022, .05), (0, .056)], .006), pr, p, (b - .16, .20, 1.04), UST, n=36); K((a + b) / 2 - .14, (a + b) / 2 + .14, .186, .20, .98, 1.04, pr, p, .004)
    lathe(rnd([(.045, -.012), (.06, 0), (.045, .012)], .004), pr, p, ((a + b) / 2, .185, 1.57), UST, n=36)
    ag([(a - 1.2, .45, 2.3), (b + .4, .45, 2.3), (b + .4, .45, 3.1), (a - 1.2, .45, 3.1)], [(0, 1, 2, 3)], oda('#ffc07c', 1.8), p)
    # isim levhası ve üstündeki fener
    em = boya('#12315c', .16, 0, .9); K(2.00, 2.52, -.022, .01, 1.70, 2.06, em, p, .008); cerceve(2.018, 2.502, 1.718, 2.042, -.0215, boya('#f3efe4', .2, 0, .8), p, .006, .0015)
    for s_, z in (('Duran', 1.945), ('Özçelik', 1.825)): yazi(s_, 'marcellus', .128, boya('#f3efe4', .2, 0, .8), p, (2.26, -.0235, z), h=.001, b=0)
    for u in (2.05, 2.47):
        for z in (1.75, 2.01): lathe([(0, .004), (.007, .002), (.008, 0)], pr, p, (u, -.022, z), UST, n=12)
    d = demir(); wire([(2.26, 0, 2.62), (2.26, -.12, 2.68), (2.26, -.20, 2.62)], .010, d, p); g = empty('fener', (2.26, -.20, 2.38), (0, 0, 0), p)
    lathe(rnd([(0, .235), (.02, .22), (.095, .17), (.10, .16), (0, .16)], .006), d, g, n=6); lathe(rnd([(0, -.02), (.05, -.02), (.062, 0), (0, 0)], .004), d, g, n=6); lathe([(.060, 0), (.088, .16)], pencere_cami(.0002), g, n=6)
    for i in range(6): t_ = tau * (i + .5) / 6; wire([(.061 * math.cos(t_), .061 * math.sin(t_), 0), (.089 * math.cos(t_), .089 * math.sin(t_), .16)], .004, d, g, smooth_=False)
    lathe(rnd([(0, .02), (.018, .02), (.022, .07), (.012, .105), (0, .11)], .006), isik_('#ffca86', 26.), g, n=20); nokta((0, 0, .06), 48, '#ffbf78', .03, g, etiket='sokak')
    # pencere: beyaz doğrama, üç kanat
    be = boya('#e6e2d6', .35, .3, .2)
    for u, v in ((x0 - .15, x0), (x1, x1 + .15)): K(u, v, -.045, .02, z0 - .02, z1, pv, p, .008)
    K(x0 - .15, x1 + .15, -.05, .02, z1, z1 + .18, pv, p, .008); silme(x0 - .22, x1 + .22, z1 + .18, pv, p, .15, .09, 2); profil([(.06, 0), (-.13, 0), (-.15, .02), (-.15, .05), (.06, .08)], x1 - x0 + .36, pv, p, (x0 - .18, 0, z0 - .08))
    for i in range(4): u = x0 + (x1 - x0) * i / 3; K(max(x0, u - .035), min(x1, u + .035), .10, .18, z0, z1, be, p, .006)
    for z in (z0 + .03, z0 + 1.42, z1 - .03): K(x0, x1, .105, .175, z - .03, z + .03, be, p, .006)
    cam_levha(x0 + .03, x1 - .03, z0 + .03, z1 - .03, .14, p)
    # oda
    D = 3.15; dv = boya('#54655f', .7, .1, 0); X0, X1 = 2.25, 6.33
    ag([(X0, .31, .15), (X1, .31, .15), (X1, D, .15), (X0, D, .15)], [(0, 1, 2, 3)], ahsap('#8a6038', '#4a2e18', 1, .35, .3), p); ag([(X0, .31, 3.1), (X0, D, 3.1), (X1, D, 3.1), (X1, .31, 3.1)], [(0, 1, 2, 3)], duz('#ddd8ca', .9), p)
    ag([(X0, D, .15), (X1, D, .15), (X1, D, 3.1), (X0, D, 3.1)], [(0, 1, 2, 3)], dv, p); ag([(X0, .31, .15), (X0, D, .15), (X0, D, 3.1), (X0, .31, 3.1)], [(0, 1, 2, 3)], dv, p); ag([(X1, .31, .15), (X1, .31, 3.1), (X1, D, 3.1), (X1, D, .15)], [(0, 1, 2, 3)], dv, p)
    raf(p, 2.42, 3.62, D - .30, .15, 2.75, ('#6b2f27', '#c7b38a', '#2f4650', '#8a7a5c', '#d9d2c0', '#35523a'), ahsap('#7b5431', '#3f2714', 0), 'kitap')
    ah = ahsap('#a9794a', '#6b4526', 0, .35, .4); K(3.86, 5.74, 1.86, 2.66, .86, .90, ah, p, .006)
    for u in (3.92, 5.64):
        for y in (1.92, 2.56): K(u, u + .05, y, y + .05, .15, .86, ah, p, .004)
    si = plastic('#0d0f11', .3, 0); im = bpy.data.images.load(str(BURA / 'ekran.png')); e = N('ekran'); t = e.n('TexImage', image=im); e.l(e.co.outputs['UV'], t.inputs[0]); e.set(Base_Color='#000000', Roughness=.2, Emission_Color=t.outputs[0], Emission_Strength=3.2)
    K(4.34, 5.22, 2.36, 2.40, 1.06, 1.60, si, p, .008); o = ag([(4.355, 2.358, 1.075), (5.205, 2.358, 1.075), (5.205, 2.358, 1.585), (4.355, 2.358, 1.585)], [(0, 1, 2, 3)], e.m, p, ad='ekran'); uv = o.data.uv_layers.new()
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = q
    K(4.74, 4.82, 2.40, 2.44, .90, 1.30, si, p, .004); K(4.62, 4.94, 2.28, 2.52, .90, .915, si, p, .004); K(4.48, 5.02, 1.98, 2.12, .90, .918, plastic('#d9d7d0', .4, 0), p, .004)
    lathe(rnd([(0, 0), (.040, 0), (.043, .095), (.036, .095), (.034, .01), (0, .01)], .004), boya('#b3392c', .2, 0, .7), p, (5.24, 2.05, .90), n=40)
    for i in range(4): K(3.98 + i * .008, 4.22 - i * .012, 2.10, 2.42, .90 + i * .034, .932 + i * .034, boya(('#2f4650', '#c7b38a', '#6b2f27', '#35523a')[i], .5, 0, .1), p, .003)
    l_ = empty('masalamba', (5.52, 2.40, .90), (0, 0, 0), p); pe = boya('#c8921f', .25, 0, .6); lathe(rnd([(0, 0), (.085, 0), (.085, .018), (.02, .028), (0, .028)], .006), pe, l_, n=48); wire([(0, 0, .02), (.06, .0, .30), (-.14, -.06, .54)], .008, pe, l_, smooth_=False)
    q = empty('bas', (-.16, -.07, .53), (.35, -.45, 0), l_); lathe(rnd([(.018, .04), (.03, .03), (.082, -.075), (.078, -.078), (.026, .02)], .005), pe, q, n=40); lathe([(0, -.03), (.022, -.04), (0, -.06)], isik_('#ffd6a0', 30.), q, n=20); nokta((0, 0, -.075), 34, '#ffc886', .03, q, 'SPOT', 120, (-.25, -.1, -1), .8, etiket='sokak')
    s_ = empty('sandalye', (4.62, 1.40, .15), (0, 0, .5), p)
    K(-.21, .21, -.21, .21, .44, .475, ah, s_, .012)
    for u in (-.19, .15):
        for y in (-.19, .15): K(u, u + .035, y, y + .035, 0, .44, ah, s_, .004)
    for u in (-.19, .155): K(u, u + .035, -.21, -.18, .47, .92, ah, s_, .006)
    for z in (.62, .74, .86): K(-.17, .17, -.205, -.185, z, z + .055, ah, s_, .006)
    for i, (u, v, c, d) in enumerate(((4.00, 4.52, 1.80, 2.42), (4.66, 5.06, 1.86, 2.36), (5.20, 5.70, 1.78, 2.46))):       # duvarda çerçeveler
        K(u, v, D - .03, D - .005, c, d, demir('#17130e', .4), p, .004); K(u + .03, v - .03, D - .034, D - .028, c + .03, d - .03, duz('#e4dfd0', .8), p, 0)
        r_ = bpy.data.images.load(str(BURA / f'uydu-{i}.png')); e = N('ekran'); t = e.n('TexImage', image=r_); e.l(e.co.outputs['UV'], t.inputs[0]); e.set(Base_Color=t.outputs[0], Roughness=.5)
        o = ag([(u + .07, D - .037, c + .09), (v - .07, D - .037, c + .09), (v - .07, D - .037, d - .07), (u + .07, D - .037, d - .07)], [(0, 1, 2, 3)], e.m, p, ad='ekran'); uv = o.data.uv_layers.new(); en = (v - u - .14) / (d - c - .16) / 2
        for q, z in enumerate(((.5 - en, 0), (.5 + en, 0), (.5 + en, 1), (.5 - en, 1))): uv.data[q].uv = z
    alan((4.3, 1.5, 3.0), (4.3, 1.7, .5), 1.6, .8, 120, '#ffc98e', p, 'sokak'); lathe(rnd([(0, 0), (.10, -.01), (.21, -.10), (.205, -.11), (.10, -.03), (0, -.02)], .01), boya('#e6e0cf', .4, 0, .2), p, (3.75, 1.5, 2.62), n=60); wire([(3.75, 1.5, 3.1), (3.75, 1.5, 2.62)], .005, demir(), p, smooth_=False); lathe([(0, -.03), (.035, -.055), (0, -.09)], isik_('#ffd6a0', 30.), p, (3.75, 1.5, 2.62), n=24); nokta((3.75, 1.5, 2.50), 60, '#ffc98e', .05, p, etiket='sokak')
    saksi(p, .34, -.32); ust(w, dict(cephe=('siva', '#b99a86'), panjur='#35503f', pen=3, isikli=.7, kat=3.15), p, 53)


def dar(p, w, tohum):
    S = dict(cephe=('kesme', '#8f8a7e', '#aca799'), pen=1, isikli=1., kat=3.15); duvar(w, 0, 3.5, [], kesme('#8d887c', '#aaa598', .7, .36), p, .3); ust(w, S, p, tohum)


def son(x):
    """sokağın sonunu kapatan bina: kemerli geçit ve saat"""
    p = empty('son', (x, 4.6, 0), (0, 0, -tau / 4)); w = 9.2; S = dict(cephe=('siva', '#a99f8c'), pen=4, isikli=.7, kat=3.15, pg=.92, stil=1); ust(w, S, p, 77)
    m = kesme('#8d887c', '#aaa598', .7, .36); duvar(w, 0, 3.5, [(w / 2 - 1.5, w / 2 + 1.5, 0, 3.3)], m, p, .5); pv = tas('#b5afa1', .7)
    n = 24; dis, ic = [(w / 2 + 1.75 * math.cos(math.pi * i / n), 1.8 + 1.75 * math.sin(math.pi * i / n) * .92) for i in range(n + 1)], [(w / 2 + 1.45 * math.cos(math.pi * i / n), 1.8 + 1.45 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    pts = [(w / 2 + 1.75, 0)] + dis + [(w / 2 - 1.75, 0), (w / 2 - 1.45, 0)] + ic[::-1] + [(w / 2 + 1.45, 0)]
    o = plate([pts], -.08, .3, pv, p, (0, 0, 0), UST, b=.02)
    for i in range(6): K(w / 2 - 3.2, w / 2 + 3.2, 1 + i, 1.05 + i, 0, 4, duz('#1a1714', .9), p, 0) if i == 5 else None
    K(w / 2 - 2, w / 2 - 1.5, .3, 7, 0, 4, siva('#7d7365'), p, 0); K(w / 2 + 1.5, w / 2 + 2, .3, 7, 0, 4, siva('#7d7365'), p, 0); K(w / 2 - 2, w / 2 + 2, .3, 7, 3.5, 4, siva('#7d7365'), p, 0)
    ag([(w / 2 - 2, .2, .002), (w / 2 + 2, .2, .002), (w / 2 + 2, 7, .002), (w / 2 - 2, 7, .002)], [(0, 1, 2, 3)], tas('#4b4945', .35), p)
    K(w / 2 - 2, w / 2 + 2, 7, 7.2, 0, 4, siva('#a08a6a'), p, 0); K(w / 2 - .6, w / 2 + .6, 6.94, 7.0, 0, 2.3, boya('#2f4a3f', .4), p, .01)
    nokta((w / 2, 3.2, 3.2), 260, '#ffbf7d', .12, p, etiket='sokak'); nokta((w / 2, 6., 3.0), 160, '#ffcf96', .12, p, etiket='sokak'); lathe(rnd([(0, 0), (.13, 0), (.13, -.2), (0, -.24)], .03), isik_('#ffd09a', 9.), p, (w / 2, 3.2, 3.42), n=32)


# ---------- gökyüzü ----------
def gok():
    w = bpy.data.worlds.new('gok'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; n = t.nodes; l = t.links.new
    co = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); l(co.outputs['Generated'], sp.inputs[0])
    def mt(op, a, b=None, k=False):
        x = n.new('ShaderNodeMath'); x.operation = op; x.use_clamp = k
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: l(v, x.inputs[i])
        return x.outputs[0]
    yuk = mt('POWER', mt('MAXIMUM', sp.outputs[2], 0.), .55)
    r = n.new('ShaderNodeValToRGB'); r.name = 'gecis'; l(yuk, r.inputs[0])
    ma = n.new('ShaderNodeMapping'); ma.inputs['Scale'].default_value = (1, 1, 3.2); l(co.outputs['Generated'], ma.inputs[0])
    bl = n.new('ShaderNodeTexNoise'); bl.inputs['Scale'].default_value = 2.3; bl.inputs['Detail'].default_value = 7; bl.inputs['Roughness'].default_value = .58; bl.inputs['Distortion'].default_value = .4; l(ma.outputs[0], bl.inputs['Vector'])
    br = n.new('ShaderNodeValToRGB'); br.color_ramp.elements[0].position, br.color_ramp.elements[1].position = .46, .74; l(bl.outputs['Fac'], br.inputs[0])
    bc = n.new('ShaderNodeRGB'); bc.name = 'bulut'; mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l(mt('MULTIPLY', br.outputs[0], .62), mx.inputs[0]); l(r.outputs[0], mx.inputs[6]); l(bc.outputs[0], mx.inputs[7])
    par = mt('POWER', mt('MAXIMUM', mt('ADD', mt('MULTIPLY', sp.outputs[0], .93), mt('MULTIPLY', sp.outputs[1], .1)), 0.), 5.)      # batan günün tarafı: sokağın sonu
    par = mt('MULTIPLY', par, mt('POWER', mt('SUBTRACT', 1., mt('MAXIMUM', sp.outputs[2], 0.)), 3.))
    gc = n.new('ShaderNodeRGB'); gc.name = 'ufuk'; m2 = n.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'ADD'; l(par, m2.inputs[0]); l(mx.outputs[2], m2.inputs[6]); l(gc.outputs[0], m2.inputs[7])
    b = n['Background']; l(m2.outputs[2], b.inputs[0]); return w


def mix3(a, b, t): return tuple((1 - t) * x + t * y for x, y in zip(a, b))


def saat_ayari(t):
    """t: 0 alacakaranlık, 1 gece. Gök kararır, sokak lambaları yanar."""
    n = bpy.context.scene.world.node_tree.nodes; e = n['gecis'].color_ramp.elements
    L = lambda c, k: tuple(v * k for v in lin(c)[:3]) + (1,)
    e[0].position, e[1].position = 0., .8
    e[0].color = mix3(L('#8aa8d8', 2.0), L('#24375c', .75), t)[:3] + (1,); e[1].color = mix3(L('#3566b4', 1.9), L('#0d1a3c', .60), t)[:3] + (1,)
    n['bulut'].outputs[0].default_value = mix3(L('#d79a8e', 1.0), L('#1f2a45', .55), t)[:3] + (1,)
    n['ufuk'].outputs[0].default_value = mix3(L('#ff9a52', 2.0), L('#6a4350', .2), t)[:3] + (1,)
    n['Background'].inputs[1].default_value = 1.


# ---------- kamera durakları ----------
def kurulum(dil='en'):
    sade = [q for q in os.environ.get('SADECE', '').split(',') if q]
    reset(); yazi_yukle(YAZI_KL); A, B = tanim(); yer = {}
    parke(-13.2, 36, -2.3, 2.3); kaldirim(-13.2, 36, 2.3 + .16, G + .5); kaldirim(-13.2, 36, -G - .5, -2.3 - .16)
    for s in (-1, 1): K(-13.2, 36, s * 2.3 if s > 0 else -2.3 - .16, s * 2.3 + .16 if s > 0 else -2.3, -.05, .004, tas('#6b6862', .4), None, .004); K(-13.2, 36, s * 2.38 - .012, s * 2.38 + .012, .003, .006, duz('#050505', .5), None, 0)
    x = 0.
    for i, S in enumerate(A):
        S['no'] = S['id']; p = empty('A' + S['id'], (x, G, 0)); T = 0 if sade and S['id'] not in sade else dukkan(S, p, 11 + i, 1); yer[S['id']] = (x, S['w'], 1, T); x += S['w']
    xs = x; x = 0.
    for i, S in enumerate(B):
        S['no'] = S['id']
        if S['tabela_yaz'] is None: S['tabela_yaz'] = infrared_yazi()
        p = empty('B' + S['id'], (x + S['w'], -G, 0), (0, 0, math.pi)); T = 0 if sade and S['id'] not in sade else dukkan(S, p, 31 + i, -1); yer[S['id']] = (x, S['w'], -1, T); x += S['w']
    ek = 2.7
    if not sade:
        ev(empty('ev', (xs + ek, -G, 0), (0, 0, math.pi)), xs + ek - x, 51); dar(empty('dar', (xs, G, 0)), ek, 61); son(xs + ek + .02)
        ev(empty('ev2', (-6.4, G, 0)), 6.4, 52); evim(empty('ev3', (0, -G, 0), (0, 0, math.pi)), 6.4); ev(empty('bas', (-13, -4.6, 0), (0, 0, tau / 4)), 9.2, 54); ev(empty('ev5', (-6.4, -G, 0), (0, 0, math.pi)), 6.6, 57); ev(empty('ev6', (-13, G, 0)), 6.6, 55)
    for i, xx in enumerate((-3.2, 2.7, 8.6, 14.5, 20.4, 26.3)): sarkit(xx, -G - .1, G + .1, 6.35, guc=800.)
    if not sade:
        bisiklet((5.32, 3.02, 0), math.pi + .05, -.12); bisiklet((27.2, -3.06, 0), .04, .12, '#6a1d1d'); bank((33.4, -3.0, 0), math.pi); posta((-2.30, -2.80, 0), math.pi)
        for xx in (29.25, 32.15): saksi(None, xx, -3.05, .46, .30)
    gok(); saat_ayari(.25); dil_sec(dil)
    return yer, xs


def durak(yer, ad):
    """(x, y, z, yön°, odak, kaydırma)"""
    if ad == 'genis': return (-4.4, -.35, 1.72, 0., 25., .13)
    if ad == 'son': return (-9.5, .9, 1.62, -8., 34., .10)
    if ad == 'ben': return (-3.2 + .62, 2.85, 1.62, -96.5, 34.5, .085)
    x, w, s, T = yer[ad]; c = x + w / 2
    return (c - s * .72, -s * 2.85, 1.62, (83.5 if s > 0 else -96.5), 34.5, .085)


def kamera_kur():
    d = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', d); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
    d.clip_start, d.clip_end, d.sensor_width = .05, 400, 36; return o


def kamera(o, k):
    x, y, z, yon, lens, kay = k; o.location = (x, y, z); o.rotation_euler = (tau / 4, 0, math.radians(yon - 90)); o.data.lens, o.data.shift_y = lens, kay


def ayar(w, h, spp, kaba=.02):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    c = sc.cycles; c.device, c.samples, c.use_denoising, c.denoiser, c.adaptive_threshold = 'GPU', spp, True, 'OPENIMAGEDENOISE', kaba
    c.denoising_use_gpu = True
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 7, 3, 4, 6, 14
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect, c.sample_clamp_direct = 4, 0; c.use_light_tree = True; c.blur_glossy = .6
    sc.render.use_persistent_data = True; sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = 'AgX', 'AgX - Medium High Contrast', float(os.environ.get('POZ', '.35'))
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = 'PNG', 'RGB'


if __name__ == '__main__' and sys.argv[1] == 'dene':
    t = time.time(); yer, xs = kurulum(); cam_ = kamera_kur(); print('kurulum', round(time.time() - t, 1), 'sn', len(bpy.data.objects), 'nesne', flush=True)
    w, h, spp = map(int, sys.argv[3:6]); ayar(w, h, spp)
    for ad in sys.argv[2].split(','):
        t = time.time(); ad, _, ti = ad.partition('@'); saat_ayari(float(ti or .3)); kamera(cam_, durak(yer, ad)); bpy.context.scene.render.filepath = str(CIKTI / f'dene-{ad}.png'); bpy.ops.render.render(write_still=True)
        print(ad, round(time.time() - t, 1), 'sn', flush=True)

def anahtarla(o, k, t, f):
    """kamera ve gök, kare başına anahtar: tek animasyon render'ı sahneyi yeniden yüklemez"""
    kamera(o, k); saat_ayari(t); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.data.keyframe_insert('lens', frame=f); o.data.keyframe_insert('shift_y', frame=f)
    nt = bpy.context.scene.world.node_tree
    for y in ('nodes["gecis"].color_ramp.elements[0].color', 'nodes["gecis"].color_ramp.elements[1].color', 'nodes["bulut"].outputs[0].default_value', 'nodes["ufuk"].outputs[0].default_value'): nt.keyframe_insert(y, frame=f)


def cek(liste, w, h, spp, ad, kab=.03, bulanik=False):
    """liste: (kamera, saat) kareleri; ad: dosya öneki"""
    sc = bpy.context.scene; o = sc.camera; ayar(w, h, spp, kab)
    for d in (o, o.data, sc.world.node_tree): d.animation_data_clear()
    for f, (k, t) in enumerate(liste): anahtarla(o, k, t, f)
    for d in (o, o.data, sc.world.node_tree):
        a = d.animation_data.action
        for lay in a.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    sc.frame_start, sc.frame_end = 0, len(liste) - 1; sc.render.use_motion_blur, sc.render.motion_blur_shutter = bulanik, .5
    sc.render.filepath = str(CIKTI / ad); sc.render.image_settings.compression = 15
    bas = [time.time()]
    def yaz(*_): print(sc.frame_current, round(time.time() - bas[0], 1), 'sn', flush=True); bas[0] = time.time()
    bpy.app.handlers.render_write.clear(); bpy.app.handlers.render_write.append(yaz); bpy.ops.render.render(animation=True)

