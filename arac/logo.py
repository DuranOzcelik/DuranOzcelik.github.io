import bpy,sys,math
from mathutils import Vector
# Sekme logosu: python logo.py <yazı klasörü> <çıktı klasörü>
Y,OUT=sys.argv[1:3]
def lin(h):
    h=h.lstrip('#');v=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in v)+(1,)
def mal(ad,renk,puruz=.35,metal=0,kat=0,isik=0):
    m=bpy.data.materials.new(ad);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=lin(renk);p.inputs['Roughness'].default_value=puruz;p.inputs['Metallic'].default_value=metal
    p.inputs['Coat Weight'].default_value=kat;p.inputs['Coat Roughness'].default_value=.05
    if isik:p.inputs['Emission Color'].default_value=lin(renk);p.inputs['Emission Strength'].default_value=isik
    return m
def alan(yer,guc,boy,renk='#ffffff'):
    l=bpy.data.lights.new('l','AREA');l.energy=guc;l.size=boy;l.color=lin(renk)[:3];o=bpy.data.objects.new('l',l);o.location=yer
    o.rotation_euler=(-Vector(yer)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o)
def zemin(m):
    bpy.ops.mesh.primitive_plane_add(size=12);bpy.context.object.data.materials.append(m)
def yazi(dosya,harf,boy,kalin,pah,m,z=0):
    c=bpy.data.curves.new('y','FONT');c.font=bpy.data.fonts.load(f'{Y}/{dosya}.ttf');c.body=harf;c.size=boy;c.extrude=kalin/2;c.bevel_depth=pah;c.bevel_resolution=8;c.align_x='CENTER'
    o=bpy.data.objects.new('y',c);bpy.context.collection.objects.link(o);c.materials.append(m);bpy.context.view_layer.update()
    b=[Vector(v) for v in o.bound_box];o.location=(-(min(v.x for v in b)+max(v.x for v in b))/2,-(min(v.y for v in b)+max(v.y for v in b))/2,z+kalin/2+pah)
def kur(egim=0,dunya='#ffffff',gd=.4,olcek=2.3):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=lin(dunya);w.node_tree.nodes['Background'].inputs[1].default_value=gd
    k=bpy.data.cameras.new('k');k.type='ORTHO';k.ortho_scale=olcek;o=bpy.data.objects.new('k',k);bpy.context.collection.objects.link(o)
    a=math.radians(egim);o.location=(0,-8*math.sin(a),8*math.cos(a));o.rotation_euler=(a,0,0);s.camera=o
    s.render.engine='CYCLES';s.cycles.samples=160;s.cycles.use_denoising=True;s.render.resolution_x=s.render.resolution_y=640;s.view_settings.view_transform='Standard'
    try:
        p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
        for d in p.devices:d.use=True
        s.cycles.device='GPU'
    except Exception as e:print('cpu',e)
def cek(ad):bpy.context.scene.render.filepath=f'{OUT}/{ad}.png';bpy.ops.render.render(write_still=True)

kur(0,gd=.25);q=mal('z','#030303',.8);q.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.04;zemin(q)
yazi('abril-fatface','D',2.35,.16,.035,mal('p','#ffc152',.26,1))
alan((-2.5,3,3),160,2.2);alan((3,-1.5,2.5),45,1.2,'#ffe2b0');alan((-1.5,1.5,9),300,4);cek('logo')
