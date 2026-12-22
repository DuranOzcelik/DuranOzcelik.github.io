# Dükkân cepheleri, üst katlar ve vitrinler.
from yapi import *

ZE, ZU, ZW, ZT0, ZT1 = .50, 2.36, 2.90, 2.97, 3.50      # eşik, üst kayıt, pencere başı, tabela altı ve üstü


def cerceve(x0, x1, z0, z1, y, mat, p, k=.022, d=.014):
    """çıtalı pano çerçevesi"""
    for a, b, c, e in ((x0, x1, z1 - k, z1), (x0, x1, z0, z0 + k), (x0, x0 + k, z0 + k, z1 - k), (x1 - k, x1, z0 + k, z1 - k)):
        K(a, b, y - d, y + .004, c, e, mat, p, .005, 3)


def silme(x0, x1, z, mat, p, derin=.10, boy=.10, tip=0):
    """kornişler: S kesitli tahta profil"""
    if tip == 0: pts = [(.02, 0), (-.012, 0), (-.012, boy * .12)] + yay(-.012, boy * .5, boy * .34, -90, 0, 6)[::1] + [(-derin * .62, boy * .55)] + yay(-derin * .62, boy * .86, boy * .26, 180 + 90, 180, 6) + [(-derin, boy * .88), (-derin, boy), (.02, boy)]
    elif tip == 1: pts = [(.02, 0), (-derin * .45, 0)] + yay(-derin * .45, boy * .5, boy * .5, -90, -180, 8) + [(-derin, boy * .62), (-derin, boy), (.02, boy)]
    else: pts = [(.02, 0), (-derin * .8, 0), (-derin, boy * .3), (-derin, boy * .7), (-derin * .85, boy), (.02, boy * 1.25)]
    return profil(pts, x1 - x0, mat, p, (x0, 0, z))


def konsol(x, w, z0, z1, mat, p):
    """tabelanın iki ucundaki kıvrımlı destek"""
    h = z1 - z0; pts = [(.0, 0), (-.045, 0)] + [(-.045 - .115 * (t ** 1.6) - .018 * math.sin(t * tau), h * .72 * t) for t in (i / 14 for i in range(1, 15))] + [(-.19, h * .74), (-.19, h), (0, h)]
    profil(pts, w, mat, p, (x, 0, z0))
    K(x - .012, x + w + .012, -.215, 0, z1 - .035, z1 + .012, mat, p, .006)
    for k in range(3): K(x + w * (.24 + .26 * k) - .012, x + w * (.24 + .26 * k) + .012, -.10, -.02, z0 + .06, z0 + h * .5, mat, p, .005)


def sutun(x, w, mat, p, tip=0):
    K(x, x + w, -.075, .02, .0, ZT0 - .02, mat, p, .006)
    K(x - .015, x + w + .015, -.10, .02, 0, .22, mat, p, .008); K(x - .008, x + w + .008, -.09, .02, .22, .26, mat, p, .008, 3)
    if tip == 0:
        cerceve(x + .055, x + w - .055, .36, ZT0 - .30, -.075, mat, p, .016, .012)
    elif tip == 1:
        n = 4
        for k in range(n):
            cx = x + w * (k + 1) / (n + 1); lathe([(0, .38), (.016, .38), (.016, ZT0 - .32), (0, ZT0 - .32)], mat, p, (cx, -.075, 0), n=14)
    else:
        for z in (.36, 1.18, 2.0): cerceve(x + .05, x + w - .05, z, z + .72, -.075, mat, p, .016, .012)
    K(x - .012, x + w + .012, -.095, .02, ZT0 - .16, ZT0 - .10, mat, p, .010, 3)


