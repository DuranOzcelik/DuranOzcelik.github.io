# Sokağın yapı taşları: malzemeler, zemin, dükkân cephesi, üst katlar, lambalar. Birim metre.
# Yerel eksenler: x cephe boyunca sağa, -y sokağa doğru, z yukarı.
import os, sys
from pathlib import Path
BURA = Path(__file__).resolve().parent
sys.path.insert(0, str(BURA / 'kaynak'))
from nesne import *          # kaynak/kit.py ve nesne.py: malzeme düğümleri, torna, levha, masadaki nesneler
import numpy as np

YAZI = {}
rnd_ = random.Random(7)


def yazi_yukle(klasor):
    for f in Path(klasor).glob('*.ttf'):
        YAZI[f.stem] = bpy.data.fonts.load(str(f))


# ---------- malzemeler (dünya koordinatı: yan yana parçalarda desen tekrar etmesin) ----------
class M(N):
    def poz(s):
        if not hasattr(s, '_p'):
            s._p = s.n('NewGeometry').outputs['Position']
            sp = s.n('SeparateXYZ'); s.l(s._p, sp.inputs[0]); s.x, s.y, s.z = sp.outputs
        return s._p

    def gur(s, olcek=1., ayrinti=4, ger=(1, 1, 1), kaba=.55, dist=0., kay=(0, 0, 0)):
        m = s.n('Mapping'); m.inputs['Scale'].default_value = ger; m.inputs['Location'].default_value = kay
        s.l(s.poz(), m.inputs['Vector'])
        x = s.n('TexNoise')
        for a, v in (('Scale', olcek), ('Detail', ayrinti), ('Roughness', kaba), ('Distortion', dist)):
            x.inputs[a].default_value = v
        s.l(m.outputs[0], x.inputs['Vector'])
        return x.outputs['Fac']

    def yuk(s, a, b):            # yükseklik maskesi: a metrede 1, b metrede 0
        s.poz(); r = s.n('MapRange', interpolation_type='SMOOTHSTEP')
        for i, v in enumerate((a, b, 1., 0.)): r.inputs[i + 1].default_value = v
        s.l(s.z, r.inputs[0]); return r.outputs[0]


@once
def boya(col, kaba=.30, kir=.55, coat=.25, firca=.0005):
    s = M('boya')
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(1.1, 5), [(.35, 0.), (.75, 1.)]), .22), col, '#0a0a0a')
    akma = s.ramp(s.gur(5, 6, (1, 1, .06), .65), [(.5, 0.), (.78, 1.)])
    c = s.mix(s.math('MULTIPLY', akma, .16), c, '#8d8a80')
    alt = s.math('MULTIPLY', s.yuk(.02, .75), s.ramp(s.gur(3.2, 8, kaba=.72), [(.34, 0.), (.7, 1.)]))
    c = s.mix(s.math('MULTIPLY', alt, kir), c, '#4a463e')
    r = s.math('ADD', s.math('ADD', kaba - .08, s.math('MULTIPLY', s.gur(2.5, 5), .2)), s.math('MULTIPLY', alt, .3), True)
    s.set(Base_Color=c, Roughness=r, Coat_Weight=coat, Coat_Roughness=.12,
          Normal=s.bump(s.gur(130, 3, (1, 1, .03)), firca, prev=s.bump(s.gur(9, 3), .0009)))
    return s.m


@once
def siva(col, leke='#3d3a34', guc=.5):
    s = M('siva')
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(.35, 6, kaba=.62), [(.3, 0.), (.75, 1.)]), .38), col, leke)
    akma = s.ramp(s.gur(1.6, 7, (1, 1, .09), .68), [(.46, 0.), (.72, 1.)])
    c = s.mix(s.math('MULTIPLY', akma, .30 * guc), c, leke)
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(22, 6, kaba=.7), [(.52, 0.), (.7, 1.)]), .10), c, '#d8d4c8')
    s.set(Base_Color=c, Roughness=.86, Normal=s.bump(s.gur(60, 6, kaba=.75), .0022, prev=s.bump(s.gur(2.2, 4), .012)))
    return s.m


def _orgu(s, g, h, derz, yumusak=.12, kay=.5):
    s.poz()
    v = s.n('CombineXYZ'); s.l(s.x, v.inputs[0]); s.l(s.z, v.inputs[1])
    b = s.n('TexBrick', offset=kay, squash=1.)
    b.inputs['Scale'].default_value = 1.
    b.inputs['Mortar Size'].default_value, b.inputs['Mortar Smooth'].default_value = derz, yumusak
    b.inputs['Brick Width'].default_value, b.inputs['Row Height'].default_value = g, h
    b.inputs['Color1'].default_value, b.inputs['Color2'].default_value, b.inputs['Mortar'].default_value = (0, 0, 0, 1), (1, 1, 1, 1), (.5, .5, .5, 1)
    s.l(v.outputs[0], b.inputs['Vector'])
    return b.outputs['Color'], b.outputs['Fac']


