"""Snowmancer, after the Frostfall lineup art: a snow monster in a rage, with a black top hat, a red knitted scarf, and real sticks for brows, arms and legs.
blender -b --factory-startup -P blender/frostfall/snowmancer.py -- <folder for pictures> [views]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OUT = args[0] if args else 'out'; VIEWS = args[1].split(',') if len(args) > 1 else ['hero']; GAME = bool(os.environ.get('GAME'))   # GAME=1 writes the parts for the game instead of pictures
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---- what it is made of
SNOW = snow(); SNOW_FACE = snow('Snow face')
inside = SNOW_FACE.ramp(SNOW_FACE.mark('mouth'), .35, .65); SNOW_FACE.over('#6b0f35', inside); SNOW_FACE.over('#2c0418', SNOW_FACE.ramp(SNOW_FACE.mark('deep'), .05, .24)); SNOW_FACE.over('#1d1026', SNOW_FACE.ramp(SNOW_FACE.mark('socket'), .0135, .0105))
HAT = plush('Hat felt', '#1b1820', '#0e0c12', '#5d566e', .4, .25); HAT.bump(HAT.noise(120, 3), .12, .004)
BAND = plush('Hat ribbon', '#d549f2', '#b42fdc', '#f3a8ff', .28, .45)
BARK = bark()
KNIT = plush('Scarf wool', '#a90f1f', '#930b1a', '#ff8f86', .55, .06); KNIT.set('Sheen Weight', .6); KNIT.over('#ea2a33', KNIT.ramp(KNIT.mark('stripe'), .42, .58)); KNIT.over('#5c0611', KNIT.ramp(KNIT.mark('dip'), .35, 1, 0, .5)); KNIT.bump(KNIT.noise(220, 2), .25, .003)
TOOTH = Look('Tooth', '#fffaf6', .14, .8, .25, (.9, .7, .6), size=.03)
TONGUE = Look('Tongue', '#d92a55', .22, .6, .35, (1, .3, .3), size=.05); TONGUE.bump(TONGUE.cells(75), .2, .004)
INK = Look('Eye', '#150d1e', .16, .9); COAL = Look('Coal button', '#2a2130', .3, .55); COAL.bump(COAL.noise(26, 5), .28, .01)
CARROT = Look('Carrot', '#ff8412', .3, .45, .25, (1, .4, .1), size=.05); CARROT.over('#ffae2e', CARROT.ramp(CARROT.mark('along'), .35, 1)); CARROT.over('#d9540a', CARROT.ramp(CARROT.mark('ring'), .3, 1, 0, .55)); CARROT.bump(CARROT.noise(30, 4), .12, .006)
EYE = Look('Eyeball', '#ffffff', .2, .45, .12, (.7, .6, 1.), size=.03); g = EYE.mark('gaze'); EYE.over('#5b1aa8', EYE.ramp(g, .0665, .0645)); EYE.over('#9a4bf0', EYE.ramp(EYE.mark('low'), .0, .06, 0, .75)); EYE.over('#ffffff', EYE.ramp(g, .0645, .0665)); EYE.over('#120a1c', EYE.ramp(g, .049, .047))
GLINT = Look('Eye glint', '#ffffff', .1, .5); GLINT.set('Emission Color', (1, 1, 1, 1)); GLINT.set('Emission Strength', .7)

ground = joint('Snowmancer'); LIFT = .215; root = joint('Torso', (0, 0, LIFT), parent=ground)   # everything but the legs hangs on the torso
def twig(name, limbs, parent, vox=.0055, rough_=1., mirror=1):   # real sticks grown together; limbs: (points, thickness along it, seed)
    m = V(mirror, 1, 1); W = []
    for pts, R, seed in limbs:
        c = spline(pts, 14); L = np.concatenate([[0], np.cumsum(ln(np.diff(c, axis=0)))]); T = np.gradient(c, axis=0); T /= ln(T)[:, None]; a = np.cross(T[0], V(.3, .2, 1) if abs(T[0][2]) < .8 else V(1, .2, 0)); A = []
        for t in T: a = a - t * (a @ t); a = a / np.linalg.norm(a); A.append(a)
        W.append((pts, R, seed, c, L, T, np.array(A), np.cross(T, np.array(A))))
    def groove(p, w):   # long wandering ridges, and a knot here and there
        _, R, seed, c, L, T, A, B = w; i = np.argmin(((p[:, None, :] - c[None]) ** 2).sum(-1), 1); q = p - c[i]; s = L[i] + (q * T[i]).sum(-1); g = np.arctan2((q * B[i]).sum(-1), (q * A[i]).sum(-1)); k = seed * 1.7
        v = .52 * np.cos(g * 6 + .9 * np.sin(s * 9 + k)) + .34 * np.cos(g * 11 + 1.3 * np.sin(s * 13 + k * 2) + 1) + .14 * np.sin(s * 22 + 2 * np.sin(g * 2 + k)); knot = sum(np.exp(-((s - z * L[-1]) / .03) ** 2 - (np.angle(np.exp(1j * (g - o - k))) / .75) ** 2) for z, o in ((.33, 1.), (.72, 3.6)))
        return v, knot
    def f(p):
        p = p * m; d = None
        for w in W: e = tube(p, w[0], w[1], 8); near = np.abs(e) < .05; v = np.zeros(len(p)); v[near] = (lambda g: -.0036 * rough_ * g[0] - .011 * rough_ * g[1])(groove(p[near], w)); e = e + v; d = e if d is None else su(d, e, .02)
        return d * .92
    def crease(p):
        p = p * m; D = np.stack([tube(p, w[0], w[1], 8) for w in W]); G = np.stack([groove(p, w)[0] for w in W]); return np.take_along_axis(G, D.argmin(0)[None], 0)[0]
    P = np.concatenate([w[3] for w in W]) * m; b = max(max(R(t) for t in (0, .5, 1)) for _, R, _ in limbs) + .04; return sculpt(name, f, P.min(0) - b, P.max(0) + b, vox, BARK.m, parent=parent, crease=crease)

# ---- body: one big soft snowball
def body(p):
    d = su(ell(p, (0, 0, .60), (.865, .81, .565)), ell(p, (0, 0, .98), (.50, .47, .30)), .16); q = p * V(1, 1, 1); q[..., 0] = np.abs(q[..., 0])
    d = su(d, ball(q, (.715, -.064, .845), .10), .12); d = su(d, ball(q, (.32, -.02, .135), .118), .12)   # snow packed round the sticks
    return d + .0055 * lumps(p, .42, 1) + .0016 * lumps(p, .11, 2)
sculpt('Body', body, (-.94, -.90, -.02), (.94, .90, 1.33), .008, SNOW.m, parent=root)
for i, (x, z, r) in enumerate([(.115, .855, .102), (.14, .52, .108)]):
    q, n = outward(body, (x * .2, 0, z), (x, -.7, 0)); M = Vector(n).to_track_quat('Z', 'Y').to_matrix().to_4x4(); M.translation = Vector(q)
    sculpt(f'Button {i + 1}', lambda p: ell(p, (0, 0, .012), (r, r * .97, .058)) + .0022 * lumps(p, .09, 3 + i), (-.12, -.12, -.06), (.12, .12, .09), .0045, COAL.m, M, root)

# ---- head, with the snarl cut into it
HEAD = joint('Head', (-.03, -.03, 1.715), (1, -4, 0), root); HEAD.scale = (1.05, 1.05, 1.04)
def skull(p): return su(ell(p, (0, 0, 0), (.588, .555, .455)), ell(p, (0, 0, -.21), (.50, .47, .25)), .10) + .0045 * lumps(p, .38, 4) + .0014 * lumps(p, .1, 5)
MW = .275
def grin(p):   # the outline, seen from the front: corners pulled down, one side hitched up in a sneer
    x = p[..., 0] - .01; z = p[..., 2] - .10 * x; u = x / MW; a = np.abs(u); top = -.072 - .180 * a ** 2.2 + .012 * np.exp(-((u - .5) / .25) ** 2); low = -.250 - .020 * a ** 2 + .014 * np.exp(-(u / .4) ** 2)
    ts = .180 * 2.2 * a ** 1.2 / MW; return si((z - top) / np.sqrt(1 + ts * ts), low - z, .03)
def front(p): return np.where(p[..., 1] < 0, 0, 1.)
EYES = [(s, V(s * .207, 0, .148 + (.008 if s > 0 else 0)), V(.108, .08, .118)) for s in (-1, 1)]; EYES = [(s, onto(skull, c[0], c[2]) + V(0, .032, 0), r) for s, c, r in EYES]
def scowl(p, s):   # the heavy ridge of snow over each eye
    return tube(p, [onto(skull, s * x, z) + V(0, y, 0) for x, z, y in ((.055, .185, .012), (.12, .232, .002), (.23, .292, .004), (.36, .325, .045))], lambda t: .058 - .026 * t, 6)
def face(p):
    h = skull(p); g = grin(p) + front(p); cheek = .032 * (np.exp(-((p[..., 0] - .35) ** 2 + (p[..., 2] + .10) ** 2) / .010) + np.exp(-((p[..., 0] + .33) ** 2 + (p[..., 2] + .11) ** 2) / .010)) * (p[..., 1] < 0)
    h = h - .011 * np.exp(-(np.maximum(g, 0) / .03) ** 2) * (p[..., 1] < 0) - cheek
    for s in (-1, 1): h = su(h, scowl(p, s), .05)
    h = h + .012 * sum(np.exp(-((p[..., 0] - x) / .009) ** 2) for x in (-.022, .022)) * step(.17, .21, p[..., 2]) * step(.32, .26, p[..., 2]) * (p[..., 1] < 0)   # a frown line or two
    return ss(h, si(g, -(h + .25), .06), .022)
sculpt('Head snow', face, (-.64, -.62, -.5), (.64, .62, .5), .006, SNOW_FACE.m, parent=HEAD, mouth=lambda p: step(.012, .026, -skull(p)) * (grin(p) + front(p) < .05), deep=lambda p: -skull(p) * (grin(p) + front(p) < .06), socket=lambda p: np.minimum(*[ell(p, c, r) for _, c, r in EYES]))
# tongue and teeth
def tongue(p): x = p[..., 0]; return su(ell(p, (.01, -.23, -.268), (.135, .15, .07)), ell(p, (.01, -.15, -.232), (.13, .14, .075)), .06) + .016 * np.exp(-((x - .01) / .016) ** 2) * step(-.36, -.27, p[..., 1])
sculpt('Tongue', tongue, (-.2, -.5, -.4), (.24, -.02, -.1), .005, TONGUE.m, parent=HEAD)
def tooth(name, x, up, size, lean=0):
    g = V(*[[x, 0, z] for z in np.linspace(-.4, .1, 2000)]); inside_ = np.where(grin(g) < 0)[0]; z = g[inside_[-1 if up else 0], 2]; y = onto(skull, x, z)[1] + (.042 if up else .068); d = -1 if up else 1
    pts = [(x * .97, y + .03, z + (.012 if up else .022)), (x + lean * .3, y + .004, z + d * size * .45), (x + lean, y + .006, z + d * size)]
    sculpt(name, lambda p: tube(p, pts, lambda t: (.047 * (1 - t) ** .75 + .007) * size / .1, 12), (x - .09, y - .08, z - .15), (x + .09, y + .09, z + .15), .0035, TOOTH.m, parent=HEAD)
tooth('Fang top left', -.140, True, .092, .006); tooth('Fang top right', .150, True, .092, -.006); tooth('Fang low left', -.075, False, .074, -.004); tooth('Fang low right', .085, False, .074, .004)
# glaring eyes, under brows of twig
for s, c, r in EYES:
    S = 'LR'[s > 0]; aim_ = V(c[0] - s * .026, 0, c[2] - .006); f = lambda p: ell(p, c, r)
    sculpt('Eye ' + S, f, c - r - .02, c + r + .02, .0042, EYE.m, parent=HEAD, gaze=lambda p: np.hypot(p[..., 0] - aim_[0], p[..., 2] - aim_[2]) + front(p), low=lambda p: aim_[2] - .012 - p[..., 2])
    for k, (x, z, w) in enumerate([(-.022, .024, .017), (.02, -.026, .008)]): q = onto(f, aim_[0] + x, aim_[2] + z); sculpt(f'Glint {S}{k}', lambda p: ell(p, q, (w, .006, w)), q - .03, q + .03, .0025, GLINT.m, parent=HEAD)
    q = [onto(face, s * x, z) + V(0, y, 0) for x, z, y in ((.062, .182, -.012), (.135, .238, -.016), (.235, .296, -.014), (.372, .334 + .012 * s, -.014))]
    twig('Brow ' + S, [(q, lambda t: .037 - .012 * t, 3 + s), ([q[2], q[2] + V(s * .035, -.02, .05), q[2] + V(s * .055, -.03, .095)], lambda t: .021 - .007 * t, 5)], HEAD, .004, .4)
# carrot
c0 = onto(skull, .004, .042); NO = [c0 + V(-.002, .035, .004), c0 + V(.004, -.05, .008), c0 + V(.014, -.19, .016), c0 + V(.028, -.32, .036), c0 + V(.046, -.43, .066)]; NL = spline(NO, 40)
def smooth_along(p): a = V(*NO[0]); d = V(*NO[-1]) - a; return np.clip((p - a) @ d / (d @ d), 0, 1)
RINGS = ((.36, .8), (.52, -.5), (.68, .4), (.82, -.7))
def ring(p): t = smooth_along(p); return sum(np.exp(-((t - r - .012 * np.sin(np.arctan2(p[..., 0] - c0[0], p[..., 2]) * 2 + k * 5)) / .011) ** 2) for r, k in RINGS)
sculpt('Carrot nose', lambda p: tube(p, NO, lambda t: .104 * (1 - t) ** .72 + .012, 14) + .0055 * ring(p), (-.12, c0[1] - .56, -.16), (.34, c0[1] + .24, .38), .005, CARROT.m, parent=HEAD, along=smooth_along, ring=lambda p: np.clip(ring(p), 0, 1))

# ---- top hat, tipped back and to one side
TOP = joint('Hat', (-.17, .095, .290), (-20, -19, 0), HEAD); TOP.scale = (1.06, 1.06, 1.06); CH = .68
rho = lambda p: np.hypot(p[..., 0], p[..., 1]); crown_r = lambda z: .405 + .085 * np.clip(z / CH, 0, 1.1) ** 1.7
curl = lambda p: .20 * p[..., 0] ** 2 - .10 * p[..., 1] ** 2
def crown(p): z, r = p[..., 2], rho(p); d = si((r - crown_r(z)) * .985, z - CH + .022 * step(.36, .30, r) , .075); return si(d, -z - .05, .02) + .0028 * lumps(p, .5, 6)
def brim(p): z, r = p[..., 2] - curl(p), rho(p); d = np.hypot(np.maximum(r - .60, 0), z) - .031; e = np.hypot(r - .612, z - .006) - .042; return su(np.maximum(d, .2 - r), e, .02) + .002 * lumps(p, .4, 7)
sculpt('Hat', lambda p: su(crown(p), brim(p), .03), (-.72, -.72, -.14), (.72, .72, .76), .0075, HAT.m, parent=TOP)
def ribbon(p):
    z = p[..., 2] - curl(p) * .55; r = rho(p); a = np.arctan2(p[..., 0], -p[..., 1]); out = r - crown_r(p[..., 2])
    pleat = .004 * np.cos(np.clip((z - .125) / .09, -1, 1) * 9.4) + .0022 * np.sin(a * 5 + z * 20); return box2(out - .008, z - .128, .022 + pleat, .092, .014) * .95
def fold(p): a = np.arctan2(p[..., 0], -p[..., 1]) + .95; r = rho(p); z = p[..., 2] - curl(p) * .55; return box2(np.hypot(a * r, 0) * np.sign(a), z - .128, .036, .099, .014) , r - crown_r(p[..., 2]) - .008
def ribbon_all(p): f, o = fold(p); return su(ribbon(p), si(f, np.abs(o) - .036, .012), .01)
sculpt('Hat ribbon', ribbon_all, (-.52, -.52, -.05), (.52, .52, .32), .005, BAND.m, parent=TOP)

# ---- knitted scarf: two soft turns round the neck and a tail with a fringe
def stitches(u, v, wide=.031, tall=.026):   # rows of little v's, 0..1
    c = v / wide; t = c - np.floor(c) - .5; a = np.abs(t); h = np.sin(np.pi * np.clip(a * 2, 0, 1)) ** .6; row = .5 + .5 * np.cos(2 * np.pi * (u / tall - a * 1.15)); return h * (.45 + .55 * row)
TURNS = ((.505, 1.072, .112, .122), (.468, 1.256, .112, .122))
chin = lambda a: .046 * np.exp(-(a / .9) ** 2)   # the scarf dips under the chin, so the mouth stays clear
def wrap_uv(p, k):
    R, Z, w, h = TURNS[k]; a = np.arctan2(p[..., 0], -p[..., 1]); wave = -chin(a) * (.3 + .7 * k) - .010 * np.cos(a) + .012 * np.sin(a * 2 + k * 2.2) + .006 * np.sin(a * 5 + k); r = rho(p) - R - .007 * np.sin(a * 4 + k * 1.7); z = p[..., 2] - Z - wave; return a, r, z, w, h
def wrap(p, k):
    a, r, z, w, h = wrap_uv(p, k); b = np.arctan2(z / h, r / w); fold_ = .006 * np.cos(b * 3 + np.sin(a * 3) * 1.5); return ell(np.stack([r, z, 0 * r], -1), (0, 0, 0), (w, h, 9)) + fold_ - .0062 * stitches(a * .5, b * .11)
def patch(p):
    a = np.arctan2(p[..., 0], -p[..., 1]); k = np.where(p[..., 2] - 1.160 + .65 * chin(a) - .012 * np.sin(a * 2 + 1) > 0, 1, 0); f = a / (2 * np.pi) * 16 + k; return step(-.09, .09, np.sin(np.pi * f))
def wrap_dip(p): k = p[..., 2] > 1.156; q = [1 - stitches(wrap_uv(p, i)[0] * .5, np.arctan2(wrap_uv(p, i)[2] / TURNS[i][3], wrap_uv(p, i)[1] / TURNS[i][2]) * .11) for i in (0, 1)]; return np.where(k, q[1], q[0])
sculpt('Scarf', lambda p: su(wrap(p, 0), wrap(p, 1), .012), (-.68, -.68, .89), (.68, .68, 1.48), .0045, KNIT.m, parent=root, stripe=patch, dip=wrap_dip)
def drape(x, z, off): q, n = outward(body, (x * .35, 0, z), (x - x * .35, -.7, 0)); return q + n * off
TP = [V(-.10, -.42, 1.312), V(-.112, -.56, 1.322), V(-.122, -.640, 1.232), V(-.142, -.682, 1.075), drape(-.18, .92, .066), drape(-.235, .80, .062), drape(-.31, .64, .06), drape(-.40, .49, .066)]
TC = spline(TP, 30); TS = np.concatenate([[0], np.cumsum(ln(np.diff(TC, axis=0)))]); TL = TS[-1]; TT = np.gradient(TC, axis=0); TT /= ln(TT)[:, None]
TN = np.array([V(-.10, -1, .15) if c[2] < 1.2 else V(-.15, -1, .2 + max(0, c[1] + .56) * 14) for c in TC])
for _ in range(40): TN[1:-1] = (TN[:-2] + TN[1:-1] + TN[2:]) / 3
TN -= (TN * TT).sum(-1)[:, None] * TT; TN /= ln(TN)[:, None]; TB = np.cross(TT, TN)
def tail_uv(p):
    d = ((p[:, None, :] - TC[None, ::3]) ** 2).sum(-1); i = np.argmin(d, 1) * 3; i = np.clip(i, 0, len(TC) - 1); q = p - TC[i]; ds = (q * TT[i]).sum(-1); s = TS[i] + ds; a = (q * TB[i]).sum(-1); b = (q * TN[i]).sum(-1) + .55 * a * a * step(.35, .7, s); return s, a, b
CUT = TL - .165
def width(s): return .145 + .085 * step(.12, .95, s / TL)
def tail(p):
    s, a, b = tail_uv(p); w = width(s); knit = .0062 * stitches(s, a) * (s < CUT + .01); b = b + .008 * np.sin(s * 9 + a * 6) * step(.2, .5, s)
    d = np.maximum(box2(a, b, w, .043, .038), np.maximum(-s, s - CUT)) - knit; n = 5
    for i in range(n):
        c = (i - 2) * w * 2 / n; e = CUT + .135 + .02 * math.sin(i * 2.4 + 1); m = (CUT - .04 + e) / 2; q = np.stack([(a - c * (1 + .16 * step(CUT, TL, s))), b + .008 * math.sin(i * 3), s - m], -1)
        half = V(w.mean() * .225 if np.ndim(w) else w * .225, .042, (e - CUT + .04) / 2); k = np.abs(q) - half + .03; f = ln(np.maximum(k, 0)) + np.minimum(k.max(-1), 0) - .03 - .003 * np.abs(np.sin(a * 190)) * (s > CUT); d = su(d, f, .006)
    return d * .85
tstripe = lambda p: (lambda s: np.where(s > CUT + .012, 0., step(-.12, .12, np.sin(np.pi * (s - .02) / .128))))(tail_uv(p)[0])
sculpt('Scarf tail', tail, (-.74, -1., .18), (.16, -.32, 1.46), .0045, KNIT.m, parent=root, stripe=tstripe, dip=lambda p: (lambda s, a, b: np.where(s < CUT, 1 - stitches(s, a), 0))(*tail_uv(p)))

# ---- arms: crooked branches, twig fingers spread like claws
for s in (() if GAME else (-1, 1)):
    S = 'LR'[s > 0]; o = .02 * s; arm = joint('Arm ' + S, (s * .64, -.06, .835), (0, 0, 0), root)
    palm = V(.315, -.14, .30 + o); limbs = [([(0, 0, 0), (.14, -.02, .045), (.24, -.045, .115 + o), (.287, -.09, .21 + o), palm], lambda t: .080 - .013 * t, 1 + s)]
    limbs += [([palm - V(.005, 0, .02), palm + V(-.070, -.022, .072), palm + V(-.092, -.078, .155), palm + V(-.070, -.135, .198)], lambda t: .046 - .014 * t, 4), ([palm - V(0, 0, .02), palm + V(.028, -.018, .098), palm + V(.040, -.074, .190), palm + V(.028, -.14, .232)], lambda t: .048 - .014 * t, 7 + s), ([palm - V(0, 0, .02), palm + V(.094, -.022, .056), palm + V(.148, -.078, .118), palm + V(.152, -.14, .152)], lambda t: .045 - .014 * t, 9)]
    limbs += [([palm - V(0, 0, .05), palm + V(-.068, -.062, -.026), palm + V(-.114, -.122, .012)], lambda t: .040 - .011 * t, 2), ([(.225, -.04, .085 + o), (.31, -.02, .075 + o + .025 * s), (.355, -.01, .095 + o + .04 * s)], lambda t: .036 - .010 * t, 6)]
    twig('Stick arm ' + S, limbs, arm, .0055, 1., s)

# ---- legs: two stout sticks with twig toes, planted wide
for s in (() if GAME else (-1, 1)):
    S = 'LR'[s > 0]; leg = joint('Leg ' + S, (s * .32, -.02, .56), (0, 0, 0), ground); H = -.56
    ankle = V(.055, -.05, H + .115); limbs = [([(-.03, 0, .03), (.02, .0, -.14), (.062, -.045, -.27 + .02 * s), ankle], lambda t: .106 - .018 * t, 3 + s)]
    limbs += [([ankle + V(0, 0, .03), ankle + V(-.052, -.09, -.03), ankle + V(-.095, -.19, -.064), ankle + V(-.112, -.25, -.074)], lambda t: .060 - .018 * t, 5), ([ankle + V(0, 0, .03), ankle + V(.018, -.105, -.022), ankle + V(.03, -.22, -.062), ankle + V(.04, -.285, -.072)], lambda t: .062 - .018 * t, 8 + s), ([ankle + V(0, 0, .03), ankle + V(.09, -.062, -.03), ankle + V(.162, -.136, -.064), ankle + V(.196, -.186, -.074)], lambda t: .060 - .018 * t, 2), ([ankle + V(0, 0, .02), ankle + V(.02, .10, -.045), ankle + V(.03, .185, -.072)], lambda t: .056 - .016 * t, 6)]
    limbs += [([(.055, -.035, -.365), (.125, -.055, -.35), (.170, -.075, -.315)], lambda t: .034 - .010 * t, 4)]
    twig('Stick leg ' + S, limbs, leg, .0055, 1., s)

# ---- the same sticks for the game: hanging straight down from where they are joined, which is how it bends them. Here +y is ahead and s = 1 is the monster's right
if GAME:
    from game import *; G = dict(body=[], top0=[], top1=[], armR=[], armL=[], legR=[], legL=[]); MORPH = {}
    for o in [o for o in bpy.data.objects if o.type == 'MESH']: G['top0' if o.name == 'Scarf tail' else 'top1' if o.parent.name == 'Hat' else 'body'].append(o)
    for s in (1, -1):
        S = 'R' if s > 0 else 'L'; palm = V(0, 0, -.50); root = .52
        F = [([palm + V(0, 0, .04), palm + V(-s * .085, -.01, -.075), palm + V(-s * .125, -.035, -.165), palm + V(-s * .118, -.085, -.225)], lambda t: .047 - .014 * t, 4), ([palm + V(0, 0, .04), palm + V(-s * .005, -.01, -.11), palm + V(0, -.035, -.215), palm + V(s * .006, -.09, -.285)], lambda t: .049 - .014 * t, 8), ([palm + V(0, 0, .04), palm + V(s * .085, -.01, -.085), palm + V(s * .135, -.035, -.18), palm + V(s * .138, -.085, -.24)], lambda t: .046 - .014 * t, 9)]
        A = [([(0, 0, .02), (s * .025, .01, -.13), (-s * .02, -.005, -.32), palm], lambda t: .082 - .015 * t, 1 + s), *F, ([(s * .01, 0, -.25), (s * .085, .02, -.31), (s * .135, .03, -.285)], lambda t: .037 - .010 * t, 6)]
        G['arm' + S].append(twig('Game arm ' + S, A, None, .006)); D = [(lambda p, q=q, r=r: tube(p, q, r, 8)) for q, r, _ in F]; MORPH['Game arm ' + S] = dict(rude=bend(D, (2.4, 0, 2.4), root, .24), grip=bend(D, (2., 2.1, 2.), root, .24))
        sole = (.465 / .70); ankle = V(0, .03, -.52); toe = lambda x, y, r, r1, seed: ([ankle + V(0, 0, .03), ankle + (V(x, y, 0) - V(0, .03, 0)) * .42 + V(0, 0, -.03), V(x * .8, y * .82, -sole + r1 + .014), V(x, y, -sole + r1)], lambda t: r + (r1 - r) * t, seed)
        G['leg' + S].append(twig('Game leg ' + S, [([(0, 0, .12), (s * .025, .01, -.13), (-s * .018, -.005, -.34), ankle], lambda t: .108 - .018 * t, 3 + s), toe(-s * .16, .24, .060, .042, 5), toe(s * .015, .32, .062, .044, 8), toe(s * .19, .22, .060, .042, 2), toe(s * .03, -.17, .056, .040, 6), ([(s * .02, 0, -.40), (s * .10, .02, -.375), (s * .15, .035, -.33)], lambda t: .034 - .010 * t, 4)], None, .006))
    def jaw(p):   # the snarl closes a little when he is calm or hurt
        x = p[:, 0] - .01; mid = -.161 - .10 * np.clip(np.abs(x) / MW, 0, 1.1) ** 2.2 + .10 * x; far = np.sqrt((x / (MW * 1.05)) ** 2 + ((p[:, 2] - mid) / .13) ** 2); q = p.copy(); k = (1 - step(.95, 1.7, far)) * step(.02, -.12, p[:, 1]); q[:, 2] = mid + (p[:, 2] - mid) * (1 - .6 * k); return q
    MORPH |= {o.name: dict(shut=jaw) for o in G['body'] if o.name in ('Head snow', 'Tongue') or o.name.startswith('Fang')}
    bpy.context.view_layer.update(); H = bpy.data.objects['Hat'].matrix_world; hat_at, hat_up = H.translation, H.to_3x3() @ Vector((0, 0, 1)); fold_at = V(*TP[1]) + V(0, 0, LIFT - .03); down_ = V(*TP[5]) + V(0, 0, LIFT) - fold_at
    LOOK = {'Snow': ('felt', .6), 'Snow face': ('felt', .6), 'Hat felt': ('toy', .42), 'Hat ribbon': ('toy', .3), 'Scarf wool': ('felt', .8), 'Bark': ('skin', .62), 'Tooth': ('teeth', .2), 'Tongue': ('teeth', .25), 'Eyeball': ('teeth', .2), 'Eye glint': ('teeth', .2), 'Coal button': ('toy', .3), 'Carrot': ('skin', .38)}
    game('snowmancer', G, LOOK, .70, [(fold_at, down_, .42, 55, .5), (tuple(hat_at), tuple(hat_up), .3, 190, .3)], MORPH, arm=[.45, -.29], leg=[.23, HIP], wide=.75); sys.exit(0)

# ---- pictures
rig, cam = studio(high=3.05); aim(rig, cam, yaw=-14, look=(0, 0, 1.42), far=9.2)
if os.environ.get('BLEND'): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['BLEND']), compress=True)
os.makedirs(OUT, exist_ok=True); SZ = float(os.environ.get('SIZE', 1)); px = lambda a: int(a * SZ)
BODY = dict(look=(0, 0, 1.42), far=9.2); ALL = dict(hero=dict(yaw=-14, **BODY), front=dict(yaw=0, **BODY), left34=dict(yaw=35, **BODY), side=dict(yaw=-90, **BODY), back34=dict(yaw=-145, **BODY), back=dict(yaw=180, **BODY), face=dict(yaw=-10, look=(0, 0, 1.91), far=4.8, w=1500, h=1200), scarf=dict(yaw=-4, look=(-.05, 0, 1.21), far=4.2, up=4, w=1500, h=1200), hat=dict(yaw=-25, look=(-.12, 0, 2.44), far=4.6, up=14, w=1500, h=1200), hands=dict(yaw=-8, look=(-.9, 0, 1.35), far=3.4, w=1200, h=1200), feet=dict(yaw=-18, look=(0, 0, .3), far=4.4, up=8, w=1500, h=1000))
ALL['icon'] = dict(yaw=-16, look=(-.03, 0, 1.5), far=8.6, w=256, h=256)   # the picture in the locker, see-through round him
if VIEWS == ['icon']: sc = bpy.context.scene; bpy.data.objects['Backdrop'].hide_render = True; sc.render.film_transparent = True; sc.render.image_settings.file_format = 'WEBP'; sc.render.image_settings.color_mode = 'RGBA'
for v in VIEWS: k = dict(ALL[v]); k['w'], k['h'] = px(k.get('w', 1200)), px(k.get('h', 1500)); shoot(rig, cam, os.path.join(os.path.abspath(OUT), v + ('.webp' if v == 'icon' else '.png')), **k)
