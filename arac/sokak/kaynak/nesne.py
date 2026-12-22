from kit import *
import json

STEEL = lambda: metal('#c2c4c6', .27, .14, .0010, aniso=.7, radial=True, dirt=.12)
NICKEL = lambda: metal('#d2cec5', .16, .12, .0008)
CHROME = lambda: metal('#dcdedf', .06, .05, .0003)
DARKST = lambda: metal('#4a4c50', .2, .12, .0006)
BRASS = lambda: turned('#e3bd6c', .2, dirt=.35)
INK = lambda: flat('#15181a', .55)
WHITEINK = lambda: flat('#efe9da', .5)


def pol(r, a):
    return r * math.cos(a), r * math.sin(a)


def testere(Rt=9., Z=40):
    g, p = empty('testere'), tau / Z
    out = []
    for i in range(Z):
        a = -i * p
        for r, da in ((Rt, 0), (Rt - .30, .035), (Rt - .62, .085), (Rt - .80, .16), (Rt - .86, .25), (Rt - .80, .35), (Rt - .60, .47), (Rt - .36, .60), (Rt - .17, .80), (Rt - .07, .97)):
            out.append(pol(r, a - da * p))
    loops = [out, circ(1.5, 96)] + [circ(.34, 32, *pol(2.75, a)) for a in (.4, .4 + tau / 2)]
    for k in range(5):  # expansion slots, then the thin damping cuts
        a0 = k * tau / 5 + .3 * p
        path = [(Rt - 1.05 - 1.55 * t, a0 + .10 * t * t) for t in (i / 10 for i in range(11))]
        L = [pol(r, a + .028 / r) for r, a in path]
        Rr = [pol(r, a - .028 / r) for r, a in path]
        cx, cy = pol(path[-1][0] - .12, path[-1][1])
        ang = math.atan2(L[-1][1] - cy, L[-1][0] - cx)
        hole = [(cx + .14 * math.cos(ang + (tau - .45) * i / 22), cy + .14 * math.sin(ang + (tau - .45) * i / 22)) for i in range(23)]
        loops.append(L + hole + Rr[::-1])
        b0 = a0 + tau / 10
        s = [(4.75 + 1.5 * t + .0, b0 + .42 * (t - .5) + .11 * math.sin(tau * t)) for t in (i / 24 for i in range(25))]
        loops.append([pol(r + .022, a) for r, a in s] + [pol(r - .022, a + .003) for r, a in s][::-1])
    plate(loops, .05, .27, STEEL(), g, b=.012, bres=1)
    tip = metal('#8f9296', .3, .1, .0006)
    for i in range(Z):
        a = -i * p
        x, y = pol(Rt - .20, a + .075 * p)
        box((.46, .15, .34), tip, g, (x, y, -.01), (0, 0, a + .02), b=.018, seg=2)
    ink = flat('#1b2a30', .5)
    for r in (2.05, 6.55):
        plate([circ(r + .025, 160), circ(r - .025, 160)], .27, .274, ink, g, b=.0005, bres=0)
    ringtext('KERF', 3.55, 1.45, ink, g, .272, 90, w=800, space=1.12)
    ringtext('Ø250 × 3,2 / 2,2 × 30   Z40', 3.55, .52, ink, g, .272, -90, True)
    return g


