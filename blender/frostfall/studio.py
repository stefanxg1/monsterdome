"""The Frostfall look: sculpting, materials and lights that every monster in the collection shares.
Blender's own axes: z up, the monster faces -y, x to the right as you look at its front. Ground at z = 0."""
import bpy, math, os, sys, numpy as np, openvdb
from mathutils import Vector, Matrix, Euler
QUICK = float(os.environ.get('QUICK', 1))  # 2 = half the mesh detail, for tests
V = lambda *a: np.array(a, float)
rad = math.radians

# ---- shapes, as distance fields -------------------------------------------------
def ln(p): return np.sqrt((p * p).sum(-1))
def ell(p, c, r): q = p - V(*c); r = V(*r); a = ln(q / r); return a * (a - 1) / np.maximum(ln(q / (r * r)), 1e-6)
def ball(p, c, r): return ln(p - V(*c)) - r
def cone(p, a, b, r1, r2):
    a, b = V(*a), V(*b); ab = b - a; h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return ln(p - a - h[..., None] * ab) - (r1 + (r2 - r1) * h)
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def ss(a, b, k): return -su(-a, b, k)      # cut b out of a
def si(a, b, k): return -su(-a, -b, k)     # both a and b
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def box2(x, y, w, h, r): qx, qy = np.abs(x) - w + r, np.abs(y) - h + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
def spline(pts, n=24):
    P = [V(*p) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for i in range(1, len(P) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * P[i] + (P[i+1] - P[i-1]) * t + (2 * P[i-1] - 5 * P[i] + 4 * P[i+1] - P[i+2]) * t * t + (3 * P[i] - P[i-1] - 3 * P[i+1] + P[i+2]) * t ** 3))
    return np.array(out + [P[-2]])
def tube(p, pts, radius, n=10):            # radius: a number, or a function of 0..1 along the curve
    c = spline(pts, n); R = radius if callable(radius) else (lambda t: radius); d = None
    for i in range(len(c) - 1): e = cone(p, c[i], c[i+1], R(i / (len(c) - 1)), R((i + 1) / (len(c) - 1))); d = e if d is None else np.minimum(d, e)
    return d
_r = np.random.default_rng(7); _D = _r.normal(size=(40, 3)); _D /= ln(_D)[:, None]; _F = _r.uniform(0, 6.28, 40)
def lumps(p, size, seed=0, n=9):           # soft uneven surface, about -1..1
    s = 0
    for i in range(n): j = (i + seed * 7) % 40; s = s + np.sin(p @ _D[j] * (6.28 / size) * (.7 + .08 * i) + _F[j] + seed)
    return s / math.sqrt(n) / 1.4
def grad(f, p, e=.002): return np.stack([f(p + e * d) - f(p - e * d) for d in np.eye(3)], -1) / (2 * e)
def onto(f, x, z, far=-2.):                # the front surface at x, z
    y = np.linspace(far, 0, 4000); q = np.stack([np.full_like(y, x), y, np.full_like(y, z)], -1); return q[np.argmax(f(q) < 0)]
def outward(f, o, d, far=2.):              # where a ray from inside leaves the shape, and the way it faces there
    o, d = V(*o), V(*d) / np.linalg.norm(d); t = np.linspace(.15, far, 4000); q = o + t[:, None] * d; q = q[np.argmax(f(q) > 0)]; n = grad(f, q[None], .01)[0]; return q, n / np.linalg.norm(n)

