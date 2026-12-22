import bpy, bmesh, math, random, sys
from mathutils import Vector, Matrix, Euler, noise as mnoise
from pathlib import Path
R = Path(__file__).parent
tau = math.tau
FONT = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    FONT.clear()
    for w in (400, 600, 800):
        FONT[w] = bpy.data.fonts.load(str(R / f'f/NP{w}.ttf'))


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)


# ---------- materials ----------
class N:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name)
        s.m.use_nodes = True
        s.t = s.m.node_tree
        s.b = s.t.nodes['Principled BSDF']
        s.co = s.t.nodes.new('ShaderNodeTexCoord')

    def n(s, kind, **k):
        x = s.t.nodes.new('ShaderNode' + kind)
        for a, v in k.items():
            if a.startswith('i_'):
                x.inputs[a[2:].replace('_', ' ')].default_value = v
            else:
                setattr(x, a, v)
        return x

    def l(s, a, b):
        s.t.links.new(a, b)

    def coord(s, scale=(1, 1, 1), rot=(0, 0, 0), src='Object', loc=(0, 0, 0)):
        x = s.n('Mapping')
        x.inputs['Scale'].default_value = scale
        x.inputs['Rotation'].default_value = rot
        x.inputs['Location'].default_value = loc
        s.l(s.co.outputs[src], x.inputs['Vector'])
        return x.outputs['Vector']

    def noise(s, scale=5, detail=4, stretch=(1, 1, 1), rot=(0, 0, 0), rough=.55, src='Object', dist=0):
        x = s.n('TexNoise')
        x.inputs['Scale'].default_value = scale
        x.inputs['Detail'].default_value = detail
        x.inputs['Roughness'].default_value = rough
        x.inputs['Distortion'].default_value = dist
        s.l(s.coord(stretch, rot, src), x.inputs['Vector'])
        return x.outputs['Fac']

    def ramp(s, fac, stops, interp='LINEAR'):
        x = s.n('ValToRGB')
        x.color_ramp.interpolation = interp
        e = x.color_ramp.elements
        while len(e) < len(stops):
            e.new(.5)
        for el, (p, c) in zip(e, stops):
            el.position = p
            el.color = lin(c) if isinstance(c, str) else (c, c, c, 1)
        s.l(fac, x.inputs['Fac'])
        return x.outputs['Color']

    def math(s, op, a, b=None, clamp=False):
        x = s.n('Math', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                x.inputs[i].default_value = v
            else:
                s.l(v, x.inputs[i])
        return x.outputs[0]

    def mix(s, fac, a, b, mode='MIX'):
        x = s.n('Mix', data_type='RGBA', blend_type=mode)
        for sock, v in ((x.inputs[0], fac), (x.inputs[6], a), (x.inputs[7], b)):
            if isinstance(v, str):
                sock.default_value = lin(v)
            elif isinstance(v, (int, float)):
                sock.default_value = v if sock.type == 'VALUE' else (v, v, v, 1)
            else:
                s.l(v, sock)
        return x.outputs[2]

    def bump(s, height, dist=.01, strength=1, prev=None):
        x = s.n('Bump')
        x.inputs['Strength'].default_value = strength
        x.inputs['Distance'].default_value = dist
        s.l(height, x.inputs['Height'])
        if prev is not None:
            s.l(prev, x.inputs['Normal'])
        return x.outputs['Normal']

    def set(s, **k):
        for a, v in k.items():
            sock = s.b.inputs[a.replace('_', ' ')]
            if isinstance(v, str):
                sock.default_value = lin(v)
            elif isinstance(v, (int, float)) and sock.type == 'RGBA':
                sock.default_value = (v, v, v, 1)
            elif isinstance(v, (int, float, tuple)):
                sock.default_value = v
            else:
                s.l(v, sock)
        return s


MATS = {}


def once(f):
    def g(*a, **k):
        key = (f.__name__, a, tuple(sorted(k.items())))
        m = MATS.get(key)
        try:
            if m and m.name in bpy.data.materials:
                return m
        except ReferenceError:
            pass
        MATS[key] = f(*a, **k)
        return MATS[key]
    return g


@once
def plastic(col, rough=.38, grain=.0022, gs=90, coat=0, var=.05, sss=0):
    s = N('plastic')
    big = s.noise(1.4, 5)
    r = s.math('ADD', rough - .09, s.math('MULTIPLY', big, .18))
    s.set(Base_Color=s.mix(s.math('MULTIPLY', s.noise(3, 3), var), col, '#000000'), Roughness=r, IOR=1.5, Coat_Weight=coat, Coat_Roughness=.08)
    if sss:
        s.set(Subsurface_Weight=sss, Subsurface_Scale=.25, Subsurface_Radius=(1., .35, .2))
    if grain:
        s.set(Normal=s.bump(s.noise(gs, 2), grain))
    return s.m


@once
def metal(col, rough=.25, var=.16, scratch=.0012, aniso=0, radial=False, dirt=0, grain=0, dirtcol='#1a1712'):
    s = N('metal')
    r = s.math('ADD', rough - var / 2, s.math('MULTIPLY', s.noise(1.1, 6, rough=.65), var), True)
    base = col
    if dirt:
        d = s.ramp(s.noise(.55, 8, rough=.7), [(.42, 0.), (.75, 1.)])
        base = s.mix(s.math('MULTIPLY', d, dirt), col, dirtcol)
    s.set(Base_Color=base, Metallic=1., Roughness=r)
    h = None
    if scratch:
        a = s.noise(60, 2, (1, .018, 1), (0, 0, .5))
        b = s.noise(44, 2, (.02, 1, 1), (0, 0, -.3))
        h = s.bump(s.math('ADD', a, b), scratch)
    if grain:
        h = s.bump(s.noise(130, 3), grain, prev=h)
    if h:
        s.set(Normal=h)
    if aniso:
        t = s.n('Tangent', direction_type='RADIAL', axis='Z')
        s.set(Anisotropic=float(aniso), Tangent=t.outputs[0])
        if not radial:
            s.set(Anisotropic_Rotation=.25)
    return s.m


@once
def turned(col, rough=.2, step=34., depth=.0016, dirt=.0):
    """lathe-turned metal: concentric tool marks around Z"""
    s = N('turned')
    sep = s.n('SeparateXYZ')
    s.l(s.co.outputs['Object'], sep.inputs[0])
    rad = s.math('SQRT', s.math('ADD', s.math('POWER', sep.outputs[0], 2.), s.math('POWER', sep.outputs[1], 2.)))
    v = s.n('CombineXYZ')
    s.l(rad, v.inputs[0])
    s.l(sep.outputs[2], v.inputs[1])
    x = s.n('TexNoise')
    x.inputs['Scale'].default_value = step
    x.inputs['Detail'].default_value = 5
    s.l(v.outputs[0], x.inputs['Vector'])
    r = s.math('ADD', rough - .07, s.math('MULTIPLY', s.noise(1.3, 6, rough=.7), .2), True)
    base = col
    if dirt:
        base = s.mix(s.math('MULTIPLY', s.ramp(s.noise(.9, 7, rough=.7), [(.45, 0.), (.8, 1.)]), dirt), col, '#2a1c0e')
    t = s.n('Tangent', direction_type='RADIAL', axis='Z')
    s.set(Base_Color=base, Metallic=1., Roughness=r, Anisotropic=.55, Tangent=t.outputs[0],
          Normal=s.bump(s.noise(50, 2, (1, .03, 1)), .0008, prev=s.bump(x.outputs['Fac'], depth)))
    return s.m


@once
def wood(light='#c79b63', dark='#8a5a2e', axis=0, scale=1., rough=.5, ply=False, coat=0.):
    s = N('wood')
    st = [(.09, 1, 1), (1, .09, 1)][axis]
    st2 = [(.02, 1, 1), (1, .02, 1)][axis]
    rings = s.noise(1.1 * scale, 3, st, dist=1.4)
    w = s.math('FRACT', s.math('MULTIPLY', rings, 9.))
    w = s.math('ABSOLUTE', s.math('SUBTRACT', w, .5))
    fib = s.noise(26 * scale, 4, st2, rough=.7)
    pore = s.ramp(s.noise(48 * scale, 2, st2), [(.56, 0.), (.72, 1.)])
    f = s.math('ADD', s.math('MULTIPLY', w, .9), s.math('MULTIPLY', fib, .5), True)
    c = s.mix(f, dark, light)
    c = s.mix(s.math('MULTIPLY', pore, .35), c, dark)
    if ply:
        g = s.n('NewGeometry')
        sn = s.n('SeparateXYZ')
        tr = s.n('VectorTransform', vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT')
        s.l(g.outputs['Normal'], tr.inputs[0])
        s.l(tr.outputs[0], sn.inputs[0])
        side = s.math('LESS_THAN', s.math('ABSOLUTE', sn.outputs[2]), .6)
        sp = s.n('SeparateXYZ')
        s.l(s.co.outputs['Object'], sp.inputs[0])
        z = s.math('ADD', sp.outputs[2], s.math('MULTIPLY', s.noise(3, 2), .03))
        layer = s.math('FRACT', s.math('MULTIPLY', z, 1 / .32))
        st = s.ramp(layer, [(0, '#6f4a28'), (.46, '#7d5530'), (.5, '#d9b581'), (.96, '#cfa873'), (1, '#5e3d20')])
        st = s.mix(s.math('MULTIPLY', s.noise(30, 4, (1, 1, .3)), .35), st, '#4a2f18')
        c = s.mix(side, c, st)
    s.set(Base_Color=c, Roughness=s.math('ADD', rough - .08, s.math('MULTIPLY', fib, .2)), Coat_Weight=coat, Coat_Roughness=.2,
          Normal=s.bump(s.math('ADD', fib, s.math('MULTIPLY', pore, -.8)), .006))
    return s.m


@once
def lino(col='#24404a', v=.10, rough=.5):
    s = N('lino')
    a = s.noise(9, 8, rough=.75, src='Object')
    b = s.noise(1.2, 4, (1, .35, 1))
    c = s.mix(s.math('MULTIPLY', a, v * 2), col, '#0b1417')
    c = s.mix(s.math('MULTIPLY', s.ramp(s.noise(60, 2), [(.60, 0.), (.72, 1.)]), .10), c, '#9fc0c4')
    s.set(Base_Color=c, Roughness=s.math('ADD', rough - .1, s.math('MULTIPLY', b, .2)), Specular_IOR_Level=.42,
          Normal=s.bump(s.noise(42, 6, rough=.7), .0045, prev=s.bump(s.noise(.7, 2), .05)))
    return s.m


@once
def ceviz(koyu='#26170e', orta='#4e301c', acik='#7d5236', rough=.44, coat=.32):
    """yağlı ceviz masa: X boyunca uzun lif, halka çizgileri, gözenek ve tahta tahta renk farkı"""
    s = N('ceviz')
    lif = s.noise(.8, 6, (.03, 1, 1), rough=.6, dist=.7)
    halka = s.math('ABSOLUTE', s.math('SUBTRACT', s.math('FRACT', s.math('MULTIPLY', lif, 6.)), .5))
    ince = s.noise(16, 5, (.018, 1, 1), rough=.7)
    goz = s.ramp(s.noise(75, 2, (.012, 1, 1)), [(.6, 0.), (.76, 1.)])
    tahta = s.ramp(s.noise(.05, 2, (.2, 1, 1)), [(.3, 0.), (.75, 1.)])
    f = s.math('ADD', s.math('MULTIPLY', halka, 1.15), s.math('MULTIPLY', ince, .42), True)
    c = s.mix(f, koyu, orta)
    c = s.mix(s.math('MULTIPLY', tahta, .5), c, acik)
    c = s.mix(s.math('MULTIPLY', goz, .5), c, '#150b05')
    s.set(Base_Color=c, Roughness=s.math('ADD', rough - .06, s.math('MULTIPLY', ince, .14)), Coat_Weight=coat, Coat_Roughness=.3,
          Normal=s.bump(s.math('ADD', s.math('MULTIPLY', ince, .5), s.math('MULTIPLY', goz, -1.)), .0035, prev=s.bump(s.noise(.45, 2), .02)))
    return s.m


@once
def kece(col='#38393b', rough=.92):
    """yün keçe altlık: ince lif dokusu, hafif kadife parlaması"""
    s = N('kece')
    a = s.noise(60, 6, rough=.8)
    b = s.noise(3, 4, rough=.6)
    c = s.mix(s.math('MULTIPLY', a, .22), col, '#1c1c1d')
    c = s.mix(s.math('MULTIPLY', b, .12), c, '#4a4b4e')
    s.set(Base_Color=c, Roughness=rough, Sheen_Weight=.6, Sheen_Roughness=.45,
          Normal=s.bump(s.noise(140, 4, rough=.85), .003, prev=s.bump(a, .004)))
    return s.m


@once
def flat(col, rough=.6, emit=0.):
    s = N('flat')
    s.set(Base_Color=col, Roughness=rough)
    if emit:
        s.set(Emission_Color=col, Emission_Strength=emit)
    return s.m


@once
def glass(tint='#ffffff', film=0., rough=.0, ior=1.5):
    s = N('glass')
    s.set(Base_Color=tint, Transmission_Weight=1., Roughness=rough, IOR=ior)
    if film:
        s.set(Thin_Film_Thickness=film, Thin_Film_IOR=1.38)
    return s.m


@once
def picture(path, rough=.7, bump=.002):
    s = N('picture')
    im = s.n('TexImage', image=bpy.data.images.load(str(path)))
    s.l(s.co.outputs['UV'], im.inputs[0])
    s.set(Base_Color=im.outputs[0], Roughness=rough, Normal=s.bump(s.noise(35, 5), bump))
    return s.m


# ---------- geometry ----------
def add(name, data, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    if mat:
        o.data.materials.append(mat)
    o.parent = parent
    return o


def empty(name='grup', loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    return add(name, None, None, parent, loc, rot)


def smooth(o, ang=40):
    for p in o.data.polygons:
        p.use_smooth = True
    m = o.modifiers.new('wn', 'WEIGHTED_NORMAL')
    m.keep_sharp = True
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(ang):
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    return o


def bev(o, w=.03, seg=3, ang=35):
    m = o.modifiers.new('bev', 'BEVEL')
    m.width, m.segments, m.limit_method, m.angle_limit = w, seg, 'ANGLE', math.radians(ang)
    m.harden_normals = False
    for p in o.data.polygons:
        p.use_smooth = True
    w = o.modifiers.new('wn', 'WEIGHTED_NORMAL')
    w.keep_sharp = False
    return o


def box(size, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), b=.03, seg=3, name='kutu'):
    """size (x, y, z); sits on loc.z"""
    x, y, z = (v / 2 for v in size)
    me = bpy.data.meshes.new(name)
    v = [(i * x, j * y, k) for k in (0, 2 * z) for j in (-1, 1) for i in (-1, 1)]
    me.from_pydata(v, [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)])
    o = add(name, me, mat, parent, loc, rot)
    return bev(o, b, seg) if b else o


def lathe(prof, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), n=160, ang=30, name='torna'):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        rings.append([bm.verts.new((0, 0, z))] if r < 1e-5 else [bm.verts.new((r * math.cos(tau * i / n), r * math.sin(tau * i / n), z)) for i in range(n)])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], b[0], a[j]))
            else:
                bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return smooth(add(name, me, mat, parent, loc, rot), ang)