def olta():
    g = empty('olta')
    L, nu, nv = 8.6, 90, 28
    V, F = [], []
    for i in range(nu + 1):
        t = i / nu
        hw = 1.62 * max(1 - abs(2 * t - 1) ** 2.7, 0) ** .58 * (.70 + .38 * t) + .02
        for j in range(nv + 1):
            v = 2 * j / nv - 1
            V.append((v * hw, L * (.5 - t), .42 * v * v * (hw / 1.6) + .30 * math.sin(tau * t * .95 + .4) + .62))
    for i in range(nu):
        for j in range(nv):
            q = i * (nv + 1) + j
            F.append((q, q + nv + 1, q + nv + 2, q + 1))
    me = bpy.data.meshes.new('kasik')
    me.from_pydata(V, [], F)
    s = N('mine')
    sep = s.n('SeparateXYZ')
    s.l(s.co.outputs['Object'], sep.inputs[0])
    wave = s.math('SUBTRACT', sep.outputs[0], s.math('MULTIPLY', s.math('SINE', s.math('MULTIPLY', sep.outputs[1], .95)), .62))
    mask = s.math('LESS_THAN', s.math('ABSOLUTE', wave), .40)
    edge = s.math('LESS_THAN', s.math('ABSOLUTE', wave), .47)
    chips = s.ramp(s.noise(2.2, 9, rough=.75), [(.66, 0.), (.68, 1.)])
    c = s.mix(edge, '#a5121a', '#e9c36a')
    c = s.mix(mask, c, '#efe8d6')
    s.set(Base_Color=c, Roughness=.32, Coat_Weight=1., Coat_Roughness=.04, Metallic=.0, Normal=s.bump(s.noise(1.6, 3), .02))
    o = add('kasik', me, s.m, g)
    o.data.materials.append(NICKEL())
    for q in o.data.polygons:
        q.use_smooth = True
    m = o.modifiers.new('s', 'SOLIDIFY')
    m.thickness, m.offset, m.material_offset, m.material_offset_rim = .11, 1, 1, 1
    for y in (L / 2 - .42, -L / 2 + .42):
        cut = lathe([(0, -2), (.17, -2), (.17, 3), (0, 3)], flat('#111111'), g, (0, y, 0), n=32)
        cut.hide_render = cut.hide_viewport = True
        b = o.modifiers.new('d', 'BOOLEAN')
        b.object, b.solver = cut, 'EXACT'
    m = o.modifiers.new('b', 'BEVEL')
    m.width, m.segments, m.limit_method, m.angle_limit = .03, 3, 'ANGLE', 1.
    for x in (-.55, .55):  # eyes
        lathe([(0, .13), (.13, .12), (.23, .07), (.28, 0)], flat('#f0dc8a', .2), g, (x, 2.75, .80), (0, -x * .35, 0), n=48)
        lathe([(0, .16), (.08, .15), (.14, .10), (.16, .05)], flat('#0a0a0a', .1), g, (x, 2.75, .80), (0, -x * .35, 0), n=48)

    def ring(y, z, r=.42, rx=1.0, rz=0.):
        pts = [(r * math.cos(tau * 2 * i / 80), r * math.sin(tau * 2 * i / 80), .05 * (i / 80 * 2 - 1)) for i in range(81)]
        return wire(pts, .042, NICKEL(), g, (0, y, z), (rx, 0, rz), smooth_=False)
    ring(L / 2 - .12, .62, rx=1.15)
    ring(-L / 2 + .10, .60, rx=-1.1)
    h = empty('kanca', (0, -L / 2 - .32, .52), (0, 0, 0), g)
    bk = DARKST()
    wire([(.17 * math.cos(tau * i / 24), .17 * math.sin(tau * i / 24), 0) for i in range(24)], .055, bk, h, (0, -.02, 0), (0, tau / 4, 0), cyc=True, smooth_=False)
    for k in range(3):
        f = empty('uc', (0, 0, 0), (0, tau * k / 3 + tau / 12, 0), h)
        pts = [(0.03, -.15, 0), (0.05, -1.35, 0)] + [(.66 - .60 * math.cos(math.pi * i / 10), -1.5 - .62 * math.sin(math.pi * i / 10), 0) for i in range(1, 10)] + [(1.27, -1.42, 0), (1.25, -1.05, 0), (1.16, -.62, 0)]
        wire(pts, .062, bk, f, taper=[1.1, 1.1] + [1.] * 9 + [.95, .75, .06])
        wire([(1.245, -.98, 0), (1.10, -1.10, 0), (1.02, -1.22, 0)], .035, bk, f, taper=[1, .7, .05])
    sw = empty('firdondu', (0, L / 2 + .62, .30), (0, 0, 0), g)
    lathe(rnd([(0, .42), (.10, .42), (.15, .2), (.15, -.2), (.10, -.42), (0, -.42)], .04), BRASS(), sw, rot=(tau / 4, 0, 0), n=40)
    for d in (-1, 1):
        wire([(.15 * math.cos(tau * i / 20), .15 * math.sin(tau * i / 20), 0) for i in range(20)], .03, BRASS(), sw, (0, d * .58, 0), (0, d * .9, 0), cyc=True, smooth_=False)
    return g


