"""The soft play kit all races are built from: vinyl crash mats and blown up tubes in plain colours, creased only at their seams.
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
    def put(s, o, f): # another shape, moved by f
        b = len(s.P); s.P += [tuple(map(float, f(*p))) for p in o.P]; s.F += [[k + b for k in q] for q in o.F]; s.C += o.C; s.U += o.U; return s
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
foot = [(.0, 0), (.72, 0), (.86, .08), (.92, .25), (.88, .46), (.7, .62), (.5, .68)]; drop = lambda R, H: [(.0, 0), (R * .9, 0), (R, H * .06), (R * 1.02, H * .16), (R * .97, H * .36), (R * .87, H * .6), (R * .72, H * .8), (R * .48, H * .94), (R * .22, H * .99), (0.0005, H)] # a gumdrop
lip = [(-.6, 0), (-.42, 0), (-.33, -.01), (-.27, -.035), (-.2, -.008), (-.1, -.02), (-.02, -.08), (.02, -.17), (.03, -.25)]
def cushion(half, r, n=96, bands=6, side=1): # a padded block along x with danger stripes that wind round it slantwise; both ends are one plain colour
    g = Shape(); L, hy, hz = half; ring = []
    for q, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): ring += [(a * (hy - r) + math.cos(t) * r, b * (hz - r) + math.sin(t) * r) for t in q * math.pi / 2 + np.linspace(0, math.pi / 2, 7)]
    ring = np.array(ring); go = np.r_[0, np.cumsum(ln(np.diff(np.r_[ring, ring[:1]], axis=0)))]; at = np.sort(np.r_[go[:-1], np.setdiff1d(np.round(np.linspace(0, go[-1], n, endpoint=False), 4), np.round(go, 4))]); ring = np.stack([np.interp(at, go, np.r_[ring, ring[:1]][:, k]) for k in (0, 1)], 1); m = len(at); at = np.r_[at, go[-1]]
    flat = L - .3; wide = go[-1] / bands # one turn round the block is a whole number of stripes, so they meet
    puff = lambda x: 1 + .05 * (1 - (x / L) ** 2)
    ends = [(flat + .3 * math.sin(t), 1 - .3 * (1 - math.cos(t)) / .9) for t in np.linspace(0, math.pi / 2, 7)]
    def skin(rows, colour): # rows of (x, y, z) with their own colour, leaving out what has no width
        b = len(g.P); g.P += [p for row in rows for p in row]
        for i in range(len(rows) - 1):
            for j in range(m):
                k = (j + 1) % m; f = [b + i * m + j, b + i * m + k, b + (i + 1) * m + k, b + (i + 1) * m + j]
                if abs(g.P[f[3]][0] - g.P[f[0]][0]) + abs(g.P[f[2]][0] - g.P[f[1]][0]) < 1e-4: continue
                g.F.append(f); g.C.append(colour(i)); g.U += [(at[j], flat - abs(g.P[f[0]][0])), (at[j + 1], flat - abs(g.P[f[1]][0])), (at[j + 1], flat - abs(g.P[f[2]][0])), (at[j], flat - abs(g.P[f[3]][0]))]
    xs = lambda i, j: float(np.clip(-flat + i * wide / 2 - at[j] / go[-1] * wide * 2, -flat, flat))
    count = int((2 * flat + 2 * wide) / (wide / 2)) + 2
    skin([[(side * xs(i, j), ring[j][0] * puff(xs(i, j)), ring[j][1] * puff(xs(i, j))) for j in range(m)] for i in range(count)], lambda i: PINK if i % 2 else WHITE)
    for s in (-1, 1): g.rows([[(side * s * x, y * k * puff(flat), z * k * puff(flat)) for y, z in ring] for x, k in ends] + [[(side * s * (L + .03), y * k, z * k) for y, z in ring] for k in (.4, .1)], PINK, ends=(False, True), seam=lambda i, j: (at[j], i * .08))
    return g
def melt(name, balls, colour, voxel=.28, smooth=14, ratio=.16): # balls (x, y, z, radius) melted together into one soft shape
    bpy.ops.object.select_all(action='DESELECT'); parts = []
    for x, y, z, R in balls: bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=R, location=(x, y, z)); parts.append(bpy.context.object)
    for o in parts: o.select_set(True)
    bpy.ops.object.join(); o = bpy.context.object
    for kind, kw in (('REMESH', dict(mode='VOXEL', voxel_size=voxel)), ('SMOOTH', dict(factor=.6, iterations=smooth)), ('DECIMATE', dict(ratio=ratio))):
        m = o.modifiers.new('m', kind); [setattr(m, a, b) for a, b in kw.items()]; bpy.ops.object.modifier_apply(modifier='m')
    me = o.data; bpy.ops.object.transform_apply(location=True); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o.name = me.name = name; n = len(me.loops)
    [me.uv_layers.remove(q) for q in list(me.uv_layers)]; me.uv_layers.new(name='seam').data.foreach_set('uv', np.tile((0, 9), n).astype(np.float32)); at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', np.tile((*colour, 1), n).astype(np.float32)); pieces.append(o)

def ship(file): # soft shade in the hollows, baked into the colours, then one file with all pieces
    print('PROBE built', len(pieces), sum(map(triangles, pieces)), round(time.time() - T0, 1), flush=True)
    sc = cycles(48); w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = 1.6; sc.render.bake.target = 'VERTEX_COLORS'; mat = bpy.data.materials.new('plain')
    for o in pieces: o.location.x += 0; o.hide_render = True
    for o in pieces:
        me = o.data; me.materials.clear(); me.materials.append(mat); o.hide_render = False; a = me.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); ao = np.empty(len(me.vertices) * 4, np.float32); me.color_attributes['AO'].data.foreach_get('color', ao); ao = np.clip(ao[::4] * 1.3, 0, 1); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
        c = me.color_attributes['Color']; v = np.empty(len(me.loops) * 4, np.float32); c.data.foreach_get('color', v); v = v.reshape(-1, 4); k = ao[vi]; flat = np.array([q.normal.z > .995 and q.area > 5 for q in me.polygons]); k[np.repeat(flat, [q.loop_total for q in me.polygons])] = 1; # big flat tops stay perfectly even
        v[:, :3] *= mix(V(.5, .36, .52), V(1, 1, 1), k); c.data.foreach_set('color', v.astype(np.float32).ravel())
        me.color_attributes.remove(me.color_attributes['AO']); me.color_attributes.active_color = me.color_attributes['Color']; me.materials.clear(); o.hide_render = True
    print('PROBE shaded', round(time.time() - T0, 1), flush=True)
    export(pieces, f'{OUT}/{file}.glb', True)
def show(path, place, loc, at): # a quick picture to check by eye
    m = bpy.data.materials.get('vc') or material('vc', .42)
    for o in pieces: o.data.materials.clear(); o.data.materials.append(m); o.hide_render = False; o.location = place.get(o.name, (0, 0, -500))
    look(f'{OUT}/{path}.jpg', loc, at, 30, 1200, 700)