@once
def tugla(a='#6e3a2a', b='#9a5a41', derz='#8b8478'):
    s = M('tugla')
    ton, d = _orgu(s, .22, .073, .0085)
    c = s.mix(ton, a, b)
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(9, 6), [(.4, 0.), (.7, 1.)]), .35), c, '#3a2620')
    c = s.mix(d, c, derz)
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(.5, 6, (1, 1, .3), .65), [(.42, 0.), (.75, 1.)]), .42), c, '#2b2623')
    h = s.math('ADD', s.math('MULTIPLY', d, -1.), s.math('MULTIPLY', s.gur(55, 5, kaba=.7), .28))
    s.set(Base_Color=c, Roughness=.84, Normal=s.bump(h, .006))
    return s.m


@once
def kesme(a='#a7a194', b='#c1bbad', g=.62, h=.31, derz='#5d584f'):
    s = M('kesme')
    ton, d = _orgu(s, g, h, .006, .3)
    c = s.mix(ton, a, b)
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(1.1, 7, kaba=.7), [(.4, 0.), (.75, 1.)]), .35), c, '#5a554b')
    c = s.mix(d, c, derz)
    h_ = s.math('ADD', s.math('MULTIPLY', d, -1.6), s.math('MULTIPLY', s.gur(30, 7, kaba=.72), .5))
    s.set(Base_Color=c, Roughness=.8, Normal=s.bump(h_, .007))
    return s.m


@once
def tas(col='#8f8b82', kaba=.62, islak=0.):
    s = M('tas')
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(2.2, 8, kaba=.7), [(.36, 0.), (.74, 1.)]), .45), col, '#3f3c37')
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(120, 3), [(.55, 0.), (.68, 1.)]), .22), c, '#cfcabf')
    r = s.math('ADD', kaba - .1 - islak * .35, s.math('MULTIPLY', s.gur(3, 5), .3), True)
    s.set(Base_Color=c, Roughness=r, Normal=s.bump(s.gur(70, 6, kaba=.75), .0012))
    return s.m


@once
def pencere_cami(dalga=.0011, ton=(.90, .95, .93, 1)):
    s = M('cam'); t = s.t
    tr = s.n('BsdfTransparent'); tr.inputs[0].default_value = ton
    gl = s.n('BsdfAnisotropic'); gl.inputs['Roughness'].default_value = .012; gl.inputs['Color'].default_value = (1, 1, 1, 1)
    s.l(s.bump(s.gur(1.3, 1), dalga), gl.inputs['Normal'])
    yu = s.n('LayerWeight'); yu.inputs['Blend'].default_value = .5      # Fresnel düğümü arka yüzde tam yansımaya geçip içeriden çıkan ışığı kesiyor; Schlick iki yüzde aynı
    k = s.math('ADD', .07, s.math('MULTIPLY', s.math('POWER', yu.outputs['Facing'], 5.), .9), True)
    # camın alt köşelerinde silinmeyen toz
    toz = s.n('BsdfDiffuse'); toz.inputs[0].default_value = lin('#a8a498')
    mx = s.n('MixShader'); s.l(k, mx.inputs[0]); s.l(tr.outputs[0], mx.inputs[1]); s.l(gl.outputs[0], mx.inputs[2])
    m2 = s.n('MixShader'); s.l(s.math('MULTIPLY', s.ramp(s.gur(3, 7, (1, 1, .5), .7), [(.45, 0.), (.85, 1.)]), .035), m2.inputs[0])
    s.l(mx.outputs[0], m2.inputs[1]); s.l(toz.outputs[0], m2.inputs[2])
    s.l(m2.outputs[0], t.nodes['Material Output'].inputs['Surface'])
    return s.m


@once
def isik_(col='#ffd9a8', guc=8.):
    s = N('isik'); s.set(Base_Color='#000000', Emission_Color=col, Emission_Strength=guc); return s.m


@once
def pirinc(kaba=.22):
    s = M('pirinc')
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(14, 7, kaba=.7), [(.45, 0.), (.8, 1.)]), .12), '#ecc676', '#5c401c')
    s.set(Base_Color=c, Metallic=.62, Roughness=s.math('ADD', kaba - .03, s.math('MULTIPLY', s.gur(5, 3), .08)))
    return s.m


@once
def demir(col='#15171a', kaba=.42):
    s = M('demir')
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(18, 7, kaba=.7), [(.55, 0.), (.8, 1.)]), .3), col, '#5a3a26')
    s.set(Base_Color=c, Roughness=kaba, Coat_Weight=.2, Normal=s.bump(s.gur(90, 4), .0006))
    return s.m


@once
def ahsap(acik='#a9794a', koyu='#5c3a20', eksen=0, kaba=.42, coat=.3, boy=1.):
    s = M('ahsap')
    st = [(.10, 1, 1), (1, .10, 1), (1, 1, .10)][eksen]; ince = [(.025, 1, 1), (1, .025, 1), (1, 1, .025)][eksen]
    halka = s.gur(9 * boy, 3, st, dist=1.3)
    w = s.math('ABSOLUTE', s.math('SUBTRACT', s.math('FRACT', s.math('MULTIPLY', halka, 8.)), .5))
    lif = s.gur(150 * boy, 4, ince, .7)
    c = s.mix(s.math('ADD', s.math('MULTIPLY', w, .95), s.math('MULTIPLY', lif, .45), True), koyu, acik)
    s.set(Base_Color=c, Roughness=s.math('ADD', kaba - .08, s.math('MULTIPLY', lif, .2)), Coat_Weight=coat, Coat_Roughness=.18, Normal=s.bump(lif, .0009))
    return s.m