def veri(ad='antalya'):
    return json.loads((R / f'{ad}.json').read_text())


GR = ('#d09a35', '#4d7345', '#dcd6c6', '#2a5a80')
GH = (.42, .62, 1.05, .16)


def kabartma(when='after', p=.52):
    g, d = empty('kabartma'), veri()
    G, C, B = d[when], d['conf'], d['before']
    n = len(G)
    W = n * p
    ply = wood('#d8b98a', '#b08a58', 0, .8, .5, ply=True)
    box((W + 1.5, W + 1.5, .96), ply, g, b=.05)
    lib = {}
    random.seed(4)
    for r in range(n):
        for c in range(n):
            k = G[r][c]
            lv = 0 if k == 3 else (mnoise.noise((r * .31, c * .31, 3.)) * .5 + .5) * (.5 if k != 2 else .95) + random.random() * .12
            q = round((GH[k] + lv) * 12) / 12
            if (k, q) not in lib:
                o = box((p - .035, p - .035, q), plastic(GR[k], .5 if k != 3 else .16, .0016, 60, coat=.0 if k != 3 else .6, var=.12), None, b=.035, seg=2)
                me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
                bpy.data.objects.remove(o)
                lib[k, q] = me
            o = add('hucre', lib[k, q], None, g, ((c - (n - 1) / 2) * p, ((n - 1) / 2 - r) * p, .96))
            o['g0'], o['g1'] = B[r][c], G[r][c]
    return g


GREY, DGREY = '#cfd2cf', '#23272a'


def modul(g, x, w=1.77, ad='C16', on=True, lever='#1d2226', rcd=False, blank=False):
    pl = plastic(GREY, .4, .0016, 120)
    prof = [(-4.1, 0), (4.1, 0), (4.1, 2.7), (2.42, 2.7), (2.28, 4.25), (-2.28, 4.25), (-2.42, 2.7), (-4.1, 2.7)]
    m = empty('modul', (x, 0, .55), parent=g)
    plate([prof], -w / 2 + .012, w / 2 - .012, pl, m, rot=(tau / 4, 0, tau / 4), b=.07, bres=3)
    pr = flat('#2b3135', .5)
    if blank:
        return m
    box((w * .52 if not rcd else 1.5, 1.75, .012), flat('#0d0f10', .5), m, (0, -.35, 4.25), b=0)
    t = empty('kol', (0, -.35, 4.05), (math.radians(-24 if on else 24), 0, 0), m)
    box((w * .46 if not rcd else 1.36, .62, .95), plastic(lever, .3, .001, 60), t, (0, 0, 0), b=.12, seg=4)
    text('I' if on else 'O', .3, flat('#e9e9e2'), t, (0, 0, .953), h=.002)
    t['kol'] = 1
    text(ad, .46, pr, m, (0, 1.62, 4.252), h=.002, w=800)
    text('230 V~', .19, pr, m, (0, 1.16, 4.252), h=.002)
    text('PANO', .22, pr, m, (0, -1.72, 4.252), h=.002, w=800, space=1.1)
    box((.5, .2, .01), flat('#b3261e' if on else '#2c7a4b', .3), m, (0, .80, 4.25), b=0)
    for sx in ((0,) if not rcd else (-.88, .88)):
        for sy in (-3.28, 3.28):
            lathe([(0, .0), (.50, 0), (.50, .012), (.56, .02), (.60, 0)], flat('#101213', .6), m, (sx, sy, 2.70), n=40)
            tread(sx, sy, 2.66, .40, NICKEL(), m)
    if rcd:
        box((.62, .42, .16), plastic('#d9822b', .35, 0), m, (.95, .95, 4.22), b=.05)
        text('T', .26, pr, m, (.95, .95, 4.385), h=.002)
        text('30 mA', .24, pr, m, (-.9, .95, 4.252), h=.002)
    return m


