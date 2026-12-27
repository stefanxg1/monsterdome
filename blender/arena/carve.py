"""MONSTERDOME building kit: dense shapes from distance fields, painted by their own curvature and shade, then baked onto light meshes.
x right, y forward, z up."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import *
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f'{HERE}/out'; os.makedirs(OUT, exist_ok=True)
smax = lambda a, b, k: -su(-a, -b, k)
def hashed(i, seed): # one repeatable random number per whole-numbered cell
    h = (i[..., 0].astype(np.int64) * 374761393 + i[..., 1].astype(np.int64) * 668265263 + i[..., 2].astype(np.int64) * 2147483647 + seed * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffffff) / 0xffffff
def noise(p, size, seed=0):
    q = p / size; i = np.floor(q).astype(np.int64); f = q - i; f = f * f * (3 - 2 * f); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): out = out + hashed(i + np.array([a, b, c]), seed) * np.abs(1 - a - f[..., 0]) * np.abs(1 - b - f[..., 1]) * np.abs(1 - c - f[..., 2])
    return out
fbm = lambda p, size, seed=0: noise(p, size, seed) * .55 + noise(p, size / 2.1, seed + 1) * .3 + noise(p, size / 4.3, seed + 2) * .15
def poly(p, pts): # signed distance to a flat outline
    x, y = p[..., 0], p[..., 1]; d = np.full(x.shape, 1e9); s = np.ones(x.shape); n = len(pts)
    for i in range(n):
        a, b = V(*pts[i]), V(*pts[i - 1]); e = b - a; wx, wy = x - a[0], y - a[1]; h = np.clip((wx * e[0] + wy * e[1]) / (e @ e), 0, 1); d = np.minimum(d, (wx - e[0] * h) ** 2 + (wy - e[1] * h) ** 2)
        c1, c2, c3 = y >= a[1], y < b[1], e[0] * wy > e[1] * wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)
def box3(p, c, h, r=0): q = np.abs(p - V(*c)) - V(*h) + r; return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def linear(c): return np.clip(c, 0, 1)
def painted(f, p, N, base, size, edge=.35, dirt=.55, seed=0, grain=.09):
    """Like brushwork: lit edges, darker and more saturated hollows, soft uneven colour. size = how big the details are"""
    e = size * .25; lap = -6 * f(p); 
    for d in np.eye(3): lap = lap + f(p + e * d) + f(p - e * d)
    lap = lap / e * .5; occ = np.ones(len(p))
    for h in (size * .5, size * 1.2, size * 3, size * 7): occ *= np.clip(f(p + N * h) / h, 0, 1) ** .45 * .75 + .25
    c = base * (1 + grain * 2 * (fbm(p * V(1, 1, 1.6), size * 6, seed) - .5))[:, None]; c = mix(c, c * V(.93, .97, 1.08), fbm(p, size * 11, seed + 7))
    c = c * (1 - dirt * (1 - occ))[:, None] * mix(V(1, 1, 1), V(.82, .72, .98), np.clip((1 - occ) * 1.4, 0, 1))
    return linear(mix(c, 1 - (1 - c) * .35, np.clip(lap - .12, 0, 1) * edge))
def dense(name, f, lo, hi, vox, paintf):
    lo, hi = V(*lo), V(*hi); n = np.ceil((hi - lo) / vox).astype(int) + 1; D = sample(f, lo, n, vox); g = openvdb.FloatGrid(4.0); g.copyFromArray(np.clip(D, -4, 4).astype(np.float32)); pts, quads = g.convertToQuads(isovalue=0)
    p = settle(f, pts * vox + lo, vox); N = grad(f, p, vox * .4); N /= np.maximum(ln(N), 1e-9)[..., None]; a, b, c = p[quads[:, 0]], p[quads[:, 1]], p[quads[:, 2]]
    if (np.cross(b - a, c - a) * N[quads[:, 0]]).sum() < 0: quads = quads[:, ::-1]
    C = np.concatenate([paintf(q, m) for q, m in zip(np.array_split(p, len(p) // 150000 + 1), np.array_split(N, len(p) // 150000 + 1))])
    me = bpy.data.meshes.new(name); me.vertices.add(len(p)); me.vertices.foreach_set('co', p.astype(np.float32).ravel()); me.loops.add(quads.size); me.loops.foreach_set('vertex_index', quads.astype(np.int32).ravel()); me.polygons.add(len(quads)); me.polygons.foreach_set('loop_start', np.arange(0, quads.size, 4, dtype=np.int32)); me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth', np.ones(len(quads), bool)); me.normals_split_custom_set_from_vertices(N.tolist())
    at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel()); me.color_attributes.active_color = at
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(flatlight()); print('PROBE', name, len(quads)); return o
def flatlight(): # shows the painted colour as it is, for baking
    m = bpy.data.materials.get('flatlight')
    if not m:
        m = bpy.data.materials.new('flatlight'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; e = t.nodes.new('ShaderNodeEmission'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0])
    return m
def light_mesh(name, P, F, UV, N=None): # P points, F faces, UV per face corner, N per point
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in P], [], [tuple(map(int, f)) for f in F]); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(F))
    l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.array([c for f in UV for c in f], np.float32).ravel())
    if N is not None: me.normals_split_custom_set_from_vertices([tuple(map(float, n)) for n in N])
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def canvas(name, w, h, colour=True):
    i = bpy.data.images.new(name, w, h, alpha=False, float_buffer=False); i.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'; return i
def cycles(samples=8):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3; return sc
def bake(high, low, image, kind, reach, margin=6, clear=False): # from the dense shapes onto the light one
    m = bpy.data.materials.get('target') or bpy.data.materials.new('target'); m.use_nodes = True; t = m.node_tree; n = t.nodes.get('to') or t.nodes.new('ShaderNodeTexImage'); n.name = 'to'; n.image = image; t.nodes.active = n
    low.data.materials.clear(); low.data.materials.append(m); bpy.ops.object.select_all(action='DESELECT')
    for o in high: o.select_set(True)
    low.select_set(True); bpy.context.view_layer.objects.active = low
    bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=reach, max_ray_distance=reach * 2.2, margin=margin, margin_type='EXTEND', use_clear=clear, normal_space='TANGENT')
def save(image, path, quality=88, edit=None):
    w, h = image.size; a = np.empty(w * h * 4, np.float32); image.pixels.foreach_get(a); a = a.reshape(h, w, 4)
    if edit: edit(a); image.pixels.foreach_set(a.ravel()); image.update()
    sc = bpy.context.scene; s = sc.render.image_settings; s.file_format = 'WEBP'; s.color_mode = 'RGB'; s.quality = quality; sc.view_settings.view_transform = 'Raw' if image.colorspace_settings.name == 'Non-Color' else 'Standard'
    if image.colorspace_settings.name == 'Non-Color': image.file_format = 'WEBP'; image.filepath_raw = path; image.save(quality=quality)
    else: image.file_format = 'WEBP'; image.filepath_raw = path; image.save(quality=quality)
    print('Saved', path, os.path.getsize(path)); return a
def export(objects, path, colours=False):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_materials='EXPORT' if colours else 'NONE', export_apply=True, export_normals=True, export_texcoords=True, export_animations=False, export_yup=True, **({'export_vertex_color': 'ACTIVE', 'export_all_vertex_colors': True} if colours else {})); print('Saved', path, os.path.getsize(path))
def triangles(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def clean():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def lighten(hi, name, tris, size, reach, angle=62, margin=4): # a light copy with its own texture, baked from the dense one
    import time; t = time.time(); me = hi.data.copy(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    me.materials.clear(); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tris / max(1, triangles(o)); bpy.ops.object.modifier_apply(modifier='d'); 
    me = o.data; me.color_attributes.remove(me.color_attributes[0]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=.0015, area_weight=.2); bpy.ops.object.mode_set(mode='OBJECT')
    col, nor = canvas(name + 'c', size, size), canvas(name + 'n', size, size, False); nor.generated_color = (.5, .5, 1, 1); cycles(8); print('PROBE light', name, triangles(o), round(time.time() - t, 1), flush=True)
    bake([hi], o, col, 'EMIT', reach, margin); bake([hi], o, nor, 'NORMAL', reach, margin); save(col, f'{OUT}/{name}.webp', 86); save(nor, f'{OUT}/{name}_n.webp', 88); o.data.materials.clear(); print('PROBE baked', name, round(time.time() - t, 1), flush=True); return o
def look(path, loc, at, lens=35, w=900, h=700, sun=3.2): # a quick picture to check by eye
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
    if not sc.camera: c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(c); sc.camera = c; l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = sun; l.rotation_euler = (.7, .3, .5); bpy.context.collection.objects.link(l); sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; b = sc.world.node_tree.nodes['Background']; b.inputs[0].default_value = (.75, .7, 1, 1); b.inputs[1].default_value = .9
    c = sc.camera; c.data.lens = lens; c.data.clip_end = 900; c.location = loc; c.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y = w, h; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.filepath = path; bpy.ops.render.render(write_still=True); print('Saved', path)
def textured(o, name, size=None): # wear the baked pictures
    m = bpy.data.materials.new(name + 'm'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .5
    c = t.nodes.new('ShaderNodeTexImage'); c.image = bpy.data.images.load(f'{OUT}/{name}.webp'); n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{OUT}/{name}_n.webp'); n.image.colorspace_settings.name = 'Non-Color'; k = t.nodes.new('ShaderNodeNormalMap'); t.links.new(c.outputs[0], b.inputs['Base Color']); t.links.new(n.outputs[0], k.inputs[1]); t.links.new(k.outputs[0], b.inputs['Normal']); o.data.materials.clear(); o.data.materials.append(m)