@once
def kumas(col='#7a1420', parlak=.8):
    s = M('kumas')
    s.set(Base_Color=s.mix(s.math('MULTIPLY', s.gur(8, 5), .35), col, '#060204'), Roughness=.85, Sheen_Weight=parlak, Sheen_Roughness=.35,
          Normal=s.bump(s.gur(420, 3), .0006))
    return s.m


@once
def duz(col, kaba=.7):
    s = N('duz'); s.set(Base_Color=col, Roughness=kaba); return s.m


# ---------- geometri ----------
def K(x0, x1, y0, y1, z0, z1, mat, p=None, b=.006, seg=2, name='k'):
    return box((x1 - x0, y1 - y0, z1 - z0), mat, p, ((x0 + x1) / 2, (y0 + y1) / 2, z0), b=b, seg=seg, name=name)


def ag(V, F, mat, p=None, loc=(0, 0, 0), rot=(0, 0, 0), yumusak=False, ad='ag', ang=40):
    me = bpy.data.meshes.new(ad); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); me.validate()
    o = add(ad, me, mat, p, loc, rot)
    return smooth(o, ang) if yumusak else o


def profil(pts, L, mat, p=None, loc=(0, 0, 0), ang=35, ad='profil'):
    """(y, z) kapalı kesiti x boyunca L kadar uzatır; loc sol uç"""
    n = len(pts)
    V = [(x, y, z) for x in (0, L) for y, z in pts]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    o = ag(V, F, mat, p, loc, ad=ad)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return smooth(o, ang)


def yay(cy, cz, r, a0, a1, n=8):
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def duvar(w, z0, z1, delik, mat, p=None, kal=.24, x0=0., y=0.):
    """delikli duvar yüzü ve deliklerin iç kenarları"""
    xs = sorted({x0, x0 + w, *[d[0] for d in delik], *[d[1] for d in delik]}); zs = sorted({z0, z1, *[d[2] for d in delik], *[d[3] for d in delik]})
    V, F = [], []
    def q(a, b, c, d): n = len(V); V.extend((a, b, c, d)); F.append((n, n + 1, n + 2, n + 3))
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            mx, mz = (a + b) / 2, (c + d) / 2
            if any(h[0] < mx < h[1] and h[2] < mz < h[3] for h in delik): continue
            q((a, y, c), (b, y, c), (b, y, d), (a, y, d))
    for a, b, c, d in delik:
        q((a, y, c), (a, y + kal, c), (b, y + kal, c), (b, y, c)); q((a, y, d), (b, y, d), (b, y + kal, d), (a, y + kal, d))
        q((a, y, c), (a, y, d), (a, y + kal, d), (a, y + kal, c)); q((b, y, c), (b, y + kal, c), (b, y + kal, d), (b, y, d))
    return ag(V, F, mat, p, ad='duvar')


def cam_levha(x0, x1, z0, z1, y, p, ad='cam'):
    return ag([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], pencere_cami(), p, ad=ad)


def yazi(s, font, boy, mat, p=None, loc=(0, 0, 0), rot=(tau / 4, 0, 0), h=.012, b=.0015, ara=1., gen=None, ad='tabela_yazi'):
    cu = bpy.data.curves.new(ad, 'FONT')
    cu.body, cu.size, cu.font = s, boy, YAZI[font]
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.space_character, cu.resolution_u = h, b, 2, ara, 8
    o = add(ad, cu, mat, p, loc, rot)
    if gen:      # tabelaya sığdır
        bpy.context.view_layer.update(); d = o.dimensions.x
        if d > gen: cu.size = boy * gen / d
    return o


# ---------- büyük nesneler: masadaki modeller vitrinlere dev boyda girer ----------
def agac(o):
    yield o
    for c in o.children: yield from agac(c)


_kop = {}


def olcekle(g, s):
    """cm ile çizilmiş nesneyi s katına getirir. Cycles kabartma mesafesini dünya biriminde okur, malzeme kopyasında küçültülür."""
    g.scale = (s, s, s)
    for o in agac(g):
        if not getattr(o.data, 'materials', None): continue
        for sl in o.material_slots:
            m = sl.material
            if not m: continue
            k = (m.name, round(s, 5))
            if k not in _kop:
                c = m.copy()
                for n in c.node_tree.nodes:
                    if n.type == 'BUMP': n.inputs['Distance'].default_value *= s
                _kop[k] = c
            sl.link = 'OBJECT'; sl.material = _kop[k]
    return g