def pano(n=5):
    g = empty('pano')
    rail = metal('#b9bcb9', .34, .2, .0014, dirt=.2)
    box((n * 1.8 + 7.4, 3.5, .1), rail, g, (0, 0, .42), b=.02)
    for s in (-1, 1):
        box((n * 1.8 + 7.4, .1, .42), rail, g, (0, s * 1.3, 0), b=.02)
    x = -(n * 1.77 + 3.54) / 2
    modul(g, x + 1.77, 3.54, '40 A', rcd=True, lever='#20435a')
    x += 3.54
    for i in range(n):
        modul(g, x + .885 + i * 1.77, ad=('B10', 'B16', 'C16', 'C16', 'C20')[i % 5], on=i != n - 1)
    cols = ('#5b3a22', '#1f5f93', '#5b3a22', '#1f5f93', '#5b3a22', '#1f5f93')
    for i in range(n):
        X = x + .885 + i * 1.77
        L = 2.2 + .55 * i
        wire([(X, -3.9, 2.3), (X, -4.6, 2.3), (X, -5.3, 1.6), (X, -5.8, .45), (X + .02, -6.4, .2), (X, -6.4 - L * .5, .19), (X - .02, -6.4 - L, .19)], .165, plastic(cols[i], .32, .0008, 40), g)
        wire([(X - .02, -6.3 - L, .19), (X - .02, -7.0 - L, .19)], .085, metal('#d98a5b', .25, .1), g, smooth_=False)
    return g


def anahtar():
    g = empty('anahtar')
    pts = [(0, 4.5), (2.35, .5), (0, -4.3), (-2.35, .5)]

    def rounded(P, r, k=9):
        out = []
        for i in range(len(P)):
            a, b, c = (Vector(P[(i + d) % len(P)]) for d in (-1, 0, 1))
            u, v = b + (a - b).normalized() * r, b + (c - b).normalized() * r
            out += [tuple((1 - t) ** 2 * u + 2 * t * (1 - t) * b + t * t * v) for t in (j / k for j in range(k + 1))]
        return out
    red = plastic('#8f0d14', .16, 0, coat=1., var=.0, sss=.0)
    plate([rounded(pts, 1.5), circ(.36, 40, 0, 3.35)], .02, .46, red, g, b=.07, bres=4)
    inn = [(x * .86, y * .86 + .02) for x, y in pts]
    inn2 = [(x * .835, y * .835 + .02) for x, y in pts]
    wi = WHITEINK()
    a = rounded(inn, 1.35)
    b2 = rounded(inn2, 1.32)
    plate([a, b2], .455, .464, wi, g, b=.001, bres=0)
    text('6379', 1.42, wi, g, (0, .22, .461), h=.002, w=600)
    lathe(rnd([(.29, .0), (.29, .50), (.52, .50), (.52, .44)], .03), metal('#d9b468', .2), g, (0, 3.35, 0), n=48)
    R1 = 1.25
    ring = [(R1 * math.cos(tau * 2 * i / 140), R1 * math.sin(tau * 2 * i / 140), .06 * (2 * i / 140 - 1)) for i in range(141)]
    wire(ring, .062, NICKEL(), g, (0, 4.32, .36), (.30, .10, .5), smooth_=False)
    k = empty('dis', (.10, 6.05, .42), (-.10, .03, math.radians(4)), g)
    bow = [pol(1.25, math.radians(a)) for a in range(-68, 249, 6)]
    bow = [(x, y + 1.15) for x, y in bow][::-1]
    lx, rx, tip = -.44, .44, 6.2
    cuts = [(rx, 2.55), (rx, 3.0), (.12, 3.3), (.12, 3.45), (.34, 3.7), (.02, 4.05), (.02, 4.2), (.30, 4.5), (.16, 4.75), (.16, 4.9), (.36, 5.15), (.06, 5.45), (.06, 5.6), (.10, 5.9)]
    # key drawn upwards: bow at the ring, blade away from it
    body = [(x, 2.3 - y if False else y) for x, y in bow]
    blade = [(rx + .12, 2.35)] + cuts + [(-.12, tip), (lx, tip - .35), (lx, 2.35)]
    key = [(x, y) for x, y in ([pol(1.25, math.radians(a)) for a in range(112, 429, 6)])]
    key = [(x, y + 1.05) for x, y in key]
    plate([key + blade, circ(.36, 40, 0, .45)], -.11, .11, metal('#cdbb8f', .24, .16, .0012, dirt=.3), k, b=.025, bres=2)
    for z in (.108, -.112):
        box((.10, 3.1, .006), flat('#2b2518', .7), k, (-.16, 4.2, z), b=0)
    text('D.Ö.', .42, flat('#3a3120', .6), k, (0, 1.35, .112), h=.001, w=600)
    return g


