"""MONSTERDOME modelling kit. Shapes are distance fields, meshed and shaded in Blender.
x right, y forward (the way the monster faces), z up; origin at the middle of the body."""
import bpy, math, numpy as np, openvdb
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
V = lambda *a: np.array(a, float)
def ln(p): return np.sqrt((p * p).sum(-1))
def ell(p, c, r): q = p - V(*c); r = V(*r); a = ln(q / r); return a * (a - 1) / np.maximum(ln(q / (r * r)), 1e-6)
def ball(p, c, r): return ln(p - V(*c)) - r
def cone(p, a, b, r1, r2): # a rod with rounded ends that can taper
    a, b = V(*a), V(*b); ab = b - a; h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return ln(p - a - h[..., None] * ab) - (r1 + (r2 - r1) * h)
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def ss(a, b, k): return -su(-a, b, k) # cut b out of a, with a soft edge
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def spline(pts, n=24):
    P = [V(*p) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * P[i] + (P[i+1] - P[i-1]) * t + (2 * P[i-1] - 5 * P[i] + 4 * P[i+1] - P[i+2]) * t * t + (3 * P[i] - P[i-1] - 3 * P[i+1] + P[i+2]) * t ** 3))
    return out + [P[-2]]
def tube(p, pts, r0, r1=None): # along a curve
    c = spline(pts, 6); r1 = r0 if r1 is None else r1; d = None
    for i in range(len(c) - 1):
        a, b = i / (len(c) - 1), (i + 1) / (len(c) - 1); e = cone(p, c[i], c[i+1], r0 + (r1 - r0) * a, r0 + (r1 - r0) * b); d = e if d is None else np.minimum(d, e)
    return d
def rgb(h): c = np.array([int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def mix(a, b, t): t = np.asarray(t)[..., None]; return a * (1 - t) + b * t
def grad(f, p, e=.004): return np.stack([(f(p + e * d) - f(p - e * d)) for d in np.eye(3)], -1) / (2 * e)
def toward(f, o, d, far=2): # where a ray from inside leaves the shape
    o, d = V(*o), V(*d) / np.linalg.norm(d); t = np.linspace(0, far, 800); q = o + t[:, None] * d; i = np.argmax(f(q) > 0); return q[i]
MATS = {}
def material(name, rough, metal=0, alpha=1, coat=0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; m.node_tree.links.new(a.outputs[0], b.inputs['Base Color'])
    if alpha < 1: b.inputs['Alpha'].default_value = alpha; m.surface_render_method = 'BLENDED'
    MATS[name] = m; return m
PARTS = []
def build(name, f, lo, hi, vox, colour, mat, group='body', shut=None, pose=None):
    lo, hi = V(*lo), V(*hi); n = np.ceil((hi - lo) / vox).astype(int) + 1
    P = np.stack(np.meshgrid(*[lo[i] + np.arange(n[i]) * vox for i in range(3)], indexing='ij'), -1); D = f(P) / vox
    g = openvdb.FloatGrid(4.0); g.copyFromArray(np.clip(D, -4, 4).astype(np.float32)); pts, quads = g.convertToQuads(isovalue=0)
    p = pts * vox + lo
    for _ in range(3): d = grad(f, p); L = np.maximum((d * d).sum(-1), .2); p = p - np.clip(f(p) / L, -vox, vox)[..., None] * d
    N = grad(f, p); N /= np.maximum(ln(N), 1e-9)[..., None]
    a, b, c = p[quads[:, 0]], p[quads[:, 1]], p[quads[:, 2]]; fn = np.cross(b - a, c - a)
    if (fn * N[quads[:, 0]]).sum() < 0: quads = quads[:, ::-1]
    raw, flat = p, colour(p, N)
    if pose:
        p = pose(p); a, b, c, e = (p[quads[:, i]] for i in range(4)); fn = np.cross(c - a, e - b); N = np.zeros_like(p); [np.add.at(N, quads[:, i], fn) for i in range(4)]; N /= np.maximum(ln(N), 1e-12)[..., None]
    me = bpy.data.meshes.new(name); me.from_pydata(p.tolist(), [], quads.tolist()); me.update()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(N.tolist())
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); me.materials.append(material(*mat) if isinstance(mat, tuple) else mat)
    PARTS.append(dict(ob=ob, p=p, n=N, raw=raw, c=np.clip(flat, 0, 1), q=quads, group=group, shut=shut)); return ob
def shade(strength=.55, rays=28, reach=.45, warm='#5a2a6a'): # soft shadow in creases, baked into the colours
    rng = np.random.default_rng(1); dirs = rng.normal(size=(rays, 3)); dirs /= ln(dirs)[:, None]; tint = rgb(warm)
    for grp in {q['group'] for q in PARTS}:
        mine = [q for q in PARTS if q['group'] == grp]; vs, fs, o = [], [], 0
        for q in mine: vs += q['p'].tolist(); fs += (q['q'] + o).tolist(); o += len(q['p'])
        tree = BVHTree.FromPolygons(vs, fs)
        for q in mine:
            occ = np.zeros(len(q['p']))
            for i, (p, n) in enumerate(zip(q['p'], q['n'])):
                d = dirs * np.sign(dirs @ n)[:, None]; w = d @ n; o1 = Vector(p + n * .008); hit = 0
                for k in range(rays):
                    h = tree.ray_cast(o1, Vector(d[k]), reach)
                    if h[0]: hit += w[k] * (1 - h[3] / reach)
                occ[i] = hit / w.sum()
            c = mix(q['c'], q['c'] * (tint * .8 + .1), np.clip(occ * 1.7, 0, 1) * strength); me = q['ob'].data
            at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel()); me.color_attributes.active_color = at
def keys():
    for q in PARTS:
        if q['shut']:
            q['ob'].shape_key_add(name='Basis')
            for nm, fn in (q['shut'] if isinstance(q['shut'], dict) else {'shut': q['shut']}).items(): k = q['ob'].shape_key_add(name=nm, from_mix=False); k.data.foreach_set('co', fn(q['raw']).astype(np.float32).ravel()); k.value = 0
def join(name, group, keep=()): # one object per moving part
    obs = [q['ob'] for q in PARTS if q['group'] == group and q['ob'].name not in keep]; bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    obs[0].name = name; return obs[0]
def stage(path, views, eyes=(), px=640):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 32; sc.render.resolution_x = sc.render.resolution_y = px; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.72, .86, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    for loc, e, s, col in [((2.5, 3.5, 4), 170, 2.5, (1, .95, .86)), ((-4, 1, 2), 60, 3, (.8, .88, 1)), ((0, -4, 3), 110, 2, (1, .9, .95))]:
        l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = s; l.color = col; o = bpy.data.objects.new('l', l); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o)
    def sphere(c, r, col, scale=(1, 1, 1), rough=.12):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=c); o = bpy.context.object; o.scale = [r * k for k in scale]; bpy.ops.object.shade_smooth(); m = bpy.data.materials.new('e'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rgb(col), 1); b.inputs['Roughness'].default_value = rough; o.data.materials.append(m)
    for (x, y, z, r) in eyes: sphere((x, y, z), r, '#ffffff'); sphere((x * .97, y + .72 * r, z), r, '#23102b', (.52, .36, .6)); sphere((x * .97 + .2 * r, y + 1.03 * r, z + .24 * r), r, '#ffffff', (.17, .08, .2))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.lens = 60; bpy.context.collection.objects.link(cam); sc.camera = cam
    for i, (loc, look) in enumerate(views):
        cam.location = loc; cam.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{path}{i}.png'; bpy.ops.render.render(write_still=True)