def ikiz(g, p, loc, rot, s):
    """nesne ağacını veriyi paylaşarak kopyalar"""
    def al(o, pa):
        n = o.copy(); bpy.context.scene.collection.objects.link(n); n.parent = pa; n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for c in o.children: al(c, n)
        return n
    n = al(g, p); n.location, n.rotation_euler = loc, rot
    for o in agac(n):                     # boolean kesicileri yeni kopyayı göstersin
        for m in o.modifiers:
            if m.type == 'BOOLEAN': pass
    return olcekle2(n, g.scale[0], s)


def olcekle2(n, eski, s):
    n.scale = (s, s, s)
    for o in agac(n):
        if not getattr(o.data, 'materials', None): continue
        for sl in o.material_slots:
            m = sl.material
            if not m: continue
            k = (m.name, round(s, 5))
            if k not in _kop:
                c = m.copy()
                for q in c.node_tree.nodes:
                    if q.type == 'BUMP': q.inputs['Distance'].default_value *= s / eski
                _kop[k] = c
            sl.link = 'OBJECT'; sl.material = _kop[k]
    return n


# ---------- zemin ----------
def parke(x0, x1, y0, y1, dilim=4):
    """yelpaze dizili granit küp taşlar: tek ağ, her taş kendi eğimi, boyu ve tonuyla"""
    W = (y1 - y0) / dilim; R_ = W / math.sqrt(2); d = .098; nt = 13
    k = np.arange(int((x1 - x0) / d) + 14); th = (np.arange(nt) + .5) / nt * (math.pi / 2) - math.pi / 4
    C, Kk, T = np.meshgrid(np.arange(dilim), k, th, indexing='ij')
    C, Kk, T = C.ravel(), Kk.ravel(), T.ravel()
    T = T + np.where(Kk % 2 == 1, .5, 0.) * (math.pi / 2) / nt; ok = T < math.pi / 4 + .02; C, Kk, T = C[ok], Kk[ok], T[ok]
    r = np.random.default_rng(3); n = len(T)
    cx = x0 - .6 + Kk * d + R_ * np.cos(T) - R_ * math.cos(math.pi / 4); cy = y0 + (C + .5) * W + R_ * np.sin(T)
    a = T + r.normal(0, .035, n)
    hr = d * np.cos(T) / 2 - .0052; ht = R_ * (math.pi / 2) / nt / 2 - .0052
    hr = hr * r.uniform(.9, 1.0, n); ht = ht * r.uniform(.9, 1.0, n)
    u = np.array([-1, -.62, .62, 1.]); U, V = np.meshgrid(u, u, indexing='ij'); U, V = U.ravel(), V.ravel()
    kose = 1 - .10 * (np.abs(U) * np.abs(V)) ** 3
    zt = -.0125 * (np.maximum(np.abs(U), np.abs(V)) > .9) - .006 * ((np.abs(U) > .9) & (np.abs(V) > .9))
    e1, e2 = r.normal(0, .035, n), r.normal(0, .035, n); dz = r.normal(0, .0028, n)
    P = np.empty((n, 28, 3))
    lx, ly = U[None] * kose[None] * hr[:, None], V[None] * kose[None] * ht[:, None]
    lz = zt[None] + lx * e1[:, None] + ly * e2[:, None] + dz[:, None] + r.normal(0, .0009, (n, 16))
    P[:, :16, 0] = cx[:, None] + lx * np.cos(a)[:, None] - ly * np.sin(a)[:, None]
    P[:, :16, 1] = cy[:, None] + lx * np.sin(a)[:, None] + ly * np.cos(a)[:, None]
    P[:, :16, 2] = lz
    cev = np.array([0, 4, 8, 12, 13, 14, 15, 11, 7, 3, 2, 1])           # üst yüzün çevresi
    P[:, 16:, :] = P[:, cev, :]; P[:, 16:, 2] = -.05
    ust = np.array([(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1) for i in range(3) for j in range(3)])
    yan = np.array([(cev[i], 16 + i, 16 + (i + 1) % 12, cev[(i + 1) % 12]) for i in range(12)])
    F = np.concatenate([ust, yan]); Fa = (F[None] + (np.arange(n) * 28)[:, None, None]).reshape(-1, 4)
    keep = np.ones(n, bool)
    me = bpy.data.meshes.new('parke'); nv, nf = n * 28, len(Fa)
    me.vertices.add(nv); me.vertices.foreach_set('co', P.reshape(-1).astype(np.float32))
    me.loops.add(nf * 4); me.loops.foreach_set('vertex_index', Fa.reshape(-1).astype(np.int32))
    me.polygons.add(nf); me.polygons.foreach_set('loop_start', (np.arange(nf) * 4).astype(np.int32)); me.polygons.foreach_set('loop_total', np.full(nf, 4, np.int32))
    me.polygons.foreach_set('use_smooth', np.ones(nf, bool))
    at = me.attributes.new('ton', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.repeat(r.random(n), 28).astype(np.float32))
    me.update(); me.validate()
    s = M('parke')
    t = s.n('Attribute', attribute_name='ton').outputs['Fac']
    c = s.mix(t, '#26282b', '#5a5753')
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(160, 3), [(.5, 0.), (.66, 1.)]), .35), c, '#8a8780')
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(1.3, 6), [(.4, 0.), (.7, 1.)]), .4), c, '#17181a')
    su = s.ramp(s.gur(.55, 5, kaba=.6, kay=(3, 1, 0)), [(.42, 0.), (.60, 1.)])            # yağmur sonrası: bazı yerler su, bazı yerler nemli
    r_ = s.math('SUBTRACT', s.math('ADD', .25, s.math('MULTIPLY', s.gur(40, 4), .14)), s.math('MULTIPLY', su, .24), True)
    s.set(Base_Color=c, Roughness=r_, Specular_IOR_Level=.6, Coat_Weight=s.math('MULTIPLY', su, .7), Coat_Roughness=.06, Normal=s.bump(s.gur(140, 4, kaba=.7), .0011))
    add('parke', me, s.m)
    d_ = M('derz'); d_.set(Base_Color='#0d0d0d', Roughness=d_.math('ADD', .05, d_.math('MULTIPLY', d_.gur(2, 4), .25)), Specular_IOR_Level=.6, Normal=d_.bump(d_.gur(12, 3), .001))
    ag([(x0, y0, -.0165), (x1, y0, -.0165), (x1, y1, -.0165), (x0, y1, -.0165)], [(0, 1, 2, 3)], d_.m, ad='derz')