def agirlik():
    g = empty('agirlik')
    box((19.6, 5.4, 2.3), wood('#7d5332', '#3d2415', 0, .9, .42, coat=.35), g, b=.16, seg=4)
    x = -9.8 + .75
    for r, t in ((2.02, '500'), (1.68, '200'), (1.38, '100'), (1.12, '50'), (.88, '20'), (.68, '10')):
        x += r
        lathe([(r + .12, .02), (r + .06, .04), (r + .03, -.2)], flat('#1a0f08', .8), g, (x, 0, 2.29), n=80)
        h = 1.55 * r
        kr = .56 * r
        prof = [(0, 0), (r, 0), (r, h)] + [(.86 * r, h + .02 * r), (.52 * r, h + .06 * r), (.36 * r, h + .2 * r), (.33 * r, h + .34 * r)]
        body = rnd(prof, .09 * r, 5)
        c = h + .34 * r + kr * .78
        knob = [(kr * math.cos(a), c + kr * .92 * math.sin(a)) for a in (math.radians(q) for q in range(-52, 91, 8))]
        knob[-1] = (0, c + kr * .92)
        w = lathe(body + knob, BRASS(), g, (x, 0, 2.05), n=128)
        w['agirlik'] = 1
        ringtext(t, r * .71, r * .27, flat('#33240c', .6), empty('no', (x, 0, 2.05), parent=g), h + .035 * r, -90, True, h=.004, w=800)
        x += r + .52
    return g


SHA = 'dc0'


def hurufat(sha):
    g = empty('hurufat')
    pw, ph = 1.14, 1.52
    W, H = 10 * pw, 4 * ph
    st = metal('#a9adb0', .3, .2, .0016, dirt=.35)
    box((W + 3.3, H + 3.7, .12), st, g, b=.02)
    for s in (-1, 1):
        box((.16, H + 3.7, 1.7), st, g, (s * (W + 3.14) / 2, 0, 0), b=.04)
        box((W + 3.3, .16, 1.7), st, g, (0, s * (H + 3.54) / 2, 0), b=.04)
        w1, w2 = wood('#b98d57', '#7a4f29', 1, .9, .55), wood('#a97c49', '#6b4322', 0, .9, .55)
        box((1.32, H + 3.2, 1.78), w1, g, (s * (W / 2 + .72), 0, .12), b=.05)
        box((W + .04, 1.5, 1.72), w2, g, (0, s * (H / 2 + .80), .12), b=.05)
    lead = metal('#8b8f94', .38, .22, .0014, dirt=.55, dirtcol='#101215')
    face = metal('#33363b', .26, .2, .001)
    random.seed(9)
    for i, ch in enumerate(sha):
        r, c = divmod(i, 10)
        s = empty('harf', ((4.5 - c) * pw, (1.5 - r) * ph, .12 + random.uniform(-.02, .02)), (0, 0, random.uniform(-.006, .006)), g)
        s['harf'] = i
        box((pw - .012, ph - .012, 2.12), lead, s, b=.028, seg=2)
        text(ch, 1.32, face, s, (0, .02, 2.17), h=.05, b=.035, w=800, mirror=True)
    return g


