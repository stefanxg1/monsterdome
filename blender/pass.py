"""Pictures for the battle pass: gold and a chest, into images/pass/. ONLY=gold,chest. The monsters come from frost.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
OUT = os.path.join(HERE, '..', 'images', 'pass'); os.makedirs(OUT, exist_ok=True); PX = int(os.environ.get('PX', 512)); ONLY = os.environ.get('ONLY', 'gold,chest').split(',')
GOLD, DEEP, PALE, VIO, INK = '#ffbe1c', '#f08a12', '#ffe07a', '#7d45ea', '#4a1c9e'; METAL = ('toy', .26)
def clean():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    PARTS.clear()
def lid(x, y, z, r, c, open_, tilt=0):
    import bmesh; bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1.07 * r); o = bpy.context.object; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < -1e-4], context='VERTS'); b.to_mesh(o.data); b.free(); bpy.ops.object.shade_smooth()
    o.location = (x, y, z); o.rotation_euler = (open_, tilt, 0); m = bpy.data.materials.new('lid'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*rgb(c), 1); o.data.materials.append(m)
def shoot(name, look, dist, high=.16, turn=.0, eyes=(), lids=None, warm='#5a2a6a'):
    shade(warm=warm, eyes=[dict(p=e[:3], r=e[3], dot=False) for e in eyes]); sc = bpy.context.scene; sc.render.film_transparent = True; stage('', [], eyes, PX)
    if lids: [lid(*e, lids[0], lids[1], (1 if e[0] > 0 else -1 if e[0] < 0 else 0) * lids[2]) for e in eyes]
    sc.eevee.taa_render_samples = 64; bg = sc.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.93, .9, 1, 1); bg.inputs[1].default_value = .72
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.energy *= 1.12
    c = sc.camera; c.data.lens = 85; c.location = (math.sin(turn) * dist, math.cos(turn) * dist, look[2] + high * dist); c.rotation_euler = (Vector(look) - c.location).to_track_quat('-Z', 'Y').to_euler()
    f = sc.render.image_settings; f.file_format = 'WEBP'; f.color_mode = 'RGBA'; f.quality = 88; sc.render.filepath = os.path.join(OUT, name + '.webp'); bpy.ops.render.render(write_still=True); print('PROBE', name)
# ── gold: thick coins with a star on them
def coin(name, at, up, r=.4, h=.075, vox=.022):
    u, e, f = frame(up); at = V(*at); L = lambda p: np.stack([(p - at) @ e, (p - at) @ f, (p - at) @ u], -1); st = star(r * .4)
    def rim(q): R = np.hypot(q[..., 0], q[..., 1]); return R, np.abs(q[..., 2])
    def d(p):
        q = L(p); R, z = rim(q); disc = ln(np.maximum(np.stack([R - r + .03, z - h + .03], -1), 0)) + np.minimum(np.maximum(R - r + .03, z - h + .03), 0) - .03
        dish = np.maximum(R - r * .76, h - .028 - z); d_ = ss(disc, dish, .014); return su(d_, np.maximum(st(q[..., 0], q[..., 1]), z - h + .004), .014)
    m = r + .12; build(name, d, at - m, at + m, vox, flat(GOLD), METAL, paint=[(lambda p: np.maximum(np.hypot(*L(p)[:, :2].T) - r * .765, h - .03 - np.abs(L(p)[:, 2]) - .02), DEEP), (lambda p: np.maximum(st(*L(p)[:, :2].T) - .012, h - .035 - np.abs(L(p)[:, 2])), PALE)])
if 'gold' in ONLY:
    clean(); rng = np.random.default_rng(4)
    for i, (x, y, n) in enumerate(((.46, -.16, 3), (-.42, -.2, 4), (0.02, .34, 2))):
        for j in range(n): coin(f'c{i}{j}', (x + rng.uniform(-.035, .035), y + rng.uniform(-.035, .035), -.5 + j * .152), (rng.uniform(-.03, .03), rng.uniform(-.03, .03), 1))
    coin('up', (.05, .36, .2), (-.18, 1, .28), .47, .085); shoot('gold', (0, 0, -.06), 5.3, .24, -.1, warm='#a8480a')
# ── a chest full of it
if 'chest' in ONLY:
    clean(); W, D_, H = .74, .48, .34; box = lambda p: rbox(p, (0, 0, -.32), (W, D_, H), .09); hollow = lambda p: rbox(p, (0, 0, -.02), (W - .1, D_ - .1, .34), .05)
    build('box', lambda p: ss(box(p), hollow(p), .02), (-.9, -.65, -.8), (.9, .65, .2), .026, flat(VIO), TOY, paint=[(lambda p: hollow(p) - .012, INK)])
    band = lambda p: np.minimum(np.abs(np.abs(p[..., 0]) - .46) - .075, np.abs(p[..., 2] + .03) - .05); build('bands', lambda p: ss(np.maximum(box(p) - .035, band(p)), hollow(p) + .01, .012), (-.92, -.68, -.82), (.92, .68, .2), .022, flat(GOLD), METAL)
    A = math.radians(52); hinge = V(0, -D_, .03); ca, sa = math.cos(A), math.sin(A)
    def T(p): q = p - hinge; return np.stack([q[..., 0], q[..., 1] * ca + q[..., 2] * sa, -q[..., 1] * sa + q[..., 2] * ca], -1) - V(0, D_, 0)
    dome = lambda q, g=0: np.maximum(np.maximum(np.hypot(q[..., 1] * 1.0, q[..., 2] * 1.25) - D_ - g, np.abs(q[..., 0]) - W - g), -q[..., 2] - g * .4) * .8 - .02
    inner = lambda q, g: np.maximum(np.hypot(q[..., 1], q[..., 2] * 1.25) - D_ - g, np.abs(q[..., 0]) - W - g) * .8 - .02 # open underneath
    lidf = lambda p: ss(dome(T(p)), inner(T(p), -.1), .02); build('lid', lidf, (-.95, -1.15, -.1), (.95, .35, 1.2), .026, flat('#9561f5'), TOY, paint=[(lambda p: inner(T(p), -.05), INK)])
    build('lidband', lambda p: ss(np.maximum(dome(T(p), .035), np.minimum(np.abs(np.abs(T(p)[..., 0]) - .46) - .075, np.abs(T(p)[..., 2] - .03) - .055)), inner(T(p), -.09), .012), (-.95, -1.2, -.12), (.95, .4, 1.25), .022, flat(GOLD), METAL)
    build('lock', lambda p: rbox(p, (0, D_ + .04, -.13), (.13, .06, .15), .05), (-.25, .3, -.4), (.25, .7, .15), .016, flat(GOLD), METAL, paint=[(lambda p: np.maximum(np.minimum(np.hypot(p[:, 0], p[:, 2] + .1) - .04, np.maximum(np.abs(p[:, 0]) - .02, np.abs(p[:, 2] + .16) - .055)), D_ + .07 - p[:, 1]), INK)])
    rng = np.random.default_rng(8)
    for i, (x, y, z) in enumerate(((-.42, .05, .06), (0, -.05, .1), (.42, .05, .06), (-.22, .2, .13), (.24, .18, .14), (.02, .1, .24))): coin(f'c{i}', (x, y, z), (rng.uniform(-.5, .5), .75 + rng.uniform(-.2, .2), .8), .27, .055)
    shoot('chest', (0, -.08, .02), 6.1, .22, -.28, warm='#6a1f7a')