def kaldirim(x0, x1, y0, y1, bas=.0):
    """şaşırtmalı granit plaklar"""
    V, F, r = [], [], random.Random(5); n = 3; h = (y1 - y0) / n; L = .74
    for j in range(n):
        x = x0 - L * (.5 if j % 2 else 0) - r.random() * .1
        while x < x1:
            w = L * r.uniform(.85, 1.15); a, b, c, d = x + .003, x + w - .003, y0 + j * h + .003, y0 + (j + 1) * h - .003
            z = bas + r.uniform(-.0015, .0015); e = r.uniform(-.0022, .0022); q = len(V); k = .006
            V += [(a, c, z - .04), (b, c, z - .04), (b, d, z - .04), (a, d, z - .04), (a, c, z - .005), (b, c, z - .005 + e), (b, d, z - .005 + e), (a, d, z - .005),
                  (a + k, c + k, z), (b - k, c + k, z + e), (b - k, d - k, z + e), (a + k, d - k, z)]
            F += [(q + i, q + (i + 1) % 4, q + 4 + (i + 1) % 4, q + 4 + i) for i in range(4)] + [(q + 4 + i, q + 4 + (i + 1) % 4, q + 8 + (i + 1) % 4, q + 8 + i) for i in range(4)] + [(q + 8, q + 9, q + 10, q + 11)]
            x += w
    s = M('plak')
    g = s.n('NewGeometry')
    ton = s.n('TexWhiteNoise', noise_dimensions='1D'); s.l(g.outputs['Random Per Island'], ton.inputs['W'])
    c = s.mix(ton.outputs['Value'], '#5d5b57', '#7d7a73')
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(150, 3), [(.5, 0.), (.66, 1.)]), .3), c, '#b4b0a6')
    c = s.mix(s.math('MULTIPLY', s.ramp(s.gur(1.1, 7, kaba=.65), [(.36, 0.), (.7, 1.)]), .5), c, '#2c2b29')
    su = s.ramp(s.gur(.7, 5, kay=(1, 4, 0)), [(.45, 0.), (.63, 1.)])
    s.set(Base_Color=c, Roughness=s.math('SUBTRACT', .40, s.math('MULTIPLY', su, .33), True), Normal=s.bump(s.gur(95, 5, kaba=.7), .0007))
    ag(V, F, s.m, ad='plak')
    ag([(x0, y0, bas - .012), (x1, y0, bas - .012), (x1, y1, bas - .012), (x0, y1, bas - .012)], [(0, 1, 2, 3)], duz('#141312', .7), ad='plakalt')


# ---------- lambalar ----------
def nokta(loc, guc, col='#ffcf96', r=.04, p=None, tip='POINT', aci=100, hedef=None, yum=.6, ad='isik', etiket=None):
    d = bpy.data.lights.new(ad, tip); d.energy, d.color, d.shadow_soft_size = guc, lin(col)[:3], r
    o = bpy.data.objects.new(ad, d); bpy.context.scene.collection.objects.link(o); o.parent = p; o.location = loc
    if tip == 'SPOT':
        d.spot_size, d.spot_blend = math.radians(aci), yum
        o.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if etiket is not None: o['no'] = etiket
    o['guc'] = guc
    return o