def kadran():
    g = empty('kadran')
    bake = plastic('#121314', .2, .0005, 20, coat=.5, var=0)
    lathe(rnd([(0, 0), (6.6, 0), (6.6, .5), (6.0, 1.05), (5.62, 1.12), (5.55, .62), (0, .62)], .12, 5), bake, g, n=200)
    lathe(rnd([(0, .66), (5.45, .66), (5.45, .6)], .03), plastic('#e6dcc0', .3, .0005, 20, var=.03), g, n=160)
    dk = flat('#1a1c1e', .5)
    ABC = ('', 'ABC', 'DEF', 'GHI', 'JKL', 'MNO', 'PRS', 'TUV', 'WXY', '')
    A = [math.radians(62 + 30 * i) for i in range(10)]
    for i, a in enumerate(A):
        x, y = pol(4.02, a)
        text(str((i + 1) % 10), .82, dk, g, (x, y + (.12 if ABC[i] else 0), .664), h=.002, w=600)
        if ABC[i]:
            text(ABC[i], .27, flat('#8d1a1a', .5), g, (x, y - .43, .664), h=.002, w=600, space=1.15)
    c = empty('cark', (0, 0, 0), parent=g)
    c['cark'] = 1
    plate([circ(5.12, 200)] + [circ(.80, 48, *pol(4.02, a)) for a in A], .98, 1.14, metal('#c6c8c9', .22, .14, .0009, aniso=.65, radial=True), c, b=.05, bres=3)
    lathe(rnd([(1.95, 1.14), (1.95, 1.34), (1.62, 1.34), (1.60, 1.18)], .06, 5), CHROME(), c, n=120)
    lathe([(0, 1.19), (1.66, 1.19)], flat('#efe7d2', .8), c, n=80)
    text('198.41.0.4', .50, dk, c, (0, .10, 1.194), h=.002, w=600)
    text('a.root-servers.net', .23, dk, c, (0, -.42, 1.194), h=.002, w=400)
    a = math.radians(-8 - 22)
    s = empty('durak', (0, 0, 0), (0, 0, a), g)
    ch = CHROME()
    wire([(6.15, 0, .9), (6.05, 0, 1.35), (5.6, 0, 1.52), (5.0, .02, 1.46), (4.35, .10, 1.34), (3.75, .28, 1.27)], .17, ch, s, taper=[1.1, 1.1, 1., .95, .85, .7])
    tread(6.2, 0, .82, .24, ch, s)
    return g


def mercek():
    g = empty('mercek')
    blk = metal('#1b1d1f', .34, .12, .0004, grain=.0012)
    rub = plastic('#141516', .62, .003, 60, var=0)
    lathe(rnd([(0, 0), (4.35, 0), (4.35, 1.0), (4.5, 1.1), (4.5, 4.2), (4.35, 4.3), (4.35, 5.0), (4.22, 5.35), (4.05, 5.42), (3.05, 4.86), (3.0, 4.6), (3.0, 1.2), (0, 1.2)], .07, 4), blk, g, n=200)
    for i in range(84):
        a = tau * i / 84
        box((.16, .19, 2.7), rub, g, (*pol(4.52, a), 1.3), (0, 0, a), b=.045, seg=2)
    for i in range(3):
        lathe(rnd([(3.02, 4.5 - i * .42), (2.88 - i * .18, 4.46 - i * .42), (2.88 - i * .18, 4.1 - i * .42)], .02), flat('#0a0b0b', .55), g, n=140)

    def el(r, z, up, dn, film):
        pu = [(r * math.sin(t), up * (math.cos(t) - 0) - 0) for t in ()]
        prof = [(r * i / 24, z + up * (1 - (i / 24) ** 2)) for i in range(25)] + [(r * i / 24, z - .14 - dn * (1 - (i / 24) ** 2)) for i in range(24, -1, -1)]
        return lathe(prof, glass('#ffffff', film), g, n=140, ang=60)
    el(2.9, 4.30, .62, .10, 420.)
    el(2.35, 3.2, -.25, .3, 300.)
    el(1.75, 1.75, .35, .1, 520.)
    iris = metal('#26282b', .3, .1, .0005)
    n, rh = 9, .95
    for i in range(n):
        a = tau * i / n
        s = empty('kanat', (0, 0, 2.45 + .012 * i), (0, 0, a), g)
        s['kanat'] = i
        plate([[(rh, -1.6), (rh + .10, 0), (rh, 1.6), (rh + .5, 2.2), (2.3, 1.7), (2.5, 0), (2.0, -1.9)]], 0, .02, iris, s, b=.004, bres=1)
    lathe([(0, 1.25), (2.9, 1.25)], flat('#020202', .9), g, n=60)
    wi = WHITEINK()
    tilt = math.atan2(5.42 - 4.86, 1.0)
    s = 'IR 35 mm  1:1.0     128 × 128 px     16 × 3D-CNN     '
    adv = tau / len(s)
    for i, ch in enumerate(s):
        if ch != ' ':
            a = tau / 4 - i * adv
            r = 3.62
            text(ch, .36, wi, g, (*pol(r, a), 5.185), (tilt * .98, 0, a - tau / 4), h=.003, w=600)
    lathe([(0, .05), (.13, .04), (.16, 0)], flat('#c23b22', .3), g, (0, -3.42, 5.07), (-tilt, 0, 0), n=32)
    return g