def vitrin(x0, x1, mat, p, S):
    """camlı bölme: eşik, taban panosu, üst camlar"""
    alt = S.get('taban', 'pano')
    if alt == 'cini':
        r = random.Random(3); t = .098; nx = max(1, round((x1 - x0) / t)); g = (x1 - x0) / nx; V, F = [], []
        for i in range(nx):
            for j in range(5):
                a, b, c, d = x0 + i * g + .002, x0 + (i + 1) * g - .002, .02 + j * .092 + .002, .02 + (j + 1) * .092 - .002; q = len(V); e = r.uniform(-.0012, .0012); k = .006
                V += [(a, -.04, c), (b, -.04, c), (b, -.04, d), (a, -.04, d), (a + k, -.047 + e, c + k), (b - k, -.047, c + k), (b - k, -.047 - e, d - k), (a + k, -.047, d - k)]
                F += [(q + u, q + (u + 1) % 4, q + 4 + (u + 1) % 4, q + 4 + u) for u in range(4)] + [(q + 4, q + 5, q + 6, q + 7)]
        m = M('cini'); ge = m.n('NewGeometry'); m.set(Base_Color=m.mix(ge.outputs['Random Per Island'], S['cini'][0], S['cini'][1]), Roughness=.09, Coat_Weight=.6)
        ag(V, F, m.m, p, ad='cini'); K(x0, x1, -.04, .03, 0, ZE, duz('#8d897e', .9), p, 0)
    else:
        K(x0, x1, -.04, .03, 0, ZE, mat, p, .004); n = max(1, round((x1 - x0) / .85)); g = (x1 - x0) / n
        for i in range(n): cerceve(x0 + i * g + .06, x0 + (i + 1) * g - .06, .10, ZE - .07, -.04, mat, p, .020, .014)
    profil([(.05, 0), (-.085, 0), (-.105, .012), (-.105, .032), (-.085, .046), (.05, .062)], x1 - x0, mat, p, (x0, 0, ZE))
    zb = ZE + .06
    for a, b in ((x0, x0 + .055), (x1 - .055, x1)): K(a, b, -.045, .05, zb, ZW, mat, p, .008, 3)
    K(x0, x1, -.045, .05, ZW - .055, ZW + .07, mat, p, .008, 3)
    ic0, ic1 = x0 + .055, x1 - .055
    n = S.get('bolme', 1); g = (ic1 - ic0) / n
    if S.get('ust', True):
        K(ic0, ic1, -.05, .045, ZU - .03, ZU + .03, mat, p, .010, 3)
        m = max(2, round((ic1 - ic0) / S.get('ust_en', .42))); h = (ic1 - ic0) / m
        for i in range(1, m): K(ic0 + i * h - .012, ic0 + i * h + .012, -.032, .03, ZU + .03, ZW - .055, mat, p, .006)
        cam_levha(ic0, ic1, ZU, ZW - .05, .006, p); ust = ZU - .03
    else: ust = ZW - .055
    for i in range(1, n): K(ic0 + i * g - .019, ic0 + i * g + .019, -.045, .04, zb, ust, mat, p, .009, 3)
    cam_levha(ic0, ic1, zb - .01, ust, .0, p)