def alan(loc, hedef, sx, sy, guc, col='#ffd3a0', p=None, etiket=None):
    d = bpy.data.lights.new('alan', 'AREA'); d.energy, d.color, d.shape, d.size, d.size_y = guc, lin(col)[:3], 'RECTANGLE', sx, sy
    o = bpy.data.objects.new('alan', d); bpy.context.scene.collection.objects.link(o); o.parent = p; o.location = loc
    o.rotation_euler = (Vector(hedef) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False; o['guc'] = guc
    if etiket is not None: o['no'] = etiket
    return o


def deveboynu(x, z, p, renk='#14201d', no=None, guc=7., don=0.):
    """tabelayı aydınlatan duvar lambası"""
    g = empty('lamba', (x, 0, z), (0, 0, don), p); m = boya(renk, .22, 0, .5)
    lathe(rnd([(0, 0), (.045, 0), (.045, .018), (0, .018)], .006), m, g, (0, -.02, 0), (tau / 4, 0, 0), n=32)
    wire([(0, -.02, 0), (0, -.14, .02), (0, -.30, .10), (0, -.46, .10), (0, -.56, .02), (0, -.575, -.04)], .0095, m, g)
    s = empty('abajur', (0, -.578, -.05), (math.radians(-24), 0, 0), g)
    lathe(rnd([(.018, .02), (.022, -.02), (.05, -.045), (.105, -.10), (.118, -.125)], .012), m, s, n=48)
    lathe(rnd([(.116, -.124), (.102, -.098), (.048, -.048), (.015, -.03)], .01), duz('#f3efe4', .4), s, n=48)
    lathe([(0, -.045), (.02, -.05), (.028, -.07), (.022, -.092), (0, -.10)], isik_('#ffd6a0', 26.), s, n=24)
    nokta((0, 0, -.112), guc, '#ffcb92', .03, s, 'SPOT', 125, (0, .06, -1), .8, etiket=no)
    return g


def sarkit(x, y0, y1, z, no='sokak', guc=60.):
    """karşıdan karşıya gerili telde asılı sokak lambası"""
    d = demir(); ym = (y0 + y1) / 2
    for dx in (0, .10):
        wire([(x + dx, y0 + (y1 - y0) * t, z + .55 * (2 * t - 1) ** 2) for t in (i / 16 for i in range(17))], .005, d, smooth_=False)
    g = empty('sarkit', (x + .05, ym, z - .02))
    lathe(rnd([(0, 0), (.035, 0), (.035, -.10), (.06, -.13), (.17, -.20), (.27, -.275), (.285, -.30)], .015), boya('#1c2422', .3, 0, .4), g, n=64)
    lathe(rnd([(.28, -.298), (.262, -.272), (.16, -.205), (.05, -.15)], .01), duz('#efece3', .4), g, n=64)
    lathe([(0, -.255), (.13, -.255), (.13, -.262), (0, -.262)], isik_('#ffd8a6', 14.), g, n=40)
    nokta((0, 0, -.31), guc, '#ffdcae', .13, g, 'SPOT', 150, (0, 0, -1), .9, etiket=no)
    return g


def kivrim(p, loc, r, tur=1.4, yon=1, k=.007, mat=None):
    pts = []
    for i in range(40):
        t = i / 39; a = yon * tur * tau * t; q = r * (1 - .82 * t)
        pts.append((q * math.cos(a), 0, q * math.sin(a)))
    return wire(pts, k, mat or demir(), p, loc, smooth_=True)


def aski(p, x, z, boy=.95):
    """ferforje tabela kolu, sokağa dik; ucuna bir zanaat işareti asılır"""
    d = demir(); g = empty('aski', (x, 0, z), parent=p)
    K(-.035, .035, -.02, .01, -.22, .22, d, g, .004)
    for zz in (-.17, .17): lathe(rnd([(0, 0), (.012, 0), (.012, .008), (0, .012)], .003), d, g, (0, -.02, zz), (tau / 4, 0, 0), n=16)
    wire([(0, -.02, .12), (0, -boy, .12)], .012, d, g, smooth_=False)
    lathe(rnd([(0, -.03), (.02, -.02), (.026, 0), (.02, .02), (0, .035)], .006), d, g, (0, -boy - .01, .12), (tau / 4, 0, 0), n=24)
    s = empty('k', (0, 0, 0), (0, 0, tau / 4), g)     # kıvrımlar kolun düzleminde
    kivrim(s, (-.20, 0, .005), .105, 1.3, -1, mat=d); kivrim(s, (-.42, 0, .055), .06, 1.2, 1, .006, d); kivrim(s, (-.60, 0, .075), .04, 1.1, -1, .005, d)
    wire([(0, -.02, -.16), (0, -.12, -.12), (0, -.24, -.02), (0, -.34, .08), (0, -.42, .115)], .008, d, g)
    return g


def zincir(p, a, b, r=.0028, mat=None):
    a, b = Vector(a), Vector(b); n = max(2, int((b - a).length / .022)); m = mat or demir()
    for i in range(n):
        t = (i + .5) / n; c = a.lerp(b, t)
        wire([(.0065 * math.cos(tau * k / 12), 0, .0135 * math.sin(tau * k / 12)) for k in range(12)], r, m, p, c, (0, 0, tau / 4 * (i % 2)), cyc=True, smooth_=False)


def saksi(p, x, y, boy=.42, r=.27, renk='#3b4247', top=True):
    """çinko saksıda budanmış şimşir"""
    g = empty('saksi', (x, y, 0), (0, 0, rnd_.uniform(0, 6)), p); m = boya(renk, .45, .6, .1)
    t = .19
    V = [(sx * q, sy * q, z) for q, z in ((t * .82, 0), (t, boy), (t + .018, boy), (t + .018, boy + .03), (t - .02, boy + .03), (t - .025, boy - .04)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    F = [(4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i) for k in range(5) for i in range(4)] + [(20, 21, 22, 23)]
    o = ag(V, F, m, g); bev(o, .006, 2)
    K(-t + .03, t - .03, -t + .03, t - .03, boy - .05, boy - .012, duz('#1d1510', .95), g, 0)
    wire([(0, 0, boy - .05), (.008, .004, boy + .16), (0, 0, boy + .30)], .016, ahsap('#5a4630', '#33261a', 2), g)
    yap = yaprak_top(r); add('yaprak', yap, None, g, (0, 0, boy + .20 + r * .86))
    return g


@once
def yaprak_mat(a='#1d3a1c', b='#4b7a36'):
    s = M('yaprak'); g = s.n('NewGeometry')
    c = s.mix(g.outputs['Random Per Island'], a, b)
    s.set(Base_Color=c, Roughness=.42, Specular_IOR_Level=.5, Subsurface_Weight=.0, Transmission_Weight=0.)
    return s.m


_yap = {}


def yaprak_top(r, n=9000):
    if r in _yap: return _yap[r]
    q = np.random.default_rng(int(r * 1000)); u = q.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]
    rad = r * (.80 + .20 * q.random(n) ** .6) * (1 + .04 * np.sin(u[:, 0] * 9) * np.cos(u[:, 1] * 7)); c = u * rad[:, None]
    nrm = u + q.normal(0, .55, (n, 3)); nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    t = np.cross(nrm, q.normal(size=(n, 3))); t /= np.linalg.norm(t, axis=1)[:, None]; b = np.cross(nrm, t)
    L, W = .017 * q.uniform(.8, 1.25, n)[:, None], .0085 * q.uniform(.8, 1.2, n)[:, None]
    P = np.stack([c - t * L, c + b * W - nrm * .002, c + t * L, c - b * W - nrm * .002], 1).reshape(-1, 3)
    F = np.arange(n * 4).reshape(n, 4); me = bpy.data.meshes.new('yaprak'); me.from_pydata(P.tolist(), [], F.tolist()); me.materials.append(yaprak_mat())
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r * .82); bm.to_mesh(me); bm.free()
    _yap[r] = me; return me


# ---------- sokak eşyası ----------
def halka(r, k, mat, p, loc, n=96, m=12):
    """Y eksenli simit: lastik, jant"""
    V = [((r + k * math.cos(tau * j / m)) * math.cos(tau * i / n), k * math.sin(tau * j / m), (r + k * math.cos(tau * j / m)) * math.sin(tau * i / n)) for i in range(n) for j in range(m)]
    F = [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n) for j in range(m)]
    return ag(V, F, mat, p, loc, yumusak=True, ang=80, ad='halka')


