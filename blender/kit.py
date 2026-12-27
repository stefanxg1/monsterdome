"""MONSTERDOME modelling kit. Shapes are distance fields, meshed and shaded in Blender.
x right, y forward (the way the monster faces), z up; origin at the middle of the body."""
import bpy, math, os, numpy as np, openvdb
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
    c = spline(pts, 10); r1 = r0 if r1 is None else r1; d = None
    for i in range(len(c) - 1):
        a, b = i / (len(c) - 1), (i + 1) / (len(c) - 1); e = cone(p, c[i], c[i+1], r0 + (r1 - r0) * a, r0 + (r1 - r0) * b); d = e if d is None else np.minimum(d, e)
    return d
def rgb(h): c = np.array([int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def mix(a, b, t): t = np.asarray(t)[..., None]; return a * (1 - t) + b * t
def grad(f, p, e=.004): return np.stack([(f(p + e * d) - f(p - e * d)) for d in np.eye(3)], -1) / (2 * e)
def toward(f, o, d, far=2): # where a ray from inside leaves the shape
    o, d = V(*o), V(*d) / np.linalg.norm(d); t = np.linspace(0, far, 800); q = o + t[:, None] * d; i = np.argmax(f(q) > 0); return q[i]
MATS = {}
# How the special materials look in the pictures; index.html has the same ones for the game (MADE)
def shine(edge=0, lit=0, grain=0, size=(20, 20, 20), bump=0, tint=(1, 1, 1)): # edge: lighter where you look along it, lit: gives light itself, grain: uneven colour
    def look(m, b, c):
        t = m.node_tree; k = t.links.new; add = lambda n: t.nodes.new('ShaderNode' + n)
        def ramp(x, lo, hi, a=0, z=1):
            r = add('MapRange'); k(x, r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = a, z, lo, hi; return r.outputs[0]
        if grain or bump:
            o, s, n = add('TexCoord'), add('Mapping'), add('TexNoise'); s.inputs['Scale'].default_value = size; n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 3; k(o.outputs['Object'], s.inputs[0]); k(s.outputs[0], n.inputs[0])
            v = add('VectorMath'); v.operation = 'SCALE'; k(c, v.inputs[0]); k(ramp(n.outputs[0], 1 - grain, 1 + grain, .3, .7), v.inputs['Scale']); c = v.outputs[0]; k(c, b.inputs['Base Color'])
            if bump: u = add('Bump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .01; k(n.outputs[0], u.inputs['Height']); k(u.outputs[0], b.inputs['Normal'])
        w = add('LayerWeight'); w.inputs[0].default_value = .35; x = add('Mix'); x.data_type = 'RGBA'; x.inputs[0].default_value = .35 if edge else 0; x.inputs[7].default_value = (*tint, 1); k(c, x.inputs[6]); k(x.outputs[2], b.inputs['Emission Color']); k(ramp(w.outputs['Facing'], lit, lit + edge), b.inputs['Emission Strength'])
    return look
LOOKS = dict(ice=shine(.3, .04, .22, (6, 6, 6), 0, (.75, .95, 1)), gel=shine(.5, .1, 0, tint=(1, .8, .95)), stone=shine(.05, 0, .12, (14, 14, 14), .4), felt=shine(.2, 0, .045, (45, 45, 45), .2), fur=shine(.16, 0, .06, (60, 60, 14), .2), lava=shine(0, .6, .35, (9, 9, 9)), lit=shine(0, .55))
CLEAR = ('glass', 'dome', 'lit', 'lava') # no soft shadows on these
def material(name, rough, metal=0, alpha=1, coat=0):
    key = (name, rough, metal, alpha)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; m.node_tree.links.new(a.outputs[0], b.inputs['Base Color'])
    if alpha < 1: b.inputs['Alpha'].default_value = alpha; m.surface_render_method = 'BLENDED'
    if name in LOOKS: LOOKS[name](m, b, a.outputs[0])
    MATS[key] = m; return m
PARTS = []
FINE = float(os.environ.get('FINE', .5)) # how much finer than the sizes written in the monster files
def sample(f, lo, n, vox, C=4): # distances on a grid, worked out only near the surface
    cn = -(-n // C); at = lambda i: lo[i] + (np.arange(cn[i]) * C + (C - 1) / 2) * vox
    G = np.stack(np.meshgrid(*[at(i) for i in range(3)], indexing='ij'), -1).reshape(-1, 3); c = np.concatenate([f(q) for q in np.array_split(G, len(G) // 200000 + 1)]).reshape(cn) / vox
    big = lambda a: a.repeat(C, 0).repeat(C, 1).repeat(C, 2)[:n[0], :n[1], :n[2]]
    D = np.clip(big(c), -4, 4); at = np.argwhere(big(np.abs(c) < 13)); P = lo + at * vox; D[tuple(at.T)] = np.concatenate([f(q) for q in np.array_split(P, len(P) // 200000 + 1)]) / vox; return D
def settle(f, p, vox, times=3): # onto the true surface
    for _ in range(times): d = grad(f, p); L = np.maximum((d * d).sum(-1), .2); p = p - np.clip(f(p) / L, -vox, vox)[..., None] * d
    return p
def cut(f, p, t, tag, mask, vox): # split triangles along the line where mask is 0, so two colours meet in a clean edge
    s = mask(p); g = grad(mask, p); gl = np.maximum(ln(g), 1e-3); near = np.abs(s) < .22 * vox * gl
    p = p.copy(); p[near] = settle(f, p[near] - np.clip(s[near] / gl[near], -vox, vox)[:, None] * g[near] / gl[near][:, None], vox, 1); s = np.where(near, 0, np.sign(s)).astype(int)
    S = s[t]; cr = np.stack([S[:, i] * S[:, (i + 1) % 3] < 0 for i in range(3)], 1); hit = cr.any(1)
    if hit.any():
        E = np.concatenate([np.stack([t[cr[:, i], i], t[cr[:, i], (i + 1) % 3]], 1) for i in range(3)]); E = np.unique(np.sort(E, 1), axis=0)
        A, B = p[E[:, 0]], p[E[:, 1]]; sa = s[E[:, 0]]; lo, hi = np.zeros(len(E)), np.ones(len(E))
        for _ in range(14): m = (lo + hi) / 2; same = np.sign(mask(A + (B - A) * m[:, None])) == sa; lo, hi = np.where(same, m, lo), np.where(same, hi, m)
        o = len(p); p = np.concatenate([p, settle(f, A + (B - A) * lo[:, None], vox, 1)]); s = np.concatenate([s, np.zeros(len(E), int)]); key = E[:, 0] * (o + 1) + E[:, 1]
        mid = lambda a, b: o + np.searchsorted(key, np.minimum(a, b) * (o + 1) + np.maximum(a, b))
        two = cr.sum(1) == 2; T2, G2 = t[two], tag[two]; s2 = s[T2]; lone = np.argmax(s2 * s2.sum(1)[:, None] < 0, 1); r = np.arange(len(T2)); a, b, c = (T2[r, (lone + i) % 3] for i in range(3)); m, n = mid(a, b), mid(a, c)
        one = cr.sum(1) == 1; T1, G1 = t[one], tag[one]; z = np.argmax(s[T1] == 0, 1); r = np.arange(len(T1)); x, y, w = (T1[r, (z + i) % 3] for i in range(3)); q = mid(y, w)
        t = np.concatenate([t[~hit], np.stack([a, m, n], 1), np.stack([m, b, c], 1), np.stack([m, c, n], 1), np.stack([x, y, q], 1), np.stack([x, q, w], 1)]); tag = np.concatenate([tag[~hit], G2, G2, G2, G1, G1])
    u = s[t].sum(1); flat0 = u == 0
    if flat0.any(): u[flat0] = np.sign(mask(p[t[flat0]].mean(1)))
    return p, t, tag, u < 0
def build(name, f, lo, hi, vox, colour, mat, group='body', shut=None, pose=None, paint=()): # paint: (where, colour) pairs; where is below 0 inside
    vox = max(vox * FINE, min(vox, .0085)); lo, hi = V(*lo), V(*hi); n = np.ceil((hi - lo) / vox).astype(int) + 1; D = sample(f, lo, n, vox)
    g = openvdb.FloatGrid(4.0); g.copyFromArray(np.clip(D, -4, 4).astype(np.float32)); pts, quads = g.convertToQuads(isovalue=0)
    p = settle(f, pts * vox + lo, vox); N = grad(f, p); a, b, c = p[quads[:, 0]], p[quads[:, 1]], p[quads[:, 2]]
    if (np.cross(b - a, c - a) * N[quads[:, 0]]).sum() < 0: quads = quads[:, ::-1]
    Q = quads.astype(np.int64); d1, d2 = ln(p[Q[:, 0]] - p[Q[:, 2]]), ln(p[Q[:, 1]] - p[Q[:, 3]]); w = (d1 <= d2)[:, None]
    t = np.concatenate([np.where(w, Q[:, [0, 1, 2]], Q[:, [0, 1, 3]]), np.where(w, Q[:, [0, 2, 3]], Q[:, [1, 2, 3]])]); tag = np.zeros(len(t), int)
    for i, (mask, _) in enumerate(paint): p, t, tag, inside = cut(f, p, t, tag, mask, vox); tag = np.where(inside, i + 1, tag)
    N = grad(f, p); N /= np.maximum(ln(N), 1e-9)[..., None]; C = np.asarray(colour(p, N))[t].copy()
    for i, (_, col) in enumerate(paint): on = tag == i + 1; C[on] = np.asarray((flat_colour(col) if isinstance(col, str) else col)(p, N))[t[on]]
    raw = p
    if pose:
        p = pose(p); fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); N = np.zeros_like(p); [np.add.at(N, t[:, i], fn) for i in range(3)]; N /= np.maximum(ln(N), 1e-12)[..., None]
    return solid_part(name, p, t, N, C, mat, group, shut, raw)
flat_colour = lambda c: lambda p, n: np.broadcast_to(rgb(c), p.shape).copy()
def solid_part(name, p, t, N, C, mat, group='body', shut=None, raw=None):
    me = bpy.data.meshes.new(name); me.from_pydata(p.tolist(), [], t.tolist()); me.update()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(N.tolist())
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob); me.materials.append(material(*mat) if isinstance(mat, tuple) else mat)
    PARTS.append(dict(ob=ob, p=p, n=N, raw=p if raw is None else raw, c=np.clip(C, 0, 1), q=t, group=group, shut=shut)); return ob
def spines(name, places, colour, mat, group='body', r=.014, L=.07, sides=8): # many tiny thorns: (point, direction)
    P, T, NN = [], [], []
    for i, (c, u) in enumerate(places):
        c, u = V(*c), V(*u) / np.linalg.norm(u); e = V(1, 0, 0) if abs(u[0]) < .8 else V(0, 1, 0); a = np.cross(u, e); a /= np.linalg.norm(a); b = np.cross(u, a); o = i * (sides * 3 + 1)
        for h, k, up in ((-.15, 1, .1), (.55, .55, .25), (.93, .24, .7)):
            for j in range(sides): q = j * 2 * math.pi / sides; w = a * math.cos(q) + b * math.sin(q); P.append(c + u * h * L + w * r * k); m = w + u * up; NN.append(m / np.linalg.norm(m))
        P.append(c + u * L); NN.append(u)
        for l in range(2):
            for j in range(sides): x, y = o + l * sides + j, o + l * sides + (j + 1) % sides; T += [(x, y, y + sides), (x, y + sides, x + sides)]
        for j in range(sides): T.append((o + 2 * sides + j, o + 2 * sides + (j + 1) % sides, o + 3 * sides))
    P, T, NN = np.array(P), np.array(T), np.array(NN); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    if (fn * NN[T[:, 0]]).sum() < 0: T = T[:, ::-1]
    return solid_part(name, P, T, NN, np.asarray(colour(P, NN))[T], mat, group)
def shade(strength=.5, rays=40, reach=.42, warm='#5a2a6a', eyes=()): # soft shadow in creases, baked into the colours
    rng = np.random.default_rng(1); dirs = rng.normal(size=(rays, 3)); dirs /= ln(dirs)[:, None]; tint = rgb(warm)
    U = [(math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)) for a in np.linspace(0, math.pi, 13) for b in np.linspace(0, 2 * math.pi, 24, endpoint=False)]; UF = [(i * 24 + j, i * 24 + (j + 1) % 24, i * 24 + 24 + (j + 1) % 24, i * 24 + 24 + j) for i in range(12) for j in range(24)]
    for grp in {q['group'] for q in PARTS}:
        mine = [q for q in PARTS if q['group'] == grp]; vs, fs, o = [], [], 0
        for q in mine:
            if q['ob'].data.materials[0].name.split('.')[0] in CLEAR: continue
            vs += q['p'].tolist(); fs += (q['q'] + o).tolist(); o += len(q['p'])
        if grp == 'body':
            for e in [e for e in eyes if not e['dot']]: vs += [tuple(V(*e['p']) + V(*u) * e['r'] * .97) for u in U]; fs += [tuple(k + o for k in g) for g in UF]; o += len(U)
        tree = BVHTree.FromPolygons(vs, fs) if fs else None
        for q in mine:
            occ = np.zeros(len(q['p'])); see = q['ob'].data.materials[0].name.split('.')[0] in CLEAR
            for i, (p, n) in enumerate(zip(q['p'], q['n'])):
                if see: break
                w = dirs @ n; d = dirs * np.sign(w)[:, None]; w = np.abs(w); o1 = Vector(p + n * .008); hit = 0
                for k in range(rays):
                    h = tree.ray_cast(o1, Vector(d[k]), reach)
                    if h[0]: hit += w[k] * (1 - h[3] / reach)
                occ[i] = hit / w.sum()
            t = q['q']; E = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
            for _ in range(4): s, m = occ * 2, np.full(len(occ), 2.); np.add.at(s, E[:, 0], occ[E[:, 1]]); np.add.at(m, E[:, 0], 1); np.add.at(s, E[:, 1], occ[E[:, 0]]); np.add.at(m, E[:, 1], 1); occ = s / m
            c = q['c']; c = c + (c * (tint * .8 + .1) - c) * (np.clip(occ * 1.7, 0, 1) * strength)[t][..., None]; me = q['ob'].data
            at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', np.concatenate([c, np.ones(c.shape[:2] + (1,))], -1).astype(np.float32).ravel()); me.color_attributes.active_color = at
def area_normals(p, t):
    fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); N = np.zeros_like(p); [np.add.at(N, t[:, i], fn) for i in range(3)]; return N / np.maximum(ln(N), 1e-12)[..., None]
def dump(path): # every part at full detail, for light.mjs
    out, parts, mats, at = [], [], [], 0; gl = lambda a: a[:, [0, 2, 1]] * V(1, 1, -1)
    def put(a, kind):
        nonlocal at
        b = np.ascontiguousarray(a, kind).ravel(); out.append(b.tobytes()); r = [at, len(b)]; at += len(out[-1]); return r
    for q in PARTS:
        t, me, m = q['q'], q['ob'].data, q['ob'].data.materials[0]; col = np.zeros(len(t) * 12, np.float32); me.color_attributes['Color'].data.foreach_get('color', col); col = np.clip(col.reshape(-1, 4)[:, :3], 0, 1)
        key = np.c_[t.ravel(), np.round(col * 4096).astype(np.int64)]; _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); v = t.ravel()[first]; base = area_normals(q['p'], t); M = []
        if q['shut']:
            for nm, fn in (q['shut'] if isinstance(q['shut'], dict) else {'shut': q['shut']}).items(): s = fn(q['raw']); n = q['n'] + area_normals(s, t) - base; n /= np.maximum(ln(n), 1e-9)[..., None]; M.append(dict(name=nm, P=put(gl(s - q['p'])[v], '<f4'), N=put(gl(n - q['n'])[v], '<f4')))
        b = m.node_tree.nodes['Principled BSDF']; spec = dict(name=m.name.split('.')[0], rough=round(b.inputs['Roughness'].default_value, 3), metal=round(b.inputs['Metallic'].default_value, 3), alpha=round(b.inputs['Alpha'].default_value, 3))
        if spec not in mats: mats.append(spec)
        parts.append(dict(group=q['group'], name=q['ob'].name, mat=mats.index(spec), P=put(gl(q['p'])[v], '<f4'), N=put(gl(q['n'])[v], '<f4'), C=put(col[first], '<f4'), I=put(inv.reshape(-1), '<u4'), M=M))
    open(path + '.parts.bin', 'wb').write(b''.join(out)); import json; json.dump(dict(parts=parts, mats=mats), open(path + '.parts.json', 'w'))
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