def kapi(x0, x1, y, mat, p, S, sag=True):
    """camlı ahşap kapı, üst ışıklık, pirinç kol"""
    pr = pirinc()
    for a, b in ((x0, x0 + .06), (x1 - .06, x1)): K(a, b, y - .05, y + .06, 0, ZW, mat, p, .008, 3)
    K(x0, x1, y - .05, y + .06, ZW - .055, ZW + .07, mat, p, .008); K(x0, x1, y - .05, y + .05, 2.18, 2.24, mat, p, .008, 3)
    cam_levha(x0 + .06, x1 - .06, 2.24, ZW - .055, y, p)
    a, b = x0 + .065, x1 - .065; yk = y + .01; s = .10
    K(a, b, yk - .022, yk + .022, .02, .30, mat, p, .005); cerceve(a + .07, b - .07, .08, .26, yk - .022, mat, p, .014, .010)
    K(a, a + s, yk - .022, yk + .022, .30, 2.17, mat, p, .005); K(b - s, b, yk - .022, yk + .022, .30, 2.17, mat, p, .005); K(a, b, yk - .022, yk + .022, 2.06, 2.17, mat, p, .005)
    K(a, b, yk - .022, yk + .022, .86, .95, mat, p, .005)
    cam_levha(a + s, b - s, .95, 2.06, yk, p); cam_levha(a + s, b - s, .30, .86, yk, p)
    K(a + .02, b - .02, yk - .026, yk - .02, .03, .20, pr, p, .002)
    kx = b - s / 2 if sag else a + s / 2
    for z in (1.0, 1.42): lathe(rnd([(0, 0), (.017, 0), (.017, .012), (.009, .02), (.009, .05), (0, .05)], .004), pr, p, (kx, yk - .02, z), (tau / 4, 0, 0), n=24)
    wire([(kx, yk - .068, .96), (kx, yk - .068, 1.46)], .0125, pr, p, smooth_=False)
    K((a + b) / 2 - .13, (a + b) / 2 + .13, yk - .028, yk - .02, .885, .93, pr, p, .003)      # mektup ağzı
    K(x0 - .02, x1 + .02, y - .32, y + .06, -.01, .02, tas('#77736a', .45), p, .012)


def tabela(w, S, p, no):
    """tabela alnı, harfler ve korniş"""
    m, x0, x1 = S['m'], .05, w - .05
    K(x0, x1, -.055, .02, ZT0 - .05, ZT0, m, p, .01, 3)
    g = empty('tabela', (0, -.07, ZT0), (math.radians(-S.get('egim', 7)), 0, 0), p)
    zemin = S.get('tabela', m); h = ZT1 - ZT0
    K(x0 + .16, x1 - .16, -.02, .03, 0, h, zemin, g, .004)
    if S.get('cita', True): cerceve(x0 + .22, x1 - .22, .035, h - .035, -.02, S.get('cita_m', m), g, .016, .012)
    konsol(x0 + .015, .19, ZT0 - .06, ZT1 + .02, m, p); konsol(x1 - .205, .19, ZT0 - .06, ZT1 + .02, m, p)
    silme(x0 - .02, x1 + .02, ZT1 + .015, m, p, S.get('korn', .26), .15, 0); K(x0 - .03, x1 + .03, -.285, .02, ZT1 + .165, ZT1 + .18, demir('#3d4347', .5), p, .004)
    S['tabela_yaz'](g, w / 2, h / 2, w - .95)
    if S.get('lamba', 2):
        n = S.get('lamba', 2)
        for k in range(n): deveboynu(w * (.17 + .66 * k / max(1, n - 1)), ZT1 + .28, p, S.get('lamba_renk', '#14201d'), no, S.get('lamba_guc', 150.), .42 if k == 0 else -.42)      # yazının üstüne gölge düşmesin diye uçlarda, içe dönük


def govde(w, S, p, no):
    """dükkânın içi: döşeme, duvarlar, tavan, arka raf, ışıklar"""
    ic = boya(S.get('ic', '#c9c2b0'), .55, .1, 0.); D = S.get('derin', 3.2)
    ag([(.08, .06, .01), (w - .08, .06, .01), (w - .08, D, .01), (.08, D, .01)], [(0, 1, 2, 3)], ahsap('#8a6038', '#4a2e18', 1, .35, .3), p, ad='doseme')
    ag([(.08, .06, 0), (.08, D, 0), (.08, D, 3.06), (.08, .06, 3.06)], [(0, 1, 2, 3)], ic, p); ag([(w - .08, .06, 0), (w - .08, .06, 3.06), (w - .08, D, 3.06), (w - .08, D, 0)], [(0, 1, 2, 3)], ic, p)
    ag([(.08, D, 0), (w - .08, D, 0), (w - .08, D, 3.06), (.08, D, 3.06)], [(0, 1, 2, 3)], ic, p); ag([(.08, .06, 3.06), (.08, D, 3.06), (w - .08, D, 3.06), (w - .08, .06, 3.06)], [(0, 1, 2, 3)], duz('#ddd8ca', .9), p)
    alan((w / 2, D * .62, 3.0), (w / 2, D * .62, 0), w * .5, .9, S.get('ic_guc', 300), S.get('isik', '#ffcf9a'), p, no)
    if S.get('raf', True): raf(p, .25, w - .25, D - .30, .15, 2.7, S.get('raf_renk', ('#6b2f27', '#c7b38a', '#2f4650', '#8a7a5c', '#d9d2c0')), S.get('raf_m', ahsap('#7b5431', '#3f2714', 0)), S.get('raf_tip', 'kutu'))


