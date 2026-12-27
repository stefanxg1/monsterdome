"""Candy Sprint: every piece of the first race. Soft play: vinyl crash mats and blown up tubes in plain colours, creased only at their seams; only what hits you is striped.
x right, y forward, z up. Each piece sits where the game puts its body, see index.html."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arena'))
import carve; from carve import *
import time; T0 = time.time(); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'); os.makedirs(OUT, exist_ok=True); clean(); rng = np.random.default_rng(4)
BLUE, YELLOW, MINT, PINK, WHITE, ORANGE, CREAM, GOLD, LILAC, ROSE = map(rgb, ('#2c9fe3', '#fdc02b', '#2db79d', '#f73d88', '#fff6ec', '#f5822a', '#f7e6cd', '#f7b417', '#b391ee', '#f78fb8'))
pieces = []; TAU = 2 * math.pi

class Shape: # points and faces, with one colour per face, and for every corner how far along a seam and how far from it (the game creases the vinyl there)
    def __init__(s): s.P, s.F, s.C, s.U = [], [], [], []
    def rows(s, rows, colour, closed=True, ends=(False, False), flip=False, seam=lambda i, j: (0, 9)): # skin over rows of equally many points; colour: one, or a function of (row, column)
        b, n = len(s.P), len(rows[0]); s.P += [tuple(map(float, p)) for r in rows for p in r]; get = colour if callable(colour) else lambda i, j: colour
        for i in range(len(rows) - 1):
            for j in range(n if closed else n - 1):
                k = (j + 1) % n; f = (b + i * n + j, b + i * n + k, b + (i + 1) * n + k, b + (i + 1) * n + j); q = [seam(i, j), seam(i, j + 1), seam(i + 1, j + 1), seam(i + 1, j)]; s.F.append(f[::-1] if flip else f); s.U += q[::-1] if flip else q; s.C.append(get(i, j))
        for at, end in ((0, ends[0]), (len(rows) - 1, ends[1])):
            if end: f = [b + at * n + j for j in range(n)]; s.F.append(f[::-1] if (at == 0) != flip else f); s.U += [(0, 9)] * n; s.C.append(get(min(at, len(rows) - 2), 0))
        return s
    def lathe(s, prof, colour, at=(0, 0, 0), n=40, wave=lambda a: 1, seams=()): # prof: (radius, height) from the bottom up
        L = np.r_[0, np.cumsum(ln(np.diff(np.array(prof, float), axis=0)))]; R = max(r for r, z in prof); gap = [min([abs(l - L[k]) for k in seams] or [9]) for l in L]
        return s.rows([[(at[0] + math.cos(a) * r * wave(a), at[1] + math.sin(a) * r * wave(a), at[2] + z) for a in np.arange(n) / n * TAU] for r, z in prof], colour, ends=(prof[0][0] > .001, prof[-1][0] > .001), seam=lambda i, j: (j / n * TAU * R, gap[i]))
    def tube(s, path, r, colour, n=20, twist=0, ribs=0, puff=0, caps=True, seams=(), step=.8, pinch=.2): # along a path, with round ends; seams: where along the path it is pinched
        path = np.array(path, float); gap = None
        if len(seams):
            l = np.r_[0, np.cumsum(ln(np.diff(path, axis=0)))]; seams = [q * l[-1] for q in seams]; near = [q + k for q in seams for k in (-.5, -.3, -.18, -.1, -.05, -.02, 0, .02, .05, .1, .18, .3, .5)]; base = [q for q in np.linspace(0, l[-1], max(3, int(l[-1] / step))) if min(abs(q - k) for k in seams) > .55]
            at = np.array(sorted({round(float(q), 4) for q in [0, l[-1], *near, *base] if 0 <= q <= l[-1]})); path = np.stack([np.interp(at, l, path[:, k]) for k in range(3)], 1); gap = np.array([min(abs(q - k) for k in seams) for q in at]); r = r * (1.03 - pinch * np.exp(-gap * 8))
        r = np.broadcast_to(np.array(r, float), len(path)).copy(); d = np.gradient(path, axis=0); d /= ln(d)[:, None]; u = np.cross(d[0], (0, 0, 1) if abs(d[0][2]) < .9 else (0, 1, 0)); rows = []; L = np.r_[0, np.cumsum(ln(np.diff(path, axis=0)))]; far = []
        def ring(c, dd, uu, rr, a0): v = np.cross(dd, uu); return [c + (uu * math.cos(a + a0) + v * math.sin(a + a0)) * rr * (1 + puff * abs(math.cos(a * ribs / 2)) if ribs else 1) for a in np.arange(n) / n * TAU]
        for i, c in enumerate(path):
            u = u - d[i] * (u @ d[i]); u /= np.linalg.norm(u)
            if i == 0 and caps: rows += [ring(c - d[i] * r[i] * math.cos(t), d[i], u, r[i] * math.sin(t), -twist * r[i] * math.cos(t)) for t in np.linspace(.02, 1.3, 6)]; far += [9] * 6
            rows.append(ring(c, d[i], u, r[i], twist * L[i])); far.append(9 if gap is None else gap[i])
            if i == len(path) - 1 and caps: rows += [ring(c + d[i] * r[i] * math.cos(t), d[i], u, r[i] * math.sin(t), twist * (L[i] + r[i] * math.cos(t))) for t in np.linspace(1.3, .02, 6)]; far += [9] * 6
        R = float(np.max(r)); return s.rows(rows, colour, ends=(True, True), seam=lambda i, j: (j / n * TAU * R, far[i]))
    def block(s, c, h, r, colour, seg=4): # box with round edges: c middle, h half sizes
        n = 4 * (seg + 1); c, h = V(*c), V(*h); r = min(r, *h); rows = []
        def ring(k, z): return [(c[0] + sx_ * (h[0] - r) + math.cos(a) * k, c[1] + sy_ * (h[1] - r) + math.sin(a) * k, z) for q, (sx_, sy_) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for a in np.linspace(q, q + 1, seg + 1) * math.pi / 2]
        for t in np.linspace(0, math.pi / 2, seg + 1): rows.append(ring(max(r * math.sin(t), .0), c[2] - h[2] + r - r * math.cos(t)))
        for t in np.linspace(math.pi / 2, 0, seg + 1): rows.append(ring(r * math.sin(t), c[2] + h[2] - r + r * math.cos(t)))
        return s.rows(rows, colour, ends=(True, True))
    def ball(s, c, r, colour, n=28, m=16, squash=1, turn=0): # turn: lets stripes twist from pole to pole
        return s.rows([[(c[0] + math.cos(a + turn * z) * math.sin(t) * r, c[1] + math.sin(a + turn * z) * math.sin(t) * r, c[2] + z * r * squash) for a in np.arange(n) / n * TAU] for t in np.linspace(math.pi - .02, .02, m) for z in [math.cos(t)]], colour, ends=(True, True))
    def done(s, name, sharp=50):
        me = bpy.data.meshes.new(name); me.from_pydata(s.P, [], s.F); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(s.F)); at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER')
        at.data.foreach_set('color', np.array([(*c, 1) for f, c in zip(s.F, s.C) for _ in f], np.float32).ravel()); me.uv_layers.new(name='seam').data.foreach_set('uv', np.array(s.U, np.float32).ravel()); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
        m = o.modifiers.new('n', 'WEIGHTED_NORMAL'); m.weight = 80; m.keep_sharp = True; bpy.ops.object.modifier_apply(modifier='n'); pieces.append(o); return o
# candy cane: pink and white bands that wind round, each a little puffy
def cane(i, j, k=8): return PINK if j // (24 // k) % 2 else WHITE

# A crash mat: a plain flat top, a piped edge with a seam on both sides of it, and full round sides over a cream base. Top at z = 0
EDGE = [(-.75, 0), (-.55, 0), (-.42, -.004), (-.34, -.018), (-.29, -.05), (-.24, -.022), (-.17, -.002), (-.09, -.012), (-.03, -.05), (0, -.11), (-.01, -.18), (-.055, -.235), (0, -.29), (.05, -.38), (.085, -.52), (.095, -.68), (.08, -.85), (.03, -1.02), (-.05, -1.13)]; PIPED = (4, 11, 18)
BASE = [(-.03, -1.17), (.01, -1.28), (.03, -1.45), (.01, -1.65), (-.07, -1.82), (-.2, -1.92), (-.45, -1.95)]
def slab(s, w, d, colour, z=0, edge=EDGE, base=BASE, pipes=PIPED, R=.8):
    hw, hd = w / 2 - R, d / 2 - R; step = 1.2; line = []
    for q, (a, b) in enumerate((((hw, -hd), (hw, hd)), ((hw, hd), (-hw, hd)), ((-hw, hd), (-hw, -hd)), ((-hw, -hd), (hw, -hd)))): # sides and corners, going round
        a, b = V(*a), V(*b); n = max(2, int(np.linalg.norm(b - a) / step)); t0 = q * math.pi / 2; line += [(a + (b - a) * i / n, V(math.cos(t0), math.sin(t0))) for i in range(n)]
        line += [(b, V(math.cos(t0 + t), math.sin(t0 + t))) for t in np.linspace(0, math.pi / 2, 8, endpoint=False)]
    prof = edge + base; pos = np.array([c + n * R for c, n in line]); along = np.r_[0, np.cumsum(ln(np.diff(np.r_[pos, pos[:1]], axis=0)))]; L = np.r_[0, np.cumsum(ln(np.diff(np.array(prof), axis=0)))]; gap = [min(abs(l - L[k]) for k in pipes) for l in L]
    rows = [[(*(c + n * (R + p[0])), z + p[1]) for c, n in line] for p in prof]
    return s.rows(rows, lambda i, j: colour if i < len(edge) else CREAM, ends=(True, True), flip=True, seam=lambda i, j: (along[j], gap[i]))
for name, w, d, c in (('blue_14x54', 14, 54, BLUE), ('yellow_14x7.8', 14, 7.8, YELLOW), ('yellow_4.6x28', 4.6, 28, YELLOW), ('blue_16x28', 16, 28, BLUE), ('yellow_14x9', 14, 9, YELLOW), ('blue_16x17.4', 16, 17.4, BLUE)): slab(Shape(), w, d, c, z=.75).done(name)
r = Shape(); LEN = math.hypot(30, 9); slab(r, 13, LEN + .6, MINT, z=.75)
for k in (-1, 1): r.tube([(k * 6.5, y, 1.32) for y in np.linspace(-LEN / 2 + .1, LEN / 2 - .1, 14)], .46, CREAM, 28, seams=(.25, .5, .75), step=1.6, pinch=.12)
r.done('ramp')

foot = [(.0, 0), (.72, 0), (.86, .08), (.92, .25), (.88, .46), (.7, .62), (.5, .68)]; drop = lambda R, H: [(.0, 0), (R * .9, 0), (R, H * .06), (R * 1.02, H * .16), (R * .97, H * .36), (R * .87, H * .6), (R * .72, H * .8), (R * .48, H * .94), (R * .22, H * .99), (0.0005, H)] # a gumdrop
for w, tag, c in ((13, 'blue', BLUE), (13, 'orange', ORANGE), (14, 'orange', ORANGE), (13, 'gold', GOLD)): # gates: a soft arch on two round feet
    g = Shape(); g.tube([(-w / 2 * math.cos(t), 0, 3.4 + 4.2 * math.sin(t) ** .9) if True else 0 for t in np.linspace(0, math.pi, 400)], .64, c, 36, caps=False, seams=(.14, .38, .62, .86), step=.5)
    for k in (-1, 1): g.tube([(k * w / 2, 0, z) for z in np.linspace(.3, 3.4, 5)], .54, CREAM, 32, seams=(.1,), step=.4); g.lathe(foot, c, (k * w / 2, 0, 0), 32); g.lathe([(.5, -.3), (.7, -.24), (.76, 0), (.7, .24), (.5, .3)], CREAM, (k * w / 2, 0, 3.45), 32)
    g.done(f'gate_{w}_{tag}')
for arms in (1, 2): # spinning canes on a gumdrop
    g = Shape(); g.lathe(drop(.98, 1.62), YELLOW, n=40)
    for i in range(arms): a = i * math.pi / arms; g.tube([(math.cos(a) * x, math.sin(a) * x, .55) for x in np.linspace(-6.2, 6.2, 71)], .33, cane, 24, twist=1.5, ribs=8, puff=.07)
    g.done(f'spinner{arms}')
Shape().tube([(0, 0, z) for z in np.linspace(-3, 2.9, 6)], .5, CREAM, 28).tube([(0, y, 3.05) for y in np.linspace(-2.6, 2.6, 6)], .3, CREAM, 18).done('post')
lip = [(-.6, 0), (-.42, 0), (-.33, -.01), (-.27, -.035), (-.2, -.008), (-.1, -.02), (-.02, -.08), (.02, -.17), (.03, -.25)]; slab(Shape(), 12, 6, ORANGE, z=.25, edge=lip + [(x, -.5 - y) for x, y in lip[-2::-1]], base=[], pipes=(3, 13), R=.62).done('board')
g = Shape() # the frame a hammer hangs from
for k in (-1, 1): g.tube([(k * 8.4, 0, z) for z in np.linspace(-9, 9.3, 8)], .42, CREAM, 28, seams=(.5,), step=1.6, pinch=.12); g.ball((k * 8.4, 0, 9.4), .85, ORANGE, 26, 14)
g.tube([(x, 0, 9.4) for x in np.linspace(-8.2, 8.2, 6)], .36, CREAM, 28, seams=(.25, .75), step=1.4, pinch=.12).ball((0, 0, 9.4), .62, ORANGE, 26, 14).done('frame')
Shape().tube([(0, 0, z) for z in np.linspace(-6.9, -.2, 4)], .17, WHITE, 14).ball((0, 0, -7.9), 1.27, lambda i, j: PINK if j // 3 % 2 else WHITE, 48, 24, turn=1.1).done('hammer')
g = Shape() # wall with four openings, the middle of the beam at 0
for i in range(5): g.block((-7.6 + i * 3.8, 0, -2.25), (.42, .34, 2.4), .3, CREAM); 
g.block((0, 0, .1), (8.15, .55, .72), .5, BLUE, 6).done('wall')
Shape().block((0, 0, 0), (1.42, .2, 1.9), .16, ORANGE).block((0, .17, .0), (1.02, .12, 1.45), .11, ORANGE).block((0, -.17, .0), (1.02, .12, 1.45), .11, ORANGE).done('door')
Shape().lathe([(r_, z - .85) for r_, z in drop(.92, 1.95)], PINK, n=36).done('bumper')
Shape().ball((0, 0, 0), 1.15, lambda i, j: WHITE if 9 <= i <= 12 else BLUE, 36, 23).done('gumball')
for tag, c in (('white', CREAM), ('pink', PINK)): # turntables: a big biscuit, so its wavy rim shows how it turns
    g = Shape(); wave = lambda a: 1 + .035 * abs(math.cos(a * 7)) ** .8; g.lathe([(0.001, -.55), (3.5, -.55), (3.95, -.42), (4.1, -.16), (4.12, 0), (4.06, .14), (4.0, .19), (4.05, .25), (4.03, .33), (3.95, .385), (3.85, .395), (3.78, .37), (3.7, .392), (3.6, .4), (1.7, .4), (1.05, .4), (.7, .4), (.001, .4)], YELLOW, n=168, wave=wave, seams=(6, 11)); g.lathe([(r_, .38 + z) for r_, z in drop(.8, 1.7)], c, n=36).done(f'table_{tag}')
g = Shape(); n = 100; star_ = lambda a: 1.08 + .5 * (abs(((a / TAU * 5) % 1) - .5) * 2) ** 1.25 # a puffy star
rows = [[(math.sin(a) * star_(a) * t, sgn * .5 * (1 - t ** 3) ** .5, math.cos(a) * star_(a) * t) for a in np.arange(n) / n * TAU] for sgn, ts in ((-1, np.linspace(.03, 1, 12)), (1, np.linspace(1, .03, 12)[1:])) for t in ts]; g.rows(rows, GOLD, ends=(True, True)).done('star')
for tag, c in (('rose', ROSE), ('lilac', LILAC), ('cream', CREAM)): Shape().lathe([(r_, z) for r_, z in drop(1, 1.25)], c, n=56).done(f'drop_{tag}')
for tag, c in (('rose', ROSE), ('lilac', LILAC)): # lollipops in the distance
    g = Shape(); g.tube([(0, 0, z) for z in np.linspace(0, 13, 6)], .34, WHITE, 14); g.rows([[(math.cos(a) * r_, y, 16 + math.sin(a) * r_) for a in np.arange(56) / 56 * TAU] for r_, y in ((.01, -.95), (1.6, -.93), (3, -.8), (3.7, -.5), (3.95, 0), (3.7, .5), (3, .8), (1.6, .93), (.01, .95))], c, ends=(True, True)).done(f'lolly_{tag}')
def cloud(k): # balls melted together
    bpy.ops.object.select_all(action='DESELECT'); r2 = np.random.default_rng(k + 9); parts = []
    for i, (x, R) in enumerate(((-5.2, 1.9), (-2.4, 2.9), (.9, 3.5), (3.9, 2.5), (6.2, 1.6))): bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=R, location=(x + r2.uniform(-.4, .4), r2.uniform(-.8, .8), R * .62 + r2.uniform(-.2, .3))); parts.append(bpy.context.object)
    for o in parts: o.select_set(True)
    bpy.ops.object.join(); o = bpy.context.object
    for kind, kw in (('REMESH', dict(mode='VOXEL', voxel_size=.28)), ('SMOOTH', dict(factor=.6, iterations=14)), ('DECIMATE', dict(ratio=.16))):
        m = o.modifiers.new('m', kind); [setattr(m, a, b) for a, b in kw.items()]; bpy.ops.object.modifier_apply(modifier='m')
    me = o.data; bpy.ops.object.transform_apply(location=True); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o.name = me.name = f'cloud{k}'; at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', np.ones(len(at.data) * 4, np.float32)); pieces.append(o)
cloud(0); cloud(1); print('PROBE built', len(pieces), sum(map(triangles, pieces)), round(time.time() - T0, 1), flush=True)

# soft shade in the hollows, baked into the colours
sc = cycles(48); w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = 1.6; sc.render.bake.target = 'VERTEX_COLORS'; mat = bpy.data.materials.new('plain')
for o in pieces: o.location.x += 0; o.hide_render = True
for o in pieces:
    me = o.data; me.materials.clear(); me.materials.append(mat); o.hide_render = False; a = me.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); ao = np.empty(len(me.vertices) * 4, np.float32); me.color_attributes['AO'].data.foreach_get('color', ao); ao = np.clip(ao[::4] * 1.3, 0, 1); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
    c = me.color_attributes['Color']; v = np.empty(len(me.loops) * 4, np.float32); c.data.foreach_get('color', v); v = v.reshape(-1, 4); k = ao[vi]; flat = np.array([q.normal.z > .995 and q.area > 5 for q in me.polygons]); k[np.repeat(flat, [q.loop_total for q in me.polygons])] = 1; # big flat tops stay perfectly even
    v[:, :3] *= mix(V(.5, .36, .52), V(1, 1, 1), k); c.data.foreach_set('color', v.astype(np.float32).ravel())
    me.color_attributes.remove(me.color_attributes['AO']); me.color_attributes.active_color = me.color_attributes['Color']; me.materials.clear(); o.hide_render = True
print('PROBE shaded', round(time.time() - T0, 1), flush=True)
export(pieces, f'{OUT}/candy.glb', True)

# The sugar on the gumdrops far away: a fine even grain that repeats without a seam. Red and green tilt the surface, blue is how rough it is
n = 512; f = np.hypot(np.fft.fftfreq(n)[:, None] * n, np.fft.fftfreq(n)[None] * n); band = lambda lo, hi, seed: (lambda q: q / q.std())(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n))) * np.exp(-((np.log(f + 1e-6) - math.log(math.sqrt(lo * hi))) / math.log(hi / lo) * 2) ** 2)).real)
h = band(38, 110, 1) * .75 + band(10, 26, 2) * .5; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)), (np.roll(h, -1, 0) - np.roll(h, 1, 0)); k = .16 / np.std(np.r_[gx, gy]); tex = np.stack([.5 + gx * k, .5 + gy * k, .5 + band(16, 60, 3) * .16, np.ones((n, n))], -1)
i = canvas('sugar', n, n, False); i.pixels.foreach_set(np.clip(tex, 0, 1).astype(np.float32).ravel()); i.update(); save(i, f'{OUT}/sugar.webp', 90)

m = material('vc', .42)
for o in pieces: o.data.materials.append(m); o.hide_render = False
x = {}
place = {'blue_14x54': (0, 0, -.75), 'spinner1': (0, -8, 0), 'gate_13_blue': (0, 12, 0), 'spinner2': (0, 4, 0), 'gumball': (4, -20, 1.2), 'bumper': (-4, -19, .85), 'door': (0, -18, 2), 'drop_rose': (-14, 0, -3), 'lolly_rose': (-16, 14, -6), 'cloud0': (18, 30, 8), 'star': (0, 12, 5), 'table_white': (13, -14, 0), 'hammer': (13, 6, 9)}
for o in pieces: o.location = place.get(o.name, (0, 0, -500)); 
look(f'{OUT}/look1.jpg', (3, -36, 9), (0, -6, 1), 30, 1200, 700)
place = {'yellow_14x9': (0, 0, -.75), 'wall': (0, 1, 4.6), 'door': (-1.9, 1, 1.95), 'yellow_4.6x28': (-15, 0, -.75), 'ramp': (0, 26, 2), 'frame': (22, 6, 0), 'hammer': (22, 6, 9.4), 'table_pink': (13, -10, -.4), 'board': (-10, -14, -.2), 'post': (-10, -14, -3.4), 'gate_14_orange': (0, -3, 0), 'lolly_lilac': (-26, 10, -5), 'drop_lilac': (-20, -8, -1), 'cloud1': (-12, 40, 12)}
for o in pieces: o.location = place.get(o.name, (0, 0, -500))
look(f'{OUT}/look2.jpg', (4, -36, 11), (1, 0, 1.5), 30, 1200, 700); print('PROBE done', round(time.time() - T0, 1))
