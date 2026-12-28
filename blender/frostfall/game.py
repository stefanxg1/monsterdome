"""Turns a sculpted Frostfall monster into the parts the game loads: colours baked into the points, one group for everything that moves by itself.
Writes out/<name>.parts.json and .bin for ../light.mjs, and out/<name>.json for models/monsters.json. The game's space (see ../kit.py): the monster faces +y, the soles are at SOLE."""
import json; from studio import *
SOLE, HIP = -1.005, -.54
def paint(obs):   # what colour every point has, without any light on it
    bpy.context.scene.render.engine = 'CYCLES'; c = bpy.context.scene.cycles; c.samples = 1; c.use_denoising = False; fast(c)
    for m in {o.data.materials[0] for o in obs}:
        t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); e = t.nodes.new('ShaderNodeEmission'); s = b.inputs['Base Color']; out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
        if s.links: t.links.new(s.links[0].from_socket, e.inputs[0])
        else: e.inputs[0].default_value = s.default_value
        t.links.new(e.outputs[0], out.inputs['Surface'])
    return take(obs, 'EMIT', 'paint')
def take(obs, kind, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: a = o.data.color_attributes.new(name, 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = a; o.select_set(True)
    out = {}; alone = kind == 'EMIT'       # a part's own colour does not depend on the others: with those out of the way it goes much faster
    for o in obs if alone else obs[:1]:
        if alone: [setattr(q, 'hide_render', q != o) for q in bpy.data.objects if q.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type=kind, target='VERTEX_COLORS')
    for o in obs: v = np.zeros(len(o.data.vertices) * 4, np.float32); o.data.color_attributes[name].data.foreach_get('color', v); out[o.name] = v.reshape(-1, 4)[:, :3].astype(float)
    return out
def area_normals(p, t):
    fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); N = np.zeros_like(p)
    for i in range(3): np.add.at(N, t[:, i], fn)
    return N / np.maximum(ln(N), 1e-12)[:, None]
def game(name, groups, mats, size, tops=(), morphs={}, warm='#4a55c8', dark=.5, apart=(), **spec):
    """groups: group -> objects. mats: material -> (the game's name for it, roughness). tops: (at, direction, length, spring, sway) in the sculpture's space, for groups top0, top1... morphs: object -> {name: where its points go, in its own space}. apart: groups that swing so far that they should leave no shadow on the rest"""
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = .5; bpy.context.view_layer.update(); allobs = [o for g in groups.values() for o in g]; C = paint(allobs); sc.cycles.samples = 32
    still = [g for g in groups if g[:3] not in ('arm', 'leg') and g not in apart]
    for set_ in [still] + [[g] for g in groups if g not in still]:   # soft shadow in the creases; limbs on their own, they never stay in one place
        obs = [o for g in set_ for o in groups[g]]
        for o in allobs: o.hide_render = o not in obs
        for k, v in take(obs, 'AO', 'shade').items(): occ = np.clip((1 - v[:, :1]) * 1.5, 0, 1); C[k] = C[k] + (C[k] * (np.array(lin(warm)[:3]) * .8 + .1) - C[k]) * occ * dark
    gl = lambda a: np.asarray(a)[..., [0, 2, 1]] * V(1, 1, -1); home = lambda p: np.stack([-p[:, 0], -p[:, 1], p[:, 2]], 1) * size + V(0, 0, SOLE); T = []
    for at, d, *_ in tops: at, d = home(V(*at)[None])[0], V(-d[0], -d[1], d[2]); d = d / np.linalg.norm(d); T.append((at, d, np.array(Vector((0, 0, 1)).rotation_difference(Vector(d)).to_matrix())))
    out, parts, specs, at, count = [], [], [], 0, 0
    def put(a, kind):
        nonlocal at; b = np.ascontiguousarray(a, kind).ravel(); out.append(b.tobytes()); r = [at, len(b)]; at += len(out[-1]); return r
    for g, obs in groups.items():
        for o in obs:
            me = o.data; me.calc_loop_triangles(); q = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', q); q = q.reshape(-1, 3).astype(float); t = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); M = np.array(o.matrix_world)
            def go(q):
                if g[:3] in ('arm', 'leg'): return q * size   # built in the game's own way already
                p = home(q @ M[:3, :3].T + M[:3, 3])
                if g[:3] == 'top': a, _, R = T[int(g[3:])]; p = (p - a) @ R
                return p
            P = go(q); N = area_normals(P, t); L = [dict(name=k, P=put(gl(go(f(q)) - P), '<f4'), N=put(gl(area_normals(go(f(q)), t) - N), '<f4')) for k, f in morphs.get(o.name, {}).items()]
            nm, rough = mats[me.materials[0].name]; s = dict(name=nm, rough=rough, metal=0, alpha=1); count += len(t)
            if s not in specs: specs.append(s)
            parts.append(dict(group=g, name=o.name, mat=specs.index(s), P=put(gl(P), '<f4'), N=put(gl(N), '<f4'), C=put(np.clip(C[o.name], 0, 1), '<f4'), I=put(t, '<u4'), M=L))
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', name); os.makedirs(os.path.dirname(here), exist_ok=True); open(here + '.parts.bin', 'wb').write(b''.join(out)); json.dump(dict(parts=parts, mats=specs), open(here + '.parts.json', 'w'))
    rnd = lambda v: [round(float(x), 3) for x in v]
    json.dump(dict(dict(eyes=[], lid='#888888', calm=False, wide=0, hover=0) | spec | dict(tops=[dict(at=rnd(gl(a)), dir=rnd(gl(d)), len=L, k=k, sway=sw) for (a, d, _), (_, _, L, k, sw) in zip(T, tops)])), open(here + '.json', 'w')); print('PROBE game', name, count, 'triangles before thinning', flush=True)
def bend(limbs, turns, root, long):   # curls twig fingers towards -y: limbs are their distance fields, turns how far each goes, root how far down they start, long their length
    def f(p):
        d = np.stack([l(p) for l in limbs], -1); w = np.exp(-(d - d.min(-1, keepdims=True)) / .008); w /= w.sum(-1, keepdims=True); out = np.zeros_like(p); s = -p[:, 2] - root; m = np.clip(s, 0, long)
        for i, A in enumerate(turns):
            A = A or 1e-4; th = A * m / long; h = -p[:, 1]; z = np.where(s > 0, long / A * np.sin(th) + (s - m) * np.cos(th) - h * np.sin(th), s); y = np.where(s > 0, long / A * (1 - np.cos(th)) + (s - m) * np.sin(th) + h * np.cos(th), h); out += w[:, i:i+1] * np.stack([p[:, 0], -y, -root - z], -1)
        return out
    return f