def para(d):
    g = empty('para' + d)
    Ro, h = 1.95, .22
    lathe(rnd([(0, 0), (Ro, 0), (Ro, h), (Ro - .16, h), (Ro - .20, h - .045), (1.28, h - .045)], .02, 3), metal('#cfcdc8', .36, .16, .0012, dirt=.25), g, n=180)
    lathe(rnd([(1.28, h - .05), (1.26, h - .03), (0, h - .03)], .012, 3), metal('#a87a35', .42, .16, .0012, dirt=.55), g, n=120)
    for i in range(130):
        a = tau * i / 130
        box((.05, .045, h - .05), metal('#bdbcb8', .25), g, (*pol(Ro, a), .025), (0, 0, a), b=0)
    m = metal('#f1d38c', .24, .12, .0008)
    text(d, 2.7, m, g, (0, .06, h - .02), h=.05, b=.025, w=800)
    sm = metal('#cfcecb', .2, .12)
    ringtext('FIAT SHAMIR 1986', 1.52, .22, sm, g, h - .035, 90, h=.018, w=800, space=1.2)
    for i in range(27):
        a = math.radians(-215 + 250 * i / 26)
        lathe([(0, .035), (.03, .025), (.045, 0)], sm, g, (*pol(1.53, a), h - .045), n=12)
    return g


def form():
    g = empty('form')
    W, H = 10.4, 14.7
    random.seed(3)
    pw = N('kagit')
    pw.set(Base_Color='#e9e6dd', Roughness=.85, Normal=pw.bump(pw.noise(35, 5), .003))
    for i in range(12):
        o = box((W, H, .018), pw.m, g, (random.uniform(-.06, .06), random.uniform(-.05, .05), .02 + i * .022), (0, 0, random.uniform(-.007, .007)), b=0)
    n = 40
    V = [(W * (i / n - .5), H * (j / n - .5), .31 + .55 * max(0, (i / n - .62)) ** 2 * max(0, .5 - j / n) * 4) for j in range(n + 1) for i in range(n + 1)]
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    me = bpy.data.meshes.new('ust')
    me.from_pydata(V, [], F)
    uv = me.uv_layers.new()
    for lp in me.loops:
        x, y, _ = V[lp.vertex_index]
        uv.data[lp.index].uv = (x / W + .5, y / H + .5)
    for q in me.polygons:
        q.use_smooth = True
    add('ust', me, picture(R / ('form_' + (__import__('os').environ.get('DIL') or 'en') + '.png'), .85, .003), g)
    bl = plastic('#0f1011', .22, .0004, 30, coat=.6, var=0)
    c = empty('klips', (0, H / 2, 0), parent=g)
    y0, y1, w = -1.05, .55, 3.3
    prof = [(y0, .36), (y1 - .1, 1.12), (y1, 1.08), (y1, .02), (y1 - .07, .02), (y1 - .07, 1.0), (y0, .29)]
    plate([prof], -w / 2, w / 2, bl, c, rot=(tau / 4, 0, tau / 4), b=.012, bres=2)
    wire([(-w / 2, y0, .36), (w / 2, y0, .36)], .075, bl, c, smooth_=False)
    ni = NICKEL()
    wire([(-1.05, y0, .40), (-.95, y0 - .5, .42), (-.62, y0 - 1.5, .42), (-.55, y0 - 2.1, .42), (-.2, y0 - 2.55, .42), (.2, y0 - 2.55, .42), (.55, y0 - 2.1, .42), (.62, y0 - 1.5, .42), (.95, y0 - .5, .42), (1.05, y0, .40)], .06, ni, c)
    wire([(-1.05, y1, .08), (-.95, y1 + .5, .08), (-.62, y1 + 1.3, .08), (-.55, y1 + 1.8, .08), (-.2, y1 + 2.2, .08), (.2, y1 + 2.2, .08), (.55, y1 + 1.8, .08), (.62, y1 + 1.3, .08), (.95, y1 + .5, .08), (1.05, y1, .08)], .06, ni, c)
    return g