def bisiklet(loc, rz, yat=.0, renk='#1f3b3a'):
    g = empty('bisiklet', loc, (yat, 0, rz)); b = boya(renk, .2, .2, .9); kr = metal('#d8dadc', .14, .1, .0002); la = plastic('#101112', .7, .0, 60, var=0); de = kumas('#5a3520', .2)
    A, O, P, Q, H0, H1 = (0, 0, .345), (1.03, 0, .345), (.42, 0, .295), (.29, 0, .80), (.875, 0, .66), (.835, 0, .82)
    for c in (A, O):
        halka(.330, .017, la, g, c); halka(.312, .008, kr, g, c, m=8); lathe(rnd([(0, -.045), (.018, -.045), (.018, .045), (0, .045)], .004), kr, g, c, UST_, n=20)
        V, F = [], []
        for i in range(32):
            a = tau * i / 32; s = 1 if i % 2 else -1; a2 = a + s * .28; q = len(V); d = .0011
            p0, p1 = Vector((.016 * math.cos(a2), s * .03, .016 * math.sin(a2))), Vector((.31 * math.cos(a), 0, .31 * math.sin(a))); t = Vector((-math.sin(a), 0, math.cos(a))) * d; y = Vector((0, d, 0))
            V += [p0 - t, p0 + t, p0 + y, p1 - t, p1 + t, p1 + y]; F += [(q, q + 1, q + 4, q + 3), (q + 1, q + 2, q + 5, q + 4), (q + 2, q, q + 3, q + 5)]
        ag(V, F, kr, g, c, ad='tel')
        for a0, a1 in (((-20, 165) if c == A else (15, 175)),): wire([(c[0] + .355 * math.cos(math.radians(a0 + (a1 - a0) * i / 20)), 0, c[2] + .355 * math.sin(math.radians(a0 + (a1 - a0) * i / 20))) for i in range(21)], .014, b, g, smooth_=False)
    for u, v, r in ((P, Q, .015), (P, H0, .017), (Q, H1, .0145), (H0, H1, .019)): wire([u, v], r, b, g, smooth_=False)
    for s in (-.05, .05):
        wire([(P[0], s * .6, P[2]), (0, s, .345)], .009, b, g, smooth_=False); wire([(Q[0], s * .4, Q[2] - .02), (0, s, .345)], .008, b, g, smooth_=False)
        wire([(H0[0], s * .3, H0[2]), (.905, s, .56), (.97, s, .44), (1.03, s, .345)], .009, b, g)
    wire([Q, (.265, 0, .90)], .012, kr, g, smooth_=False)
    V = [(.12 + .26 * u, (.075 * (1 - u) ** 1.3 + .014) * v, .915 + .02 * (1 - abs(v)) - .012 * u) for u in (0, .15, .35, .6, .85, 1) for v in (-1, -.6, 0, .6, 1)]
    o = ag(V, [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(5) for j in range(4)], de, g, yumusak=True, ang=80); o.modifiers.new('s', 'SOLIDIFY').thickness = .03
    wire([H1, (.825, 0, .93), (.86, 0, .97)], .011, kr, g); wire([(.62, -.27, .955), (.74, -.25, .985), (.86, -.10, .975), (.87, 0, .97), (.86, .10, .975), (.74, .25, .985), (.62, .27, .955)], .010, kr, g)
    for s in (-1, 1): wire([(.60, s * .272, .952), (.70, s * .262, .975)], .016, de, g, smooth_=False)
    lathe(rnd([(0, 0), (.09, 0), (.09, .004), (0, .004)], .001), kr, g, (P[0], -.03, P[2]), UST_, n=48)
    for s, dz in ((-1, .16), (1, -.16)): wire([(P[0], s * .055, P[2]), (P[0] + .05, s * .065, P[2] + dz)], .008, kr, g, smooth_=False); K(P[0] + .01, P[0] + .09, s * .11 - .045, s * .11 + .045, P[2] + dz - .012, P[2] + dz + .012, la, g, .004)
    lathe(rnd([(0, 0), (.045, .0), (.05, .03), (.035, .08), (0, .09)], .008), kr, g, (.95, 0, .80), (0, -tau / 4, 0), n=32)
    hm = ahsap('#b48a54', '#7a5630', 0)                          # ön sepet
    for z, k in ((.70, .82), (.76, .88), (.82, .94), (.88, 1.)):
        wire([(1.05 + sx * .13 * k, sy * .17 * k, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .006, hm, g, cyc=True, smooth_=False)
    for i in range(22):
        t = i / 22 * 4; e = int(t); f = t - e; c = ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)); x, y = c[e][0] + (c[e + 1][0] - c[e][0]) * f, c[e][1] + (c[e + 1][1] - c[e][1]) * f
        wire([(1.05 + x * .105, y * .139, .69), (1.05 + x * .13, y * .17, .885)], .0045, hm, g, smooth_=False)
    return g