def raf(p, x0, x1, y, z0, z1, renk, mat, tip='kutu'):
    """arka duvar rafı ve üstündeki eşya: tek ağ, rengi adadan"""
    n = 5; r = random.Random(int(x1 * 100) + len(tip)); V, F = [], []
    for i in range(n + 1): K(x0, x1, y, y + .28, z0 + (z1 - z0) * i / n - .012, z0 + (z1 - z0) * i / n + .012, mat, p, .003, 1)
    m = max(2, round((x1 - x0) / 1.1))
    for i in range(m + 1): K(x0 + (x1 - x0) * i / m - .012, x0 + (x1 - x0) * i / m + .012, y, y + .28, z0, z1, mat, p, .003, 1)
    def kut(a, b, c, d, e, f):
        q = len(V); V.extend([(a, c, e), (b, c, e), (b, d, e), (a, d, e), (a, c, f), (b, c, f), (b, d, f), (a, d, f)])
        F.extend([(q, q + 1, q + 5, q + 4), (q + 4, q + 5, q + 6, q + 7), (q + 1, q + 2, q + 6, q + 5), (q + 3, q, q + 4, q + 7)])
    for i in range(n):
        zb = z0 + (z1 - z0) * i / n + .013; hmax = (z1 - z0) / n - .06; x = x0 + .03
        while x < x1 - .1:
            w = {'kutu': r.uniform(.10, .26), 'kitap': r.uniform(.022, .05), 'klasor': .062, 'kucuk': r.uniform(.05, .10)}[tip]; h = hmax * (r.uniform(.45, .95) if tip != 'klasor' else .86)
            if r.random() < .9: kut(x, x + w * .94, y + r.uniform(.0, .06), y + .26, zb, zb + h)
            x += w + (r.uniform(0, .05) if tip in ('kutu', 'kucuk') else .001)
    s = N('esya'); g = s.n('NewGeometry'); k = len(renk)
    s.set(Base_Color=s.ramp(g.outputs['Random Per Island'], [(i / k, c) for i, c in enumerate(renk)], 'CONSTANT'), Roughness=.55)
    ag(V, F, s.m, p, ad='esya')


def sahne(x0, x1, p, S, no, hedef=(None, 1.35), arka=None, guc=130, y=.62):
    """vitrin platformu, raylı spotlar ve istenirse arka pano"""
    K(x0, x1, .06, 1.25, .36, ZE + .02, S.get('platform', ahsap('#9a7147', '#5e3d20', 0)), p, .006)
    cx = hedef[0] if hedef[0] is not None else (x0 + x1) / 2
    K(x0 + .15, x1 - .15, .28, .32, 2.80, 2.83, demir('#101214'), p, .003)
    for dx in S.get('spot', (-.62, .62)):
        X = cx + dx; s = empty('spot', (X, .30, 2.76), (0, 0, 0), p)
        yon = (Vector((cx, y, hedef[1])) - Vector((X, .30, 2.70))); q = yon.to_track_quat('-Z', 'Y').to_euler()
        k = empty('govde', (0, 0, 0), q, s); lathe(rnd([(0, .07), (.032, .07), (.036, -.07), (.030, -.07), (.028, -.05), (0, -.05)], .004), demir('#0e0f10', .35), k, n=28)
        lathe([(0, -.052), (.027, -.052)], isik_('#ffdcb0', 30.), k, n=20)
        o = nokta((X, .30, 2.70), guc * 2.6, S.get('isik', '#ffd2a0'), .03, p, 'SPOT', 62, (cx, y, hedef[1]), .7, etiket=no)
        o.location = Vector((X, .30, 2.70)) + yon.normalized() * .09
    alan((cx, .20, 2.72), (cx, y + .1, hedef[1] - .1), min(2.2, x1 - x0 - .5), .30, S.get('on_guc', 150), S.get('isik', '#ffdcb4'), p, no)      # camın hemen arkasından öne vuran uzun ışık
    if arka:
        K(x0 + .10, x1 - .10, 1.18, 1.23, ZE, arka[1], arka[0], p, .004)
        if len(arka) < 3: cerceve(x0 + .22, x1 - .22, ZE + .12, arka[1] - .12, 1.18, arka[0], p, .02, .014)