def cetvel(L=30):
    g = empty('cetvel')
    box((L + 1.6, 2.5, .07), metal('#c4c6c6', .26, .16, .0010, aniso=.5, dirt=.15), g, b=.015)
    V, F = [], []
    for i in range(L * 10 + 1):
        x = -L / 2 + i / 10
        h = .85 if i % 10 == 0 else .62 if i % 5 == 0 else .4
        q = len(V)
        V += [(x - .008, 1.24 - h, .0715), (x + .008, 1.24 - h, .0715), (x + .008, 1.24, .0715), (x - .008, 1.24, .0715)]
        F.append((q, q + 1, q + 2, q + 3))
    me = bpy.data.meshes.new('cizgi')
    me.from_pydata(V, [], F)
    add('cizgi', me, INK(), g)
    for i in range(1, L):
        text(str(i), .42, INK(), g, (-L / 2 + i, .02, .0715), h=.001, w=600)
    text('mm', .3, INK(), g, (-L / 2 + .02, .02, .0715), h=.001)
    return g


def kalem(L=13.5, col='#1d4f46'):
    g = empty('kalem')
    k = empty('g', (0, 0, .36), (0, tau / 4, 0), g)
    pr = plate([circ(.40, 6, a0=tau / 12)], -L / 2, L / 2, plastic(col, .22, 0, coat=.8, var=0), k, b=.03, bres=3)
    lathe([(0, L / 2 + 1.55), (.05, L / 2 + 1.5), (.13, L / 2 + 1.1)], metal('#2e2f31', .35), k, n=40)
    lathe([(.125, L / 2 + 1.12), (.37, L / 2 - .05), (.43, L / 2 - .36), (.3, L / 2 - .4)], wood('#d6a86e', '#a8713d', 1, 2., .6), k, n=60)
    text('HB', .32, flat('#d9b468', .4), g, (-L / 2 + 1.1, 0, .712), h=.001, w=800)
    return g


def kartvizit():
    """iki kartvizit üst üste; üstteki dile göre (DIL) basılı"""
    import os
    g = empty('kart')
    W, H = 8.5, 5.5
    kg = N('kart_kagit')
    kg.set(Base_Color='#eeeae2', Roughness=.9, Normal=kg.bump(kg.noise(60, 5, rough=.7), .002))
    box((W, H, .045), kg.m, g, (.35, -.42, 0), (0, 0, math.radians(7)), b=.004, seg=1)
    u = empty('ust', (0, 0, .046), parent=g)
    box((W, H, .045), kg.m, u, (0, 0, 0), b=.004, seg=1)
    dil = os.environ.get('DIL') or 'en'
    ink = flat('#1e1c1a', .6)
    text('Duran Özçelik', .76, ink, u, (-W / 2 + .7, .85, .0455), h=.0008, w=600, align='LEFT')
    text({'en': 'Software developer', 'tr': 'Yazılım geliştirici'}[dil], .4, flat('#57524c', .6), u, (-W / 2 + .7, .02, .0455), h=.0008, w=400, align='LEFT')
    text('github.com/DuranOzcelik', .3, flat('#57524c', .6), u, (-W / 2 + .7, -1.95, .0455), h=.0008, w=400, align='LEFT')
    box((.9, .06, .002), flat('#b0473b', .5), u, (-W / 2 + 1.15, -.62, .045), b=0)
    return g
