"""Shared parts for the MONSTERDOME monsters: mouths, eyes, fur, horns, limbs, decals, export and pictures."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand import *
HERE = os.path.dirname(os.path.abspath(__file__)); SKIN, TOY, GLASS, FUR = ('skin', .42), ('toy', .4), ('glass', .05, 0, .35), ('skin', .42)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
flat = lambda c: lambda p, n: np.broadcast_to(rgb(c) if isinstance(c, str) else c, p.shape).copy()
smin = lambda ds, k: (lambda it: [d := next(it)] + [d := su(d, e, k) for e in it])(iter(ds))[-1]
def near(a, b): return np.minimum(a, b)
def rbox(p, c, h, r): q = np.abs(p - V(*c)) - V(*h) + r; return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def ring(p, c, R, r, axis=2): q = p - V(*c); i = [k for k in range(3) if k != axis]; return np.sqrt((np.hypot(q[..., i[0]], q[..., i[1]]) - R) ** 2 + q[..., axis] ** 2) - r
def poly(u, v, pts): # signed distance to a flat outline
    P = np.array(pts, float); d = np.full(u.shape, 1e9); s = np.ones(u.shape)
    for i in range(len(P)):
        a, b = P[i], P[i - 1]; e = b - a; wu, wv = u - a[0], v - a[1]; h = np.clip((wu * e[0] + wv * e[1]) / (e @ e), 0, 1); d = np.minimum(d, (wu - e[0] * h) ** 2 + (wv - e[1] * h) ** 2)
        c1, c2, c3 = v >= a[1], v < b[1], e[0] * wv > e[1] * wu; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)
STAR = [(math.sin(i * math.pi / 5) * (1 if i % 2 == 0 else .55), math.cos(i * math.pi / 5) * (1 if i % 2 == 0 else .55)) for i in range(10)]
star = lambda r: (lambda u, v: poly(u, v, [(a * r, b * r) for a, b in STAR]) - r * .12)
def front(solid, x, z): return toward(solid, (x, 0, z), (0, 1, 0))[1]
def decal(solid, x, z, shape, t=.02, k=.012): # something flat stuck on the front
    return lambda p: np.where(p[..., 1] > 0, ss(np.abs(solid(p)) - t, -shape(p[..., 0] - x, p[..., 2] - z), k), .3)
def dots(solid, places, t=.014): # round spots anywhere on the surface: a direction from the middle, and a size
    C = [(toward(solid, (0, 0, 0), d), r) for d, r in places]
    return lambda p: ss(np.abs(solid(p)) - t, -np.min([ball(p, c, r) for c, r in C], 0), .012)
def line(solid, pts, r=.02): return lambda p, q=[(x, front(solid, x, z) + .004, z) for x, z in pts]: tube(p, q, r) # drawn on the face
arc = lambda x, z, w=.11, h=.08: [(x - w, z - h * .5), (x - w * .72, z + h * .22), (x, z + h * .6), (x + w * .72, z + h * .22), (x + w, z - h * .5)] # a happy closed eye
class Horn: # a curved horn with grooves round it
    def __init__(o, pts, r, rings=(), tip=.018, deep=.17): o.c = np.array(spline(pts, 18)); o.n = len(o.c) - 1; o.r, o.rings, o.tip, o.deep = r, rings, tip, deep
    def size(o, t): return (o.r * (1 - t) ** .72 + o.tip) * (1 - sum(o.deep * np.exp(-((t - q) / .02) ** 2) for q in o.rings))
    def both(o, p):
        d = np.full(p.shape[:-1], 9.); T = np.zeros(d.shape)
        for i in range(o.n):
            a, b = o.c[i], o.c[i + 1]; ab = b - a; h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); t = (i + h) / o.n; e = ln(p - a - h[..., None] * ab) - o.size(t); k = e < d; d = np.where(k, e, d); T = np.where(k, t, T)
        return d, T
    def __call__(o, p): return o.both(p)[0]
    def along(o, p): return o.both(p)[1]
def horn_part(name, pts, r, lo, hi, base, tip, groove, rings=(.16, .34, .5, .64), group='body', vox=.03, mat=None, **k):
    H = Horn(pts, r, rings, **k); build(name, H, lo, hi, vox, lambda p, n: mix(flat(base)(p, n), rgb(tip), step(.45, 1, H.along(p))), mat or SKIN, group, paint=[(lambda p: np.min([np.abs(H.along(p) - q) - .013 for q in rings], 0) * r * 4, groove)] if rings else ())
def shag(solid, rows, down, T=.055, amp=.12, q=1.7, drop=.05, span=.6, about=2, amount=None, seed=3, wild=.25): # layers of soft pointed tufts: rows are (where the tufts start to end, how many)
    rng = np.random.default_rng(seed); R = [(e, c, rng.uniform(1 - wild, 1 + wild, c), rng.uniform(.75, 1.15, c), rng.uniform(-.12, .12, c), rng.uniform(0, 1)) for e, c in rows]
    def f(p):
        s = down(p); a = np.arctan2(p[..., 0], p[..., 1]) / (2 * math.pi); h = np.zeros(p.shape[:-1])
        for i, (e, c, A, B, sk, jit) in enumerate(R):
            t = a * c + .5 * (i % 2) + jit; k = np.floor(t); u = 2 * (t - k) - 1; j = k.astype(int) % c; v = np.clip(u + sk[j] * (1 - u * u), -1, 1); w = 1 - np.abs(v) ** q
            edge = e + amp * A[j] * w; r = np.clip((s - edge + span) / span, 0, 1); body = T * B[j] * r ** 1.3 * (.62 + .38 * (1 - v * v) + .1 * np.cos(v * 6)); o = body * np.sqrt(np.clip(1 - np.clip((s - edge + drop) / (2 * drop), 0, 1) ** 2.4, 0, 1)); h = np.where(o > h, o, h) if i == 0 else -su(-h, -o, .012)
        return (solid(p) - h * (1 if amount is None else amount(p))) * .7
    return f
polar = lambda zc=0: (lambda p: np.arctan2(np.hypot(p[..., 0], p[..., 1]), p[..., 2] - zc)) # 0 at the top of the head, pi underneath
class Mouth: # an open mouth that a shape key can close; teeth and tongue move with it
    def __init__(m, solid, z, w, h, curve=1., x=0, tuck=.3):
        m.x, m.z, m.w, m.h, m.curve, m.solid = x, z, w, h, curve, solid; m.y = front(solid, x, z); m.tuck = tuck
    def mid(m, x): return m.z + m.curve * (x - m.x) ** 2
    def cut(m, p): return ell(np.stack([p[..., 0], p[..., 1], p[..., 2] - m.mid(p[..., 0])], -1), (m.x, m.y - .02, 0), (m.w, m.tuck, m.h))
    def shut(m, p):
        x = np.clip(p[:, 0], m.x - m.w * 1.05, m.x + m.w * 1.05); z = m.mid(x); far = np.sqrt(((p[:, 0] - m.x) / (m.w * 1.03)) ** 2 + ((p[:, 2] - z) / (m.h * 1.2)) ** 2)
        k = (1 - step(.95, 1.8, far)) * step(m.y - .42, m.y - .2, p[:, 1]); q = p.copy(); q[:, 2] = z + (p[:, 2] - z) * (1 - .86 * k); return q
    def carve(m, d, p, k=.03): return ss(d, m.cut(p), k)
    def inside(m, lip=.012): return lambda p: np.maximum(m.solid(p) + lip, m.cut(p) - .05) # everything past the lips
    def dark(m, near='#6b1540', far='#2c0a22'): return lambda p, n: mix(flat(near)(p, n), rgb(far), step(.02, .2, m.y - p[:, 1] - .04))
    def paint(m, lip=.012, **k): return (m.inside(lip), m.dark(**k))
    def fit(m, ups=(), downs=(), tongue=True, out=False, back=.05, bone='#fff6e2', red='#ff6f8f'):
        edge = lambda x: m.h * math.sqrt(max(.05, 1 - ((x - m.x) / m.w) ** 2)); T = []
        for s, group in ((1, ups), (-1, downs)):
            for x, L, r in group: x += m.x; T.append(((x, front(m.solid, x, m.mid(x)) - back, m.mid(x) + s * (edge(x) + .02)), -s * (L + .02), r))
        if T: build('teeth', lambda p: np.min([cone(p, a, (a[0], a[1] + .012, a[2] + L), r, r * .38) for a, L, r in T], 0), (m.x - m.w - .1, m.y - .35, m.z - .3), (m.x + m.w + .1, m.y + .2, m.z + .35), .02, flat(bone), ('teeth', .25), shut=m.shut)
        if tongue: build('tongue', lambda p: ell(p, (m.x, m.y - .12, m.z - m.h * .72), (m.w * .66, .16, m.h * .5)) + .007 * np.exp(-((p[..., 0] - m.x) / .013) ** 2), (m.x - m.w, m.y - .4, m.z - m.h * 2), (m.x + m.w, m.y + .15, m.z + m.h), .022, flat(red), ('teeth', .25), shut=m.shut)
        if out is not False: # sticking out, with a groove down the middle
            x = m.x + out; z = m.z - m.h * .55; pts = [(x * .55, m.y - .2, z + .02), (x * .55, m.y - .02, z + .02), (x * .55, m.y + .06, z - .035), (x * .55, m.y + .075, z - .1), (x * .55, m.y + .07, z - .16)]
            build('lick', lambda p: tube(p * V(.55, 1, 1), pts, .046, .052) + .012 * np.exp(-((p[..., 0] - x) / .014) ** 2) * (p[..., 2] > z - .19), (x - .18, m.y - .32, z - .3), (x + .18, m.y + .25, z + .16), .02, flat(red), ('teeth', .25))
def pillow(solid, x, z, shape, up=.012, puff=.55, cap=.07, k=.012): # a puffy flat-backed shape stuck on the front
    return lambda p: np.where(p[..., 1] > 0, -su(-shape(p[..., 0] - x, p[..., 2] - z), -(solid(p) - up - puff * np.clip(-shape(p[..., 0] - x, p[..., 2] - z), 0, cap)), k) * .7, .3)
def spots(solid, places): # for paint: round spots, by direction from the middle and size
    C = [(toward(solid, (0, 0, 0), d), r) for d, r in places]; return lambda p: np.min([ball(p, c, r) for c, r in C], 0)
def dabs(places, zc=0): # round spots seen from the middle, so they stay round over fur
    D = [(unit(d), r) for d, r in places]; return lambda p: np.min([ln((lambda q: q / np.maximum(ln(q), 1e-6)[..., None])(p - V(0, 0, zc)) - d) * .6 - r for d, r in D], 0)
def on(solid, x, z, dy=0): return V(x, front(solid, x, z) + dy, z)
def fur(solid, rows, L=.13, r=.085, gap=.19, out=.05, tip=.022, skip=lambda x, y, z: False, k=.025, seed=3): # rings of tufts that hang down and overlap
    rng = np.random.default_rng(seed); T = []
    for i, z in enumerate(rows):
        R = toward(solid, (0, 0, z), (0, 1, 0)); n = max(5, round(2 * math.pi * abs(R[1]) / gap))
        for j in range(n):
            a = (j + (i % 2) / 2) * 2 * math.pi / n; u = V(math.sin(a), math.cos(a), 0); b = toward(solid, (0, 0, z), u)
            if skip(*b): continue
            q = rng.uniform(.85, 1.15); side = V(u[1], -u[0], 0) * rng.uniform(-.03, .03); T.append((b - u * r * .75 + V(0, 0, L * .35), b + u * out * q - V(0, 0, L * q) + side))
    def f(p):
        d = solid(p)
        for a, b in T: d = su(d, cone(p, a, b, r, tip), k)
        return d
    return f
def frame(u): u = unit(u); e = np.cross(u, (0, 1, 0) if abs(u[1]) < .9 else (1, 0, 0)); e /= np.linalg.norm(e); return u, e, np.cross(u, e)
def crystal(b, d, L, r, turn=0, tip=.42, k=.007, lean=.0): # a six-sided crystal with a pointed end, growing out of b
    u, e, f = frame(d); b = V(*b); S = [(math.cos(a), math.sin(a)) for a in np.arange(6) * math.pi / 3 + turn]; R = [r * (1 + lean * math.sin(i * 2.4 + turn)) for i in range(6)]; ca, sa = tip / math.hypot(1, tip), 1 / math.hypot(1, tip)
    def f_(p):
        q = p - b; t, x, y = q @ u, q @ e, q @ f; m = [x * c + y * s for c, s in S]; w = .72 + .28 * np.clip(t / (L * .6), 0, 1); return -smin([-(a - R_ * w) for a, R_ in zip(m, R)] + [-((t - L) * ca + a * sa) for a in m] + [t + .1], k) * .92
    return f_
def rock(c, r, seed=0, n=22, k=.012, rough=.13): # a boulder with flat faces and slightly worn edges
    rng = np.random.default_rng(seed); i = np.arange(n) + .5; z = 1 - 2 * i / n; a = math.pi * (1 + 5 ** .5) * i + seed; D = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1) + rng.normal(size=(n, 3)) * .16; D /= ln(D)[:, None]
    c, r = V(*c), V(*r); h = ln(D * r) * rng.uniform(1 - rough, 1.0, n); return lambda p: -smin([-((p - c) @ d - w) for d, w in zip(D, h)], k)
def streak(solid, dirs, r, c=(0, 0, 0), ends=(.25, .25)): # for paint: a stripe over the surface through these directions, thin at the ends
    q = [toward(solid, c, d) for d in spline(dirs, 7)]; n = len(q) - 1; w = lambda t: r * (1 - (1 - ends[0]) * (1 - min(1, t / .5)) ** 1.5 if t < .5 else 1 - (1 - ends[1]) * (1 - min(1, (1 - t) / .5)) ** 1.5)
    return lambda p: np.min([cone(p, q[i], q[i + 1], w(i / n), w((i + 1) / n)) for i in range(n)], 0)
def stitches(solid, pts, n=5, L=.045, r=.011, c='#3a2c60', name='stitch', group='body', mat=('toy', .5)): # a seam with little crossbars, on the front
    c_ = spline(pts, 12); q = [V(x, front(solid, x, z) + .003, z) for x, z in c_]; B = []
    for t in np.linspace(.08, .92, n): i = int(t * (len(q) - 2)); d = q[i + 1] - q[i]; d /= np.linalg.norm(d); a = V(-d[2], 0, d[0]) * L; o = q[i] + a; e = q[i] - a; B.append(((o[0], front(solid, o[0], o[2]) + .004, o[2]), (e[0], front(solid, e[0], e[2]) + .004, e[2])))
    build(name, lambda p: np.min([tube(p, q[::4], r)] + [cone(p, a, b, r * 1.15, r * 1.15) for a, b in B], 0), np.min(q, 0) - .09, np.max(q, 0) + .09, .014, flat(c), mat, group)
SOLE = -.465
def flatfoot(d, p, z=SOLE, k=.03): return -su(-d, p[..., 2] - z, k) # a flat sole
def arms(arm_c, hand_c=None, thick=.1, cuff=None, sleeve=None, wrist=-.27, rough=.42, extra=None, mat='skin'):
    for s, nm in ((1, 'R'), (-1, 'L')):
        arm('arm' + nm, s, flat(arm_c) if isinstance(arm_c, str) else arm_c, thick, rough=rough, mat=mat, paint=[(lambda p: p[:, 2] - wrist, hand_c)] if hand_c and hand_c != arm_c else ())
        if sleeve: # layered fur down to the wrist
            base = lambda p: cone(p, (0, 0, .02), (0, 0, -.21), thick * 1.12, thick * .98); build('sleeve' + nm, shag(base, [(-.02, 5), (.07, 5), (.16, 6)], lambda p: -p[..., 2], T=.045, amp=.075, span=.13, drop=.024, seed=5 + s, amount=lambda p: step(.12, .0, p[..., 2])), (-.3, -.3, -.42), (.3, .3, .22), .026, flat(sleeve), (mat, rough), 'arm' + nm)
        if cuff: build('cuff' + nm, lambda p: ring(p, (0, 0, -.265), thick * .82, .034), (-.2, -.2, -.33), (.2, .2, -.2), .022, flat(cuff), TOY, 'arm' + nm)
        if extra: extra(s, 'arm' + nm)
def legs(make):
    for s, nm in ((1, 'R'), (-1, 'L')): make(s, 'leg' + nm)
LB = ((-.36, -.36, -.52), (.36, .46, .4)) # room for a leg
def top(i): return f'top{i}'
def tops_at(at, d, length, k, sway=1, carry=False): return dict(at=at, dir=d, len=length, k=k, sway=sway, carry=carry) # sway: how much of the swing shows, less for a hat; carry: goes along with the hops of the happy emote
def eye(solid, x, z, r, open=.9, out=.55, tilt=0, dot=False, y=None): return dict(p=[x, (front(solid, x, z) if y is None else y) - r * (1 - out), z], r=r, open=open, tilt=tilt, dot=dot)
def finish(name, eyes, tops=(), lid='#888888', armat=(.5, 0), legat=(.24, -.54), hover=0, calm=False, wide=0, idle='jiggle', colours=('#888888', '#cccccc'), warm='#5a2a6a', pic=(.16, 1)):
    shade(warm=warm, eyes=eyes); dump(f'{HERE}/out/{name}'); keys(); tris = sum(len(q['q']) for q in PARTS); groups = list(dict.fromkeys(q['group'] for q in PARTS)); O = {g: join(g, g) for g in groups}; gl = lambda v: [round(float(v[0]), 3), round(float(v[2]), 3), round(-float(v[1]), 3)]
    json.dump(dict(eyes=[dict(at=gl(e['p']), r=e['r'], open=e['open'], tilt=e['tilt'], dot=e['dot']) for e in eyes], lid=lid, arm=list(armat), leg=list(legat), calm=calm, wide=wide, hover=hover, tops=[dict(at=gl(t['at']), dir=gl(t['dir']), len=t['len'], k=t['k'], **({'sway': t['sway']} if t['sway'] < 1 else {}), **({'carry': True} if t['carry'] else {})) for t in tops]), open(f'{HERE}/out/{name}.json', 'w'))
    for s, n in ((1, 'R'), (-1, 'L')):
        O['arm' + n].location = (s * armat[0], .02, armat[1]); O['arm' + n].rotation_euler = (math.radians(10), math.radians(-s * 46), 0)
        if 'leg' + n in O: O['leg' + n].location = (s * legat[0], 0, legat[1])
    for i, t in enumerate(tops): o = O[f'top{i}']; o.location = t['at']; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(t['dir']).normalized())
    def lidded(e):
        x, y, z = e['p']; r = e['r']
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1.07 * r); o = bpy.context.object; me = o.data; import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < -1e-4], context='VERTS'); b.to_mesh(me); b.free(); bpy.ops.object.shade_smooth()
        o.location = (x, y, z); o.rotation_euler = (e['open'], e['tilt'], 0); m = bpy.data.materials.new('lid'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*rgb(lid), 1); o.data.materials.append(m)
    for e in eyes:
        if not e['dot']: lidded(e)
    sc = bpy.context.scene; sc.render.film_transparent = True; ey = [(*e['p'], e['r']) for e in eyes if not e['dot']]
    for e in eyes:
        if e['dot']:
            x, y, z = e['p']; r = e['r']
            for c, k, col in (((x, y, z), (.82, .5, 1), '#23102b'), ((x + r * .28, y + r * .42, z + r * .36), (.24, .16, .26), '#ffffff')): bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=c); o = bpy.context.object; o.scale = [r * q for q in k]; bpy.ops.object.shade_smooth(); m = bpy.data.materials.new('d'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*rgb(col), 1); o.data.materials.append(m)
    stage(f'{HERE}/out/{name}_', [((1.7, 5.2, .9), (0, 0, -.03)), ((-2.6, -4.7, 1.6), (0, 0, 0))], ey, int(os.environ.get("PX", 600)))
    cam = sc.camera; cam.data.lens = 96; sc.render.resolution_x = sc.render.resolution_y = 256; cam.location = Vector((1.3, 4.6, .59)) * pic[1] + Vector((0, 0, pic[0])); cam.rotation_euler = (Vector((0, 0, pic[0])) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.image_settings.file_format = 'WEBP'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = f'{HERE}/out/{name}_icon.webp'; bpy.ops.render.render(write_still=True)
    print('PROBE', name, tris, 'triangles', {q: 0 for q in groups}.keys())