def rnd(prof, r=.04, k=4):
    """round the corners of a lathe profile"""
    out = [prof[0]]
    for a, b, c in zip(prof, prof[1:], prof[2:]):
        a, b, c = Vector(a), Vector(b), Vector(c)
        d1, d2 = min(r, (a - b).length * .45), min(r, (c - b).length * .45)
        p, q = b + (a - b).normalized() * d1, b + (c - b).normalized() * d2
        for i in range(k + 1):
            t = i / k
            out.append(tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q))
    return out + [prof[-1]]


def plate(loops, z0, z1, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), b=.02, bres=2, name='levha'):
    """flat plate from closed 2D loops, inner loops become holes"""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions, cu.fill_mode = '2D', 'BOTH'
    cu.extrude, cu.bevel_depth, cu.bevel_resolution = max((z1 - z0) / 2 - b, 0), b, bres
    cu.offset = -b
    for lp in loops:
        sp = cu.splines.new('POLY')
        sp.points.add(len(lp) - 1)
        for p, (x, y) in zip(sp.points, lp):
            p.co = (x, y, 0, 1)
        sp.use_cyclic_u = True
    tmp = bpy.data.objects.new('t', cu)
    bpy.context.scene.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    me.transform(Matrix.Translation((0, 0, (z0 + z1) / 2)))
    me.materials.clear()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.to_mesh(me)
    bm.free()
    return smooth(add(name, me, mat, parent, loc, rot), 32)


