"""Imp, after ../imp.py: a sly little devil with ringed horns, bat wings, goat's legs and an arrow on his tail. The same monster, modelled finer.
blender -b --factory-startup -P blender/frostfall/imp.py -- <folder for pictures> [views]     QUICK=1.7 GAME=1 writes the parts for the game instead of pictures (then ../light.mjs with .0010 and .0045, and gltfpack as in ../pack.sh)
Sizes are the old ones / .7 and turned round, so he is as big as the others in the studio. The torso's own middle is at (0, 0, 0). ONLY=Body,Horn builds just the parts whose names start so."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import *
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OUT = args[0] if args else 'out'; VIEWS = args[1].split(',') if len(args) > 1 else ['hero']
bpy.ops.wm.read_factory_settings(use_empty=True)
ONLY = [n for n in os.environ.get('ONLY', '').split(',') if n]
make = sculpt
def sculpt(name, *a, **k): return make(name, *a, **k) if not ONLY or name.startswith(tuple(ONLY)) else None

# ---- what he is made of
HIDE = skin('Imp skin', '#64459a', '#4d3285', '#8362bd', (.8, .4, 1.))
HIDE.over('#3a2562', HIDE.ramp(HIDE.mark('low'), 0, 1, 0, .6)); HIDE.over('#8362bd', HIDE.ramp(HIDE.mark('belly'), .2, .8)); HIDE.over('#53378a', HIDE.ramp(HIDE.mark('seam'), .1, 1, 0, .6)); HIDE.over('#3a2562', HIDE.ramp(HIDE.mark('spot'), .25, .75, 0, .92))
HIDE.over('#4a3080', HIDE.ramp(HIDE.mark('ring'), 0, 1, 0, .6)); HIDE.over('#3a2466', HIDE.ramp(HIDE.mark('crease'), .2, 1, 0, .55)); HIDE.over('#d8345f', HIDE.ramp(HIDE.mark('ear'), .3, .7)); HIDE.over('#8f1c48', HIDE.ramp(HIDE.mark('eardeep'), .1, 1, 0, .8)); HIDE.over('#513883', HIDE.mark('lid'))
HIDE.over('#3a2562', HIDE.ramp(HIDE.mark('ink'), .3, .7)); HIDE.over('#5a3f8c', HIDE.ramp(HIDE.mark('pad'), .2, 1, 0, .55)); HIDE.over('#5c1238', HIDE.ramp(HIDE.mark('mouth'), .35, .65)); HIDE.over('#1f0818', HIDE.ramp(HIDE.mark('deep'), .05, .26))
HORN = Look('Horn', '#f0385f', .3, .45, .08, (1, .3, .3), spec=.5, size=.04); HORN.over('#ff97a8', HORN.ramp(HORN.mark('along'), .55, 1.)); HORN.over('#c42650', HORN.ramp(HORN.mark('along'), .22, .0, 0, .8)); HORN.over('#a81d45', HORN.ramp(HORN.mark('dip'), .15, 1, 0, .85)); HORN.over('#ff7f95', HORN.ramp(HORN.mark('worn'), .3, 1, 0, .22)); HORN.bump(HORN.noise(30, 5), .1, .005)
MEMBRANE = Look('Wing skin', '#e8406c', .4, .25, .3, (1, .25, .35), .25, size=.05); MEMBRANE.set('Sheen Tint', lin('#ff9db0')); MEMBRANE.over('#9c2350', MEMBRANE.ramp(MEMBRANE.mark('low'), 0, 1)); MEMBRANE.over('#b32a58', MEMBRANE.ramp(MEMBRANE.mark('near'), .1, 1, 0, .75)); MEMBRANE.over('#ff6f8f', MEMBRANE.ramp(MEMBRANE.mark('rim'), .2, 1, 0, .55)); MEMBRANE.over('#a5264f', MEMBRANE.ramp(MEMBRANE.mark('vein'), .2, 1, 0, .7)); MEMBRANE.bump(MEMBRANE.noise(28, 5), .14, .006)
DARK = skin('Dark skin', '#3a2562', '#2c1a50', '#5a3f8c', (.8, .4, 1.)); DARK.over('#5a3f8c', DARK.ramp(DARK.mark('worn'), .2, 1, 0, .6));
FUR = plush('Shag', '#3a2562', '#2a1950', '#6b4da3', .5, .12); FUR.over('#1f1140', FUR.ramp(FUR.mark('dip'), .35, 1, 0, .8)); FUR.over('#553a88', FUR.ramp(FUR.mark('worn'), .3, 1, 0, .6))
CLAW = Look('Claw', '#24153f', .18, .7, .1, spec=.55); CLAW.over('#6a4f9e', CLAW.ramp(CLAW.mark('along'), .35, 1, 0, .7))
TOOTH = Look('Tooth', '#fff6e2', .16, .7, .25, (.9, .7, .5), size=.03); TOOTH.over('#dcc083', TOOTH.ramp(TOOTH.mark('root'), .15, 1, 0, .7))
TONGUE = Look('Tongue', '#ff6f8f', .22, .6, .3, (1, .3, .3), size=.05); TONGUE.over('#d8436c', TONGUE.ramp(TONGUE.mark('dip'), .2, 1, 0, .7)); TONGUE.bump(TONGUE.cells(75), .2, .004)
GUM = Look('Gums', '#8c2752', .25, .6, .25, (1, .3, .3), size=.04)
EYE = Look('Eyeball', '#ffffff', .16, .7, .12, (.7, .6, 1.), size=.03); EYE.over('#d3c6ee', EYE.ramp(EYE.mark('shade'), 0, 1, 0, .8)); EYE.over('#23102b', EYE.ramp(EYE.mark('gaze'), 1.0, .975)); EYE.over('#5a2f78', EYE.ramp(EYE.mark('glow'), .1, 1, 0, .5))
GLINT = Look('Eye glint', '#ffffff', .1, .5); GLINT.set('Emission Color', (1, 1, 1, 1)); GLINT.set('Emission Strength', .7)

ground = joint('Imp'); MID = 1.4357; root = joint('Torso', (0, 0, MID), parent=ground)   # everything but the legs hangs on the torso
def mirror(p, s): return p * V(s, 1, 1)
def both(p): return np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)   # the same on either side

# ---- body and head are one egg
def trunk(p): return su(ell(p, (0, 0, -.257), (.829, .757, .700)), ell(p, (0, 0, .343), (.729, .671, .671)), .286)
EYES = [(s, onto(trunk, s * .286, .343), .2214) for s in (1, -1)]; EYES = [(s, q, q + V(0, .45 * r, 0), r) for s, q, r in EYES]   # side, where on the face, middle, size
MX, MZ, MW, MH, SMILE = -.0286, -.0143, .2857, .0971, .63; MY = onto(trunk, MX, MZ)[1]
def mid(x): return MZ + SMILE * (x - MX) ** 2
def gape(p, flat=False): x, z = p[..., 0], p[..., 2]; return ell(np.stack([x, np.full_like(x, MY + .0286) if flat else p[..., 1], z - mid(x)], -1), (MX, MY + .0286, 0), (MW, .4286, MH))
BROW = [[onto(trunk, s * x, z) + V(0, .012, 0) for x, z in ((.130, .556), (.240, .600), (.370, .618), (.500, .596))] for s in (1, -1)]
# ears: pointed leaves with a hollow in front, one with a nick in it
EA, EB = V(.560, .010, .345), V(1.010, .030, .590); EU = unit(*(EB - EA)); EV = unit(-EU[2], 0, EU[0]); EL = ln(EB - EA)
def ear_uv(p, s): q = mirror(p, s) - EA; u, v = q @ EU, q @ EV; return u, v + .10 * (np.clip(u, 0, 1) / EL) ** 2 * EL - .02, q[..., 1]
def ear_out(u, v): t = np.clip(u / EL, 0, 1); return np.abs(v) - .148 * (1 - t) ** .75 * (.80 + .55 * t)
def ear(p, s):
    u, v, y = ear_uv(p, s); t = np.clip(u / EL, 0, 1); o = ear_out(u, v); d = every(.035, o * .8, np.abs(y - .02 * t) - .062 * (1 - .6 * t), u - EL * .985, -.06 - u)
    if s < 0: d = ss(d, ball(np.stack([u, v, 0 * u], -1), (.285, -.125, 0), .046), .016)
    return ss(d, ear_in(p, s), .022) * .85
def ear_in(p, s): u, v, y = ear_uv(p, s); return ell(np.stack([u, v, y], -1), (.225, -.004, -.074), (.215, .082, .080))
def ears(p, f, pick=np.minimum): return pick(f(p, 1), f(p, -1))
def shape(p):                              # with a heavy brow over each eye
    d = trunk(p)
    for b in BROW: d = su(d, tube(p, b, lambda t: .044 + .026 * math.sin(math.pi * t), 12), .085)
    return su(d, ears(p, ear), .05)
# horns
HA = [(.414, 0, .686), (.686, 0, .914), (.729, 0, 1.214), (.529, -.029, 1.457)]
RINGS = (.170, .285, .405, .530)
class HornPath(Path):
    def f(s, p, side):
        d, t, a = s.at(p); w = .012 * np.sin(a * 2 + side) + .006 * np.sin(a * 3 + 2 * side); r = .200 * (1 - t) ** .70 + .020; groove = sum(bell(t - k - w, .0115) * (1 - .6 * i / len(RINGS)) for i, k in enumerate(RINGS)); swell = .008 * np.sin(np.clip((t - RINGS[0]) / (RINGS[-1] - RINGS[0]), 0, 1) * np.pi)
        return d - r * (1 + .045 * np.cos(a * 2)) - swell + .0135 * groove , t, groove
HP = HornPath(HA)
near_horn = lambda p: cone(both(p), (.40, 0, .672), (.60, 0, .830), .200, .185)
# spots, wrinkles, belly plates
SPOTS = [(outward(trunk, (0, 0, 0), d)[0], r) for d, r in [((.7, .5, .3), .100), ((.4, .85, .5), .129), ((-.3, .95, .25), .107), ((-.75, .55, .35), .086), ((.15, .9, -.1), .079), ((.62, .70, .02), .050), ((-.55, .85, .60), .058)]]
def spots(p): w = 1 + .13 * lumps(p, .17, 3); return np.max([step(r * 1.05, r * .86, ln(p - c) * w) for c, r in SPOTS], 0)
CREASES = [(arc((s * .286, 0, .343), .282, 222, 318), .017, .008) for s in (1, -1)]   # bags under the eyes
CREASES += [([(MX + s * .352, .140), (MX + s * .388, .078), (MX + s * .376, .010)], .030, .0055) for s in (1, -1)] + [([(-.105, -.200), (MX, -.214), (.050, -.198)], .018, .007)]   # a dimple at each end of the grin, and a chin
BC, BR = -.590, (.500, .350)
def plates(p):                             # soft armour on his belly: inside of the edge (below 0), and how far down its own plate
    x, z = p[..., 0], p[..., 2]; k = (np.arctan2(-(z + .257) / .700, np.hypot(x / .829, p[..., 1] / .757)) + .16 * (x / .5) ** 2 + .04) / .235; f = k - np.floor(k)
    w = BR[0] * np.sqrt(np.clip(1 - ((z - BC) / BR[1]) ** 2, .0004, 1)); o = np.maximum((np.abs(x) - w) * np.clip(w / BR[0], .25, 1) + .030 * np.abs(2 * f - 1) ** 4, (np.abs(z - BC) - BR[1]) * .9); return np.where(p[..., 1] < 0, o, .5), f
def spine(p): return (p[..., 1] > 0) * step(-.62, -.40, p[..., 2]) * step(.95, .70, p[..., 2])
def face(p):
    F = p[..., 1] < 0; x, z = p[..., 0], p[..., 2]; d = shape(p)
    d = d - F * (.022 * np.exp(-((np.abs(x - MX) - .455) ** 2 + (z - .060) ** 2) / .014) + .012 * np.exp(-((x - MX) ** 2 / .03 + (z + .165) ** 2 / .002)))   # cheeks and chin
    for _, _, c, r in EYES: d = su(d, ball(p, c, r - .006), .05)   # the skin comes up round each eyeball
    g = gape(p, True); d = d - F * .019 * bell(g - .020, .030)     # lips
    return ss(d + F * lines(x, z, CREASES), gape(p), .024)
WING = V(.600, .486, .171)                  # where the wings grow
def body(p):
    d = face(p) + .0050 * lumps(p, .48, 1) + .0008 * lumps(p, .13, 2) - .0045 * spots(p); o, f = plates(p); on = step(.012, -.020, o)
    d = d - on * (.011 + .014 * f * step(1, .90, f)) + .004 * bell(o - .014, .010) * (o < .3)
    b = spine(p); d = d - b * (.020 * bell(p[..., 0], .050) * (.45 + .55 * np.cos(p[..., 2] * 6.2832 / .150)) - .010 * bell(np.abs(p[..., 0]) - .115, .045))   # a row of knobs down his back
    q = both(p); w = ln(q - WING); d = su(d, ball(q, WING - V(.10, .09, .02), .175), .10) - .013 * bell(w - .150, .030)
    d = d - .015 * bell(ln(p - V(0, .686, -.500)) - .165, .040)     # a roll of skin where the tail comes out
    return d - .026 * bell(near_horn(p) - .030, .030)               # and round the horns
low = lambda p: step(.14, -1., p[..., 2])
ring = lambda p: np.max([1 - step(r * .95, r * 1.45, ln(p - q) * (1 + .05 * lumps(p, .3, 5))) for _, q, _, r in EYES], 0)
def belly(p): return step(.006, -.006, plates(p)[0])
sculpt('Body', body, (-1.08, -.88, -1.02), (1.08, .90, 1.10), .0066, HIDE.m, parent=root, low=low, spot=spots, ring=ring, belly=belly, seam=lambda p: belly(p) * np.maximum(step(.90, .99, plates(p)[1]), step(.12, .0, plates(p)[1])),
    crease=lambda p: np.clip(lines(p[..., 0], p[..., 2], CREASES) / .012, 0, 1) * (p[..., 1] < 0), ear=lambda p: step(.012, -.004, ears(p, ear_in)), eardeep=lambda p: step(-.045, .004, p[..., 1]) * step(.012, -.004, ears(p, ear_in)),
    mouth=lambda p: step(.010, .024, -shape(p)) * (gape(p) < .05), deep=lambda p: -shape(p) * (gape(p) < .06))
for s in (1, -1):
    f = lambda p: HP.f(mirror(p, s), s); b = np.array(HA) * V(s, 1, 1); sculpt('Horn ' + 'LR'[s > 0], lambda p: f(p)[0] * .9, b.min(0) - .24, b.max(0) + .24, .0062, HORN.m, parent=root, along=lambda p: f(p)[1], dip=lambda p: np.clip(f(p)[2], 0, 1), worn=lambda p: np.clip(1 - 1.6 * f(p)[2], 0, 1) * step(.1, .2, f(p)[1]) * step(.7, .5, f(p)[1]))

# ---- eyes, real ones: a ball with a big dark pupil, under sleepy, scheming lids
for s, q, c, r in EYES:
    S = 'LR'[s > 0]; ax, az = c[0] - .030 * s, c[2] - .004; f = lambda p: ball(p, c, r)
    gaze = lambda p: np.hypot((p[..., 0] - ax) / (.515 * r), (p[..., 2] - az) / (.615 * r)) + (p[..., 1] > c[1])
    sculpt('Eye ' + S, f, c - r - .02, c + r + .02, .0042, EYE.m, parent=root, gaze=gaze, glow=lambda p: (gaze(p) < 1) * step(.35, .95, np.hypot((p[..., 0] - ax - .02 * r) / (.515 * r), (p[..., 2] - az + .02 * r) / (.615 * r))) * step(.1, -.45, (p[..., 2] - az) / r), shade=lambda p: step(-.05, .30, (p[..., 2] - c[2]) / r))
    for j, (x, z, w, h) in enumerate([(-.150, .120, .165, .165), (.190, -.270, .060, .070)]):
        o = onto(f, ax + x * r, az + z * r); sculpt(f'Glint {S}{j}', lambda p: ell(p, o, (w * r, .012, h * r)), o - .07, o + .07, .003, GLINT.m, parent=root)
    up = unit(-s * .115, .270, .955)
    def lid(p):                            # a thick fold of skin over the ball
        q = p - c; R = ln(q); h = q @ up; edge = .010 * bell(h, .024); fold = .009 * bell(h - .34 * r, .015); return every(.016, R - r - .026 - edge + fold + .002 * lumps(p, .16, 8), r + .002 - R, -h)
    sculpt('Eyelid ' + S, lid, c - r - .06, c + r + .06, .0045, HIDE.m, parent=root, lid=lambda p: np.full(p.shape[:-1], 1.), crease=lambda p: .8 * bell((p - c) @ up - .34 * r, .013))

# ---- tongue, gums and two fangs
lip = lambda x, up: mid(x) + (1 if up else -1) * MH * math.sqrt(max(.05, 1 - ((x - MX) / MW) ** 2))
def tongue(p): x = p[..., 0] - MX; return ell(p, (MX, MY + .185, MZ - .064), (.185, .205, .062)) + .013 * bell(x + .006 * np.sin(p[..., 1] * 20), .013) * step(-.01, .05, p[..., 2] - MZ + .085) + .003 * lumps(p, .1, 4)
sculpt('Tongue', tongue, (MX - .23, MY - .10, MZ - .17), (MX + .23, MY + .43, MZ + .05), .005, TONGUE.m, parent=root, dip=lambda p: bell(p[..., 0] - MX, .016))
def gum(p): return some(.02, *[tube(p, [(MX + u * MW, onto(trunk, MX + u * MW, mid(MX + u * MW))[1] + .105 + .04 * abs(u), lip(MX + u * MW, up) + (.006 if up else -.006)) for u in (-.86, -.45, 0, .45, .86)], .026, 5) for up in (True, False)]) + .003 * lumps(p, .09, 2)
sculpt('Gums', gum, (MX - MW - .03, MY - .04, MZ - .18), (MX + MW + .03, MY + .32, MZ + .22), .005, GUM.m, parent=root)
for nm, dx, L in (('left', -.1714, .142), ('right', .1714, .142)):
    x = MX + dx; z = lip(x, True); y = onto(trunk, x, z)[1] + .058; pts = [(x, y + .030, z + .022), (x + .004 * np.sign(dx), y - .002, z - L * .45), (x - .010 * np.sign(dx), y + .006, z - L)]
    sculpt('Fang ' + nm, lambda p: tube(p, pts, lambda t: .050 * (.50 + .50 * (1 - t ** 1.6)) * (1 - .34 * t), 10) + .0020 * lumps(p, .06, 5), (x - .09, y - .08, z - .22), (x + .09, y + .11, z + .12), .0036, TOOTH.m, parent=root, root=lambda p: 1 - step(.0, .05, z - p[..., 2]))

# ---- wings. x runs back along the wing, z out to its tip; the old ones were flat, these belly out between the bones
sheet = lambda x: -.133 * (x + .143) ** 2
on_sheet = lambda pts: [V(x, sheet(x), z) for x, z in pts]
ARM = on_sheet([(-.029, -.130), (-.170, .080), (-.236, .300), (-.243, .614)])
FINGERS = [on_sheet(q) for q in ([(-.243, .610), (-.200, .800), (-.095, .985)], [(-.243, .610), (-.030, .755), (.222, .838)], [(-.240, .600), (.150, .600), (.505, .535)], [(-.236, .585), (.110, .400), (.530, .108)])]
TIPS = [(-.100, .955), (.214, .820), (.488, .533), (.512, .118), (.050, -.115)]
def outline():
    E = [(-.150, .060), (-.215, .290), (-.225, .600), (-.212, .800)]
    for i, (a, b) in enumerate(zip(TIPS, TIPS[1:])):
        for t in np.linspace(0, 1, 11, endpoint=False): k = (.24, .22, .22, .15)[i] * (4 * t * (1 - t)) ** .8; m = V(*a) + (V(*b) - V(*a)) * t; E.append(tuple(m + (V(-.05, .30) * (i == 3) + V(-.24, .60) * (i < 3) - m) * k))
    return E + [TIPS[-1]]
EDGE = outline()
VEINS = [([(-.10, .72), (.02, .77), (.10, .74)], .011, .007), ([(.02, .60), (.12, .66), (.24, .66)], .011, .007), ([(.12, .59), (.22, .54), (.36, .55)], .010, -.006), ([(-.02, .49), (.12, .48), (.30, .44)], .012, .007), ([(.10, .42), (.24, .40), (.38, .30)], .011, .007), ([(-.16, .44), (-.06, .30), (.10, .20)], .013, .009), ([(-.18, .26), (-.06, .16), (.06, .02)], .013, .009), ([(-.04, .34), (.08, .26), (.26, .19)], .011, .007), ([(-.10, .22), (.02, .16), (.14, .10)], .011, -.007)]
def bones2(p): q = p * V(1, 0, 1); return np.min([tube(q, [b * V(1, 0, 1) for b in f], .010, 5) for f in [ARM] + FINGERS], 0)
def membrane(s):
    def g(p):
        p = mirror(p, s); x, y, z = p[..., 0], p[..., 1], p[..., 2]; o = poly(x, z, EDGE); b = np.maximum(bones2(p), 0)
        h = sheet(x) + .050 * (1 - np.exp(-(b / .085) ** 2)) + .010 * np.sin(np.arctan2(z - .60, x + .25) * 15) * step(.05, .25, np.hypot(x + .25, z - .60)) * step(.0, .05, b) + lines(x, z, VEINS) * step(.005, .05, b); return every(.012, o, np.abs(y - h) - .0125 - .006 * bell(o + .012, .016)) * .8, o, b
    return g
def knobbly(p, pts, r0, r1, joints=(.48,), sharp=0):   # a wing bone, thicker at its joints
    return tube(p, pts, lambda t: (r0 + (r1 - r0) * t) * (1 - sharp * max(0, t - .86) / .14) + sum(.009 * math.exp(-((t - j) / .09) ** 2) for j in joints), 9)
def bones(p):
    d = some(.018, knobbly(p, ARM, .068, .046, (.60,)), *[knobbly(p, f, .039, .025, j, .55) for f, j in zip(FINGERS, ((.45,), (.42,), (.40, .72), (.38, .70)))]); d = su(d, ball(p, on_sheet([(-.243, .614)])[0], .062), .03)
    return d + .0030 * lumps(p, .10, 7)
THUMB = [V(-.245, .000, .625), V(-.306, .010, .690), V(-.334, .008, .758), V(-.316, .000, .818)]
for s in (1, -1):                          # 1 is his own right
    W = spring('Wing ' + 'RL'[s < 0], (-s * WING[0], WING[1], WING[2]), (-s, .35, .55), root); g = membrane(s); X = lambda a, b: (min(a * s, b * s), max(a * s, b * s)); (x0, x1), n_ = X(-.33, .62), 'RL'[s < 0]
    sculpt('Wing skin ' + n_, lambda p: g(p)[0], (x0, -.18, -.22), (x1, .13, 1.06), .0056, MEMBRANE.m, parent=W, low=lambda p: step(.50, -.07, p[..., 2] + .3 * p[..., 0] * s), near=lambda p: bell(g(p)[2], .035), rim=lambda p: bell(g(p)[1], .022), vein=lambda p: np.clip(lines(p[..., 0] * s, p[..., 2], VEINS) / .007, 0, 1))
    (x0, x1) = X(-.36, .60); sculpt('Wing bones ' + n_, lambda p: bones(mirror(p, s)), (x0, -.18, -.26), (x1, .13, 1.06), .0056, DARK.m, parent=W, worn=lambda p: bell(np.min([ln(mirror(p, s) - spline(f, 20)[int(20 * 2 * j)]) for f, j in zip(FINGERS, (.45, .42, .40, .38))], 0), .06))
    (x0, x1) = X(-.44, -.18); sculpt('Wing claw ' + n_, lambda p: tube(mirror(p, s), THUMB, lambda t: .040 * (1 - t) ** .8 + .006, 12), (x0, -.08, .55), (x1, .08, .92), .0042, CLAW.m, parent=W, along=lambda p: step(.66, .83, p[..., 2]))

# ---- tail, with a plump arrowhead
TAIL = spring('Tail', (0, .686, -.500), (-.45, 1, .35), root); TL = [(0, 0, -.171), (0, -.043, .143), (0, -.029, .400), (0, .143, .571), (0, .386, .571)]; TP = Path(TL, 12)
def tail(p): d, t, a = TP.at(p); k = np.sin(t * 6.2832 * 13 + .5 * np.sin(a)); return (d - (.104 - .056 * t ** .8) + .0050 * step(.35, 1, k) * step(.08, .16, t) * step(.98, .85, t)) * .92
sculpt('Tail', tail, (-.15, -.20, -.30), (.15, .52, .72), .0056, HIDE.m, parent=TAIL, low=lambda p: .35 * step(.0, .55, TP.at(p)[1]), crease=lambda p: .8 * step(.45, 1, np.sin(TP.at(p)[1] * 6.2832 * 13)) * step(.08, .16, TP.at(p)[1]))
def barb(p):
    q = np.stack([np.abs(p[..., 0]), p[..., 1], (p[..., 2] - .571 - .22 * p[..., 0] ** 2) * 1.5], -1); return some(.045, cone(q, (0, .44, 0), (0, .735, 0), .098, .020), cone(q, (.050, .455, 0), (.178, .338, 0), .082, .024)) * .68 - .008 * bell(p[..., 0], .018) * step(.36, .46, p[..., 1]) * step(.74, .64, p[..., 1])
sculpt('Tail arrow', barb, (-.27, .23, .42), (.27, .80, .74), .0052, HORN.m, parent=TAIL, along=lambda p: .22 + .70 * step(.46, .74, p[..., 1]), dip=lambda p: .7 * step(.40, .33, p[..., 1]))

# ---- arms: the skin turns dark at the wrist, as if he had dipped his hands in ink
for s in (1, -1):
    S = 'RL'[s < 0]; A = limb('Arm ' + S, (-s * .714, -.0286, 0), -s * 46, 10, root); D = digits(s)
    tips = [(at(L), at(L) - at(L * .8), -c, b) for at, d, c, L, a, b, _ in D]; tips = [(q, t / np.linalg.norm(t), n, b) for q, t, n, b in tips]; tips = [(q, t, unit(*(n - (n @ t) * t)), b) for q, t, n, b in tips]
    ink = lambda p: step(-.392, -.418, p[..., 2] + .052 * tri(np.arctan2(p[..., 0], p[..., 1]) * 6 / 6.2832 + .2 * s) ** 1.4 + .010 * np.sin(np.arctan2(p[..., 0], p[..., 1]) * 4 + 1) - .030)
    pads = lambda p: np.min([ell(p, at(L * .72) + c * b * .62, (.052, .052, .062)) for at, d, c, L, a, b, _ in D] + [ell(p, (0, -.105, -.545), (.088, .050, .070))], 0)
    def hand(p):
        g = some(.014, *[tube(p, [at(m) for m in np.linspace(-.07, L, 6)], lambda t, a=a, b=b: a + (b - a) * t - .007 * math.exp(-((t - .52) / .10) ** 2), 3) for at, d, c, L, a, b, _ in D]); d = su(cone(p, (0, 0, .0286), (0, 0, -.486), .164, .120), ell(p, (0, .012, -.250), (.146, .140, .170)), .05); d = su(su(d, ell(p, (0, 0, -.536), (.169, .126, .143)), .086), g, .040)
        d = d + .0040 * bell(p[..., 2] + .470 + .02 * np.sin(p[..., 0] * 20), .013) + .0045 * lumps(p, .22, 3) + .0012 * lumps(p, .08, 5) - .010 * bell(ln(p[..., :2] - V(.0, .12)), .05) * step(-.62, -.52, p[..., 2]) * step(-.40, -.48, p[..., 2]); d = d - .007 * step(.012, -.012, pads(p))
        for q, t, n, b in tips: d = d - .008 * bell(ln(p - q - t * b * .42 - n * b * .55) - .040, .014)   # the skin comes up round each claw
        return d
    sculpt('Arm skin ' + S, hand, (-.44, -.34, -1.04), (.44, .30, .26), .006, HIDE.m, parent=A, low=lambda p: .8 * step(-.20, -.60, p[..., 2]), ink=ink, pad=lambda p: step(.006, -.010, pads(p)), crease=lambda p: .6 * bell(p[..., 2] + .470 + .02 * np.sin(p[..., 0] * 20), .010))
    for i, (q, t, n, b) in enumerate(tips):
        o = q + t * b * .42 + n * b * .50; pts = [o - t * .030, o + t * .034 + n * .010, o + t * .068 - n * .002, o + t * .090 - n * .022]; lo, hi = np.min(pts, 0) - .06, np.max(pts, 0) + .06
        sculpt(f'Claw {S}{i}', lambda p: tube(p, pts, lambda u: .042 * (1 - u) ** .7 + .006, 8), lo, hi, .0038, CLAW.m, parent=A, along=lambda p: np.clip((p - o) @ t / .090, 0, 1))

# ---- goat's legs, shaggy over split hooves
FLOOR = -.664
for s in (1, -1):
    S = 'RL'[s < 0]; L = limb('Leg ' + S, (-s * .343, 0, MID - .771), 0, 0, ground)
    def shank(p): return some(.07, cone(p, (0, 0, .143), (0, -.014, -.171), .293, .214), cone(p, (0, -.014, -.143), (0, .010, -.340), .200, .150))
    sculpt('Leg skin ' + S, lambda p: shank(p) + .005 * lumps(p, .22, 14 + s), (-.36, -.36, -.62), (.36, .36, .46), .0085, HIDE.m, parent=L, low=lambda p: step(.10, -.35, p[..., 2]))
    base = lambda p: cone(p, (0, .012, -.200), (0, .036, -.400), .172, .176); coat, dip = tufts(base, [(.215, 9), (.285, 10), (.355, 11), (.420, 12)], lambda p: -p[..., 2], T=.074, amp=.115, span=.17, drop=.026, seed=4 + s)
    sculpt('Shag ' + S, lambda p: ss(every(.02, coat(p), p[..., 2] + .10), ell(p, (0, .066, -.600), (.165, .240, .170)), .03), (-.34, -.32, -.62), (.34, .38, -.06), .0050, FUR.m, parent=L, dip=dip, worn=lambda p: step(.21, .27, np.hypot(p[..., 0], p[..., 1] - .03)) * (1 - dip(p)))
    def hoof(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = cone(p * V(1, .92, 1), (0, .029, -.371), (0, .066, -.614), .158, .236); a = np.arctan2(x, y - .05); d = d + .0034 * sum(bell(z + k + .008 * np.sin(a * 3 + k * 40), .009) for k in (.520, .580)) + .0010 * np.sin(a * 26 + 2 * np.sin(z * 18))
        return si(ss(d, cleft(p), .034), FLOOR - z, .022)
    cleft = lambda p: np.maximum(np.abs(p[..., 0]) - .006 - .17 * np.clip(p[..., 1] - .045, 0, .30) - .030 * step(-.50, -.66, p[..., 2]), .045 - p[..., 1])   # split in two, wider towards the front
    sculpt('Hoof ' + S, hoof, (-.30, -.28, -.70), (.30, .40, -.32), .0054, HORN.m, parent=L, along=lambda p: .22 * step(-.66, -.45, p[..., 2]) + .10, dip=lambda p: np.maximum(np.clip(sum(bell(p[..., 2] + k + .008 * np.sin(np.arctan2(p[..., 0], p[..., 1] - .05) * 3 + k * 40), .008) for k in (.520, .580)), 0, 1) * .45, step(.016, -.002, cleft(p))), worn=lambda p: step(-.60, -.655, p[..., 2]))

# ---- the same monster for the game. Its limbs hang the right way already; it draws the eyes itself, so that they can look about and blink
if os.environ.get('GAME'):
    from game import *; HOME = {'Torso': 'body', 'Wing L': 'top0', 'Wing R': 'top1', 'Tail': 'top2', 'Arm R': 'armR', 'Arm L': 'armL', 'Leg R': 'legR', 'Leg L': 'legL'}; G = {g: [] for g in HOME.values()}
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(('Eye', 'Glint'))]: G[HOME[o.parent.name]].append(o)
    MORPH = {o.name: dict(shut=closing(MX, MY, MW, MH, mid)) for o in G['body'] if o.name.startswith(('Body', 'Tongue', 'Gums', 'Fang'))}
    for s, g in ((1, 'armR'), (-1, 'armL')): D = digits(s); MORPH |= {o.name: dict(rude=curl(D, (2.7, 0, 2.7), (.8, 1.5, .8)), grip=curl(D, (1.3, 1.7, 1.7))) for o in G[g]}
    LOOK = {'Imp skin': ('skin', .42), 'Horn': ('skin', .36), 'Wing skin': ('skin', .42), 'Dark skin': ('skin', .42), 'Shag': ('skin', .5), 'Claw': ('toy', .2), 'Tooth': ('teeth', .2), 'Tongue': ('teeth', .22), 'Gums': ('teeth', .25)}
    K = .70; look = [dict(at=[round(float(v), 3) for v in (-c[0] * K, c[2] * K, c[1] * K)], r=round(r * K, 3), open=.3, tilt=.12 * s, dot=False) for s, _, c, r in EYES]
    game('imp', G, LOOK, K, [((-s * WING[0], WING[1], MID + WING[2]), (-s, .35, .55), .45, 60, 1) for s in (-1, 1)] + [((0, .686, MID - .500), (-.45, 1, .35), .45, 50, 1)], MORPH, warm='#2a1050', dark=.5, eyes=look, lid='#513883', arm=[.5, 0], leg=[.24, HIP], calm=True, wide=.75)
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'imp.json'); j = json.load(open(f)); [q.pop('sway') for q in j['tops']]; json.dump(j, open(f, 'w'))
    f = f[:-5] + '.parts.json'; j = json.load(open(f))
    for q in j['parts']: q['far'] = .3 if q['name'].startswith(('Claw', 'Wing claw', 'Gums', 'Fang', 'Shag')) else 1   # what the light version can do without
    json.dump(j, open(f, 'w')); sys.exit(0)

# ---- pictures
rig, cam = studio(high=3.05); aim(rig, cam, yaw=-18, look=(0, 0, 1.52), far=9.6)
if os.environ.get('BLEND'): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['BLEND']), compress=True)
os.makedirs(OUT, exist_ok=True); SZ = float(os.environ.get('SIZE', 1)); px = lambda a: int(a * SZ)
BODY = dict(look=(0, 0, 1.52), far=9.6); ALL = dict(hero=dict(yaw=-18, **BODY), front=dict(yaw=0, **BODY), left34=dict(yaw=35, **BODY), side=dict(yaw=-90, **BODY), back34=dict(yaw=-145, **BODY), back=dict(yaw=180, **BODY),
    face=dict(yaw=-8, look=(0, 0, 1.75), far=4.9, w=1500, h=1200), belly=dict(yaw=10, look=(0, 0, .95), far=4.2, w=1500, h=1200), wing=dict(yaw=-150, look=(.75, .5, 1.9), far=4.2, w=1200, h=1200), hands=dict(yaw=0, look=(-.95, 0, 1.05), far=3.4, w=1200, h=1200), feet=dict(yaw=-14, look=(0, 0, .32), far=4.4, up=8, w=1500, h=1000))
ALL['icon'] = dict(yaw=-15.8, look=(0, 0, 1.664), far=6.2, up=7, w=256, h=256)   # the picture in the locker, see-through round him
if VIEWS == ['icon']: sc = bpy.context.scene; bpy.data.objects['Backdrop'].hide_render = True; sc.render.film_transparent = True; sc.render.image_settings.file_format = 'WEBP'; sc.render.image_settings.color_mode = 'RGBA'
for v in [v for v in VIEWS if v != 'none']: k = dict(ALL[v]); k['w'], k['h'] = px(k.get('w', 1200)), px(k.get('h', 1500)); shoot(rig, cam, os.path.join(os.path.abspath(OUT), v + ('.webp' if v == 'icon' else '.png')), **k)