# ---- meshes ---------------------------------------------------------------------
def chunks(f, P): return np.concatenate([f(q) for q in np.array_split(P, len(P) // 150000 + 1)]) if len(P) else np.zeros(0)
def sculpt(name, f, lo, hi, vox, mat, at=None, parent=None, **marks):   # marks: name -> function giving a value the material can use
    vox *= QUICK; lo, hi = V(*lo), V(*hi); C = 6; n = (np.ceil((hi - lo) / vox / C).astype(int) + 1) * C; cn = n // C
    G = np.stack(np.meshgrid(*[lo[i] + (np.arange(cn[i]) * C + (C - 1) / 2) * vox for i in range(3)], indexing='ij'), -1).reshape(-1, 3)
    c = (chunks(f, G) / vox).reshape(cn); big = lambda a: a.repeat(C, 0).repeat(C, 1).repeat(C, 2)
    D = np.clip(big(c), -4, 4).astype(np.float32); ix = np.argwhere(big(np.abs(c) < 15)); D[tuple(ix.T)] = np.clip(chunks(f, lo + ix * vox) / vox, -4, 4)
    g = openvdb.FloatGrid(4.); g.copyFromArray(D); pts, quads = g.convertToQuads(isovalue=0); p = pts * vox + lo
    for _ in range(2): d = chunks(lambda q: grad(f, q), p); L = np.maximum((d * d).sum(-1), .25); p = p - np.clip(chunks(f, p) / L, -vox, vox)[:, None] * d * .8
    a, b, e = p[quads[:, 0]], p[quads[:, 1]], p[quads[:, 2]]
    if (np.cross(b - a, e - a) * grad(f, a)).sum() < 0: quads = quads[:, ::-1]
    me = bpy.data.meshes.new(name); me.vertices.add(len(p)); me.vertices.foreach_set('co', p.astype(np.float32).ravel())
    me.loops.add(len(quads) * 4); me.loops.foreach_set('vertex_index', quads.astype(np.int32).ravel()); me.polygons.add(len(quads)); me.polygons.foreach_set('loop_start', np.arange(0, len(quads) * 4, 4, dtype=np.int32))
    me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    for k, fn in marks.items(): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', chunks(fn, p).astype(np.float32))
    print('PROBE', name, len(quads), flush=True); return place(name, me, mat, at, parent)
def place(name, me, mat, at=None, parent=None):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if parent: o.parent = parent
    if at is not None: o.matrix_local = at
    return o
def joint(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):              # something to pose by
    o = bpy.data.objects.new(name, None); o.empty_display_size = .15; bpy.context.collection.objects.link(o); o.parent = parent; o.matrix_local = Matrix.Translation(loc) @ Euler([rad(a) for a in rot]).to_matrix().to_4x4(); return o
def gem(name, pos, n, w, h, out, turn, mat, edge, parent=None, seed=0):        # a cut ice crystal lying on a surface, its point facing out
    r = np.random.default_rng(seed); j = lambda a: 1 + r.uniform(-a, a)
    z = Vector(n).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > .05 else Vector((1, 0, 0)); y = z.cross(x); R = Matrix((x, y, z)).transposed().to_4x4()
    top = (r.uniform(-.1, .1) * w, r.uniform(-.02, .16) * h, out); rim = [(w * j(.1), h * .12 * j(.6), 0), (w * .1 * r.uniform(-1, 1), h * j(.08), 0), (-w * j(.1), h * .1 * j(.6), 0), (w * .1 * r.uniform(-1, 1), -h * j(.08), 0)]
    me = bpy.data.meshes.new(name); me.from_pydata([*rim, top, (0, 0, -out * .8)], [], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]); me.update()
    for k, v in (('facet', (.75, .1, .0, .35, 0, 0, .1, .1)), ('shade', (0, 0, .55, .1, .6, .7, .5, .5))): me.attributes.new(k, 'FLOAT', 'FACE').data.foreach_set('value', v)   # each face its own blue, like cut glass
    o = place(name, me, mat, Matrix.Translation(Vector(pos) + z * out * .12) @ R @ Matrix.Rotation(rad(turn), 4, 'Z'), parent)
    b = o.modifiers.new('soft edges', 'BEVEL'); b.width = min(w, h) * .032; b.segments = 3; b.limit_method = 'NONE'; b.harden_normals = False; me.materials.append(edge); b.material = 1
    return o

# ---- materials ------------------------------------------------------------------
def lin(h): c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)
class Look:                                # a Principled material, with short ways to add to it
    def __init__(s, name, colour, rough=.4, coat=0, sss=0, glow=(.9, .55, .75), sheen=0, spec=.5, size=.05):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED'); s.c = None; s.m.diffuse_color = lin(colour)
        s.set('Base Color', lin(colour)); s.set('Roughness', rough); s.set('Coat Weight', coat); s.set('Coat Roughness', .12); s.set('Subsurface Weight', sss); s.set('Subsurface Radius', glow); s.set('Subsurface Scale', size); s.set('Sheen Weight', sheen); s.set('Sheen Roughness', .4); s.set('Specular IOR Level', spec)
        s.co = s.add('TexCoord').outputs['Object']; s.first = lin(colour)
    def set(s, k, v): s.b.inputs[k].default_value = v
    def add(s, kind, **kw):
        n = s.t.nodes.new('ShaderNode' + kind); [setattr(n, k, v) for k, v in kw.items()]; return n
    def link(s, a, b): s.t.links.new(a, b)
    def mark(s, name): return s.add('Attribute', attribute_name=name).outputs['Fac']
    def ramp(s, x, a, b, lo=0., hi=1.):
        r = s.add('MapRange', interpolation_type='SMOOTHSTEP'); s.link(x, r.inputs[0])
        for i, v in zip((1, 2, 3, 4), (a, b, lo, hi)): r.inputs[i].default_value = v
        return r.outputs[0]
    def over(s, colour, fac):              # paint another colour on, where fac is 1
        x = s.add('Mix', data_type='RGBA'); s.link(fac, x.inputs[0]); x.inputs[6].default_value = s.first; x.inputs[7].default_value = lin(colour)
        if s.c: s.link(s.c, x.inputs[6])
        s.c = x.outputs[2]; s.link(s.c, s.b.inputs['Base Color']); return s
    def noise(s, scale, detail=4, rough=.6): n = s.add('TexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; s.link(s.co, n.inputs['Vector']); return n.outputs[0]
    def cells(s, scale, out='Distance'): n = s.add('TexVoronoi'); n.inputs['Scale'].default_value = scale; s.link(s.co, n.inputs['Vector']); return n.outputs[out]
    def bump(s, h, strength, dist, mask=None):
        u = s.add('Bump'); u.inputs['Strength'].default_value = strength; u.inputs['Distance'].default_value = dist; s.link(h, u.inputs['Height']); old = s.b.inputs['Normal']
        if mask: s.link(mask, u.inputs['Strength'])
        if old.links: s.link(old.links[0].from_socket, u.inputs['Normal'])
        s.link(u.outputs[0], old); return s
    def facing(s, a, b): w = s.add('LayerWeight'); w.inputs[0].default_value = .5; return s.ramp(w.outputs['Facing'], a, b)
def snow(name='Snow', colour='#faf7ff'):   # packed snow: soft light inside, grains, tiny glints
    m = Look(name, colour, .46, .22, .35, (.7, .65, 1.), spec=.4, size=.07); m.set('Coat Roughness', .3)
    m.over('#e6e0fc', m.ramp(m.noise(3.2, 3), .5, .8, 0, .55)); m.bump(m.noise(15, 7, .66), .42, .02).bump(m.cells(80), .15, .007).bump(m.noise(150, 2), .22, .004)
    w = m.add('SeparateColor'); m.link(m.cells(130, 'Color'), w.inputs[0]); m.link(m.ramp(w.outputs[0], .93, .99, .46, .1), m.b.inputs['Roughness']); return m
def plush(name, colour, deep, light, rough=.42, coat=.2):   # smooth monster skin or felt: deeper in the shade, lighter on the edge
    m = Look(name, colour, rough, coat, .12, (1., .35, .9), .25, size=.04); m.set('Sheen Tint', lin(light)); m.over(deep, m.ramp(m.noise(2.6, 2), .52, .8, 0, .35)); m.over(light, m.facing(.62, 1.02)); return m
def bark():                                # a smooth cartoon stick: warm brown, darker down in its grooves
    m = Look('Bark', '#93502a', .56, .1, .12, (1., .4, .2), size=.03); m.over('#4a210f', m.ramp(m.mark('crease'), -.25, -.95, 0, .6)); m.over('#bb7443', m.ramp(m.mark('crease'), .2, 1., 0, .5)); m.over('#6f3517', m.ramp(m.noise(4, 2), .5, .8, 0, .3)); m.bump(m.noise(48, 5), .3, .006); return m
def ice_edge(): m = Look('Ice edge', '#e2f4ff', .15, .5); m.set('Emission Color', lin('#d6f0ff')); m.set('Emission Strength', .12); return m
def ice():
    m = Look('Ice', '#a9dcff', .07, .6, .15, (.4, .8, 1.), size=.05); m.set('Transmission Weight', .28); m.set('IOR', 1.31); m.over('#f2fbff', m.mark('facet')); m.over('#4f9ff0', m.mark('shade')); m.set('Emission Color', lin('#9fd4ff')); m.set('Emission Strength', .1); return m

def skin(name, colour, deep, light, glow=(.7, 1., .45)):   # monster skin that has seen better days: blotchy, with pores and fine wrinkles
    m = Look(name, colour, .43, .2, .16, glow, .18, size=.045); m.set('Sheen Tint', lin(light)); m.over(deep, m.ramp(m.noise(2.3, 4), .52, .78, 0, .34)); m.over(light, m.ramp(m.noise(4.6, 5), .56, .8, 0, .32)); m.over(light, m.facing(.72, 1.05))
    m.bump(m.noise(17, 5, .58), .06, .010).bump(m.cells(58), .07, .005); return m
def cloth(name, colour, deep, light, rough=.78, threads=390, weave=.28):   # woven cloth; the marks u and v are how far along the cloth a point is, dip is how deep in a fold
    m = Look(name, colour, rough, .02, .06, (.8, .8, 1.), .35, .3, size=.03); m.set('Sheen Tint', lin(light)); m.over(deep, m.ramp(m.noise(2.8, 3), .5, .8, 0, .28)); m.over(deep, m.ramp(m.mark('dip'), .1, 1, 0, .65)); m.over(light, m.ramp(m.mark('worn'), .1, 1, 0, .7))
    def wave(k): x = m.add('Math', operation='MULTIPLY'); m.link(m.mark(k), x.inputs[0]); x.inputs[1].default_value = threads; y = m.add('Math', operation='SINE'); m.link(x.outputs[0], y.inputs[0]); return y.outputs[0]
    h = m.add('Math', operation='MULTIPLY'); m.link(wave('u'), h.inputs[0]); m.link(wave('v'), h.inputs[1]); m.bump(h.outputs[0], weave, .004).bump(m.noise(26, 4), .16, .008); return m
def bone(name='Bone', colour='#fff3d6', deep='#dcb884'):   # old bone: worn smooth, stained down in the dents (mark dip), a few pits
    m = Look(name, colour, .4, .25, .2, (1., .75, .45), spec=.45, size=.035); m.over(deep, m.ramp(m.noise(3.4, 5), .54, .82, 0, .4)); m.over(deep, m.ramp(m.mark('dip'), .15, 1, 0, .85)); m.bump(m.noise(24, 6), .2, .008).bump(m.cells(44), .1, .005); return m

# ---- the photo studio -----------------------------------------------------------
def light(name, loc, look, energy, size, colour):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = lin(colour)[:3]; o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o); return o
def fast(c):                               # on the graphics chip, whichever kind this computer has
    pr = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try: pr.compute_device_type = kind; pr.get_devices()
        except Exception: continue
        if any(d.type == kind for d in pr.devices): [setattr(d, 'use', d.type == kind) for d in pr.devices]; c.device = 'GPU'; return print('PROBE rendering on', kind, flush=True)
    print('PROBE rendering on the processor', flush=True)
def studio(back='#e0ddff', high=2.72):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = int(os.environ.get('SAMPLES', 160)); c.use_denoising = True; c.adaptive_threshold = .02; c.max_bounces = 8; c.sample_clamp_indirect = 4
    fast(c)
    sc.view_settings.view_transform = 'Khronos PBR Neutral'; w = bpy.data.worlds.new('Studio'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = lin('#e4deff'); bg.inputs[1].default_value = .5
    # a floor that curves up into the wall, turned with the camera
    P, F = [], []; prof = [(-9, 0), (3, 0)] + [(3 + 3 * math.sin(a), 3 - 3 * math.cos(a)) for a in np.linspace(.1, math.pi / 2, 16)] + [(6, 14)]
    for y, z in prof: P += [(-16, y, z), (16, y, z)]
    for i in range(len(prof) - 1): F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    me = bpy.data.meshes.new('Backdrop'); me.from_pydata(P, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); m = Look('Backdrop', back, .75, spec=.15)
    rig = joint('Studio'); place('Backdrop', me, m.m, parent=rig); mid = (0, 0, high * .5)
    for a in [light('Key', (-2.7, -4.2, 4.6), mid, 235, 2.6, '#fff4ea'), light('Fill', (4.2, -3.4, 2.2), mid, 80, 4, '#e8e0ff'), light('Rim left', (-3.3, 2.5, 3.4), mid, 290, 1.6, '#ffe6ff'), light('Rim right', (3.5, 2.4, 2.8), mid, 330, 1.6, '#e2dcff'), light('Top', (0, .8, 5.6), mid, 90, 3, '#ffffff')]: a.parent = rig
    cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); cam.data.lens = 85; bpy.context.collection.objects.link(cam); cam.parent = rig; sc.camera = cam; return rig, cam
def aim(rig, cam, yaw=0, look=(0, 0, 1.34), far=8.4, up=0., w=1200, h=1500, lens=85):   # the whole studio goes round the monster, so the light is the same from every side
    sc = bpy.context.scene; rig.rotation_euler = (0, 0, rad(yaw)); cam.data.lens = lens; a = Vector(look); loc = a + Vector((0, -far * math.cos(rad(up)), far * math.sin(rad(up)))); cam.location = loc; cam.rotation_euler = (a - loc).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = w, h
def shoot(rig, cam, path, **view): aim(rig, cam, **view); sc = bpy.context.scene; sc.render.filepath = path; bpy.ops.render.render(write_still=True); print('PROBE shot', path, flush=True)