def circ(r, n=96, x=0, y=0, a0=0):
    return [(x + r * math.cos(a0 + tau * i / n), y + r * math.sin(a0 + tau * i / n)) for i in range(n)]


def rrect(w, h, r, n=10, x=0, y=0):
    out = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 1), (-w / 2 + r, -h / 2 + r, 2), (w / 2 - r, -h / 2 + r, 3)):
        out += [(x + cx + r * math.cos(tau / 4 * (a + i / n)), y + cy + r * math.sin(tau / 4 * (a + i / n))) for i in range(n + 1)]
    return out


def wire(pts, r, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), cyc=False, res=12, taper=None, smooth_=True, name='tel'):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = r, 6, res
    cu.use_fill_caps = True
    if smooth_:
        sp = cu.splines.new('NURBS')
        sp.points.add(len(pts) - 1)
        for i, (p, c) in enumerate(zip(sp.points, pts)):
            p.co = (*c, 1)
            if taper:
                p.radius = taper[i]
        sp.order_u, sp.use_endpoint_u = 4, True
    else:
        sp = cu.splines.new('POLY')
        sp.points.add(len(pts) - 1)
        for i, (p, c) in enumerate(zip(sp.points, pts)):
            p.co = (*c, 1)
            if taper:
                p.radius = taper[i]
    sp.use_cyclic_u = cyc
    return add(name, cu, mat, parent, loc, rot)