# ---------- üst katlar ----------
def pencere(cx, z, g, h, p, renk, ac, pervaz, stil=0, tohum=0):
    x0, x1 = cx - g / 2, cx + g / 2; r = random.Random(tohum)
    if pervaz:
        for a, b in ((x0 - .14, x0), (x1, x1 + .14)): K(a, b, -.045, .02, z - .02, z + h, pervaz, p, .008)
        K(x0 - .14, x1 + .14, -.05, .02, z + h, z + h + .17, pervaz, p, .008)
        profil([(.02, 0), (-.06, 0), (-.10, .035), (-.13, .04), (-.13, .07), (.02, .09)], g + .40, pervaz, p, (x0 - .20, 0, z + h + .17))
        K((x0 + x1) / 2 - .07, (x0 + x1) / 2 + .07, -.085, .02, z + h - .005, z + h + .18, pervaz, p, .012)
    profil([(.06, 0), (-.10, 0), (-.115, .02), (-.115, .045), (.06, .07)], g + .30, pervaz or renk, p, (x0 - .15, 0, z - .07))
    y = .13
    for a, b in ((x0, x0 + .055), (x1 - .055, x1)): K(a, b, y - .035, y + .04, z, z + h, renk, p, .006)
    K(x0, x1, y - .035, y + .04, z + h - .055, z + h, renk, p, .006); K(x0, x1, y - .035, y + .04, z, z + .06, renk, p, .006)
    K(cx - .032, cx + .032, y - .045, y + .035, z, z + h, renk, p, .008)
    zu = z + h * .72; K(x0, x1, y - .045, y + .035, zu - .026, zu + .026, renk, p, .008)
    if stil:
        for s in (-1, 1): K(cx + s * (g / 4) - .010, cx + s * (g / 4) + .010, y - .02, y + .02, z, z + h, renk, p, .003, 1)
        K(x0, x1, y - .02, y + .02, z + h * .36 - .01, z + h * .36 + .01, renk, p, .003, 1)
    cam_levha(x0 + .05, x1 - .05, z + .05, z + h - .05, y, p)
    # perde ve oda
    pr = r.choice(('#d8d2c4', '#c9c6be', '#b9ab93', '#8e9aa0'))
    ac_ = ac
    for s in (-1, 1):
        en = g * r.uniform(.18, .34); a = x0 if s < 0 else x1 - en; n = 40
        V = [(a + en * i / n, y + .10 + .022 * math.sin(i * 1.15 + s) + .01 * math.sin(i * .37), zz) for zz in (z, z + h) for i in range(n + 1)]
        ag(V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], perde(pr), p, yumusak=True, ang=80)
    odam = oda(('#ffbf7a', '#ffd19a', '#ffb066')[tohum % 3], r.uniform(.45, 1.0)) if ac_ else duz('#07090c', .9)
    ag([(x0 - .3, y + .55, z - .2), (x1 + .3, y + .55, z - .2), (x1 + .3, y + .55, z + h + .2), (x0 - .3, y + .55, z + h + .2)], [(0, 1, 2, 3)], odam, p, ad='oda')


