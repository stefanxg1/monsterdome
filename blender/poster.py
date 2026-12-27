"""Pictures for the three cards in the lobby: finished monsters (from dump) in a pose, holding something. POSTER=chomp|yeti|goo"""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand import *
from mathutils import Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); WHO = os.environ['POSTER']; PX = int(os.environ.get('PX', 900))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
J = json.load(open(f'{HERE}/out/{WHO}.parts.json')); B = open(f'{HERE}/out/{WHO}.parts.bin', 'rb').read(); spec = json.load(open(f'{HERE}/out/{WHO}.json'))
arr = lambda r, k='<f4': np.frombuffer(B, k, r[1], r[0]); up = lambda a: a.reshape(-1, 3)[:, [0, 2, 1]] * V(1, -1, 1) # back to Blender's axes
def norms(p, t): fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); return fn
def smooth(p, t): # corners in the same place share a normal
    _, inv = np.unique(np.round(p * 2e4).astype(np.int64), axis=0, return_inverse=True); inv = inv.reshape(-1); n = np.zeros((inv.max() + 1, 3)); fn = norms(p, t); [np.add.at(n, inv[t[:, i]], fn) for i in range(3)]; n /= np.maximum(ln(n), 1e-12)[..., None]; return n[inv]
def bend(p, at, turn, axis, soft=.09): # an elbow: everything past z = at swings round
    a = turn * step(at + soft, at - soft, p[:, 2]); q = p - V(0, 0, at); c, s = np.cos(a), np.sin(a); ax = V(*axis) / np.linalg.norm(axis)
    return q * c[:, None] + np.cross(ax, q) * s[:, None] + ax * (q @ ax)[:, None] * (1 - c)[:, None] + V(0, 0, at)
def make(pose): # pose: morphs and arm bends by group
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    root = {}
    for q in J['parts']:
        g = q['group']; p = up(arr(q['P'])).astype(float); n = up(arr(q['N'])).astype(float); t = arr(q['I'], '<u4').reshape(-1, 3).astype(int); C = arr(q['C']).reshape(-1, 3); changed = False
        for m in q['M']:
            k = pose.get('morph', {}).get((g, m['name']), pose.get('morph', {}).get(m['name'], 0))
            if k: p = p + up(arr(m['P'])) * k; changed = True
        if g in pose.get('bend', {}):
            for b in pose['bend'][g]: p = bend(p, *b); changed = True
        if g.startswith('leg'): continue
        if changed: n = smooth(p, t)
        me = bpy.data.meshes.new(q['name']); me.from_pydata(p.tolist(), [], t.tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(t)); me.normals_split_custom_set_from_vertices(n.tolist())
        at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel()); me.color_attributes.active_color = at
        s = J['mats'][q['mat']]; me.materials.append(material(s['name'], s['rough'], s['metal'], s['alpha'])); o = bpy.data.objects.new(q['name'], me); bpy.context.collection.objects.link(o)
        if g not in root: root[g] = bpy.data.objects.new(g + '_', None); bpy.context.collection.objects.link(root[g])
        o.parent = root[g]
    for s, a in ((1, 'armR'), (-1, 'armL')):
        o, w = root[a], pose[a]; o.location = at = Vector(w.get('from', (s * spec['arm'][0], .04, spec['arm'][1]))); d = Vector(w['to']) - at; o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(d.normalized()) @ Quaternion((0, 0, 1), math.radians(w.get('twist', 0))); o.scale = [w.get('fat', 1.12)] * 2 + [d.length / .42]
    for i, tp in enumerate(spec['tops']):
        x, y, z = tp['at']; d = tp['dir']; o = root[f'top{i}']; o.location = (x, -z, y); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector((d[0], -d[2], d[1])).normalized())
    return root
def plain(name, c, rough=.3, metal=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rgb(c), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return m
def solid(name, f, lo, hi, vox, c, to, rough=.3): # a prop, held by an empty
    lo, hi = V(*lo), V(*hi); n = np.ceil((hi - lo) / vox).astype(int) + 1; D = sample(f, lo, n, vox); g = openvdb.FloatGrid(4.0); g.copyFromArray(np.clip(D, -4, 4).astype(np.float32)); pts, quads = g.convertToQuads(isovalue=0)
    p = settle(f, pts * vox + lo, vox); N = grad(f, p); a, b, cc = p[quads[:, 0]], p[quads[:, 1]], p[quads[:, 2]]
    if (np.cross(b - a, cc - a) * N[quads[:, 0]]).sum() < 0: quads = quads[:, ::-1]
    me = bpy.data.meshes.new(name); me.from_pydata(p.tolist(), [], quads.tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(quads)); me.normals_split_custom_set_from_vertices((N / np.maximum(ln(N), 1e-9)[..., None]).tolist())
    me.materials.append(plain(name, c, rough)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.parent = to; return o
def empty(loc, rot): o = bpy.data.objects.new('prop', None); o.location = loc; o.rotation_euler = [math.radians(k) for k in rot]; bpy.context.collection.objects.link(o); return o
def rbox(p, c, h, r): q = np.abs(p - V(*c)) - V(*h) + r; return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def lids(open_=None):
    import bmesh
    for e in spec['eyes']:
        x, y, z = e['at']; r = e['r']; bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1.07 * r); o = bpy.context.object; me = o.data; b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < -1e-4], context='VERTS'); b.to_mesh(me); b.free(); bpy.ops.object.shade_smooth()
        o.location = (x, -z, y); o.rotation_euler = (e['open'] if open_ is None else open_, e['tilt'], 0); me.materials.append(plain('lid', spec['lid'], .4))