def text(s, size, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), h=.004, b=0, w=600, align='CENTER', mirror=False, space=1., name='yazi'):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body, cu.size, cu.font = s, size, FONT[w]
    cu.align_x, cu.align_y = align, 'CENTER'
    cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.space_character = h, b, 2, space
    o = add(name, cu, mat, parent, loc, rot)
    if mirror:
        o.scale.x = -1
    return o


def ringtext(s, r, size, mat, parent, z, a0=90, inward=False, h=.003, w=600, space=1.):
    """letters set one by one around a circle, centred on a0 degrees"""
    adv = [(.30 if c in ' .,:|1Il' else .62) * size * space for c in s]
    a = math.radians(a0) + sum(adv) / r / 2 * (-1 if inward else 1)
    for c, d in zip(s, adv):
        a += (d / 2 / r) * (1 if inward else -1)
        if c != ' ':
            text(c, size, mat, parent, (r * math.cos(a), r * math.sin(a), z), (0, 0, a + (tau / 4 if inward else -tau / 4)), h, w=w)
        a += (d / 2 / r) * (1 if inward else -1)


def tread(x, y, z, r, mat, parent, slot=None):
    """countersunk screw head with a cross slot"""
    lathe(rnd([(0, .5 * r), (r * .8, .42 * r), (r, .2 * r), (r, 0)], r * .12), mat, parent, (x, y, z), n=40)
    for a in (0, tau / 4):
        box((1.25 * r, .2 * r, .16 * r), slot or flat('#0c0c0c', .8), parent, (x, y, z + .37 * r), (0, 0, a + .5), b=0)


