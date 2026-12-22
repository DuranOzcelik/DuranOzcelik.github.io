# Sahneyi hızlandırır: aynı dükkânın aynı malzemeli parçaları tek ağa toplanır (10 bin nesne yerine birkaç yüz).
# Nesne koordinatına bağlı dokusu olan parçalar (torna, ahşap damarı, iğne boyası) ayrı kalır.
import bpy, time, numpy as np
from collections import defaultdict
AYRI = ('turned', 'mine', 'wood', 'kor', 'picture', 'ekran', 'ceviz', 'glass')


def kok(o):
    while o.parent: o = o.parent
    return o.name


def topla():
    t = time.time(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); grup = defaultdict(list); sil = []; n0 = len(bpy.data.objects)
    for o in bpy.data.objects:
        if o.type not in ('MESH', 'CURVE', 'FONT') or o.hide_render or 'dil' in o: continue
        ms = [s.material for s in o.material_slots if s.material]
        if len(ms) != 1 or ms[0].name.startswith(AYRI) or o.name.startswith(('parke', 'yaprak')): continue
        if o.matrix_world.to_scale().x < .2 and ms[0].name.startswith('metal'): continue
        grup[(kok(o), ms[0].name)].append(o)
    for (k, m), L in grup.items():
        if len(L) < 2: continue
        P, LV, LT, SM, NR, kay = [], [], [], [], [], 0
        for o in L:
            e = o.evaluated_get(dg); me = e.to_mesh(); nv, nl, np_ = len(me.vertices), len(me.loops), len(me.polygons)
            if np_:
                M = np.array(o.matrix_world); v = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
                li = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', li); lt = np.empty(np_, np.int32); me.polygons.foreach_get('loop_total', lt); sm = np.empty(np_, bool); me.polygons.foreach_get('use_smooth', sm)
                nr = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3) @ np.linalg.inv(M[:3, :3]); nr /= np.maximum(np.linalg.norm(nr, axis=1), 1e-9)[:, None]
                P.append(v); LV.append(li + kay); LT.append(lt); SM.append(sm); NR.append(nr); kay += nv
            e.to_mesh_clear()
        sil += L
        if not P: continue
        P, LV, LT, SM, NR = map(np.concatenate, (P, LV, LT, SM, NR)); me = bpy.data.meshes.new('toplu')
        me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(len(LV)); me.loops.foreach_set('vertex_index', LV)
        me.polygons.add(len(LT)); me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(LT)[:-1]]).astype(np.int32)); me.polygons.foreach_set('loop_total', LT); me.polygons.foreach_set('use_smooth', SM)
        me.update(calc_edges=True); me.normals_split_custom_set(NR); me.materials.append(bpy.data.materials[m])
        n = bpy.data.objects.new('toplu', me); n['kok'] = k; bpy.context.scene.collection.objects.link(n)
    print('ağlar hazır', round(time.time() - t, 1), 'sn', flush=True)
    sil += [o for o in bpy.data.objects if o.hide_render and o.type == 'MESH' and 'dil' not in o]; bpy.data.batch_remove(sil)
    print('toplandı', n0, '->', len(bpy.data.objects), round(time.time() - t, 1), 'sn', flush=True)