def shoot(path, look, dist, high=.12, turn=.0, lens=85):
    eyes = [(e['at'][0], -e['at'][2], e['at'][1], e['r']) for e in spec['eyes']]; sc = bpy.context.scene; sc.render.film_transparent = True
    loc = (math.sin(turn) * dist + look[0], math.cos(turn) * dist, look[2] + high * dist); stage(path, [(loc, look)][:0], eyes, PX); sc.render.resolution_x = PX; sc.render.resolution_y = PX; sc.eevee.taa_render_samples = 48
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.93, .9, 1, 1); sc.world.node_tree.nodes['Background'].inputs[1].default_value = .72
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.energy *= 1.12
    c = sc.camera; c.data.lens = lens; c.location = loc; c.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.render.image_settings.file_format = 'WEBP'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.quality = 88; sc.render.filepath = path; bpy.ops.render.render(write_still=True)
# seen from the front, the monster's right arm (x > 0) is on the left of the picture
LOOK = (0, 0, .1)
def ticket(at, rot):
    e = empty(at, rot); hole = lambda p, x: np.hypot(p[..., 0] - x, p[..., 2]) - .06
    body = lambda dx, dy: lambda p: -su(-rbox(p, (dx, dy, 0), (.36, .02, .215), .05), np.minimum(hole(p, dx - .37), hole(p, dx + .37)), .01) if False else np.maximum(rbox(p, (dx, dy, 0), (.36, .02, .215), .02), -np.minimum(hole(p, dx - .36), hole(p, dx + .36)))
    solid('back', body(-.05, -.05), (-.46, -.1, -.26), (.36, 0, .26), .011, '#fff1d6', e); solid('front', body(0, 0), (-.4, -.05, -.26), (.4, .05, .26), .011, '#ffbe2e', e)
    frame = lambda p: np.maximum(np.abs(rbox(p * V(1, 0, 1), (0, 0, 0), (.27, 9, .16), .04)) - .008, np.abs(p[..., 1] - .02) - .012); solid('line', frame, (-.32, 0, -.2), (.32, .04, .2), .008, '#ffe08a', e)
    def who(p): # three friends
        d = 9.
        for x, k in ((-.105, .8), (.105, .8), (0, 1.05)): d = np.minimum(d, np.minimum(np.hypot(p[..., 0] - x, p[..., 2] - .055 * k) - .046 * k, np.maximum(np.hypot(p[..., 0] - x, (p[..., 2] + .085) * .9) - .078 * k, -.085 - p[..., 2])))
        return np.maximum(d, np.abs(p[..., 1] - .025) - .014)
    solid('who', who, (-.22, 0, -.12), (.22, .05, .14), .007, '#4a1c9e', e, .4); return e
def stick(at, rot):
    e = empty(at, rot); solid('base', lambda p: su(np.maximum(np.hypot(p[..., 0], p[..., 1]) - .25, np.abs(p[..., 2]) - .06) - .04, ell(p, (0, 0, .06), (.2, .2, .07)), .04), (-.34, -.34, -.14), (.34, .34, .18), .014, '#fff7fd', e)
    solid('ring', lambda p: np.sqrt((np.hypot(p[..., 0], p[..., 1]) - .29) ** 2 + (p[..., 2] + .03) ** 2) - .022, (-.34, -.34, -.08), (.34, .34, .02), .01, '#c9b2ff', e)
    solid('collar', lambda p: ell(p, (0, 0, .13), (.1, .1, .05)), (-.13, -.13, .05), (.13, .13, .2), .01, '#4a1c9e', e); solid('rod', lambda p: cone(p, (0, 0, .1), (.03, 0, .36), .034, .034), (-.08, -.08, .04), (.12, .08, .42), .009, '#7a3df0', e); solid('knob', lambda p: ball(p, (.035, 0, .44), .115), (-.1, -.14, .3), (.17, .14, .58), .011, '#7a3df0', e, .18)
    for x, y, c in ((.17, .13, '#ff4fae'), (-.17, .13, '#ffc81f')): solid('btn', lambda p: ell(p, (x, y, .1), (.05, .05, .035)), (x - .07, y - .07, .04), (x + .07, y + .07, .16), .008, c, e, .25)
    return e
ONLY = os.environ.get('ONLY', 'ab')
def do(k, pose, props, look=LOOK, dist=6.2, turn=0, lid=None):
    if k not in ONLY: return
    make(pose); lids(lid); [f(*a) for f, *a in props]; shoot(f'{HERE}/out/poster_{WHO}_{k}.webp', look, dist, .1, turn)
exec(open(f'{HERE}/poses.py').read()); print('PROBE poster', WHO)