# ---------- studio ----------
def area(loc, target, size, power, col='#ffffff', sy=None, spread=180, name='isik'):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy, d.size, d.color, d.spread = power, size, lin(col)[:3], math.radians(spread)
    if sy:
        d.shape, d.size_y = 'RECTANGLE', sy
    o = add(name, None)
    bpy.data.objects.remove(o)
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def world(top='#8fa3aa', bottom='#20282b', power=.35):
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    t = w.node_tree
    co, sep, r = t.nodes.new('ShaderNodeTexCoord'), t.nodes.new('ShaderNodeSeparateXYZ'), t.nodes.new('ShaderNodeValToRGB')
    t.links.new(co.outputs['Generated'], sep.inputs[0])
    t.links.new(sep.outputs[2], r.inputs[0])
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = lin(bottom), lin(top)
    t.links.new(r.outputs[0], t.nodes['Background'].inputs[0])
    t.nodes['Background'].inputs[1].default_value = power


def cam(loc, target, lens=60, fstop=0, focus=None, ortho=0, roll=0):
    d = bpy.data.cameras.new('cam')
    o = bpy.data.objects.new('cam', d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    q = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y')
    o.rotation_euler = (q @ Euler((0, 0, math.radians(roll))).to_quaternion()).to_euler()
    d.lens, d.clip_end, d.clip_start = lens, 5000, .5
    if ortho:
        d.type, d.ortho_scale = 'ORTHO', ortho
    if fstop:
        d.dof.use_dof = True
        d.dof.aperture_fstop = fstop / 100
        d.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
    bpy.context.scene.camera = o
    return o


def render(path, w, h, spp=64, look='AgX - Medium High Contrast', exp=0, transparent=False, bounces=8):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'OPTIX'
    p.get_devices()
    for d in p.devices:
        d.use = d.type == 'OPTIX'
    c = sc.cycles
    c.device, c.samples, c.use_denoising, c.denoiser = 'GPU', spp, True, 'OPENIMAGEDENOISE'
    c.adaptive_threshold, c.max_bounces, c.transparent_max_bounces = .02, bounces, 12
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 6
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = 'AgX', look, exp
    sc.render.resolution_x, sc.render.resolution_y, sc.render.film_transparent = w, h, transparent
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
