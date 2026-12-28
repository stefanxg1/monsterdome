"""Groan the zombie, after ../groan.py: an office worker with an open skull and a fork in the brain. The same monster, modelled finer; one hand and one leg are down to the bone.
blender -b --factory-startup -P blender/frostfall/groan.py -- <folder for pictures> [views]     QUICK=1.5 GAME=1 writes the parts for the game instead of pictures (then ../light.mjs with .0013 and .007, and gltfpack as in ../pack.sh)
Sizes are the old ones / .7 and turned round, so he is as big as the others in the studio. The torso's own middle is at (0, 0, 0). ONLY=Head,Shirt builds just the parts whose names start so."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OUT = args[0] if args else 'out'; VIEWS = args[1].split(',') if len(args) > 1 else ['hero']
bpy.ops.wm.read_factory_settings(use_empty=True)
ONLY = [n for n in os.environ.get('ONLY', '').split(',') if n]
make = sculpt
def sculpt(name, *a, **k): return make(name, *a, **k) if not ONLY or name.startswith(tuple(ONLY)) else None

# ---- a few more shapes
tri = lambda t: np.abs((t % 1) * 2 - 1)
def every(k, *ds):                         # inside all of them
    d = ds[0]
    for e in ds[1:]: d = si(d, e, k)
    return d
def some(k, *ds):                          # inside any of them
    d = ds[0]
    for e in ds[1:]: d = su(d, e, k)
    return d
def rbox(p, c, h, r): q = np.abs(p - V(*c)) - V(*h) + r; return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def poly(u, v, pts):                       # distance to a flat outline
    P = np.array(pts, float); d = np.full(u.shape, 1e9); s = np.ones(u.shape)
    for i in range(len(P)):
        a, b = P[i], P[i - 1]; e = b - a; wu, wv = u - a[0], v - a[1]; h = np.clip((wu * e[0] + wv * e[1]) / (e @ e), 0, 1); d = np.minimum(d, (wu - e[0] * h) ** 2 + (wv - e[1] * h) ** 2)
        c1, c2, c3 = v >= a[1], v < b[1], e[0] * wv > e[1] * wu; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)
def along(u, v, pts):                      # how far round the outline the nearest point of it is
    P = np.array(pts, float); d = np.full(u.shape, 1e9); L = np.zeros(u.shape); o = 0
    for i in range(len(P)): a, b = P[i - 1], P[i]; e = b - a; n = math.sqrt(e @ e); h = np.clip(((u - a[0]) * e[0] + (v - a[1]) * e[1]) / (n * n), 0, 1); q = (u - a[0] - e[0] * h) ** 2 + (v - a[1] - e[1] * h) ** 2; L = np.where(q < d, o + h * n, L); d = np.minimum(d, q); o += n
    return L
def lines(u, v, L):                        # soft ridges (+) and creases (-) drawn on a surface: (points, width, height), fading at both ends
    out = np.zeros(u.shape); q = np.stack([u, v], -1)
    for pts, w, amp in L:
        c = spline(pts, 5); n = len(c) - 1; lo, hi = c.min(0) - 3 * w, c.max(0) + 3 * w; k = ((q > lo) & (q < hi)).all(-1)
        if not k.any(): continue
        Q = q[k]; d = np.full(len(Q), 9.); t = np.zeros(len(Q))
        for i in range(n): ab = c[i + 1] - c[i]; h = np.clip(((Q - c[i]) @ ab) / (ab @ ab), 0, 1); e = ((Q - c[i] - h[:, None] * ab) ** 2).sum(-1); m = e < d; d = np.where(m, e, d); t = np.where(m, (i + h) / n, t)
        out[k] += amp * np.exp(-d / (w * w)) * np.sin(np.pi * np.clip(.06 + .88 * t, 0, 1)) ** .7
    return out
def normal(f, q): n = grad(f, V(*q)[None], .008)[0]; return n / np.linalg.norm(n)
def unit(*v): v = V(*v); return v / np.linalg.norm(v)
def turn(p): return np.arctan2(-p[..., 0], -p[..., 1])            # the way round him: 0 is straight ahead
def bone_(p, pts, r, end, tip=None):       # a cartoon bone: slim in the middle, a knob at each end
    tip = end if tip is None else tip; return tube(p, pts, lambda t: r + (end - r) * math.exp(-(t / .17) ** 2) + (tip - r) * math.exp(-((1 - t) / .17) ** 2), 7)
def thread(name, pts, r, mat, parent):     # a loose end of yarn
    if ONLY and not name.startswith(tuple(ONLY)): return
    c = spline(pts, 8); T = np.gradient(c, axis=0); T /= ln(T)[:, None]; a = np.cross(T[0], unit(.3, .5, .2)); P, F, m = [], [], 7
    for i, (q, t) in enumerate(zip(c, T)):
        a = a - t * (a @ t); a /= np.linalg.norm(a); b = np.cross(t, a); R = r * (1 - .45 * i / len(c)); P += [tuple(q + R * (a * math.cos(j * 6.2832 / m) + b * math.sin(j * 6.2832 / m))) for j in range(m)]
        if i: o = (i - 1) * m; F += [(o + j, o + (j + 1) % m, o + m + (j + 1) % m, o + m + j) for j in range(m)]
    F += [tuple(range(m))[::-1], tuple(range(len(P) - m, len(P)))]; me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); place(name, me, mat, parent=parent)

# ---- what he is made of
def needle(m, colour, w=.0042, dash=300):  # a line of sewing: the mark hem is 1 less how far from the line, run how far along it
    x = m.add('Math', operation='MULTIPLY'); m.link(m.mark('run'), x.inputs[0]); x.inputs[1].default_value = dash; y = m.add('Math', operation='SINE'); m.link(x.outputs[0], y.inputs[0]); z = m.add('Math', operation='MULTIPLY'); m.link(m.ramp(y.outputs[0], -.35, -.1), z.inputs[0]); m.link(m.ramp(m.mark('hem'), 1 - w * 1.35, 1 - w * .85), z.inputs[1]); m.over(colour, z.outputs[0])
FLESH = skin('Zombie skin', '#a9cc8c', '#8bb272', '#cbe4ae')
FLESH.over('#74a068', FLESH.ramp(FLESH.mark('low'), 0, 1, 0, .7)); FLESH.over('#7fae69', FLESH.ramp(FLESH.mark('spot'), .1, .9, 0, .8)); FLESH.over('#8a7fae', FLESH.ramp(FLESH.mark('ring'), 0, 1, 0, .75)); FLESH.over('#7d6fa0', FLESH.ramp(FLESH.mark('crease'), .2, 1, 0, .28)); FLESH.over('#86ab78', FLESH.mark('lid'))
FLESH.over('#7f8f5c', FLESH.ramp(FLESH.mark('nail'), .0135, .0165)); FLESH.over('#efe6b4', FLESH.ramp(FLESH.mark('toenail'), .0135, .0165)); FLESH.over('#7d3f63', FLESH.ramp(FLESH.mark('wound'), .1, .9, 0, .85)); FLESH.over('#5a1740', FLESH.ramp(FLESH.mark('meat'), .35, .65)); FLESH.over('#6b1540', FLESH.ramp(FLESH.mark('mouth'), .35, .65)); FLESH.over('#260719', FLESH.ramp(FLESH.mark('deep'), .05, .26))
BONE = bone()
SHIRT = cloth('Shirt cotton', '#dfe6fb', '#a9b4dd', '#f6f8ff'); SHIRT.over('#a9b4dd', SHIRT.ramp(SHIRT.mark('low'), 0, 1, 0, .7)); SHIRT.over('#a9b4dd', SHIRT.ramp(SHIRT.mark('seam'), .3, .7))
COLLAR = cloth('Collar cotton', '#f4f7ff', '#c3cbec', '#ffffff'); needle(COLLAR, '#aab6df')
TIE = cloth('Tie silk', '#f0385f', '#b81f4a', '#ff7d92', .42, 300, .2); TIE.set('Coat Weight', .2); TIE.over('#b81f4a', TIE.ramp(TIE.mark('low'), 0, 1, 0, .6)); TIE.over('#ffc83a', TIE.ramp(TIE.mark('stripe'), .0995, .1015))
TROUSER = cloth('Trouser wool', '#616c97', '#424b76', '#8792bd', .85, 300, .4); TROUSER.over('#3f486e', TROUSER.ramp(TROUSER.mark('low'), 0, 1, 0, .75)); TROUSER.over('#333b60', TROUSER.ramp(TROUSER.mark('seam'), .3, .7, 0, .8))
LEATHER = Look('Shoe leather', '#6b4433', .32, .45, .08, (1, .5, .3), size=.03); LEATHER.over('#4c2c22', LEATHER.ramp(LEATHER.noise(3, 4), .5, .8, 0, .5)); LEATHER.over('#8d6048', LEATHER.ramp(LEATHER.mark('worn'), .1, 1, 0, .25)); LEATHER.over('#3a2019', LEATHER.ramp(LEATHER.mark('dip'), .2, 1, 0, .8)); LEATHER.bump(LEATHER.cells(70), .12, .004).bump(LEATHER.noise(20, 5), .15, .006)
SOLE = Look('Shoe sole', '#2f2030', .6, .1); SOLE.bump(SOLE.noise(40, 3), .2, .005); LACE = Look('Shoelace', '#f4e6d0', .7, 0, .1, sheen=.3)
BRAIN = Look('Brain', '#ff9db4', .24, .5, .3, (1, .35, .4), size=.05); BRAIN.over('#ffbccb', BRAIN.ramp(BRAIN.noise(4, 3), .5, .8, 0, .5)); BRAIN.over('#d9487c', BRAIN.ramp(BRAIN.mark('dip'), .12, .95, 0, .9)); BRAIN.over('#b52c62', BRAIN.ramp(BRAIN.mark('gap'), .3, 1, 0, .8)); BRAIN.bump(BRAIN.noise(22, 5), .14, .006)
METAL = Look('Fork metal', '#b4bdd4', .42, .12, spec=.6); METAL.set('Metallic', .6); METAL.set('Coat Roughness', .3); METAL.over('#aab4cf', METAL.ramp(METAL.mark('dip'), .1, 1, 0, .8)); METAL.bump(METAL.noise(60, 2), .04, .003)
TOOTH = Look('Tooth', '#fff6e2', .16, .7, .25, (.9, .7, .5), size=.03); TOOTH.over('#dcc083', TOOTH.ramp(TOOTH.mark('root'), .15, 1, 0, .7))
TONGUE = Look('Tongue', '#ff6f8f', .22, .6, .3, (1, .3, .3), size=.05); TONGUE.over('#d8436c', TONGUE.ramp(TONGUE.mark('dip'), .2, 1, 0, .7)); TONGUE.bump(TONGUE.cells(75), .2, .004)
GUM = Look('Gums', '#a83a63', .25, .6, .25, (1, .3, .3), size=.04)
EYE = Look('Eyeball', '#ffffff', .16, .7, .12, (.7, .6, 1.), size=.03); EYE.over('#d9cdf0', EYE.ramp(EYE.mark('shade'), 0, 1, 0, .8)); g = EYE.mark('gaze'); EYE.over('#23102b', EYE.ramp(g, 1.0, .975)); EYE.over('#5a2f78', EYE.ramp(EYE.mark('glow'), .1, 1, 0, .5))
GLINT = Look('Eye glint', '#ffffff', .1, .5); GLINT.set('Emission Color', (1, 1, 1, 1)); GLINT.set('Emission Strength', .7)
THREAD = Look('Surgeon thread', '#43533f', .55, .15, .05, sheen=.3); THREAD.bump(THREAD.noise(90, 2), .3, .004)
SLIME = Look('Slime', '#8fe02a', .08, .9, .35, (.6, 1., .2), size=.06); SLIME.set('Transmission Weight', .15)

ground = joint('Groan'); MID = 1.4357; root = joint('Torso', (0, 0, MID), parent=ground)   # everything but the legs hangs on the torso
def limb(name, at, out, fwd, parent):      # arms and legs are built hanging straight down with +y ahead, the way the game wants them, and posed here
    o = joint(name, parent=parent); o.matrix_local = Matrix.Translation(at) @ Matrix.Rotation(math.pi, 4, 'Z') @ Euler((rad(fwd), rad(out), 0)).to_matrix().to_4x4(); return o

# ---- body and head are one: a round belly, a boxy top, cut open a little askew
def trunk(p): return su(ell(p, (0, 0, -.343), (.786, .729, .643)), rbox(p, (0, 0, .286), (.671, .629, .629), .429), .229)
def sky(p): return p[..., 2] - .65 + .1 * p[..., 0]                # above 0 there is no skull any more
def torn(p): a = turn(p); return sky(p) + .079 + .043 * tri(a * 7 / 6.2832) + .008 * np.sin(a * 29 + 2 * np.sin(a * 5))    # and above this no skin
EYES = [(1, .293, .293, .286), (-1, -.307, .264, .200)]; EYES = [(s, onto(trunk, x, z), r) for s, x, z, r in EYES]; EYES = [(s, q, q + V(0, .4 * r, 0), r) for s, q, r in EYES]   # side, where on the face, middle, size
def shape(p):                              # with a heavy brow over each eye
    d = trunk(p)
    return su(d, some(.07, *[ell(p, q + V(0, .071, .8 * r), (1.05 * r, .143, .0857)) for _, q, _, r in EYES]), .1)
MX, MZ, MW, MH = -.0286, -.0643, .2857, .1214; MY = onto(trunk, MX, MZ)[1]
def mid(x): return MZ - .245 * (x - MX) ** 2
def gape(p, flat=False): x, z = p[..., 0], p[..., 2]; return ell(np.stack([x, np.full_like(x, MY + .0286) if flat else p[..., 1], z - mid(x)], -1), (MX, MY + .0286, 0), (MW, .4286, MH))
HOLE = onto(trunk, .4286, -.60)
def hole(p): return ell(p, HOLE, (.179, .200, .179)) + .010 * np.cos(np.arctan2(p[..., 0] - HOLE[0], p[..., 2] - HOLE[2]) * 5 + 1)
SPOTS = [(outward(trunk, (0, 0, 0), d)[0], r) for d, r in [((.8, .3, .4), .114), ((-.5, .8, .35), .143), ((.2, .9, .2), .10), ((-.85, -.1, .12), .079), ((-.62, -.62, -.08), .057)]]
def spots(p): w = 1 + .16 * lumps(p, .16, 3); return np.max([1 - step(r * .78, r * 1.05, ln(p - c) * w) for c, r in SPOTS], 0)
SCARS = [([(-.071, .571), (-.20, .536), (-.336, .55), (-.457, .514)], 4, .049), ([(-.514, .057), (-.493, -.043), (-.50, -.143), (-.471, -.229)], 4, .054)]
arc = lambda c, r, a, b, sq=1: [(c[0] + r * math.cos(rad(t)), c[2] + sq * r * math.sin(rad(t))) for t in np.linspace(a, b, 5)]
E1, E2 = EYES[0], EYES[1]
CREASES = [(arc(E2[2], .262, 205, 335), .017, .011), (arc(E2[2], .310, 228, 318), .015, .007), (arc(E1[2], .350, 205, 262), .018, .010), (arc(E1[2], .395, 212, 250), .015, .006),   # bags under the eyes
    ([(-.075, .40), (-.050, .335), (-.060, .27)], .014, .009), ([(-.015, .385), (-.005, .33), (-.020, .285)], .013, .008),   # a frown between them
    ([(-.350, .000), (-.374, -.05), (-.366, -.12)], .022, .008), ([(.305, -.055), (.330, -.11), (.318, -.18)], .022, .008), ([(-.115, -.262), (-.03, -.246), (.06, -.265)], .020, .009)] + [(p_, .016, .012) for p_, _, _ in SCARS]
def face(p):
    F = p[..., 1] < 0; x, z = p[..., 0], p[..., 2]; d = shape(p)
    d = d - F * (.020 * np.exp(-((x + .43) ** 2 + (z + .03) ** 2) / .012) + .020 * np.exp(-((x - .40) ** 2 + (z + .11) ** 2) / .012) + .014 * np.exp(-((x + .02) ** 2 / .03 + (z + .30) ** 2 / .003)))   # cheeks and chin
    for _, _, c, r in EYES: d = su(d, ball(p, c, r - .006), .055)   # the skin comes up round each eyeball
    g = gape(p, True); d = d - F * .020 * np.exp(-((g - .020) / .032) ** 2)   # lips
    d = d + F * lines(x, z, CREASES); return ss(d, gape(p), .024)
def rough(p): return .0055 * lumps(p, .52, 1) + .0006 * lumps(p, .14, 2)
BOWL = ((0, 0, .690), (.565, .545, .33)); LINING = (BOWL[0], (.590, .570, .355))   # the bone reaches all the way round the bowl, seen when the brain pops out
def bowl(p, b, m):                         # what is scooped out for the brain; the bone swells over the eye sockets, so that no eye shows inside
    d = ell(p, *b)
    for _, _, c, r in EYES: d = ss(d, ball(p, c, r + m), .03)
    return d
def hide(p):   # all of the skin
    d = face(p) + rough(p) + .004 * spots(p); t = torn(p); d = d - .007 * np.exp(-(t / .035) ** 2); d = every(.014, d, t); d = ss(d, bowl(p, LINING, .030), .01)
    h = hole(p); return ss(d - .010 * np.exp(-(h / .03) ** 2), h, .022)
def body_low(p): return step(0, -1., p[..., 2])
def ring(p): return np.max([1 - step(r * .95, r * 1.55, ln(p - q) * (1 + .05 * lumps(p, .3, 5))) for _, q, _, r in EYES], 0)
sculpt('Body skin', hide, (-.90, -.86, -1.06), (.90, .84, .74), .0065, FLESH.m, parent=root, low=body_low, spot=spots, ring=ring, crease=lambda p: np.clip(lines(p[..., 0], p[..., 2], CREASES) / .012, 0, 1) * (p[..., 1] < 0),
    mouth=lambda p: (step(.010, .024, -shape(p)) * (gape(p) < .05)), deep=lambda p: -shape(p) * (gape(p) < .06), meat=lambda p: step(.004, .020, -trunk(p)) * (hole(p) < .02), wound=lambda p: np.maximum(np.exp(-(hole(p) / .02) ** 2), .55 * np.exp(-(torn(p) / .012) ** 2)))
# the bone of the skull, a bowl for the brain
CRACKS = [([(.10, .02), (.115, -.05), (.09, -.09), (.12, -.15)], .007, .014), ([(-.78, .02), (-.74, -.06), (-.78, -.12)], .007, .013), ([(1.25, .02), (1.22, -.07), (1.27, -.14)], .008, .014)]
cracks = lambda p: lines(-turn(p) * .66, sky(p), CRACKS)
def skull(p): d = every(.05, shape(p) + .020 + .5 * rough(p), sky(p) + .006 * lumps(p, .3, 6), .29 - p[..., 2]); return ss(d + cracks(p), bowl(p, BOWL, .058), .035)
sculpt('Skull', skull, (-.74, -.80, .25), (.74, .72, .80), .006, BONE.m, parent=root, dip=lambda p: np.maximum.reduce([np.clip(cracks(p) / .010, 0, 1), .55 * np.exp(-((torn(p) - .008) / .018) ** 2), .45 * step(.70, .42, p[..., 2]) * (np.abs(bowl(p, BOWL, .058)) < .03)]))

# ---- scars, sewn up with black thread
under = lambda p: np.minimum(hide(p), skull(p))   # skin or bone, whichever is on top
def on_face(x, z): q = onto(under, x, z); return q, normal(face, q)
for k, (pts, n, L) in enumerate(SCARS):
    c = spline(pts, 8); Q = [on_face(x, z) for x, z in c]; run = [q + m * .006 for q, m in Q]; B = []
    for j, t in enumerate(np.linspace(.08, .92, n)):
        i = int(t * (len(c) - 2)); d = Q[i + 1][0] - Q[i][0]; q, m = Q[i]; a = np.cross(m, d); a = a / np.linalg.norm(a) * L * (1 + .12 * (-1) ** j) + d / np.linalg.norm(d) * .010 * (-1) ** j; lie = lambda k, h: onto(under, *(q + a * k)[[0, 2]]) + m * h; B.append([lie(1.08, -.012), lie(.85, .009), q + m * .022, lie(-.85, .009), lie(-1.08, -.012)])
    f = lambda p: some(.004, tube(p, run[::4] + [run[-1]], .0125, 4), *[tube(p, b, .0150, 4) for b in B]) + .0012 * np.sin((p[..., 0] + p[..., 2] * 1.7) * 330)
    A = np.array(run); sculpt(f'Stitches {k + 1}', f, A.min(0) - .09, A.max(0) + .09, .0036, THREAD.m, parent=root)

# ---- eyes, real ones: a ball with a big dark pupil, and thick lids
for s, q, c, r in EYES:
    S = 'LR'[s > 0]; ax, az = c[0] - .012 * s, c[2] + .010; f = lambda p: ball(p, c, r)
    gaze = lambda p: np.hypot((p[..., 0] - ax) / (.505 * r), (p[..., 2] - az) / (.625 * r)) + (p[..., 1] > c[1])
    sculpt('Eye ' + S, f, c - r - .02, c + r + .02, .0042, EYE.m, parent=root, gaze=gaze, glow=lambda p: (gaze(p) < 1) * step(.35, .95, np.hypot((p[..., 0] - ax - .02 * r) / (.505 * r), (p[..., 2] - az + .02 * r) / (.625 * r))) * step(.1, -.45, (p[..., 2] - az) / r), shade=lambda p: step(.35, 1., (p[..., 2] - c[2]) / r) if s > 0 else step(-.12, .22, (p[..., 2] - c[2]) / r))
    for j, (x, z, w, h) in enumerate([(-.105, .275 if s > 0 else .085, .175, .205 if s > 0 else .165), (.20, -.27, .062, .075)]):
        o = onto(f, ax + x * r, az + z * r); sculpt(f'Glint {S}{j}', lambda p: ell(p, o, (w * r, .012, h * r)), o - .07, o + .07, .003, GLINT.m, parent=root)
def lid(c, r, up, thick, low=False):       # a fold of skin over the ball; up is the way it is turned
    up = unit(*up)
    def f(p):
        q = p - c; R = ln(q); h = q @ up; edge = .010 * np.exp(-(h / .022) ** 2); fold = .007 * np.exp(-((h - .30 * r) / .014) ** 2) + .004 * np.exp(-((h - .46 * r) / .012) ** 2)
        return every(.016, R - r - thick - edge + fold + .003 * lumps(p, .16, 8), r + .002 - R, -h)
    return f
c, r = E2[2], E2[3]; sculpt('Eyelid L', lid(c, r, (.145, .247, .958), .020), c - r - .06, c + r + .06, .0045, FLESH.m, parent=root, lid=lambda p: np.full(p.shape[:-1], 1.))
c, r = E1[2], E1[3]; sculpt('Eyelid R', lid(c, r, (.0, .905, .425), .010), c - r - .06, c + r + .06, .0055, FLESH.m, parent=root, lid=lambda p: np.full(p.shape[:-1], 1.))

# ---- tongue, gums and four crooked fangs
def tongue(p): x = p[..., 0] - MX; return ell(p, (MX, MY + .215, MZ - .094), (.190, .205, .068)) + .013 * np.exp(-((x + .006 * np.sin(p[..., 1] * 20)) / .013) ** 2) * step(-.01, .05, p[..., 2] - MZ + .11) + .003 * lumps(p, .1, 4)
sculpt('Tongue', tongue, (MX - .23, MY - .10, MZ - .20), (MX + .23, MY + .43, MZ + .03), .005, TONGUE.m, parent=root, dip=lambda p: np.exp(-((p[..., 0] - MX) / .016) ** 2))
lip = lambda x, up: mid(x) + (1 if up else -1) * MH * math.sqrt(max(.05, 1 - ((x - MX) / MW) ** 2))
def gum(p): return some(.02, *[tube(p, [(MX + u * MW, onto(trunk, MX + u * MW, mid(MX + u * MW))[1] + .105 + .04 * abs(u), lip(MX + u * MW, up) + (.004 if up else -.004)) for u in (-.86, -.45, 0, .45, .86)], .026, 5) for up in (True, False)]) + .003 * lumps(p, .09, 2)
sculpt('Gums', gum, (MX - MW - .02, MY - .02, MZ - .22), (MX + MW + .02, MY + .30, MZ + .18), .005, GUM.m, parent=root)
for nm, dx, up, L, w in [('top right', .1786, True, .114, .054), ('top left', -.0643, True, .094, .047), ('low left', -.157, False, .135, .056), ('low right', .0800, False, .092, .046)]:
    x = MX + dx; z = lip(x, up); y = onto(trunk, x, z)[1] + (.066 if up else .044); d = -1 if up else 1; pts = [(x, y + .030, z - d * .020), (x + .004, y + .004, z + d * L * .45), (x + .010 * np.sign(dx), y + .004, z + d * L)]
    sculpt('Fang ' + nm, lambda p: tube(p * V(1, 1, 1), pts, lambda t: w * (.50 + .50 * (1 - t ** 1.6)) * (1 - .32 * t), 10) + .0022 * lumps(p, .06, 5), (x - .09, y - .08, z - .2), (x + .09, y + .11, z + .2), .0036, TOOTH.m, parent=root, root=lambda p: 1 - step(.0, .055, d * (p[..., 2] - z)))
# slime dribbling from the corner of the mouth
sx = .222; sz = lip(sx, False); s0 = onto(face, sx, sz - .035); s1 = onto(face, sx + .002, sz - .060); s2 = onto(face, sx + .004, sz - .092)
def drool(p): return some(.030, tube(p, [s0 + V(-.016, .036, .022), s0 + V(-.004, .000, .006), s1 + V(0, -.006, 0), s2 + V(0, -.010, 0)], lambda t: .026 - .010 * t, 8), ell(p, s0 + V(-.010, .022, .018), (.050, .034, .022)), ell(p, s2 + V(0, -.012, -.016), (.034, .032, .045)))
sculpt('Drool', drool, (sx - .1, s0[1] - .12, sz - .26), (sx + .1, s0[1] + .16, sz + .09), .0042, SLIME.m, parent=root)

# ---- three ribs in the hole in his side
for i, z in enumerate((.092, .000, -.092)):
    into = lambda x, d: (lambda q: q - normal(trunk, q) * d)(onto(trunk, HOLE[0] + x, HOLE[2] + z + .13 * x)); pts = [into(x, d) for x, d in ((-.230, .125), (-.125, .062), (0, .046), (.115, .062), (.200, .130))]
    sculpt(f'Rib {i + 1}', lambda p: tube(p, pts, lambda t: .027 + .004 * math.sin(t * 9 + i), 8) + .003 * lumps(p, .1, i), HOLE + V(-.26, -.02, z - .10), HOLE + V(.26, .30, z + .11), .0045, BONE.m, parent=root, dip=lambda p: .6 * step(.10, .17, np.abs(p[..., 0] - HOLE[0])))

# ---- the shirt: crumpled, torn at the hem, ripped over the ribs
def neck(p): return -.336 + .357 * np.maximum(step(.143, .714, np.abs(p[..., 0])), step(-.143, .357, p[..., 1]))
def hem(p): a = turn(p); return -.736 - .0714 * tri(a * 11 / 6.2832) - .05 * np.cos(a * 3 + 1) + .005 * np.sin(a * 41 + 3 * np.sin(a * 7))
def rip(p): b = np.arctan2(p[..., 0] - HOLE[0], p[..., 2] - HOLE[2]); return ell(p, HOLE, (.236, .4286, .221)) - .023 * np.cos(b * 7) - .003 * np.cos(b * 19 + 1)
SHO = V(.700, -.029, -.190)
def dress(p): q = p * V(1, 1, 1); q = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); return su(trunk(p), ball(q, SHO, .172), .13)
FOLDS = [([(-.92, -.30), (-.70, -.44), (-.42, -.50)], .040, .018), ([(-.90, -.42), (-.66, -.56), (-.36, -.60)], .036, -.012), ([(-.84, -.14), (-.62, -.26), (-.40, -.33)], .036, .013), ([(-.80, -.60), (-.52, -.68), (-.22, -.66)], .038, .014), ([(-.30, -.42), (-.22, -.54), (-.20, -.66)], .030, -.010),
    ([(.92, -.24), (.76, -.34), (.60, -.38)], .034, .014), ([(.86, -.44), (.76, -.50), (.70, -.56)], .030, -.011), ([(.40, -.33), (.30, -.44), (.22, -.62)], .032, .013), ([(.62, -.20), (.50, -.28), (.42, -.36)], .030, -.010), ([(.92, -.62), (.78, -.70), (.62, -.80)], .034, .012),
    ([(1.36, -.22), (1.60, -.40), (1.66, -.64)], .045, .016), ([(1.90, -.10), (1.92, -.34), (1.84, -.60)], .045, .013), ([(-1.36, -.22), (-1.58, -.40), (-1.64, -.66)], .045, .016), ([(-1.92, -.08), (-1.90, -.34), (-1.98, -.62)], .045, -.012), ([(2.18, -.12), (2.14, -.40), (2.20, -.66)], .045, .013), ([(-2.16, -.20), (-2.06, -.42), (-2.10, -.70)], .042, .012)]
def folds(p): a = turn(p); z = p[..., 2]; return lines(-a * .72, z, FOLDS) + .010 * np.cos(a * 9 + 2 * np.sin(z * 6.4)) * step(-.357, -.714, z) + .004 * lumps(p, .30, 9)
def cotton(p):   # the outside of the cloth
    d = dress(p) - .045 - folds(p); x = p[..., 0]; F = p[..., 1] < 0; n = neck(p) - p[..., 2]
    d = d - .008 * step(.050, .042, n) + .005 * np.exp(-((n - .047) / .006) ** 2) - .007 * F * step(-.004, .006, x) * step(.075, .068, x)   # a band round the neck, a strip down the front
    return d - .012 * np.exp(-(np.maximum(p[..., 2] - hem(p), 0) / .045) ** 2) - .012 * np.exp(-(np.maximum(rip(p), 0) / .04) ** 2)   # torn edges curl
def shirt(p): d = cotton(p); return every(.014, d, -(d + .050), p[..., 2] - neck(p), hem(p) - p[..., 2], -rip(p)) * .85
sculpt('Shirt', shirt, (-1.0, -.92, -.96), (1.0, .90, .10), .0062, SHIRT.m, parent=root, u=lambda p: -turn(p) * .72, v=lambda p: p[..., 2], low=lambda p: step(-.286, -.886, p[..., 2]), dip=lambda p: np.clip(-folds(p) / .016, 0, 1), worn=lambda p: np.clip(folds(p) / .03, 0, .6), seam=lambda p: (p[..., 1] < 0) * np.exp(-(p[..., 0] / .006) ** 2))
wear = lambda p: dress(p) - .045
def drop(f, x, z, L, r, seed, dx=0):       # yarn hanging off a torn edge
    q = onto(f, x, z); w = np.random.default_rng(seed).uniform(-.02, .02, 6); return [q + V(0, .02, .02), q + V(w[0] + dx * .3, -.008, -L * .35), q + V(w[1] + dx * .7, -.012 + w[2] * .4, -L * .7), q + V(w[3] + dx, -.010 + w[4], -L)]
for i, (x, z, L, dx) in enumerate([(-.50, -.735, .08, .02), (.30, -.80, .06, .02), (.56, -.77, .09, -.01)]): thread(f'Yarn shirt {i}', drop(wear, x, z, L, .0045, i, dx), .0048, SHIRT.m, root)

# ---- collar, knot and tie; somebody took a bite of it
def flap(s):
    pts = [(s * .017, -.407), (s * .307, -.236), (s * .350, -.350), (s * .171, -.514)][::int(s)]
    def f(p):
        o = poly(p[..., 0], p[..., 2], pts) - .017; away = step(.05, .30, np.abs(p[..., 0])) * step(-.28, -.42, p[..., 2]); h = wear(p) - .030 - .026 * away; rim = .004 * np.exp(-((o + .026) / .006) ** 2)
        return np.where(p[..., 1] < 0, every(.014, o, np.abs(h + rim * (h < 0)) - .020), .3) * .8
    return f, lambda p: 1 - np.abs(poly(p[..., 0], p[..., 2], pts) + .012), lambda p: along(p[..., 0], p[..., 2], pts)
for s in (-1, 1): f, hem_, run = flap(s); sculpt('Collar ' + 'LR'[s > 0], f, (min(0, s * .43) - .02, -.92, -.60), (max(0, s * .43) + .02, -.40, -.17), .005, COLLAR.m, parent=root, u=lambda p: p[..., 0] + p[..., 2] * .5, v=lambda p: p[..., 2] - p[..., 0] * .5, hem=hem_, run=run)
BAND = [(.051, -.393), (-.051, -.393), (-.094, -.514), (-.150, -.757), (-.043, -.886), (.050, -.779), (.043, -.514)]; KNOT = [(.086, -.321), (-.086, -.321), (-.051, -.429), (.051, -.429)]
def bite(p): x, z = p[..., 0], p[..., 2]; return np.min([np.hypot(x - a, z - b) - r for a, b, r in ((-.158, -.655, .044), (-.146, -.722, .040), (-.170, -.592, .036))], 0)
def tie(p):
    x, z = p[..., 0], p[..., 2]; o = np.maximum(poly(x, z, BAND) - .020, -bite(p)); m = x - (-.02 + .13 * (z + .39)) ; lift = .020 * step(-.70, -.90, z) + .006 * np.sin(z * 22)
    h = wear(p) - .032 - lift - .45 * np.clip(-o, 0, .050) + .010 * np.exp(-((m - .012) / .016) ** 2) * step(-.62, -.44, z) - .007 * np.exp(-((m + .03) / .02) ** 2) * step(-.62, -.44, z)
    return np.where(p[..., 1] < 0, every(.016, o, h, -(h + .055)), .3) * .7
stripes = lambda p: .1 + .017 - np.min([np.abs(p[..., 2] + z - .35 * p[..., 0]) for z in (.543, .657, .771)], 0)
sculpt('Tie', tie, (-.26, -1.0, -1.02), (.16, -.50, -.32), .0045, TIE.m, parent=root, stripe=stripes, low=lambda p: step(-.571, -.886, p[..., 2]), u=lambda p: p[..., 0] + p[..., 2], v=lambda p: p[..., 0] - p[..., 2], dip=lambda p: .8 * np.exp(-(bite(p) / .012) ** 2))
def knot(p): x, z = p[..., 0], p[..., 2]; o = poly(x, z, KNOT) - .020; h = wear(p) - .052 - .60 * np.clip(-o, 0, .060) + .008 * np.exp(-((x - .35 * (z + .37)) / .010) ** 2) * step(-.44, -.36, z) + .005 * np.exp(-((x + .045 + .3 * (z + .37)) / .010) ** 2); return np.where(p[..., 1] < 0, every(.022, o, h, -(h + .11)), .3) * .7
sculpt('Tie knot', knot, (-.17, -1.0, -.52), (.17, -.50, -.24), .0042, TIE.m, parent=root, u=lambda p: p[..., 0] + p[..., 2], v=lambda p: p[..., 0] - p[..., 2], low=lambda p: np.full(p.shape[:-1], .30))

# ---- the brain, in its bowl, with a fork in it
TOP = joint('Brain', (0, 0, .657), (0, -2.9, 0), root)
FO, FA = V(-.186, -.10, .300), unit(-.42, -.02, 1); FX = unit(*np.cross((0, 1, 0), FA)); FN = np.cross(FA, FX); TINES = (-.094, -.0315, .0315, .094)
def worms(p):                              # 0 down in a groove, 1 on top of a fold; each half has its own
    q = (p - V(0, 0, .045)) / V(.585, .555, .405); s = q / np.maximum(ln(q), 1e-6)[..., None] * .47; side = np.sign(p[..., 0]); s = s + .012 * np.stack([lumps(s, .2, 1), lumps(s, .2, 2), lumps(s, .2, 3)], -1)
    u = s @ unit(.35, .80, .48) + .040 * side; f = np.sin(6.2832 / .40 * (u + .105 * lumps(s + .7 * side[..., None], .46, 1) + .030 * lumps(s, .21, 4)))
    t = np.clip(np.abs(f) / .92, 0, 1); return 1 - (1 - t) ** 2.3
split = lambda p: np.exp(-((p[..., 0] + .010 * np.sin(p[..., 1] * 14)) / .030) ** 2)
def brain(p):
    d = ell(p, (0, 0, .045), (.588, .558, .408)) + .052 * (1 - worms(p)) + .060 * split(p) + .025 * np.exp(-(p[..., 0] / .10) ** 2) + .004 * lumps(p, .14, 2)
    for x in TINES: d = d + .016 * np.exp(-((ln(np.cross(p - FO - FX * x, FA)) / .030) ** 2)) * (p[..., 2] > .1)
    return d * .62
sculpt('Brain folds', brain, (-.64, -.61, -.12), (.64, .61, .49), .0056, BRAIN.m, parent=TOP, dip=lambda p: 1 - worms(p), gap=split)
def fork(p):
    q = p - FO; u, w, t = q @ FX, q @ FN, q @ FA; w = w - .0714 * step(.05, .30, t) * (1 - step(.30, .50, t)); w = w + .016 * np.sin(np.clip((t + .11) / .30, 0, 1) * np.pi); q = np.stack([u, w * 1.12, t], -1)
    tines = np.min([cone(q, (x * .97, 0, -.12), (x, 0, .19), .0145, .0225) for x in TINES], 0); palm = every(.03, rbox(q, (0, 0, .245), (.1185, .031, .072), .030), np.abs(u) - .125 + .9 * np.maximum(t - .25, 0))
    grip = some(.02, cone(q, (0, 0, .43), (0, 0, .70), .030, .054), cone(q, (0, 0, .30), (0, 0, .44), .046, .029)); inset = .006 * step(.012, .004, np.abs(cone(np.stack([u, 0 * u, t], -1), (0, 0, .56), (0, 0, .69), .010, .024)) ) * (np.abs(w) > .012)
    return some(.022, some(.006, tines, palm), grip + inset) * .8
sculpt('Fork', fork, (-.72, -.26, .16), (.06, .18, 1.12), .0046, METAL.m, parent=TOP, dip=lambda p: step(.10, -.02, (p - FO) @ FA - .13))

# ---- arms. Here +y is ahead and s = 1 is his own right, which is the left as you look at him
def digits(s):                             # three chubby fingers, none alike: the way each one runs, and how thick
    out = []
    for i, (k, d, L, a, b, A) in enumerate([(V(-s * .0943, 0, -.571), unit(-s * .8, .06, -.72), .1257, .090, .0957, .2), (V(-s * .0057, 0, -.621), unit(-s * .06, 0, -1), .1786, .087, .093, .34), (V(s * .0943, 0, -.593), unit(s * .5, 0, -.9), .1286, .0786, .083, .42)]):
        c = V(0, -1, 0) if i else V(s * .35, -1, -.2); c = c - (c @ d) * d; c /= np.linalg.norm(c); at = lambda m, k=k, d=d, c=c, L=L, A=A: k + (d * m if m < 0 else L / A * math.sin(A * m / L) * d + L / A * (1 - math.cos(A * m / L)) * c); out.append((at, d, c, L, a, b, A))
    return out
def knuckle(p, a, b, up, r, w, tip=None):  # a short bone: a slim shaft with flat, flared ends; tip rounds the far one off
    a, b = V(*a), V(*b); d = unit(*(b - a)); up = unit(*(up - (up @ d) * d)); far = plate(p, b - d * .020, d, up, w * .92, .026, w * .74) if tip is None else plate(p, b - d * .030, d, up, tip, .042, tip * .8); return some(.022, cone(p, a, b - d * .02, r, r * .92), plate(p, a + d * .020, d, up, w, .026, w * .80), far)
def plate(p, q, along, up, w, l, h): side = np.cross(along, up); d = p - q; return ell(np.stack([d @ side, d @ along, d @ up], -1), (0, 0, 0), (w, l, h))   # a nail
def rag(p, z, n, amp, seed=0): a = np.arctan2(p[..., 0], p[..., 1]); return p[..., 2] - z + amp * tri(a * n / 6.2832 + seed * .37) + amp * .09 * np.sin(a * 23 + seed + 2 * np.sin(a * 4))   # below 0 under a ragged edge
def sleeve(p, s):
    a = np.arctan2(p[..., 0], p[..., 1]); z = p[..., 2]; f = .008 * np.cos(a * 5 + 3 * np.sin(z * 9) + s) * step(.05, -.12, z) + .007 * np.sin(z * 46 + 2 * np.sin(a * 2 + s)) * step(-.02, -.10, z) + .004 * lumps(p, .2, 12 + int(s)); return f
def sleeve_out(p, s): return cone(p, (0, 0, .0286), (0, 0, -.286), .195, .216) - sleeve(p, s) - .012 * np.exp(-(rag(p, -.164, 7, .05, s) / .035) ** 2)
def cuff(p, s): d = sleeve_out(p, s); return every(.014, d, -(d + .044), -rag(p, -.164, 7, .05, s)) * .85
def low_arm(p): return step(-.286, -.714, p[..., 2])
def forearm(p): return su(cone(p, (0, 0, .0286), (0, 0, -.486), .143, .106), ell(p, (0, .01, -.27), (.128, .124, .17)), .05)
for s in (1, -1):
    bony = s > 0; A = limb('Bone arm' if bony else 'Green arm', (-s * .743, -.0286, -.186), -s * 46, 10, root); D = digits(s)
    sculpt('Sleeve ' + 'RL'[bony], lambda p: cuff(p, s), (-.30, -.30, -.32), (.30, .30, .28), .0052, SHIRT.m, parent=A, u=lambda p: np.arctan2(p[..., 0], p[..., 1]) * .2, v=lambda p: p[..., 2], low=lambda p: step(.0, -.23, p[..., 2]), dip=lambda p: np.clip(-sleeve(p, s) / .014, 0, 1), worn=lambda p: np.clip(sleeve(p, s) / .03, 0, .6))
    for i, (a, L) in enumerate(((.5, .10), (2.3, .07), (4.4, .09))): d_ = V(math.sin(a), math.cos(a), 0); thread(f'Yarn sleeve {s}{i}', [d_ * .195 + V(0, 0, -.15), d_ * .205 + V(.01, 0, -.19), d_ * .200 + V(-.012, .01, -.19 - L * .5), d_ * .206 + V(.006, 0, -.19 - L)], .0046, SHIRT.m, A)
    if not bony:
        tips = [(at(L), at(L) - at(L * .8), -c, b) for at, d, c, L, a, b, _ in D]; tips = [(q, t / np.linalg.norm(t), n, b) for q, t, n, b in tips]; tips = [(q, t, unit(*(n - (n @ t) * t)), b) for q, t, n, b in tips]
        nails = lambda p: np.min([plate(p, q + t * b * .50 + n * b * .72, unit(*(t - .45 * n)), unit(*(n + .45 * t)), .046, .052, .020) for q, t, n, b in tips], 0)
        def hand(p):
            g = some(.014, *[tube(p, [at(m) for m in np.linspace(-.07, L, 6)], lambda t, a=a, b=b: a + (b - a) * t - .006 * math.exp(-((t - .52) / .10) ** 2), 3) for at, d, c, L, a, b, _ in D]); d = su(su(forearm(p), ell(p, (0, 0, -.536), (.169, .126, .143)), .086), g, .040)
            d = d + .005 * np.exp(-((p[..., 2] + .43 + .02 * np.sin(p[..., 0] * 20)) / .012) ** 2) + .0045 * lumps(p, .22, 3) + .0014 * lumps(p, .08, 5) - .010 * np.exp(-(ln(p[..., :2] - V(.0, .12)) / .05) ** 2) * step(-.62, -.52, p[..., 2]) * step(-.40, -.48, p[..., 2])
            n = nails(p); d = d + .006 * np.exp(-((n - .004) / .006) ** 2); return su(d, n, .003)
        sculpt('Green hand', hand, (-.44, -.32, -1.04), (.44, .30, .24), .006, FLESH.m, parent=A, low=low_arm, nail=lambda p: np.clip(.018 - nails(p), 0, .1), spot=lambda p: 1 - step(.03, .062, ln(p - V(.07, .10, -.34)) * (1 + .2 * lumps(p, .1, 3))))
    else:
        end = lambda p: rag(p, -.325, 5, .046, 1)
        def stump(p): d = forearm(p) + .0045 * lumps(p, .22, 3) - .009 * np.exp(-(end(p) / .03) ** 2); return ss(every(.012, d, -end(p)), cone(p, (0, 0, -.22), (0, 0, -.6), .050, .090), .012)
        sculpt('Torn arm', stump, (-.2, -.2, -.52), (.2, .2, .24), .0052, FLESH.m, parent=A, low=low_arm, wound=lambda p: np.exp(-(end(p) / .016) ** 2), meat=lambda p: step(.006, .024, -forearm(p)) * (p[..., 2] < -.15))
        def bones(p):   # two bones down the arm, a handful of pebbles, and three long fingers with knobs on
            arm = some(.006, bone_(p, [(s * .046, .0, -.16), (s * .050, .006, -.28), (s * .044, 0, -.402)], .042, .062), bone_(p, [(-s * .046, -.004, -.16), (-s * .052, -.006, -.28), (-s * .046, 0, -.394)], .035, .054)); K = [at(0) * V(1.22, 1, 1) for at, *_ in D]
            wrist = some(.008, *[ell(p, (s * x, y, z), (.054, .054, .044)) for x, y, z in ((.066, .004, -.452), (-.004, .012, -.448), (-.068, .0, -.444))]); palm = [knuckle(p, V(k[0] * .56, .004, -.474), k + V(0, .004, -.004), V(0, -1, 0), .034, .054) for k in K]; fingers = []
            for (at, d, c, L, a, b, _), k in zip(D, K): q = k - at(0); F = L + .112; fingers.append(np.minimum(knuckle(p, q + at(.012), q + at(F * .56), c, .033, .056), knuckle(p, q + at(F * .585), q + at(F), c, .030, .050, .036)))
            return some(.003, arm, wrist, *palm, *fingers) + .0018 * lumps(p, .07, 4)
        def pits(p): e = .012; return np.clip((bones(p + 0) - (bones(p + V(e, 0, 0)) + bones(p - V(e, 0, 0)) + bones(p + V(0, e, 0)) + bones(p - V(0, e, 0)) + bones(p + V(0, 0, e)) + bones(p - V(0, 0, e))) / 6) * 520, 0, 1)   # how far down in a dent
        sculpt('Bone hand', bones, (-.50, -.34, -1.06), (.50, .30, -.10), .0046, BONE.m, parent=A, dip=pits)

# ---- legs. A brown shoe on one; the other has lost its shoe, half a trouser leg and most of its shin
GROUND = -.664
flat = lambda d, p, k=.03: si(d, GROUND - p[..., 2], k)
def trouser(s):
    edge = (lambda p: rag(p, -.300, 6, .072, .54)) if s > 0 else (lambda p: rag(p, -.255 + .150 * np.exp(-((np.arctan2(p[..., 0], p[..., 1]) + .10) / .75) ** 2), 6, .066, 2.))
    def f(p):
        a = np.arctan2(p[..., 0], p[..., 1]); z = p[..., 2]; return .010 * np.cos(a * 4 + 2.5 * np.sin(z * 8 + s)) * step(-.02, -.22, z) + .005 * np.sin(z * 34 + 2.2 * np.sin(a * 2 + s * 1.3)) + .004 * lumps(p, .22, 15 + int(s))
    side = lambda p: np.exp(-(np.abs(np.arctan2(p[..., 1], s * p[..., 0])) * .28 / .008) ** 2) * (p[..., 0] * s > 0)
    def out(p): return cone(p, (0, 0, .143), (0, 0, -.40), .290, .278) - f(p) - .008 * np.exp(-(edge(p) / .04) ** 2) + .006 * side(p)
    def g(p): d = out(p); return every(.016, d, -(d + .052), -edge(p)) * .85
    return g, f, side
for s in (1, -1):
    shod = s > 0; L = limb('Shoe leg' if shod else 'Bone leg', (-s * .343, 0, MID - .771), 0, 0, ground); g, f, side = trouser(s)
    sculpt('Trouser ' + 'RL'[shod], g, (-.36, -.36, -.46), (.36, .36, .46), .0062, TROUSER.m, parent=L, u=lambda p: np.arctan2(p[..., 0], p[..., 1]) * .28, v=lambda p: p[..., 2], low=lambda p: step(.07, -.357, p[..., 2]), dip=lambda p: np.clip(-f(p) / .018, 0, 1), worn=lambda p: np.clip(f(p) / .034, 0, .5), seam=side)
    for i, (a, z, l) in enumerate(((.7, -.33, .06), (1.9, -.30, .07), (3.6, -.31, .08)) if shod else ((.95, -.27, .08), (-1.15, -.24, .10), (2.6, -.29, .09))): d_ = V(math.sin(a), math.cos(a), 0); thread(f'Yarn trouser {s}{i}', [d_ * .262 + V(0, 0, z + .05), d_ * .275 + V(.008, 0, z), d_ * .270 + V(-.012, .012, z - l * .5), d_ * .278 + V(.008, 0, z - l)], .0052, TROUSER.m, L)
    if shod:
        sculpt('Ankle', lambda p: cone(p, (0, 0, -.07), (0, 0, -.54), .186, .160) + .004 * lumps(p, .2, 3), (-.24, -.24, -.58), (.24, .24, .16), .008, FLESH.m, parent=L, low=lambda p: step(-.286, -.571, p[..., 2]))
        def last(p): return some(.071, cone(p, (0, -.01, -.471), (0, -.01, -.571), .205, .232), ell(p, (0, .186, -.550), (.236, .290, .143)))
        def upper(p):
            d = last(p); z = p[..., 2]; y = p[..., 1]; top = z + .405 - .05 * step(.05, -.2, y) - .02 * np.cos(np.arctan2(p[..., 0], y) * 2); cap = y - .345 + .9 * p[..., 0] ** 2
            d = d - .007 * step(-.004, .004, cap) + .005 * np.exp(-((z + .50 - .55 * (y - .12)) / .016) ** 2) * step(.20, .08, np.abs(y - .20)) * step(.06, .12, np.abs(p[..., 0])) + .003 * lumps(p, .16, 6)   # a toe cap, and creases where the foot bends
            d = d - .012 * np.exp(-(top / .028) ** 2); return ss(every(.018, d, top, -.612 - z), cone(p, (0, -.01, -.30), (0, -.01, -.52), .178, .168), .014)
        sculpt('Shoe', upper, (-.31, -.31, -.68), (.31, .53, -.32), .0056, LEATHER.m, parent=L, worn=lambda p: step(.34, .47, p[..., 1]), dip=lambda p: np.maximum(np.exp(-((p[..., 1] - .345 + .9 * p[..., 0] ** 2 + .006) / .007) ** 2), .8 * step(-.585, -.610, p[..., 2])))
        def welt(p): d = last(p) - .018; z = p[..., 2]; return every(.012, d + .006 * np.exp(-((z + .628) / .004) ** 2), z + .602, GROUND - z)
        sculpt('Shoe sole', welt, (-.34, -.34, -.70), (.34, .56, -.57), .0052, SOLE.m, parent=L)
        sit = lambda x, y: (x, y, (lambda z: z[np.argmin(np.abs(upper(np.stack([np.full_like(z, x), np.full_like(z, y), z], -1))))] + .008)(np.linspace(-.36, -.60, 1200)))
        for j, (y, k) in enumerate(((.200, 1), (.200, -1), (.290, 1), (.290, -1))): pts = [sit(-.096 * k, y - .036), sit(-.036 * k, y - .012), sit(.036 * k, y + .012), sit(.096 * k, y + .036)]; pts = [V(*pts[0]) - V(0, 0, .02)] + pts + [V(*pts[-1]) - V(0, 0, .02)]; sculpt(f'Lace {j}', lambda p: tube(p, pts, .0150, 5) + .0015 * np.sin((p[..., 0] * k + p[..., 1]) * 260), (-.15, .10, -.66), (.15, .42, -.34), .0042, LACE.m, parent=L)
    else:
        knee = lambda p: rag(p, -.150, 6, .045, 3); cuff_ = lambda p: -rag(p, -.432, 7, .036, 5)
        def thigh(p): d = cone(p, (0, 0, .05), (0, 0, -.40), .200, .172) + .004 * lumps(p, .2, 3) - .010 * np.exp(-(knee(p) / .03) ** 2); return ss(every(.014, d, -knee(p)), cone(p, (0, 0, -.06), (0, 0, -.5), .10, .145), .014)
        sculpt('Torn leg', thigh, (-.26, -.26, -.30), (.26, .26, .30), .0062, FLESH.m, parent=L, wound=lambda p: np.exp(-(knee(p) / .016) ** 2), meat=lambda p: step(.008, .028, .190 - np.hypot(p[..., 0], p[..., 1])) * (p[..., 2] < .05))
        TOES = [(x, .314 - abs(x) * .35, -.564) for x in (-.157, 0, .157)]
        nails = lambda p: np.min([plate(p, V(x, y + .066, z + .046), unit(x * .5, .62, -.55), unit(x * .4, .62, .72), .046, .044, .018) for x, y, z in TOES], 0)
        def foot(p):
            d = some(.030, ell(p, (0, .045, -.550), (.232, .270, .128)), *[ell(p, t, (.098, .106, .098)) for t in TOES]); d = su(d, cone(p, (0, -.02, -.40), (0, -.01, -.55), .128, .165), .07); d = d + .004 * lumps(p, .2, 4) + .0013 * lumps(p, .07, 2)
            d = d - .009 * np.exp(-(cuff_(p) / .028) ** 2); d = ss(every(.012, d, -cuff_(p)), cone(p, (0, -.01, -.40), (0, .0, -.52), .098, .070), .012); d = flat(d, p); n = nails(p); return su(d + .006 * np.exp(-((n - .004) / .006) ** 2), n, .003)
        sculpt('Bare foot', foot, (-.33, -.30, -.69), (.33, .50, -.38), .0056, FLESH.m, parent=L, low=lambda p: step(-.43, -.67, p[..., 2]), toenail=lambda p: np.clip(.018 - nails(p), 0, .1), wound=lambda p: np.exp(-(cuff_(p) / .016) ** 2) * (np.hypot(p[..., 0], p[..., 1]) < .2), meat=lambda p: step(.02, .035, .150 - np.hypot(p[..., 0], p[..., 1] + .012)) * (p[..., 2] > -.54) * (cone(p, (0, -.01, -.40), (0, .0, -.52), .098, .070) < .02))
        def shin(p): return some(.008, bone_(p, [(.020, .015, -.100), (.030, .024, -.30), (.020, .010, -.535)], .050, .092, .074), bone_(p, [(-.072, -.01, -.13), (-.084, -.004, -.31), (-.064, -.006, -.530)], .027, .046, .044), ell(p, (.02, .080, -.150), (.056, .034, .058))) + .0026 * lumps(p, .09, 4) + lines(p[..., 0], p[..., 2], [([(.045, -.33), (.020, -.36), (.035, -.40)], .006, .012)]) * (p[..., 1] > 0)
        sculpt('Shin bones', shin, (-.17, -.15, -.64), (.17, .17, .02), .0048, BONE.m, parent=L, dip=lambda p: np.maximum(np.clip(lines(p[..., 0], p[..., 2], [([(.045, -.33), (.020, -.36), (.035, -.40)], .006, .012)]) / .010, 0, 1) * (p[..., 1] > 0), .75 * step(-.44, -.50, p[..., 2])))

# ---- the same monster for the game. Its limbs hang the right way already; it draws the eyes itself, so that they can look about and blink
if os.environ.get('GAME'):
    def shut(p):                           # the mouth closes, and everything in it goes along
        x = np.clip(p[:, 0], MX - MW * 1.05, MX + MW * 1.05); z = mid(x); far = np.sqrt(((p[:, 0] - MX) / (MW * 1.03)) ** 2 + ((p[:, 2] - z) / (MH * 1.2)) ** 2)
        k = (1 - step(.95, 1.8, far)) * step(MY + .60, MY + .286, p[:, 1]); q = p.copy(); q[:, 2] = z + (p[:, 2] - z) * (1 - .86 * k); return q
    def curl(D, turns, stretch=(1, 1, 1)): # bends the fingers further: straight first, then round again. D: knuckle, direction, which way it curls, length, how far it is bent now, thickness
        def f(p):
            dist = np.stack([tube(p, [k + (L / A) * (math.sin(A * t) * d + (1 - math.cos(A * t)) * c) for t in np.linspace(0, 1, 4)], b, 3) for k, d, c, L, A, b in D], -1); w = np.exp(-(dist - dist.min(-1, keepdims=True)) / .0086); w /= w.sum(-1, keepdims=True); out = np.zeros_like(p)
            for i, (k, d, c, L, A, b) in enumerate(D):
                q = p - k; t, h = q @ d, q @ c; side = q - t[:, None] * d - h[:, None] * c; R = L / A; th = np.arctan2(t, R - h); tx, hx = t - R * math.sin(A), h - R * (1 - math.cos(A)); past = th > A
                m = np.where(past, L + tx * math.cos(A) + hx * math.sin(A), th * R); u = np.where(past, hx * math.cos(A) - tx * math.sin(A), R - np.hypot(t, R - h)); m, u = np.where(t > 0, m, t), np.where(t > 0, u, h)
                B = turns[i] or 1e-4; m = np.where(m > 0, m * stretch[i], m); n = np.clip(m, 0, L); a = B * n / L; out += w[:, i:i + 1] * (k + (L / B * np.sin(a) + (m - n) * np.cos(a) - u * np.sin(a))[:, None] * d + (L / B * (1 - np.cos(a)) + (m - n) * np.sin(a) + u * np.cos(a))[:, None] * c + side)
            return out
        return f
    def fingers_of(s, bony):
        out = []
        for at, d, c, L, a, b, A in digits(s): F = L + .112 if bony else L; out.append((at(0) * V(1.22 if bony else 1, 1, 1), d, c, F, A * F / L, .045 if bony else b))
        return out
    from game import *; G = dict(body=[], top0=[], armR=[], armL=[], legR=[], legL=[]); HOME = {'Torso': 'body', 'Brain': 'top0', 'Bone arm': 'armR', 'Green arm': 'armL', 'Shoe leg': 'legR', 'Bone leg': 'legL'}
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(('Eye', 'Glint'))]: G[HOME[o.parent.name]].append(o)
    MORPH = {o.name: dict(shut=shut) for o in G['body'] if o.name in ('Body skin', 'Tongue', 'Gums', 'Drool') or o.name.startswith('Fang')}
    for nm, s in (('Bone hand', 1), ('Green hand', -1)): D = fingers_of(s, s > 0); MORPH[nm] = dict(rude=curl(D, (2.7, 0, 2.7), (.8, 1.5 if s < 0 else 1.25, .8)), grip=curl(D, (1.3, 1.7, 1.7)))
    LOOK = {'Zombie skin': ('skin', .42), 'Bone': ('teeth', .4), 'Shirt cotton': ('felt', .75), 'Collar cotton': ('felt', .75), 'Trouser wool': ('felt', .85), 'Tie silk': ('toy', .42), 'Shoe leather': ('toy', .3), 'Shoe sole': ('toy', .6), 'Shoelace': ('toy', .7), 'Brain': ('skin', .24), 'Fork metal': ('toy', .25), 'Tooth': ('teeth', .2), 'Tongue': ('teeth', .22), 'Gums': ('teeth', .25), 'Surgeon thread': ('toy', .55), 'Slime': ('teeth', .1)}
    K = .70; look = [dict(at=[round(float(v), 3) for v in (-c[0] * K, c[2] * K, c[1] * K)], r=round(r * K, 3), open=o, tilt=t, dot=False) for (_, _, c, r), o, t in zip(EYES, (1.15, .25), (0, -.15))]
    game('groan', G, LOOK, K, [((0, 0, MID + .657), (-.05, 0, 1), .3, 95, 1)], MORPH, warm='#3a4a5a', dark=.5, eyes=look, lid='#86ab78', arm=[.52, -.13], leg=[.24, HIP], wide=.5)
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'groan.json'); j = json.load(open(f)); j['tops'] = [{k: v for k, v in dict(t, carry=True, sway=.5, most=.2, pop=.34).items() if (k, v) != ('sway', 1)} for t in j['tops']]; json.dump(j, open(f, 'w'))   # the brain hops along when he is happy, sways a little, and floats up to pop out of the skull when he falls
    f = f[:-5] + '.parts.json'; j = json.load(open(f)); small = ('Stitches', 'Lace', 'Collar', 'Tie', 'Fang', 'Rib', 'Gums', 'Drool', 'Sleeve', 'Torn', 'Shin', 'Fork')
    for q in j['parts']: q['far'] = 0 if q['name'].startswith('Yarn') else .15 if q['name'].startswith(small) else .5   # what the light version can do without
    json.dump(j, open(f, 'w')); sys.exit(0)

# ---- pictures
rig, cam = studio(high=3.05); aim(rig, cam, yaw=-18, look=(0, 0, 1.52), far=9.6)
if os.environ.get('BLEND'): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['BLEND']), compress=True)
os.makedirs(OUT, exist_ok=True); SZ = float(os.environ.get('SIZE', 1)); px = lambda a: int(a * SZ)
BODY = dict(look=(0, 0, 1.52), far=9.6); ALL = dict(hero=dict(yaw=-18, **BODY), front=dict(yaw=0, **BODY), left34=dict(yaw=35, **BODY), side=dict(yaw=-90, **BODY), back34=dict(yaw=-145, **BODY), back=dict(yaw=180, **BODY),
    face=dict(yaw=-8, look=(0, 0, 1.62), far=4.9, w=1500, h=1200), brain=dict(yaw=-20, look=(0, 0, 2.3), far=4.6, up=22, w=1500, h=1200), shirt=dict(yaw=12, look=(.1, 0, 1.0), far=4.2, w=1500, h=1200), temple=dict(yaw=40, look=(.35, 0, 1.75), far=3.6, w=1200, h=1200), hands=dict(yaw=0, look=(-.95, 0, 1.0), far=3.4, w=1200, h=1200), hands2=dict(yaw=0, look=(.95, 0, 1.0), far=3.4, w=1200, h=1200), feet=dict(yaw=-10, look=(0, 0, .3), far=4.4, up=8, w=1500, h=1000))
ALL['icon'] = dict(yaw=-15.8, look=(0, 0, 1.78), far=6.55, up=7, w=256, h=256)   # the picture in the locker, see-through round him
if VIEWS == ['icon']: sc = bpy.context.scene; bpy.data.objects['Backdrop'].hide_render = True; sc.render.film_transparent = True; sc.render.image_settings.file_format = 'WEBP'; sc.render.image_settings.color_mode = 'RGBA'
for v in [v for v in VIEWS if v != 'none']: k = dict(ALL[v]); k['w'], k['h'] = px(k.get('w', 1200)), px(k.get('h', 1500)); shoot(rig, cam, os.path.join(os.path.abspath(OUT), v + ('.webp' if v == 'icon' else '.png')), **k)