@once
def perde(col):
    s = M('perde'); t = s.t; s.set(Base_Color=col, Roughness=.9)
    tl = s.n('BsdfTranslucent'); tl.inputs[0].default_value = lin(col)
    m = s.n('MixShader'); m.inputs[0].default_value = .55; s.l(s.b.outputs[0], m.inputs[1]); s.l(tl.outputs[0], m.inputs[2]); s.l(m.outputs[0], t.nodes['Material Output'].inputs['Surface']); return s.m


@once
def oda(col, guc):
    """yanan bir odanın kaba görünüşü: yukarısı aydınlık, köşeleri karanlık"""
    s = M('oda'); s.poz()
    k = s.math('MULTIPLY', s.ramp(s.gur(.9, 2), [(.3, .25), (.7, 1.)]), guc)
    s.set(Base_Color='#000000', Emission_Color=col, Emission_Strength=k); return s.m


def panjur(x, z, g, h, p, renk):
    """dışa açık ahşap panjur kanadı"""
    m = boya(renk, .45, .4, .1)
    for a, b in ((x, x + .05), (x + g - .05, x + g)): K(a, b, -.055, -.018, z, z + h, m, p, .004)
    for a in (z, z + h * .52, z + h - .07): K(x, x + g, -.055, -.018, a, a + .07, m, p, .004)
    V, F = [], []; n = int(h / .042)
    for i in range(n):
        c = z + .05 + (h - .1) * i / n; q = len(V)
        V += [(x + .05, -.050, c), (x + g - .05, -.050, c), (x + g - .05, -.020, c + .030), (x + .05, -.020, c + .030), (x + .05, -.050, c + .007), (x + g - .05, -.050, c + .007), (x + g - .05, -.020, c + .037), (x + .05, -.020, c + .037)]
        F += [(q, q + 1, q + 5, q + 4), (q + 4, q + 5, q + 6, q + 7), (q, q + 3, q + 2, q + 1)]
    ag(V, F, m, p, ad='panjur')


def korkuluk(x0, x1, z, p, d=.32, h=.92):
    """dövme demir balkon"""
    m = demir()
    K(x0, x1, -d, .0, z - .09, z - .02, tas('#8b867b'), p, .012); profil([(0, 0), (-.05, 0), (-d + .06, .10), (-d + .02, .11), (0, .11)], x1 - x0 - .1, tas('#8b867b'), p, (x0 + .05, 0, z - .20))
    for zz in (z + .06, z + h - .14, z + h): K(x0 + .03, x1 - .03, -d + .02, -d + .042, zz, zz + .018, m, p, .003, 1)
    n = int((x1 - x0) / .115)
    for i in range(n + 1):
        x = x0 + .04 + (x1 - x0 - .08) * i / n
        wire([(x, -d + .031, z - .02), (x, -d + .031, z + h)], .0065, m, p, smooth_=False)
        if i < n and i % 2 == 0: kivrim(p, (x + .057, -d + .031, z + .32), .046, 1.1, 1, .0045, m); kivrim(p, (x + .057, -d + .031, z + .44), .046, 1.1, -1, .0045, m)
    for s in (x0 + .04, x1 - .04): K(s - .011, s + .011, -d + .03, 0, z + h, z + h + .018, m, p, .003, 1)


