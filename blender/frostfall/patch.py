"""Patch the patchwork panda, after ../patch.py: sewn together from what was left over. The same monster, modelled finer: thick felt with seams and puckers, twisted yarn, a real button, and stuffing that comes out where he has burst.
blender -b --factory-startup -P blender/frostfall/patch.py -- <folder for pictures> [views]     QUICK=1.5 GAME=1 writes the parts for the game instead of pictures (then ../light.mjs with .0021 and .007, and gltfpack as in ../pack.sh)
Sizes are the old ones / .7 and turned round, so he is as big as the others in the studio. The torso's own middle is at (0, 0, 0). ONLY=Ear,Button builds just the parts whose names start so."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OUT = args[0] if args else 'out'; VIEWS = args[1].split(',') if len(args) > 1 else ['hero']
bpy.ops.wm.read_factory_settings(use_empty=True)
ONLY = [n for n in os.environ.get('ONLY', '').split(',') if n]
make = sculpt
def sculpt(name, *a, **k): return make(name, *a, **k) if not ONLY or name.startswith(tuple(ONLY)) else None

# ---- a few more shapes
tri = lambda t: np.abs((t % 1) * 2 - 1)
bell = lambda d, w: np.exp(-(d / w) ** 2)  # 1 where d is 0, fading out over w
def every(k, *ds):                         # inside all of them
    d = ds[0]
    for e in ds[1:]: d = si(d, e, k)
    return d
def some(k, *ds):                          # inside any of them
    d = ds[0]
    for e in ds[1:]: d = su(d, e, k)
    return d
def poly(u, v, pts):                       # distance to a flat outline
    P = np.array(pts, float); d = np.full(u.shape, 1e9); s = np.ones(u.shape)
    for i in range(len(P)):
        a, b = P[i], P[i - 1]; e = b - a; wu, wv = u - a[0], v - a[1]; h = np.clip((wu * e[0] + wv * e[1]) / (e @ e), 0, 1); d = np.minimum(d, (wu - e[0] * h) ** 2 + (wv - e[1] * h) ** 2)
        c1, c2, c3 = v >= a[1], v < b[1], e[0] * wv > e[1] * wu; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)
def trace(u, v, pts, n=8):                 # how far from a flat curve, and 0..1 along it
    c = spline(pts, n); q = np.stack([u, v], -1); d = np.full(u.shape, 9.); t = np.zeros(u.shape)
    for i in range(len(c) - 1): ab = c[i + 1] - c[i]; h = np.clip(((q - c[i]) @ ab) / (ab @ ab), 0, 1); e = ln(q - c[i] - h[..., None] * ab); m = e < d; d = np.where(m, e, d); t = np.where(m, (i + h) / (len(c) - 1), t)
    return d, t
def lines(u, v, L):                        # soft creases drawn on a surface: (points, width, depth), fading at both ends
    out = np.zeros(u.shape); q = np.stack([u, v], -1)
    for pts, w, amp in L:
        c = spline(pts, 5); k = ((q > c.min(0) - 3 * w) & (q < c.max(0) + 3 * w)).all(-1)
        if k.any(): d, t = trace(u[k], v[k], pts, 5); out[k] += amp * bell(d, w) * np.sin(np.pi * np.clip(.06 + .88 * t, 0, 1)) ** .7
    return out
def pricks(p, P, w=.020):                  # where the needle went in
    out = np.zeros(p.shape[:-1])
    for q in P:
        k = (np.abs(p - q) < 3 * w).all(-1)
        if k.any(): out[k] = np.maximum(out[k], np.exp(-((p[k] - q) ** 2).sum(-1) / (w * w)))
    return out
def unit(*v): v = V(*v); return v / np.linalg.norm(v)
def normal(f, q): n = grad(f, V(*q)[None], .008)[0]; return n / np.linalg.norm(n)
def turn(p): return np.arctan2(-p[..., 0], -p[..., 1])            # the way round him: 0 is straight ahead
def spot(f, x, z, back=False):             # a point on the front or the back, and the way it faces
    s = V(1, -1 if back else 1, 1); q = onto(lambda p: f(p * s), x, z) * s; return q, normal(f, q)
class Yarn:                                # three strands twisted together, along any number of curves
    def __init__(s, curves, r, n=5, deep=.2):
        s.r, s.deep, s.C = r, deep, []
        for pts in curves:
            c = spline(pts, n); L = np.concatenate([[0], np.cumsum(ln(np.diff(c, axis=0)))]); T = np.gradient(c, axis=0); T /= ln(T)[:, None]; a = np.cross(T[0], unit(.3, .5, .2)); A = []
            for t in T: a = a - t * (a @ t); a = a / np.linalg.norm(a); A.append(a)
            s.C.append((c, L, np.array(A), np.cross(T, np.array(A))))
        q = np.concatenate([c for c, *_ in s.C]); s.lo, s.hi = q.min(0) - 2.2 * r, q.max(0) + 2.2 * r
    def both(s, p):                        # distance, and how deep between the strands
        D = np.full(p.shape[:-1], 9.); G = np.zeros(D.shape)
        for c, L, A, B in s.C:
            k = ((p > c.min(0) - .10) & (p < c.max(0) + .10)).all(-1)
            if not k.any(): continue
            q = p[k]; d = np.full(len(q), 9.); l = np.zeros(len(q)); j = np.zeros(len(q), int)
            for i in range(len(c) - 1): ab = c[i + 1] - c[i]; h = np.clip(((q - c[i]) @ ab) / (ab @ ab), 0, 1); e = ln(q - c[i] - h[:, None] * ab); m = e < d; d = np.where(m, e, d); l = np.where(m, L[i] + h * (L[i + 1] - L[i]), l); j = np.where(m, np.where(h > .5, i + 1, i), j)
            o = q - c[j]; w = np.abs(np.cos(1.5 * np.arctan2((o * B[j]).sum(-1), (o * A[j]).sum(-1)) + l * .85 / s.r)); e = d - s.r * (1 + s.deep * (w - .7)); m = e < D[k]; D[k] = np.where(m, e, D[k]); G[k] = np.where(m, 1 - w, G[k])
        return D, G
    def __call__(s, p): return s.both(p)[0] * .9
def sew(name, curves, r, mat, parent, vox=None, deep=.2): y = Yarn(curves, r, deep=deep); return sculpt(name, y, y.lo, y.hi, vox or r * .25, mat.m, parent=parent, dip=lambda p: y.both(p)[1])
def over(f, q, m, a, L, up=.014, r=.016, sink=.016):              # one stitch across q, lying on the surface f, which faces m there; a is the way it goes
    def at(k): o = q + a * L * k; d = f(o[None] + 0.)[0]; return o - m * d
    return [at(1.10) - m * sink, at(.86) + m * r * .75, q + m * (up + r * .4), at(-.86) + m * r * .75, at(-1.10) - m * sink]
def crossbars(f, pts, ts, L, up=.012, r=.016, back=False):        # stitches across a line drawn on the front or the back
    c = spline(pts, 12); out = []
    for j, t in enumerate(ts):
        i = int(t * (len(c) - 2)); q, m = spot(f, *c[i], back); d = spot(f, *c[i + 1], back)[0] - q; d /= np.linalg.norm(d); a = np.cross(m, d) + d * .16 * (-1) ** j; out.append(over(f, q, m, a / np.linalg.norm(a), L * (1 + .10 * (-1) ** (j // 2 + j)), up, r))
    return out
def rim(shape, inset, n, off=0.):          # n points evenly round a flat outline, a little inside it, with the way out
    a = np.linspace(0, 2 * np.pi, 721); r = np.linspace(.01, .4, 1600); q = []
    for t in a: d = shape(r * math.sin(t), r * math.cos(t)) + inset; i = np.argmax(d > 0); q.append((r[i] * math.sin(t), r[i] * math.cos(t)))
    q = np.array(q); L = np.concatenate([[0], np.cumsum(ln(np.diff(q, axis=0)))]); t = (np.arange(n) + off) / n * L[-1]; at = lambda t: np.stack([np.interp(t % L[-1], L, q[:, k]) for k in (0, 1)], -1); d = at(t + .012) - at(t - .012); d /= ln(d)[:, None]; return at(t), d, np.stack([-d[:, 1], d[:, 0]], -1)
def fluff(p, B, k=.022):                   # cotton wool: little clouds
    d = None
    for c, r in B: e = ball(p, c, r); d = e if d is None else su(d, e, k)
    return (d - .021 * curls(p) - .0025 * lumps(p, .034, 5)) * .7
curls = lambda p: np.minimum(np.abs(lumps(p, .125, 3)) * 1.6, 1) ** .6   # round puffs with creases between them

# ---- what he is made of
CREAM, SHADE, PURPLE, DARK, PINK, LILAC, YELLOW = '#fbeedd', '#e0c6ac', '#8a4fd6', '#5f2fa6', '#ff4d8d', '#d99cf0', '#ffb21f'
def felt(name, colour, deep, light, low=True):
    m = cloth(name, colour, deep, light, .92, 300, .10); m.bump(m.noise(120, 3), .22, .004)
    if low: m.over(deep, m.ramp(m.mark('low'), 0, 1, 0, .6))
    return m
BODY = felt('Cream felt', CREAM, SHADE, '#fff8ee'); BODY.over('#b98f7c', BODY.ramp(BODY.mark('seam'), .25, 1, 0, .75))
PLUM = felt('Purple felt', PURPLE, DARK, '#a874ea'); PLUM.over(LILAC, PLUM.ramp(PLUM.mark('pad'), .4, .6)); PLUM.over('#4a2188', PLUM.ramp(PLUM.mark('seam'), .25, 1, 0, .8))
EARS = {}
for s, c, d in ((1, PINK, '#d42a70'), (-1, LILAC, '#b06ad2')): m = EARS[s] = felt('Ear felt ' + 'LR'[s > 0], PURPLE, DARK, '#a874ea'); m.over(c, m.ramp(m.mark('inner'), .4, .6)); m.over(d, m.ramp(m.mark('deep'), 0, 1, 0, .6)); m.over('#4a2188', m.ramp(m.mark('seam'), .25, 1, 0, .8))
CUFF = felt('Cuff felt', '#a572ea', '#7340c0', '#c7a2f6'); HEART = felt('Heart felt', PINK, '#d42a70', '#ff8cb6')
BLUE = felt('Blue felt', '#59c7e8', '#2f9cc8', '#a4e8f8'); BLUE.over('#f2fdff', BLUE.ramp(BLUE.mark('print'), .4, .6)); STRIPED = felt('Striped felt', PURPLE, DARK, '#a874ea'); STRIPED.over('#b98af2', STRIPED.ramp(STRIPED.mark('print'), .4, .6))
def yarn(name, colour, deep): m = Look(name, colour, .62, .05, .08, sheen=.35); m.over(deep, m.ramp(m.mark('dip'), .35, .95, 0, .85)); m.bump(m.noise(90, 3), .2, .003); return m
BROWN = yarn('Brown yarn', '#7a5a5a', '#432c30'); GOLD = yarn('Yellow yarn', YELLOW, '#c9720c'); WHITE = yarn('White yarn', '#ffffff', '#b9b2d2'); INK = yarn('Dark yarn', '#4a3040', '#22121c'); VIOLET = yarn('Purple yarn', '#5f2fa6', '#371466'); ROSE = yarn('Pink yarn', '#ffd3e4', '#ee7fab'); FACE = yarn('Face yarn', '#3a2430', '#190b13')
COTTON = Look('Stuffing', '#ffffff', .95, 0, .3, (.9, .85, 1), sheen=.4, size=.05); COTTON.over('#dccbd8', COTTON.ramp(COTTON.mark('dip'), .2, 1, 0, .8))
BUTTON = Look('Button', '#7a3fd0', .2, .8, .12, (.7, .3, 1), size=.04); BUTTON.over('#9c62ea', BUTTON.ramp(BUTTON.mark('rim'), .2, 1, 0, .8)); BUTTON.over('#4d2196', BUTTON.ramp(BUTTON.mark('dip'), .15, .9, 0, .9)); BUTTON.over('#2a0f5a', BUTTON.ramp(BUTTON.mark('hole'), .3, .7))
NOSE = Look('Nose', '#3a2430', .2, .8); NOSE.over('#1c0d16', NOSE.ramp(NOSE.mark('dip'), .2, 1)); EYE = Look('Eye bead', '#23102b', .08, 1.); GLINT = Look('Eye glint', '#ffffff', .1, .5); GLINT.set('Emission Color', (1, 1, 1, 1)); GLINT.set('Emission Strength', .7)
LABEL = Look('Label', '#ffd24a', .7, 0, .1, sheen=.2); LABEL.over(PINK, LABEL.ramp(LABEL.mark('print'), .4, .6)); LABEL.over('#d98f1c', LABEL.ramp(LABEL.mark('dip'), .2, 1, 0, .7))

ground = joint('Patch'); MID = 1.4357; root = joint('Torso', (0, 0, MID), parent=ground)   # everything but the legs hangs on the torso
def limb(name, at, out, fwd, parent):      # arms and legs are built hanging straight down with +y ahead, the way the game wants them, and posed here
    o = joint(name, parent=parent); o.matrix_local = Matrix.Translation(at) @ Matrix.Rotation(math.pi, 4, 'Z') @ Euler((rad(fwd), rad(out), 0)).to_matrix().to_4x4(); return o

# ---- body and head are one stuffed bag: two halves, sewn together down the middle
def bag(p): return su(ell(p, (0, 0, -.357), (.80, .743, .643)), ell(p, (0, -.0143, .314), (.729, .686, .586)), .214)
def plain(p): return su(bag(p), ell(p, (0, -.543, .143), (.243, .214, .179)), .1)
def low(p): return step(-.07, -1., p[..., 2])
RIP = [(.029, -.092), (-.029, -.286), (.050, -.486), (.170, -.714)]; SCAR1 = [(-.071, .600), (-.143, .714), (-.171, .80)]; SCAR2 = [(.086, .714), (.20, .657), (.343, .643)]
BX, BZ, BR = -.307, .350, .221; EX, EZ, ER = .293, .350, .1214; (Bq, Bn), (Eq, En) = spot(plain, BX, BZ), spot(plain, EX, EZ)
FOLDS = [([(.99, -.33), (.82, -.41), (.63, -.42)], .034, .014), ([(1.02, -.47), (.85, -.56), (.66, -.59)], .034, .012), ([(.98, .00), (.82, .035), (.66, .01)], .030, .011), ([(.60, -.80), (.42, -.75), (.26, -.79)], .032, .011),   # drawn in where the arms and legs are sewn on
    ([(-.99, -.35), (-.83, -.44), (-.60, -.46)], .034, .014), ([(-1.02, -.50), (-.84, -.61), (-.68, -.62)], .034, .011), ([(-.98, -.02), (-.80, .02), (-.64, -.02)], .030, .012), ([(-.58, -.78), (-.40, -.74), (-.22, -.80)], .032, .011), ([(-.55, -.17), (-.40, -.19), (-.27, -.16)], .030, .008),
    ([(1.32, -.34), (1.50, -.42), (1.68, -.40)], .034, .012), ([(-1.32, -.02), (-1.52, .03), (-1.72, .00)], .034, .011), ([(-1.34, -.52), (-1.55, -.60), (-1.76, -.58)], .034, .012), ([(1.34, .02), (1.52, .05), (1.66, .02)], .032, .010)]
def middle(p):                             # the seam between the halves: how near, and where there is one
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; return np.abs(x - .015 * np.sin(z * 6.3)), np.maximum.reduce([step(-.05, .15, y), step(.40, .52, z), step(-.80, -.90, z)])
def gap(p):                                # the seam on his tummy: how far from it, how far along, and how wide open it is
    d, t = trace(p[..., 0], p[..., 2], RIP); return d, t, .056 * step(.48, .66, t) * step(1.0, .90, t)
def calm(p):                               # the cloth, before any needle went in
    F = p[..., 1] < 0; x, z = p[..., 0], p[..., 2]; d = plain(p); m, on = middle(p); d = d + on * (.022 * bell(m, .011) - .013 * bell(m - .046, .034))
    g, t, w = gap(p); d = d + F * (.018 * bell(g, .012) * (w < .004) - .015 * bell(np.maximum(g - w, 0) - .036, .034) * step(-.02, .06, t))
    d = d + F * (lines(x, z, [(SCAR1, .014, .017), (SCAR2, .014, .017)]) - lines(x, z, [(SCAR1, .050, .008), (SCAR2, .050, .008)]))
    q = p - Bq; h = q @ Bn; r = np.sqrt(np.maximum((q * q).sum(-1) - h * h, 0)); b = np.arctan2(q[..., 0], q[..., 2]); near = F * (np.abs(h) < .25)
    d = d + near * (.030 * step(BR, .10, r) - .018 * bell(r - BR - .030, .034) + .0055 * np.cos(b * 11 + 2 * np.sin(b * 2)) * bell(r - BR - .055, .040))   # pushed in under the button, and puckered round it
    d = d + F * .016 * bell(np.hypot((x - EX) / .82, z - EZ), .085) - F * (.012 * (bell(np.hypot(x - .215, z - .115), .085) + bell(np.hypot(x + .185, z - .085), .075)))   # the bead sits in a dip; cheeks
    return d + lines(-turn(p) * .72, z, FOLDS) + .0070 * lumps(p, .46, 1) + .0011 * lumps(p, .085, 2)
SEWN = crossbars(calm, RIP, (.07, .23, .39, .555, .885), .062, .014, .0175); SEWN[4] = crossbars(calm, RIP, (.885,), .072, .014, .0175)[0]; SEWN[3][2] += V(0, -.014, 0); SEWN[4] = [q + V(0, -h, 0) for q, h in zip(SEWN[4], (0, .012, .052, .012, 0))]   # the last one is stretched over the stuffing
SEWN1 = crossbars(calm, SCAR1, (.10, .90), .058, .010, .0175); SEWN2 = crossbars(calm, SCAR2, (.10, .50, .90), .050, .010, .0165)
SPINE = [(.0, .74), (.008, .45), (-.013, .20), (-.013, -.05), (.0, -.28)]; SEWN3 = crossbars(calm, SPINE, np.linspace(.05, .97, 9), .043, .008, .0125, True)
snap = crossbars(calm, RIP, (.725,), .060, .014, .0175)[0]   # and one that has snapped
SNAP = [[snap[0], snap[1], snap[1] + V(-.020, -.040, .012), snap[1] + V(-.014, -.062, -.034), snap[1] + V(-.030, -.058, -.075)], [snap[4], snap[3], snap[3] + V(.018, -.038, .020), snap[3] + V(.034, -.052, .012), snap[3] + V(.030, -.048, -.030)]]
if SNAP[0][0][0] > SNAP[1][0][0]: SNAP = [[snap[4], snap[3], snap[3] + V(-.020, -.040, .012), snap[3] + V(-.014, -.062, -.034), snap[3] + V(-.030, -.058, -.075)], [snap[0], snap[1], snap[1] + V(.018, -.038, .020), snap[1] + V(.034, -.052, .012), snap[1] + V(.030, -.048, -.030)]]
# patches: a heart in front, two on the back
heart = lambda u, v: su(np.min([np.hypot(u - s * .0743, v - .0429) - .0886 for s in (-1, 1)], 0), poly(u, v, [(-.1486, .0114), (0, .0714), (.1486, .0114), (0, -.1686)]), .0286)
scrap = lambda u, v: poly(u, v, [(-.171, .129), (.029, .164), (.186, .086), (.143, -.129), (-.043, -.157), (-.186, -.071)]) - .017
PATCHES = [('Heart', .307, -.443, heart, False), ('Blue patch', .272, -.357, scrap, True), ('Purple patch', -.325, .214, lambda u, v: scrap(-u, v), True)]
def whip(x, z, shape, back, n, a, b, up, r):   # stitches over the edge of a patch
    out = []; P, _, N = rim(shape, .0, n); out_ = lambda p: calm(p) - .024 * step(.004, -.010, shape(p[..., 0] - x, p[..., 2] - z)) * ((p[..., 1] > 0) == back)
    for i, (q, o) in enumerate(zip(P, N)): c = (q[0] + x, q[1] + z); S = [spot(out_, *(np.array(c) + o * k), back) for k in (-a - .008, -a * .7, 0, b * .7, b + .008)]; m = S[2][1]; out.append([S[0][0] - m * .012, S[1][0] + m * r * .8, S[2][0] + m * (r * .8 + up), S[3][0] + m * r * .8, S[4][0] - m * .014])
    return out
W1, W2 = whip(*PATCHES[1][1:], 12, .040, .040, .004, .0135), whip(*PATCHES[2][1:], 12, .040, .040, .004, .0135)
HOLES = [q for S in SEWN + SEWN1 + SEWN2 + SEWN3 for q in (S[0], S[4])] + [snap[0], snap[4]] + [S[4] for S in W1 + W2]
def hide(p):
    F = p[..., 1] < 0; d = calm(p) + .017 * pricks(p, HOLES, .021); g, t, w = gap(p); g = np.where(F, g, 9.); d = d - .010 * bell(np.maximum(g - w, 0), .022) * (w > .008); return ss(d, every(.012, g - w - .003 * np.sin(t * 60), -(d + .10)) + 9. * (w < .006), .014)
def seam(p): m, on = middle(p); g, t, w = gap(p); F = p[..., 1] < 0; return np.maximum.reduce([on * bell(m, .008), F * bell(g, .010) * (w < .008) * step(-.0, .02, t), F * np.clip(lines(p[..., 0], p[..., 2], [(SCAR1, .009, 1.), (SCAR2, .009, 1.)]), 0, 1), .8 * pricks(p, HOLES, .012), .9 * step(-.012, -.04, plain(p)) * (g < w + .03) * F])
sculpt('Body felt', hide, (-.92, -.90, -1.08), (.92, .88, 1.0), .0065, BODY.m, parent=root, low=low, dip=lambda p: np.clip(lines(-turn(p) * .72, p[..., 2], FOLDS) / .022, 0, .7), worn=lambda p: .7 * step(.62, .95, p[..., 2]), seam=seam)
c = spline(RIP, 10); rng = np.random.default_rng(5); B = []
for t in np.linspace(.60, .955, 8): x, z = c[int(t * (len(c) - 1))]; q, m = spot(plain, x + rng.uniform(-.010, .010), z); k = math.sin((t - .55) / .43 * math.pi); B += [(q + V(e * .030 * k, 0, 0) - m * (.030 - .030 * k * rng.uniform(.6, 1.2)), .034 + .018 * k * rng.uniform(.6, 1.2)) for e in (-1, 1)]
TUFT = B; A = np.array([q for q, _ in B]); sculpt('Fluff tummy', lambda p: fluff(p, TUFT), A.min(0) - .09, A.max(0) + .09, .0045, COTTON.m, parent=root, dip=lambda p: 1 - step(.15, .75, curls(p)))
q0 = [spot(calm, *a) for a in spline(RIP, 12)[:int(.56 * 36)][::4]]; sew('Yarn tummy', SEWN + [[q + m * .004 for q, m in q0]], .0175, BROWN, root, .0042); sew('Yarn snapped', SNAP, .0160, BROWN, root, .0040)
for i, (S, L, r, y) in enumerate(((SEWN1, SCAR1, .0175, VIOLET), (SEWN2, SCAR2, .0165, BROWN))): sew(f'Yarn brow {i}', S + [[q + m * .003 for q, m in [spot(calm, *a) for a in spline(L, 3)]]], r, y, root)
sew('Yarn spine', SEWN3, .0125, BROWN, root, .0038)

# ---- the patches
def piece(x, z, shape, back, thick, puff):
    def f(p):
        o = shape(p[..., 0] - x, p[..., 2] - z); h = calm(p); up = thick + puff * np.clip(-o, 0, .055) + .0022 * lumps(p, .15, 4) - .008 * bell(o + .026, .012); return np.where((p[..., 1] > 0) == back, every(.014, o - .004 * np.sin(np.arctan2(p[..., 0] - x, p[..., 2] - z) * 9), h - up, -(h + .03)), .3) * .75
    return f
for nm, x, z, shape, back in PATCHES:
    mat = {'H': HEART, 'B': BLUE, 'P': STRIPED}[nm[0]]; y = spot(plain, x, z, back)[0][1]; f = piece(x, z, shape, back, .020, .42 if nm == 'Heart' else .16)
    mark = dict(print=(lambda p: step(.021, .016, np.hypot(((p[..., 0] + .045 * (np.floor(p[..., 2] / .078) % 2)) % .090) - .045, (p[..., 2] % .078) - .039))) if nm[0] == 'B' else (lambda p: step(.40, .56, tri((p[..., 0] * .8 + p[..., 2] * .6) / .074)))) if back else {}
    sculpt(nm, f, (x - .24, min(y, y + .10 * (-1 if not back else -1.6)) - (.0 if back else .08), z - .24), (x + .24, max(y, y + .10) + (.06 if back else .10), z + .24), .0036 if back else .0050, mat.m, parent=root, dip=lambda p: .8 * bell(shape(p[..., 0] - x, p[..., 2] - z) + .026, .010), low=lambda p: .5 * step(.02, -.17, p[..., 2] - z), **mark)
f = piece(*PATCHES[0][1:4], False, .020, .42); P, D, _ = rim(heart, .026, 17, .5); R = []   # a running stitch round the heart
for q, d in zip(P, D): S = [spot(f, .307 + q[0] + d[0] * k, -.443 + q[1] + d[1] * k) for k in (-.019, -.012, 0, .012, .019)]; R.append([o + m * h for (o, m), h in zip(S, (-.010, .003, .007, .003, -.010))])
sew('Yarn heart', R, .0092, ROSE, root, .0032, .12); sew('Yarn blue', W1, .0135, WHITE, root, .0038); sew('Yarn purple', W2, .0135, GOLD, root, .0038)

# ---- the face: a button sewn on with a cross, a bead, a shiny nose and a smile
bu = Bn; be = unit(*np.cross(bu, (0, 0, 1))); bf = np.cross(be, bu); Bc = Bq + bu * .034; HB = [(a * .054, b * .054) for a in (-1, 1) for b in (-1, 1)]
flat_ = lambda p: (lambda q: (q @ bu, q @ be, q @ bf))(p - Bc)
def button(p):
    h, x, y = flat_(p); r = np.hypot(x, y); d = every(.026, r - BR, np.abs(h) - .036); d = su(d, np.hypot(r - .184, h - .036) - .035, .018); d = d + (h > 0) * (.012 * bell(r - .140, .012) + .010 * step(.12, .02, r))
    for a, b in HB: d = ss(d, np.hypot(x - a, y - b) - .0235 + .1 * np.minimum(np.abs(h) - .05, 0), .014)
    return d * .85
sculpt('Button', button, Bc - .29, Bc + .29, .0042, BUTTON.m, parent=root, dip=lambda p: (lambda h, x, y: (h > 0) * bell(np.hypot(x, y) - .141, .013))(*flat_(p)), rim=lambda p: (lambda h, x, y: (h > .03) * bell(np.hypot(x, y) - .184, .022))(*flat_(p)), hole=lambda p: (lambda h, x, y: np.max([step(.026, .021, np.hypot(x - a, y - b)) for a, b in HB], 0) * step(.040, .024, h))(*flat_(p)))
X = []
for j, (a, b) in enumerate(((1, 1), (1, -1))):
    w = unit(a, b); n = V(-w[1], w[0]); lift = .030 * j
    for k in (-1, 1): X.append([Bc + be * u + bf * v + bu * h for u, v, h in [(*(w * t + n * k * o), h) for t, o, h in ((-.080, .008, -.030), (-.078, .011, .022), (-.050, .0150, .050 + lift * .5), (0, .0165, .054 + lift), (.050, .0150, .050 + lift * .5), (.078, .011, .022), (.080, .008, -.030))]])
sew('Yarn button', X, .0168, GOLD, root, .0038)
c = Eq + V(0, .22 * ER, 0); EYEAT = c; sculpt('Eye', lambda p: ell(p, c, (.82 * ER, .5 * ER, ER)), c - .16, c + .16, .0045, EYE.m, parent=root); g = c + V(-.20, -.445, .34) * ER; sculpt('Glint', lambda p: ell(p, g, (.23 * ER, .09 * ER, .26 * ER)), g - .06, g + .06, .003, GLINT.m, parent=root)
NY = onto(plain, 0, .236)[1] - .020
def nose(p): x, z = np.abs(p[..., 0]), p[..., 2]; d = some(.032, ell(p, (0, NY, .240), (.088, .060, .052)), ell(p, (0, NY, .206), (.038, .046, .043))); return d + (p[..., 1] < NY) * .012 * bell(np.hypot((x - .036) / 1.3, z - .218 - .2 * (x - .036)), .011)
sculpt('Nose', nose, (-.13, NY - .10, .12), (.13, NY + .10, .33), .0040, NOSE.m, parent=root, dip=lambda p: (p[..., 1] < NY) * bell(np.hypot((np.abs(p[..., 0]) - .036) / 1.3, p[..., 2] - .218), .012))
smile = [[(0, .178), (0, .155), (0, .124)]] + [[(0, .127), (s * .045, .090), (s * .108, .089), (s * .152, .130)] for s in (-1, 1)]; sew('Yarn smile', [[q + m * .006 for q, m in [spot(calm, *a) for a in spline(L, 3)]] for L in smile], .0160, FACE, root, .0036, .16)

# ---- ears: one whole, the other torn and mended
def ear(s):
    C = V(s * .571, .043, .80); A, B_ = C + V(-.190, 0, .292), C + V(-.108, 0, .135); k = V(1, .3, 1); inner = lambda p: ell(p, C + V(0, -.157, 0), (.200, .136, .200)); notch = lambda p: cone(p * k, A * k, B_ * k, .082, .014) + .004 * np.sin(p[..., 2] * 70 + p[..., 0] * 30)
    def whole(p):
        e = p - C; y = e[..., 1] - .012; out = step(.20, .26, np.hypot(e[..., 0], e[..., 2])); d = ss(ell(p, C, (.300, .171, .300)), ell(p, C + V(0, -.157, 0), (.186, .107, .186)), .043); i = inner(p) * (p[..., 1] < C[1]) + .3 * (p[..., 1] >= C[1])
        return d + out * (.013 * bell(y, .010) - .010 * bell(np.abs(y) - .036, .026)) - .009 * step(.008, -.010, i) + .007 * bell(i - .010, .010) + .005 * lumps(p, .24, 6 + s) + .0010 * lumps(p, .08, 2)
    def f(p): d = whole(p); return d if s > 0 else ss(d - .010 * bell(notch(p), .022), notch(p), .016)
    sculpt('Ear ' + 'LR'[s > 0], f, C - .37, C + .37, .0056, EARS[s].m, parent=root, inner=lambda p: (inner(p) < 0) * (p[..., 1] < C[1]) * 1., deep=lambda p: step(-.03, -.17, p[..., 2] - C[2]) * (inner(p) < 0) * (p[..., 1] < C[1]), low=lambda p: step(.05, -.22, p[..., 2] - C[2]) * .8, seam=lambda p: step(.20, .26, np.hypot(p[..., 0] - C[0], p[..., 2] - C[2])) * bell(p[..., 1] - C[1] - .012, .008) + .7 * (p[..., 1] < C[1]) * bell(inner(p) - .010, .008))
    S = []
    for a in np.arange(-10, 191, 20) if s > 0 else [a for a in np.arange(-10, 191, 20) if not 108 < a < 152]:
        a = rad(a if s > 0 else 180 - (180 - a)); d = V(math.cos(a), math.sin(a)); T = [spot(whole, C[0] + d[0] * r, C[2] + d[1] * r) for r in (.158, .168, .187, .206, .216)]; S.append([q + m * h for (q, m), h in zip(T, (-.010, .006, .010, .006, -.010))])
    sew('Yarn ear ' + 'LR'[s > 0], S, .0098, VIOLET if s > 0 else WHITE, root, .0034, .14)
    if s < 0:
        d = unit(*(A - B_)); n = V(-d[2], 0, d[0]); S = []
        for t, w in ((.018, .052), (.072, .074)): q = B_ + d * t; T = [spot(whole, *(q + n * w * k)[[0, 2]]) for k in (-1.1, -.82, .82, 1.1)]; m = T[1][1]; S.append([T[0][0] - m * .012, T[1][0] + m * .012, (T[1][0] + T[2][0]) / 2 + m * .016, T[2][0] + T[2][1] * .012, T[3][0] - T[3][1] * .012])
        sew('Yarn torn ear', S, .0150, GOLD, root, .0040); B = [(B_ + d * t + V(x, y, 0), r) for t, x, y, r in ((.000, 0, -.01, .032), (.040, .010, .010, .036), (.075, -.020, -.030, .036), (.085, .020, .030, .036), (.060, .0, .050, .032), (.118, -.018, .010, .036), (.124, .024, -.012, .034), (.150, .002, .004, .030))]
        A_ = np.array([q for q, _ in B]); sculpt('Fluff ear', lambda p: fluff(p, B), A_.min(0) - .07, A_.max(0) + .07, .0045, COTTON.m, parent=root, dip=lambda p: 1 - step(.15, .75, curls(p)))
for s in (1, -1): ear(s)

# ---- the label of the shop he came from
q, m = outward(plain, (0, 0, -.46), (.92, -.30, -.10)); lu = unit(*(V(0, 0, 1) - m * m[2])); lv = np.cross(m, lu); Lc = q + m * .045
def label(p): d = p - Lc; a, b, c = d @ m, d @ lu, d @ lv; c = c + .010 * np.sin(a * 32) + .10 * a * a; return every(.007, box2(a, b, .078, .060, .010), np.abs(np.abs(c) - .0075) - .0058 + .0040 * step(.06, .075, a)) * .8
sculpt('Label', label, Lc - .13, Lc + .13, .0032, LABEL.m, parent=root, print=lambda p: (lambda d: step(.004, -.002, heart(-(d @ lv) * 0 + (d @ lu) * 5.2, ((d @ m) - .026) * -5.2) / 5.2))(p - Lc), dip=lambda p: .8 * bell(np.abs((p - Lc) @ lu) - .046, .004))

# ---- his tail, a ball of six pieces
TA, TD = V(0, .714, -.514), unit(0, 1, .2); tail = joint('Tail', parent=root); Tc = TA + TD * .080; tx = V(1, 0, 0); tz = np.cross(TD, tx)
def gores(p): q = p - Tc; x, y = q @ tx, q @ tz; a = np.arctan2(y, x) / 6.2832 * 6; return np.abs(a - np.round(a)) * 6.2832 / 6 * np.hypot(x, y)
sculpt('Tail ball', lambda p: ball(p, Tc, .186) + .015 * bell(gores(p), .009) - .010 * (1 - bell(gores(p), .05)) + .004 * lumps(p, .16, 3) + .001 * lumps(p, .07, 1), Tc - .24, Tc + .24, .0055, PLUM.m, parent=tail, seam=lambda p: bell(gores(p), .008), low=lambda p: step(.05, -.18, p[..., 2] - Tc[2]))

# ---- arms. Here +y is ahead and s = 1 is his own right, which is the left as you look at him
def digits(s):                             # three chubby fingers, none alike: the way each one runs, and how thick
    out = []
    for i, (k, d, L, a, b, A) in enumerate([(V(-s * .0943, 0, -.571), unit(-s * .8, .06, -.72), .1257, .090, .0957, .2), (V(-s * .0057, 0, -.621), unit(-s * .06, 0, -1), .1786, .087, .093, .34), (V(s * .0943, 0, -.593), unit(s * .5, 0, -.9), .1286, .0786, .083, .42)]):
        c = V(0, -1, 0) if i else V(s * .35, -1, -.2); c = c - (c @ d) * d; c /= np.linalg.norm(c); at = lambda m, k=k, d=d, c=c, L=L, A=A: k + (d * m if m < 0 else L / A * math.sin(A * m / L) * d + L / A * (1 - math.cos(A * m / L)) * c); out.append((at, d, c, L, a, b, A))
    return out
way = lambda p: np.arctan2(p[..., 0], p[..., 1])
for s in (1, -1):
    A = limb('Right arm' if s > 0 else 'Left arm', (-s * .786, -.0286, -.171), -s * 46, 10, root); D = digits(s); PADS = [(V(-s * .004, -.118, -.528), (.082, .070, .072))] + [(at(L * .80) + c * b * .86, (.046, .046, .050)) for at, d, c, L, a, b, _ in D]
    jag = lambda p: p[..., 2] + .098 + .042 * tri(way(p) * 9 / 6.2832); pad = lambda p: np.min([ell(p, c, r) for c, r in PADS], 0)
    def edge(p): return np.abs(p[..., 1] + .034 * step(-.60, -.80, p[..., 2])) + .3 * step(-.36, -.28, p[..., 2])   # the seam round the edge of the hand
    def hand(p):
        g = some(.014, *[tube(p, [at(m) for m in np.linspace(-.07, L, 6)], lambda t, a=a, b=b: a + (b - a) * t, 3) for at, d, c, L, a, b, _ in D]); d = su(su(cone(p, (0, 0, .0286), (0, 0, -.486), .179, .132), ell(p, (0, 0, -.536), (.169, .126, .143)), .086), g, .040); z = p[..., 2]; a = way(p); m = pad(p); e = edge(p)
        return d + .006 * np.cos(a * 8 + 2 * np.sin(a * 2 + s)) * step(-.30, -.15, z) + .006 * bell(z + .405 + .018 * np.sin(a * 2 + s), .016) - .007 * bell(z + .370 + .018 * np.sin(a * 2 + s), .024) + .011 * bell(e, .009) - .006 * bell(e - .032, .022) - .009 * step(.006, -.010, m) + .006 * bell(m - .009, .008) + .004 * lumps(p, .22, 3) + .0010 * lumps(p, .08, 5)
    sculpt('Hand ' + 'LR'[s > 0], hand, (-.44, -.32, -1.04), (.44, .30, .26), .0060, PLUM.m, parent=A, low=lambda p: step(-.24, -.72, p[..., 2]) * .8, pad=lambda p: (pad(p) < 0) * 1., seam=lambda p: np.maximum(bell(edge(p), .007), .7 * bell(pad(p) - .009, .007)), dip=lambda p: .8 * step(-.24, -.15, p[..., 2]))
    def folds(p): a = way(p); return .008 * np.cos(a * 5 + 2.5 * np.sin(p[..., 2] * 9) + s) * step(.10, -.10, p[..., 2]) + .004 * lumps(p, .2, 12 + s)
    def sleeve(p): d = cone(p, (0, 0, .086), (0, 0, -.143), .214, .203) - folds(p) - .012 * bell(jag(p), .030); return every(.016, d, -(d + .046), -jag(p)) * .85
    sculpt('Cuff ' + 'LR'[s > 0], sleeve, (-.30, -.30, -.26), (.30, .30, .36), .0056, CUFF.m, parent=A, low=lambda p: step(.12, -.14, p[..., 2]) * .4, dip=lambda p: np.clip(-folds(p) / .014, 0, 1))
    S = []
    for j in range(9): a = (j + .06 * (-1) ** j) * 6.2832 / 9; d = V(math.sin(a), math.cos(a), 0); e = V(math.sin(a + .10 * (-1) ** j), math.cos(a + .10 * (-1) ** j), 0); S.append([d * .190 + V(0, 0, -.036), d * .223 + V(0, 0, -.050), d * .226 + V(0, 0, -.108), e * .186 + V(0, 0, -.172), e * .150 + V(0, 0, -.186)])
    sew('Yarn cuff ' + 'LR'[s > 0], S, .0145, GOLD if s > 0 else WHITE, A, .0040)

# ---- legs: one cream with a purple boot sewn to it, one purple all the way
GROUND = -.664; HEM = -.229
for s in (1, -1):
    L = limb('Right leg' if s > 0 else 'Left leg', (-s * .343, 0, MID - .771), 0, 0, ground); nm = 'LR'[s > 0]
    def leg(p): return some(.086, cone(p, (0, 0, .171), (0, 0, -.471), .286, .236), ell(p, (0, .114, -.550), (.264, .314, .143)))
    WR = [([(-.22, -.40), (-.05, -.425), (.12, -.40)], .022, .011), ([(.02, -.345), (.18, -.365), (.32, -.34)], .020, .008), ([(.55, -.38), (.72, -.40), (.90, -.37)], .024, .010), ([(-.90, -.36), (-.70, -.39), (-.50, -.36)], .024, .010)]
    TOES = [[outward(leg, (x * .75, .114, -.55), (x * .5, math.cos(rad(e)), math.sin(rad(e))))[0] for e in (62, 45, 28, 12)] for x in (-.105, .105)]; toes = np.concatenate([spline(T, 5) for T in TOES])
    def wrap(p): z = p[..., 2]; return lines(way(p) * .26, z, WR) + .004 * lumps(p, .24, 15 + s) + .0010 * lumps(p, .08, 5) + .015 * pricks(p, toes, .020) - .008 * bell(z + .610, .030)
    hem = lambda p: p[..., 2] - HEM - .006 * np.sin(way(p) * 3 + s)
    if s > 0:
        sculpt('Cream leg', lambda p: every(.012, leg(p) + .010 + .005 * lumps(p, .24, 14) - .007 * bell(hem(p) - .045, .030) + .0065 * np.cos(way(p) * 11) * step(.05, .0, hem(p)), -(p[..., 2] - HEM + .05)), (-.36, -.36, -.34), (.36, .36, .52), .0068, BODY.m, parent=L, low=lambda p: step(.07, -.23, p[..., 2]) * .8, seam=lambda p: .7 * step(.022, .0, hem(p)))
        def boot(p): d = leg(p) - .004 + wrap(p) - .010 * bell(hem(p) + .020, .026); return si(every(.018, d, hem(p)), GROUND - p[..., 2], .03)
        sculpt('Boot', boot, (-.34, -.34, -.70), (.34, .52, -.16), .0064, PLUM.m, parent=L, low=lambda p: step(-.24, -.66, p[..., 2]), seam=lambda p: .8 * pricks(p, toes, .012), dip=lambda p: np.clip(lines(way(p) * .26, p[..., 2], WR) / .016, 0, .8))
    else:
        def long(p): return si(leg(p) + wrap(p) + .017 * bell(hem(p), .010) - .010 * bell(np.abs(hem(p)) - .034, .026), GROUND - p[..., 2], .03)
        sculpt('Purple leg', long, (-.36, -.34, -.70), (.36, .52, .52), .0068, PLUM.m, parent=L, low=lambda p: step(-.14, -.66, p[..., 2]), seam=lambda p: np.maximum(bell(hem(p), .008), .8 * pricks(p, toes, .012)), dip=lambda p: np.clip(lines(way(p) * .26, p[..., 2], WR) / .016, 0, .8))
    S = []; h = .062 if s > 0 else .040
    for j in range(11):
        a = (j + .5 + .05 * (-1) ** j) * 6.2832 / 11; d = V(math.sin(a), math.cos(a), 0); r = lambda z: .286 - .05 * (.171 - z) / .642; z0 = HEM + .006 * math.sin(a * 3 + s); S.append([d * (r(z0 + h) - .022) + V(0, 0, z0 + h + .008), d * (r(z0 + h) + .008) + V(0, 0, z0 + h - .006), d * (r(z0) + .022) + V(0, 0, z0), d * (r(z0 - h) + .012) + V(0, 0, z0 - h + .006), d * (r(z0 - h) - .022) + V(0, 0, z0 - h - .008)])
    sew('Yarn hem ' + nm, S, .0145 if s > 0 else .0115, INK if s > 0 else VIOLET, L, .0040); sew('Yarn toes ' + nm, [[q + unit(q[0], q[1] - .05, q[2] + .60) * h for q, h in zip(T, (-.004, .004, .004, -.004))] for T in TOES], .0140, INK, L, .0038)

# ---- the same monster for the game. Its limbs hang the right way already; it draws the bead itself, so that he can blink
if os.environ.get('GAME'):
    def curl(D, turns, stretch=(1, 1, 1)): # bends the fingers further: straight first, then round again. D: knuckle, direction, which way it curls, length, how far it is bent now, thickness
        def f(p):
            dist = np.stack([tube(p, [k + (L / A) * (math.sin(A * t) * d + (1 - math.cos(A * t)) * c) for t in np.linspace(0, 1, 4)], b, 3) for k, d, c, L, A, b in D], -1); w = np.exp(-(dist - dist.min(-1, keepdims=True)) / .0086); w /= w.sum(-1, keepdims=True); out = np.zeros_like(p)
            for i, (k, d, c, L, A, b) in enumerate(D):
                q = p - k; t, h = q @ d, q @ c; side = q - t[:, None] * d - h[:, None] * c; R = L / A; th = np.arctan2(t, R - h); tx, hx = t - R * math.sin(A), h - R * (1 - math.cos(A)); past = th > A
                m = np.where(past, L + tx * math.cos(A) + hx * math.sin(A), th * R); u = np.where(past, hx * math.cos(A) - tx * math.sin(A), R - np.hypot(t, R - h)); m, u = np.where(t > 0, m, t), np.where(t > 0, u, h)
                B = turns[i] or 1e-4; m = np.where(m > 0, m * stretch[i], m); n = np.clip(m, 0, L); a = B * n / L; out += w[:, i:i + 1] * (k + (L / B * np.sin(a) + (m - n) * np.cos(a) - u * np.sin(a))[:, None] * d + (L / B * (1 - np.cos(a)) + (m - n) * np.sin(a) + u * np.cos(a))[:, None] * c + side)
            return out
        return f
    from game import *; HOME = {'Torso': 'body', 'Tail': 'top0', 'Right arm': 'armR', 'Left arm': 'armL', 'Right leg': 'legR', 'Left leg': 'legL'}; G = {g: [] for g in HOME.values()}
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in ('Eye', 'Glint')]: G[HOME[o.parent.name]].append(o)
    for o in bpy.data.objects: o.hide_render = o.name in ('Eye', 'Glint')   # or their shadow stays on the felt when he blinks
    MORPH = {}
    for nm, s in (('Hand R', 1), ('Hand L', -1)): D = [(at(0), d, c, L, A, b) for at, d, c, L, a, b, A in digits(s)]; MORPH[nm] = dict(rude=curl(D, (2.7, 0, 2.7), (.8, 1.5, .8)), grip=curl(D, (1.3, 1.7, 1.7)))
    LOOK = {m.name: ('toy', .6) if m.name.endswith('yarn') else ('felt', .95) for m in bpy.data.materials} | {'Button': ('toy', .2), 'Nose': ('teeth', .22), 'Label': ('toy', .7), 'Stuffing': ('toy', .95)}
    K = .70; game('patch', G, LOOK, K, [(V(*TA) + V(0, 0, MID), TD, .2, 120, 1)], MORPH, warm='#6a3050', dark=.5, eyes=[dict(at=[round(float(v), 3) for v in (-EYEAT[0] * K, EYEAT[2] * K, EYEAT[1] * K)], r=.085, open=.9, tilt=0, dot=True)], arm=[.55, -.12], leg=[.24, HIP], wide=.5)
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'patch.parts.json'); j = json.load(open(f))
    for q in j['parts']: q['far'] = 0 if q['name'].startswith(('Yarn heart', 'Yarn ear', 'Yarn snapped', 'Label')) else .15 if q['name'].startswith(('Yarn', 'Fluff')) else .5   # what the light version can do without
    json.dump(j, open(f, 'w')); sys.exit(0)

# ---- pictures
rig, cam = studio(high=3.05); aim(rig, cam, yaw=-18, look=(0, 0, 1.36), far=9.6)
if os.environ.get('BLEND'): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['BLEND']), compress=True)
os.makedirs(OUT, exist_ok=True); SZ = float(os.environ.get('SIZE', 1)); px = lambda a: int(a * SZ)
WHOLE = dict(look=(0, 0, 1.36), far=9.6); ALL = dict(hero=dict(yaw=-18, **WHOLE), front=dict(yaw=0, **WHOLE), left34=dict(yaw=35, **WHOLE), side=dict(yaw=-90, **WHOLE), back34=dict(yaw=-145, **WHOLE), back=dict(yaw=180, **WHOLE),
    face=dict(yaw=-8, look=(0, 0, 1.78), far=5.2, w=1500, h=1200), tummy=dict(yaw=5, look=(.1, 0, 1.0), far=4.2, w=1500, h=1200), ear=dict(yaw=-10, look=(-.55, 0, 2.3), far=3.4, w=1200, h=1200), hands=dict(yaw=0, look=(-.95, 0, .95), far=3.6, w=1200, h=1200), feet=dict(yaw=-10, look=(0, 0, .35), far=4.4, up=10, w=1500, h=1000), rear=dict(yaw=175, look=(0, 0, 1.2), far=5.4, w=1500, h=1300))
ALL['icon'] = dict(yaw=-15.8, look=(0, 0, 1.737), far=6.75, up=7, w=256, h=256)   # the picture in the locker, see-through round him
if VIEWS == ['icon']: sc = bpy.context.scene; bpy.data.objects['Backdrop'].hide_render = True; sc.render.film_transparent = True; sc.render.image_settings.file_format = 'WEBP'; sc.render.image_settings.color_mode = 'RGBA'
for v in [v for v in VIEWS if v != 'none']: k = dict(ALL[v]); k['w'], k['h'] = px(k.get('w', 1200)), px(k.get('h', 1500)); shoot(rig, cam, os.path.join(os.path.abspath(OUT), v + ('.webp' if v == 'icon' else '.png')), **k)