UST_ = (tau / 4, 0, 0)


def bank(loc, rz):
    g = empty('bank', loc, (0, 0, rz)); a = ahsap('#8a5c34', '#4a2e18', 0, .38, .4); d = demir()
    for i in range(4): K(-.85, .85, -.20 + i * .115, -.10 + i * .115, .43, .465, a, g, .006)
    for i in range(3): o = K(-.85, .85, .255 + i * .022, .285 + i * .022, .54 + i * .115, .63 + i * .115, a, g, .006)
    for x in (-.70, .70): wire([(x, -.20, .0), (x, -.18, .25), (x, -.17, .42), (x, .22, .42), (x, .27, .50), (x, .33, .88)], .016, d, g); wire([(x, .20, .42), (x, .24, .2), (x, .32, .0)], .016, d, g)


def posta(loc, rz, renk='#d79a14'):
    """dökme demir posta kutusu"""
    g = empty('posta', loc, (0, 0, rz)); b = boya(renk, .24, .35, .8); s = boya('#14171a', .3, .2, .5)
    lathe(rnd([(0, 0), (.25, 0), (.25, .10), (.215, .13), (.215, .16), (0, .16)], .012), s, g, n=80)
    lathe(rnd([(0, .16), (.205, .16), (.205, 1.20), (.225, 1.21), (.225, 1.25), (.205, 1.27), (.205, 1.36), (.245, 1.38), (.245, 1.42), (.20, 1.47), (.10, 1.51), (0, 1.52)], .012), b, g, n=96)
    K(-.125, .125, -.222, -.18, 1.285, 1.335, s, g, .008); K(-.145, .145, -.232, -.19, 1.335, 1.352, b, g, .006)
    K(-.13, .13, -.215, -.17, .52, 1.06, b, g, .012); lathe(rnd([(0, 0), (.016, 0), (.016, .012), (0, .014)], .003), pirinc(), g, (.09, -.213, .80), UST_, n=20)
    zr = K(-.075, .075, -.2215, -.21, .86, .96, boya('#f2ecdc', .3, 0, .5), g, .004); wire([(-.072, -.2235, .957), (0, -.2235, .905), (.072, -.2235, .957)], .0028, s, g, smooth_=False)