def ust(w, S, p, tohum):
    """dükkânın üstündeki iki kat, kat silmesi, saçak"""
    C = S['cephe']; mat = {'tugla': tugla, 'siva': siva, 'kesme': kesme}[C[0]](*C[1:]); pv = tas(S.get('pervaz', '#b5afa1'), .7); r = random.Random(tohum)
    H = S.get('kat', 3.15); n = S.get('pen', 3 if w > 5.1 else 2); g, h = S.get('pg', .98), S.get('ph', 1.78); z0 = 3.70; delik = []; T = z0 + .35 + 2 * H + .35
    xs = [w * (i + .5) / n for i in range(n)]
    for k in range(2):
        for x in xs: delik.append((x - g / 2, x + g / 2, z0 + .85 + k * H, z0 + .85 + k * H + h))
    duvar(w, z0 - .2, T, delik, mat, p)
    K(0, .06, -.0, .3, 0, z0, mat, p, 0); K(w - .06, w, -.0, .3, 0, z0, mat, p, 0)
    silme(0, w, z0 + .24, pv, p, .12, .13, 2)
    for i, (a, b, c, d) in enumerate(delik):
        pencere((a + b) / 2, c, g, h, p, boya(S.get('dograma', '#e4e0d4'), .4, .3, .1), r.random() < S.get('isikli', .42), pv if S.get('pervazli', True) else None, S.get('stil', 0), tohum * 10 + i)
        if S.get('panjur'): panjur(a - .54, c, .5, h, p, S['panjur']); panjur(b + .04, c, .5, h, p, S['panjur'])
    if S.get('balkon'): korkuluk(xs[0] - .8, xs[0] + .8, z0 + .85, p) if S['balkon'] == 1 else [korkuluk(x - .72, x + .72, z0 + .85, p, .26) for x in xs]
    silme(-.05, w + .05, T - .06, pv, p, .42, .30, 0)
    m = max(4, int(w / .34))
    for i in range(m): K(w * (i + .5) / m - .055, w * (i + .5) / m + .055, -.20, 0, T - .20, T - .06, pv, p, .008)
    K(-.02, w + .02, .05, .4, T + .22, T + .55, mat, p, .01)
    wire([(w - .02, -.085, .05), (w - .02, -.085, T - .1)], .045, demir('#2f3437', .5), p, smooth_=False)      # yağmur borusu
    for z in (.9, 3.9, 6.3, 8.8): lathe([(.05, 0), (.056, 0), (.056, .03), (.05, .03)], demir('#23282b'), p, (w - .02, -.085, z), n=24)
    return T


def tente(x0, x1, z, p, renk, cik=1.15, dus=.48, serit=None):
    """gerili branda: iki renk şerit, dalgalı etek"""
    n = 120; V = []; satir = [(0, 0), (.25, .19), (.5, .42), (.75, .68), (1, 1)]
    for t, q in satir:
        for i in range(n + 1): V.append((x0 + (x1 - x0) * i / n, -.10 - cik * t, z - dus * q + .012 * math.sin(i * tau / 24) * t * .4))
    for i in range(n + 1):
        u = (x1 - x0) * i / n; V.append((x0 + u, -.10 - cik - .01, z - dus - .17 - .035 * abs(math.sin(u / .23 * math.pi / 2 * 2))))
    F = [(r_ * (n + 1) + i, r_ * (n + 1) + i + 1, (r_ + 1) * (n + 1) + i + 1, (r_ + 1) * (n + 1) + i) for r_ in range(5) for i in range(n)]
    s = M('tente'); s.poz(); q = s.math('LESS_THAN', s.math('FRACT', s.math('MULTIPLY', s.x, 1 / .46)), .5)
    c = s.mix(q, renk, serit or renk); c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(3, 7, kaba=.7), [(.45, 0.), (.8, 1.)]), .25), c, '#2b2822')
    s.set(Base_Color=c, Roughness=.8); t = s.t; tl = s.n('BsdfTranslucent'); s.l(c, tl.inputs[0]); m = s.n('MixShader'); m.inputs[0].default_value = .28
    s.l(s.b.outputs[0], m.inputs[1]); s.l(tl.outputs[0], m.inputs[2]); s.l(m.outputs[0], t.nodes['Material Output'].inputs['Surface'])
    ag(V, F, s.m, p, yumusak=True, ad='tente', ang=50)
    d = demir('#1b1e20', .35); wire([(x0, -.10 - cik, z - dus - .01), (x1, -.10 - cik, z - dus - .01)], .014, d, p, smooth_=False)
    for x in (x0 + .05, x1 - .05): wire([(x, -.06, z - dus - .28), (x, -.10 - cik, z - dus - .01)], .011, d, p, smooth_=False)
