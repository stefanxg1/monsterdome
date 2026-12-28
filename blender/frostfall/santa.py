"""Santa, after ../santa.py: he has had a few too many. Golden horns through his hat, fangs under the moustache, claws through his gloves and boots. The same monster, modelled finer: real locks of hair, fur, wool and leather.
blender -b --factory-startup -P blender/frostfall/santa.py -- <folder for pictures> [views]     QUICK=1.7 GAME=1 writes the parts for the game instead of pictures (then ../light.mjs with .0025 and .007, and gltfpack as in ../AGENTS.md)
Sizes are the old ones / .7 and turned round, so he is as big as the others in the studio. The torso's own middle is at (0, 0, 0). ONLY=Head,Beard builds just the parts whose names start so."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import *
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; OUT = args[0] if args else 'out'; VIEWS = args[1].split(',') if len(args) > 1 else ['hero']
bpy.ops.wm.read_factory_settings(use_empty=True)
ONLY = [n for n in os.environ.get('ONLY', '').split(',') if n]
GAME = bool(os.environ.get('GAME')); NEAT = .72 if GAME else 1   # the game keeps its colours in the points, so what is stitched needs more of them
make = sculpt
def sculpt(name, *a, **k): return make(name, *a, **k) if not ONLY or name.startswith(tuple(ONLY)) else None

# ---- what he is made of
def wave(m, k, f): x = m.add('Math', operation='MULTIPLY'); m.link(m.mark(k), x.inputs[0]); x.inputs[1].default_value = f; y = m.add('Math', operation='SINE'); m.link(x.outputs[0], y.inputs[0]); return y.outputs[0]
SKIN = skin('Santa skin', '#ffc4b2', '#f5a596', '#ffe0d2', (1., .42, .28)); SKIN.over('#ff7f86', SKIN.ramp(SKIN.mark('blush'), 0, 1, 0, .85)); SKIN.over('#e58d92', SKIN.ramp(SKIN.mark('ring'), 0, 1, 0, .6)); SKIN.over('#d9777a', SKIN.ramp(SKIN.mark('crease'), .2, 1, 0, .5)); SKIN.over('#f19c92', SKIN.mark('lid')); SKIN.over('#e4606f', SKIN.ramp(SKIN.mark('lip'), .1, .9, 0, .8))
SKIN.over('#6b1540', SKIN.ramp(SKIN.mark('mouth'), .35, .65)); SKIN.over('#260719', SKIN.ramp(SKIN.mark('deep'), .05, .26))
NOSE = Look('Red nose', '#f23a48', .2, .55, .3, (1, .25, .2), size=.05); NOSE.over('#ff7a74', NOSE.ramp(NOSE.noise(5, 3), .5, .8, 0, .5)); NOSE.over('#c21c38', NOSE.ramp(NOSE.mark('low'), 0, 1, 0, .7)); NOSE.over('#b3142f', NOSE.ramp(NOSE.mark('vein'), .3, 1, 0, .5)); NOSE.bump(NOSE.cells(46), .12, .005)
def white(name, rough, fine):              # white hair: blue down between the strands, with finer hairs drawn across each lock
    m = Look(name, '#fbfbff', rough, .08, .22, (.75, .75, 1.), .35, .4, size=.05); m.set('Sheen Tint', lin('#ffffff')); m.over('#dfe3fb', m.ramp(m.noise(3, 3), .5, .8, 0, .5)); m.over('#b4bcec', m.ramp(m.mark('dip'), .15, 1, 0, .8)); m.bump(wave(m, 'run', fine), .22, .004); return m
HAIR = white('White hair', .46, 420); FUR = white('White fur', .6, 300)
WOOL = cloth('Red wool', '#e01b28', '#a50d22', '#ff6a5c', .74, 260, .22); WOOL.set('Sheen Weight', .5); WOOL.over('#8c0a20', WOOL.ramp(WOOL.mark('low'), 0, 1, 0, .6))
def hide(name, rough, coat):               # black leather with a purple shine
    m = Look(name, '#3a2f45', rough, coat, .06, (.8, .4, 1.), .15, size=.03); m.over('#241c2e', m.ramp(m.noise(3, 4), .48, .8, 0, .7)); m.over('#6a5a7c', m.ramp(m.mark('worn'), .1, 1, 0, .55)); m.over('#1a1322', m.ramp(m.mark('dip'), .15, 1, 0, .85)); m.over('#b9a3c9', m.ramp(m.mark('stitch'), .35, .7, 0, .9)); m.bump(m.cells(64), .13, .004).bump(m.noise(18, 5), .14, .006); return m
BELT = hide('Belt leather', .34, .4); GLOVE = hide('Glove leather', .56, .1); GLOVE.set('Sheen Weight', .4); BOOT = hide('Boot leather', .28, .5)
GOLD = Look('Gold', '#ffbe1c', .24, .5, spec=.7); GOLD.set('Metallic', .35); GOLD.over('#ffe184', GOLD.ramp(GOLD.mark('worn'), .1, 1, 0, .7)); GOLD.over('#c77a0a', GOLD.ramp(GOLD.mark('dip'), .1, 1, 0, .85)); GOLD.bump(GOLD.noise(34, 4), .06, .004)
HORN = Look('Golden horn', '#ffb81c', .26, .5, .1, (1, .6, .1), spec=.6, size=.04); HORN.over('#ffe88a', HORN.ramp(HORN.mark('along'), .55, 1)); HORN.over('#e0800e', HORN.ramp(HORN.mark('along'), .35, .05, 0, .8)); HORN.over('#b85f08', HORN.ramp(HORN.mark('dip'), .15, 1, 0, .85)); HORN.bump(HORN.noise(30, 5), .1, .005)
CLAW = Look('Claw', '#f6efff', .2, .6, .15, (.8, .6, .9), spec=.55, size=.03); CLAW.over('#bfa9d3', CLAW.ramp(CLAW.mark('along'), .45, 0, 0, .8))
TOOTH = Look('Tooth', '#fff8ea', .16, .7, .25, (.9, .7, .5), size=.03); TOOTH.over('#e2c78e', TOOTH.ramp(TOOTH.mark('root'), .15, 1, 0, .7))
TONGUE = Look('Tongue', '#ff6f8f', .22, .6, .3, (1, .3, .3), size=.05); TONGUE.over('#d8436c', TONGUE.ramp(TONGUE.mark('dip'), .2, 1, 0, .7)); TONGUE.bump(TONGUE.cells(75), .2, .004)
GUM = Look('Gums', '#b03a5e', .25, .6, .25, (1, .3, .3), size=.04)
EYE = Look('Eyeball', '#ffffff', .14, .8, .12, (.7, .6, 1.), size=.03); EYE.over('#ffd3d3', EYE.ramp(EYE.mark('sore'), 0, 1, 0, .8)); EYE.over('#ec5f6c', EYE.ramp(EYE.mark('vein'), .2, 1, 0, .75)); EYE.over('#cdbfe8', EYE.ramp(EYE.mark('shade'), 0, 1, 0, .7)); EYE.over('#23102b', EYE.ramp(EYE.mark('gaze'), 1.0, .975)); EYE.over('#5a2f78', EYE.ramp(EYE.mark('glow'), .1, 1, 0, .5))
GLINT = Look('Eye glint', '#ffffff', .1, .5); GLINT.set('Emission Color', (1, 1, 1, 1)); GLINT.set('Emission Strength', .7)

ground = joint('Santa'); MID = 1.4357; root = joint('Torso', (0, 0, MID), parent=ground)   # everything but the legs hangs on the torso
def both(p): return np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)   # the same on either side
def round_(p): return np.arctan2(p[..., 0], -p[..., 1])            # the way round him: 0 is straight ahead, up to the right

# ---- body and head are one: a wide belly, a narrower head
def solid(p): return su(ell(p, (0, 0, -.329), (.857, .800, .657)), ell(p, (0, 0, .343), (.700, .657, .600)), .243)
def chin(p): return su(solid(p), ell(p, (0, -.400, -.114), (.529, .386, .386)), .143)
EYES = [(s, onto(solid, s * .236, .429), .166, unit(*u)) for s, u in ((-1, (-.19, .30, .936)), (1, (.238, .02, .971)))]; EYES = [(s, q, q + V(0, .42 * r, 0), r, u) for s, q, r, u in EYES]   # side, where on the face, middle, size, which way the lid looks
MX, MZ, MW, MH, SMILE = 0, .008, .240, .136, .77; MY = onto(chin, MX, MZ)[1]
def mid(x): return MZ + SMILE * (x - MX) ** 2
def gape(p, flat=False): x, z = p[..., 0], p[..., 2]; return ell(np.stack([x, np.full_like(x, MY + .03) if flat else p[..., 1], z - mid(x)], -1), (MX, MY + .03, 0), (MW, .43, MH))
CREASES = [(arc((s * .236, 0, .429), .205, 222, 318), .015, .009) for s in (1, -1)] + [(arc((s * .236, 0, .429), .255, 232, 300), .015, .006) for s in (1, -1)]   # bags under the eyes
CREASES += [(arc((s * .236, 0, .429), .230, 60 if s > 0 else 65, 115 if s > 0 else 120), .014, .006) for s in (1, -1)] + [([(-.050, .560), (-.036, .500), (-.046, .445)], .013, .008), ([(.046, .545), (.034, .490), (.046, .440)], .013, .008)]   # over the lids, and between them
CREASES += [([(s * .418, .47), (s * .470, .485), (s * .520, .520)], .012, .008) for s in (1, -1)] + [([(s * .422, .43), (s * .480, .425), (s * .535, .435)], .012, .008) for s in (1, -1)]   # crow's feet
def face(p):
    F = p[..., 1] < 0; x, z = p[..., 0], p[..., 2]; d = chin(p); q = both(p)
    d = d - F * .034 * np.exp(-((q[..., 0] - .42) ** 2 + (z - .270) ** 2) / .014)   # round cheeks
    for _, _, c, r, _ in EYES: d = ss(su(d, ball(p, c, r - .010), .045), ball(p, c, r + .002), .008)   # the skin comes up round each eyeball
    g = gape(p, True); d = d - F * (.030 * bell(g - .022, .030) * step(.06, -.06, z - mid(x)) + .012 * bell(g - .02, .03))   # a fat lower lip
    d = d + F * lines(x, z, CREASES) + .0045 * lumps(p, .50, 1) + .0007 * lumps(p, .13, 2)
    return every(.02, ss(d, gape(p), .024), -.55 - z)
def blush(p): q = both(p); return np.exp(-((q[..., 0] - .47) ** 2 + (p[..., 2] - .345) ** 2) / .022) * (p[..., 1] < 0) + .5 * np.exp(-(p[..., 0] ** 2 + (p[..., 2] - .33) ** 2) / .02) * (p[..., 1] < 0)
sculpt('Head', face, (-.93, -.95, -.60), (.93, .86, 1.0), .0066, SKIN.m, parent=root, blush=blush, ring=lambda p: np.max([bell(ln(p - q + V(0, 0, .05)) - .10, .085) * step(.02, -.06, p[..., 2] - q[2]) for _, q, _, r, _ in EYES], 0), crease=lambda p: np.clip(lines(p[..., 0], p[..., 2], CREASES) / .011, 0, 1) * (p[..., 1] < 0),
    lip=lambda p: bell(gape(p, True) - .018, .026) * (p[..., 1] < -.3) * step(.05, -.05, p[..., 2] - mid(p[..., 0])), mouth=lambda p: step(.010, .024, -chin(p)) * (gape(p) < .05), deep=lambda p: -chin(p) * (gape(p) < .06))

# ---- drunk eyes: bloodshot, under heavy lids, one lower than the other
for s, q, c, r, up in EYES:
    S = 'LR'[s > 0]; ax, az = c[0] - .012 * s + .006, c[2] - .010; f = lambda p: ball(p, c, r); rng = np.random.default_rng(5 + s)
    gaze = lambda p: np.hypot((p[..., 0] - ax) / (.50 * r), (p[..., 2] - az) / (.60 * r)) + 2 * (p[..., 1] > c[1])
    VEINS = [(a, rng.uniform(.8, 1.3), rng.uniform(0, 6)) for a in np.arange(0, 6.28, 6.28 / 13) + rng.uniform(-.15, .15, 13)]
    def vein(p): x, z = (p[..., 0] - ax) / r, (p[..., 2] - az) / r; R = np.hypot(x, z); a = np.arctan2(z, x); return np.max([bell(np.angle(np.exp(1j * (a - b - .16 * np.sin(R * 13 * w + o)))) * R, .022) * step(.62, 1.02, R * w ** .5) for b, w, o in VEINS], 0) * (p[..., 1] < c[1] + .05)
    sculpt('Eye ' + S, f, c - r - .02, c + r + .02, .0040, EYE.m, parent=root, gaze=gaze, vein=vein, sore=lambda p: step(.70, 1.15, np.hypot(p[..., 0] - ax, p[..., 2] - az) / r), glow=lambda p: (gaze(p) < 1) * step(.35, .95, np.hypot((p[..., 0] - ax - .02 * r) / (.50 * r), (p[..., 2] - az + .02 * r) / (.60 * r))) * step(.1, -.45, (p[..., 2] - az) / r), shade=lambda p: step(-.30, .06, (p - c) @ up / r))
    for j, (x, z, w, h) in enumerate([(-.17, .16 if s < 0 else .02, .150, .150), (.19, -.27, .060, .070)]):
        o = onto(f, ax + x * r, az + z * r); sculpt(f'Glint {S}{j}', lambda p: ell(p, o, (w * r, .010, h * r)), o - .06, o + .06, .0028, GLINT.m, parent=root)
    def lid(p):                            # a thick, tired fold of skin over the ball
        q = p - c; R = ln(q); h = q @ up; return every(.014, R - r - .024 - .010 * bell(h, .024) + .008 * bell(h - .36 * r, .013) + .008 * bell(h - .62 * r, .013) + .002 * lumps(p, .16, 8), r + .002 - R, -h)
    sculpt('Eyelid ' + S, lid, c - r - .06, c + r + .06, .0044, SKIN.m, parent=root, lid=lambda p: np.full(p.shape[:-1], 1.), crease=lambda p: np.maximum(.8 * bell((p - c) @ up - .36 * r, .012), .7 * bell((p - c) @ up - .62 * r, .012)))
    low = unit(s * .10, .62, -.78)
    def pouch(p): q = p - c; R = ln(q); h = q @ low; return every(.012, R - r - .016 - .008 * bell(h - .01, .02), r + .002 - R, -h)
    sculpt('Lower lid ' + S, pouch, c - r - .05, c + r + .05, .0044, SKIN.m, parent=root, lid=lambda p: np.full(p.shape[:-1], .55), ring=lambda p: np.full(p.shape[:-1], .6))
# nose
NO = onto(chin, 0, .300) + V(0, -.100, .022)
def nose(p): q = both(p); return some(.05, ell(p, NO, (.122, .112, .104)), ell(q, NO + V(.088, .035, -.030), (.052, .060, .048))) + .0022 * lumps(p, .09, 4)
NV = [([(NO[0] + x, NO[2] + z), (NO[0] + x + a, NO[2] + z + .022), (NO[0] + x + 2.2 * a, NO[2] + z + .03)], .0042, 1) for x, z, a in ((-.07, -.02, .018), (.05, -.03, .02), (-.02, -.062, .016), (.072, .015, -.02), (-.05, .035, .02))]
sculpt('Nose', nose, NO - .19, NO + .19, .0046, NOSE.m, parent=root, low=lambda p: step(NO[2] + .01, NO[2] - .11, p[..., 2]), vein=lambda p: lines(p[..., 0], p[..., 2], NV))

# ---- tongue, gums, two fangs above and a small one below
lip = lambda x, up: mid(x) + (1 if up else -1) * MH * math.sqrt(max(.05, 1 - ((x - MX) / MW) ** 2))
def tongue(p): x = p[..., 0] - MX; return ell(p, (MX, MY + .165, MZ - .092), (.162, .190, .070)) + .013 * bell(x + .005 * np.sin(p[..., 1] * 20), .012) * step(-.02, .04, p[..., 2] - MZ + .10) + .003 * lumps(p, .1, 4)
sculpt('Tongue', tongue, (MX - .20, MY - .06, MZ - .20), (MX + .20, MY + .40, MZ + .02), .005, TONGUE.m, parent=root, dip=lambda p: bell(p[..., 0] - MX, .016))
def gum(p): return some(.02, *[tube(p, [(MX + u * MW, onto(chin, MX + u * MW, mid(MX + u * MW))[1] + .105 + .04 * abs(u), lip(MX + u * MW, up) + (.006 if up else -.006)) for u in (-.86, -.45, 0, .45, .86)], .026, 5) for up in (True, False)]) + .003 * lumps(p, .09, 2)
sculpt('Gums', gum, (MX - MW - .03, MY - .04, MZ - .22), (MX + MW + .03, MY + .32, MZ + .24), .005, GUM.m, parent=root)
for nm, dx, L, w, up in (('left', -.122, .135, .044, True), ('right', .122, .135, .044, True), ('low', -.070, .082, .034, False)):
    x = MX + dx; z = lip(x, up); y = onto(chin, x, z)[1] + (.062 if up else .075); d = -1 if up else 1; pts = [(x, y + .020, z - d * .022), (x + .004 * np.sign(dx), y - .002, z + d * L * .45), (x - .010 * np.sign(dx), y + .004, z + d * L)]
    sculpt('Fang ' + nm, lambda p: tube(p, pts, lambda t: w * (.50 + .50 * (1 - t ** 1.6)) * (1 - .34 * t), 10) + .0020 * lumps(p, .06, 5), (x - .09, y - .08, z - .22), (x + .09, y + .11, z + .22), .0036, TOOTH.m, parent=root, root=lambda p: 1 - step(.0, .05, d * (p[..., 2] - z)))

# ---- beard, moustache and brows: locks that lie on his face. A place there is (how far round, how high)
def skin_at(X, Z, off=0): b = X / .70; q, n = outward(chin, (0, 0, Z), (math.sin(b), -math.cos(b), 0)); return q + n * off, n
def lying(P, w, h, seed, off): D = [skin_at(X, Z, o) for (X, Z), o in zip(P, off)]; return [q for q, _ in D], [n for _, n in D], w, h, seed
rng = np.random.default_rng(12); LK = []
for layer, (n, most, L0, w, h, off) in enumerate([(15, 126, .820, .140, .105, .030), (12, 110, .660, .128, .100, .095), (9, 94, .480, .112, .088, .145)]):   # long ones underneath, short ones on top
    for i, a in enumerate(np.linspace(-most, most, n)):
        a = rad(a + rng.uniform(-3, 3)); L = L0 * rng.uniform(.93, 1.07) * (1 - .16 * (abs(a) / 2.2) ** 2); s = np.sign(a) if abs(a) > .05 else 1; u, side = V(math.sin(a), -math.cos(a)), V(math.cos(a), math.sin(a)); P = []
        for t in (0, .33, .66, 1): r = .24 + (L - .24) * t; q = V(0, .045) + u * r + side * s * .055 * (math.sin(t * 4.4) * t) - V(0, .30) * abs(math.sin(a)) ** 1.5 * t * t + V(s * .035, .045) * max(0, t - .66) / .34 * (layer != 2 or 1); P.append(q)
        LK.append(lying(P, w * rng.uniform(.9, 1.1), h, i * 1.7 + layer, [off * .7, off, off * 1.05, off * (.75 + .25 * math.cos(i * 2.4))]))
BEARD = Locks(LK)
hollow = lambda p: ell(np.stack([p[..., 0], p[..., 1], p[..., 2] - mid(p[..., 0])], -1), (0, MY, -.012), (MW * 1.16, .60, MH * 1.26)); eyes_free = lambda p: ell(p, (0, -.70, .455), (.46, .70, .215))
def pad(p): X = round_(p) * .70; return every(.05, chin(p) - .075, (np.hypot(X / .60, (p[..., 2] + .20) / .43) - 1) * .43, -(chin(p) + .03))   # what the locks grow on, so that nothing shows between them
def beard(p): return ss(ss(su(BEARD.at(p)[0], pad(p), .02), hollow(p), .03), eyes_free(p), .04) + .0012 * lumps(p, .1, 3)
sculpt('Beard', beard, (-1.12, -1.22, -.86), (1.12, .30, .52), .0066, HAIR.m, parent=root, dip=lambda p: BEARD.at(p)[1], run=lambda p: BEARD.at(p)[2])
TK = []
for s in (-1, 1):
    for i, (P, w, h, o) in enumerate([([(.004, .222), (.150, .232), (.310, .190), (.450, .215), (.520, .315)], .088, .072, (.06, .130, .150, .135, .120)), ([(.006, .180), (.140, .168), (.290, .108), (.440, .098), (.560, .175)], .088, .074, (.08, .165, .185, .175, .150))]):
        TK.append(lying([(s * x, z) for x, z in P], w, h, i * 2.1 + s, o))
TASH = Locks(TK, .014, taper=.7, root=.85)
sculpt('Moustache', lambda p: TASH.at(p)[0], (-.72, -1.15, -.06), (.72, -.30, .44), .0052, HAIR.m, parent=root, dip=lambda p: TASH.at(p)[1], run=lambda p: TASH.at(p)[2])
for s in (-1, 1):                          # one brow up, one down
    S = 'LR'[s > 0]; h = -.020 * s; BK = [lying([(s * x, z + h) for x, z in P], w, .040, i * 1.9 + s, (.045, .070, .075, .045)) for i, (P, w) in enumerate([([(.085, .590), (.170, .640), (.270, .652), (.360, .690)], .046), ([(.090, .585), (.200, .612), (.330, .600), (.440, .620)], .050), ([(.110, .570), (.230, .588), (.360, .556), (.480, .545)], .046), ([(.150, .568), (.270, .566), (.385, .515), (.470, .470)], .036)])]
    B = Locks(BK, .012, taper=.7, root=.8); sculpt('Brow ' + S, lambda p: B.at(p)[0], (-.62 if s < 0 else .02, -.98, .38), (-.02 if s < 0 else .62, -.30, .78), .0046, HAIR.m, parent=root, dip=lambda p: B.at(p)[1], run=lambda p: B.at(p)[2])
# long hair from under the hat, down to his collar
HK = []
for layer, (n, wide, w, off) in enumerate([(13, 97, .150, .00), (10, 86, .135, .050)]):
    for i, a in enumerate(np.linspace(-wide, wide, n)):
        a = rad(a + rng.uniform(-2, 2)); u = V(math.sin(a), math.cos(a), 0); e = rng.uniform(-.06, .05) - .05 * (i % 2); side = V(u[1], -u[0], 0) * .05 * math.sin(i * 2.3 + layer)
        P = [V(u[0] * .714 * k, u[1] * .671 * k, z) + u * off + side * t for k, z, t in ((.78, .640, 0), (1.00, .400, .3), (1.10, .150, 1), (1.24, -.030 + e * .6 + .10 * layer, .3), (1.38, -.120 + e + .12 * layer, -.8))]; HK.append((P, [u + V(0, 0, .1)] * 5, w, .085, i * 2.1 + layer))
for s in (-1, 1):                          # and sideburns that run into the beard
    for i, (b, w, off, e) in enumerate([(66, .115, .035, 0), (80, .130, .020, -.06), (56, .085, .055, .06)]):
        P, N = [], []
        for z, k, o in ((.560, 0, .0), (.420, 2, .7), (.250, 0, 1), (.110 + e, -5, 1.9), (-.020 + e, -13, 2.6)): b_ = rad(b + k); q, m = outward(chin, (0, 0, z), (s * math.sin(b_), -math.cos(b_), 0)); P.append(q + m * (off * o + .01)); N.append(m)
        HK.append((P, N, w, .070, i * 1.9 + s))
HAIRS = Locks(HK, taper=.6)
sculpt('Long hair', lambda p: HAIRS.at(p)[0] + .0012 * lumps(p, .1, 4), (-1.10, -.74, -.36), (1.10, 1.06, .74), .0070, HAIR.m, parent=root, dip=lambda p: HAIRS.at(p)[1], run=lambda p: HAIRS.at(p)[2])

# ---- fur trim: a soft roll with layers of tufts. ring gives (how far out of the middle of the roll, how far up)
def roll(ring, r, rows, seed, T=.064, amp=.110, span=.17, flat=1.):
    base = lambda p: (lambda o, z: np.hypot(o * flat, z) - r)(*ring(p)); down = lambda p: (lambda o, z: np.arctan2(o, z) * r)(*ring(p)); f, dip = tufts(base, rows, down, T=T, amp=amp, span=span, drop=.026, seed=seed, strands=3, wild=.5); return f, dip
def trim_(name, f, dip, lo, hi, vox, parent, R): return sculpt(name, f, lo, hi, vox, FUR.m, parent=parent, dip=dip, run=lambda p: np.arctan2(p[..., 0], p[..., 1]) * R)
R4 = lambda r, n: [(r * .10, n), (r * .95, n + 2), (r * 1.75, n + 1), (r * 2.55, n + 3)]   # four rows from the top to underneath

# ---- the coat, flared at the bottom, in creased wool
def flare(p): return .043 + .107 * step(-.43, -.886, p[..., 2])
def sh(p): return solid(p) - flare(p)
def collar(p): return .020 - .376 * step(-.36, -.64, p[..., 1])
def folds(p):                              # how the wool creases: above the belt, below it, and under the arms
    a, z = round_(p), p[..., 2]; f = .60 * bell(z + .43, .13) * np.sin(a * 13 + 1.6 * np.sin(a * 4) + z * 5) + .9 * step(-.66, -.86, z) * np.sin(a * 12 + 1.2 * np.sin(a * 5 + 1)); q = both(p)
    for k, (z0, t) in enumerate(((-.27, .55), (-.35, .30), (-.20, .75))): e = q[..., 2] - z0 - t * (np.abs(np.abs(a) - 1.75)) + .02 * np.sin(a * 9 + k); f = f - 1.1 * bell(e, .032) * step(1.0, .15, np.abs(np.abs(a) - 1.75))
    return f
def coat(p): o = sh(p) - .011 * folds(p) + .003 * lumps(p, .3, 6); t = p[..., 2] - collar(p); return every(.024, o - .022 * bell(t + .035, .030), -(sh(p) + .12), t, -.87 - p[..., 2]) * .9
def wool_marks(R=.85, z0=0): return dict(u=lambda p: round_(p) * R, v=lambda p: p[..., 2])
sculpt('Coat', coat, (-1.10, -1.06, -.92), (1.10, 1.06, .09), .0080, WOOL.m, parent=root, dip=lambda p: np.clip(-folds(p), 0, 1), worn=lambda p: np.clip(folds(p) - .45, 0, 1) * .5, low=lambda p: step(-.50, -.90, p[..., 2]), **wool_marks())
hem = lambda p: (sh(p) + .020, p[..., 2] + .855 + .012 * np.sin(round_(p) * 5)); f, dip = roll(hem, .088, R4(.088, 19), 4)
trim_('Hem', f, dip, (-1.24, -1.18, -1.06), (1.24, 1.18, -.66), .0066, root, .95)
# the belt
BZ = -.600; bz = lambda p: p[..., 2] - BZ - .010 * np.sin(round_(p) * 2 + 1); sew = lambda p, R, f=.95: bell(np.abs(bz(p)) - .072, .0095) * step(-.35, .15, np.sin(round_(p) * R * 6.2832 / .060))
def belt(p): z = bz(p); return box2(sh(p) - .020, z, .042, .102, .026) * .9 + .0050 * bell(np.abs(z) - .074, .011) - .0060 * sew(p, .95) + .0022 * lumps(p, .16, 9)
sculpt('Belt', belt, (-1.06, -1.02, -.74), (1.06, 1.02, -.46), .0062 * NEAT, BELT.m, parent=root, stitch=lambda p: sew(p, .95), worn=lambda p: bell(np.abs(bz(p)) - .100, .012) * step(.0, .04, sh(p)), dip=lambda p: .6 * bell(np.abs(bz(p)) - .074, .010) * (1 - sew(p, .95)))
TA = .72; HOLES = (.36, .47, .58)          # its loose end, through the buckle and a loop, with holes in it
def strap(p):
    a, z = round_(p), bz(p) + .010; e = np.hypot(np.maximum(a * .95 - TA * .95 + .085, 0), z) - .085; d = every(.018, np.abs(sh(p) - .082) - .024, e, -.02 - a * .95)
    for h in HOLES: d = ss(d, np.hypot((a - h) * .95, z) - .016, .006)
    return d * .85
sculpt('Belt end', strap, (-.06, -1.10, -.74), (.80, -.50, -.46), .0052, BELT.m, parent=root, worn=lambda p: .8 * bell(np.hypot(np.maximum(round_(p) * .95 - TA * .95 + .085, 0), bz(p) + .010) - .083, .010), dip=lambda p: np.max([bell(np.hypot((round_(p) - h) * .95, bz(p) + .010) - .012, .012) for h in HOLES], 0))
sculpt('Belt loop', lambda p: every(.014, np.abs(np.hypot(np.maximum(np.abs(bz(p)) - .100, 0), np.maximum(sh(p) - .09, 0)) - .012) - .016, np.abs(round_(p) - .27 * 1) * .95 - .034, -(sh(p) + .0)) * .85, (.10, -1.14, -.78), (.44, -.60, -.42), .0050, BELT.m, parent=root, worn=lambda p: .7 * bell(np.abs(round_(p) - .27) * .95 - .032, .010))
BY = onto(sh, 0, BZ)[1] - .066; bow = lambda p: p[..., 1] - BY - .62 * p[..., 0] ** 2 + .030 * np.sin(0)
def tipped(p): c, s = math.cos(rad(-4)), math.sin(rad(-4)); x, z = p[..., 0], p[..., 2] - BZ; return c * x - s * z, s * x + c * z   # it hangs a bit crooked
def buckle(p): x, z = tipped(p); e = box2(x, z, .190, .152, .060); return box2(np.abs(e + .030) - .004, bow(p), .034, .032, .020) + .006 * bell(e + .030, .010) * (bow(p) < 0) + .0014 * lumps(p, .07, 5)
sculpt('Buckle', buckle, (-.27, BY - .10, BZ - .24), (.27, BY + .14, BZ + .24), .0046, GOLD.m, parent=root, dip=lambda p: (lambda e: bell(e + .030, .012) * .8)(box2(*tipped(p), .190, .152, .060)), worn=lambda p: (lambda e: np.maximum(bell(e, .010), bell(e + .062, .010)))(box2(*tipped(p), .190, .152, .060)))
def prong(p): x, z = tipped(p); y = bow(p); return su(cone(np.stack([x, y, z], -1), (-.150, -.018, 0), (.165, -.040, 0), .025, .019), np.hypot(np.hypot(y, x + .158) - .034, np.maximum(np.abs(z) - .020, 0)) - .012, .012)
sculpt('Buckle pin', prong, (-.24, BY - .12, BZ - .09), (.24, BY + .12, BZ + .09), .0044, GOLD.m, parent=root)

# ---- the hat: it folds over to one side; the horns come through the fur
HAT = joint('Hat', parent=root); HAT.matrix_local = Matrix.Translation((0, .043, .714)) @ Vector((0, 0, 1)).rotation_difference(Vector((-.03, .07, 1))).to_matrix().to_4x4()
HP = Path([(0, 0, -.143), (0, .029, .143), (-.071, .057, .386), (-.286, .071, .543), (-.560, .071, .500), (-.760, .043, .270)], 12); HB = np.gradient(HP.T, axis=0); HB /= np.maximum(ln(HB), 1e-9)[:, None]
WR = [(.33, .020, .5, 0), (.42, .024, 1.4, 1), (.51, .022, .2, 2), (.60, .022, 2.2, 3), (.69, .019, .9, 4), (.79, .017, 1.7, 5), (.88, .014, .3, 6)]
FOLD = 31; TJ = HP.L[FOLD] / HP.L[-1]; hat_r = lambda t: .612 * (1 - t) ** .80 + .062   # where it folds over, and how thick it is
def hat_(p, tip):                          # both halves end in a ball round the same place, so no gap opens when the tip swings
    k0, k1 = (FOLD, len(HP.c)) if tip else (0, FOLD + 1); j, k_, f = nearest(p, HP.c[k0:k1], HP.T[k0:k1]); mix = lambda A: A[k0:k1][j] + (A[k0:k1][k_] - A[k0:k1][j]) * (f if A.ndim == 1 else f[:, None]); q = p - mix(HP.c); d = ln(q); t = mix(HP.L) / HP.L[-1]; a = np.arctan2((q * mix(HP.B)).sum(-1), (q * mix(HP.A)).sum(-1)); w = np.zeros(d.shape)
    for tk, wd, o, k in WR: w = w + bell(t - tk - .022 * np.sin(a * 2 + o) - .010 * np.sin(a * 5 + k), wd) * (.55 + .45 * np.sin(a + o * 2))
    w = w + .7 * sum(bell(np.angle(np.exp(1j * (a - b - 1.2 * t))), .16) * step(.04, .12, t) * step(.42, .20, t) for b in (.4, 1.9, 3.3, 5.1)); return d, t, a, w
def hat(p): d, t, a, w = hat_(p, False); return every(.02, d - hat_r(t) + .030 * w * np.clip(hat_r(t) / .4, .35, 1) + .0035 * lumps(p, .3, 7), -.02 - p[..., 2]) * .82
def tip(p): d, t, a, w = hat_(p, True); return (d - hat_r(t) - .012 * bell(t - TJ, .05) + .030 * w * np.clip(hat_r(t) / .4, .35, 1) * step(TJ, TJ + .05, t) + .0035 * lumps(p, .3, 7)) * .82
def hat_marks(tip): return dict(dip=lambda p: np.clip(hat_(p, tip)[3], 0, 1), worn=lambda p: .45 * step(.5, .1, hat_(p, tip)[3]) * step(.35, .75, hat_(p, tip)[1]), low=lambda p: .8 * step(.16, .02, p[..., 2]), u=lambda p: hat_(p, tip)[2] * .5, v=lambda p: hat_(p, tip)[1] * 1.35)
sculpt('Hat', hat, (-.85, -.78, -.06), (.78, .82, 1.0), .0080, WOOL.m, parent=HAT, **hat_marks(False))
TIP = joint('Hat tip', parent=HAT); TIP.matrix_local = Matrix(); at_fold = HP.c[FOLD]   # it turns round at_fold
sculpt('Tip', tip, (-1.0, -.45, -.02), (.18, .60, 1.0), .0080, WOOL.m, parent=TIP, **hat_marks(True))
brim = lambda p: ((np.hypot(p[..., 0] / .655, p[..., 1] / .612) - 1) * .63, p[..., 2] - .056 + .014 * np.sin(round_(p) * 3)); f, dip = roll(brim, .100, R4(.100, 14), 6, T=.072, amp=.125, span=.19)
trim_('Hat fur', f, dip, (-.90, -.86, -.24), (.90, .86, .24), .0066, HAT, .65)
PC = HP.c[-1] + V(-.030, 0, -.085)
pf, pdip = tufts(lambda p: ball(p, (0, 0, 0), .128), [(.03, 4), (.12, 7), (.20, 9), (.28, 8), (.35, 5)], lambda p: np.arccos(np.clip(p[..., 2] / np.maximum(ln(p), 1e-6), -1, 1)) * .13, T=.070, amp=.110, span=.16, drop=.026, seed=9, strands=3, wild=.5)
PO = joint('Pompom', tuple(PC), (24, -28, 0), TIP); trim_('Pompom', pf, pdip, (-.23,) * 3, (.23,) * 3, .0058, PO, .14)
RINGS = (.26, .38, .50, .62)
for s in (-1, 1):
    H = Path([(s * .330, -.370, .030), (s * .455, -.540, .150), (s * .540, -.590, .310), (s * .490, -.565, .500)], 14); S = 'LR'[s > 0]
    def horn(p, H=H): d, t, a = H.at(p); g = sum(bell(t - k - .010 * np.sin(a * 2 + s) - .005 * np.sin(a * 3), .013) for k in RINGS); return (d - (.122 * (1 - t) ** .72 + .012) * (1 + .04 * np.cos(a * 2)) + .0105 * g) * .92, t, g
    sculpt('Horn ' + S, lambda p: horn(p)[0], H.c.min(0) - .15, H.c.max(0) + .13, .0055, HORN.m, parent=HAT, along=lambda p: horn(p)[1], dip=lambda p: np.clip(horn(p)[2], 0, 1))

# ---- arms: red sleeves, fur cuffs, and gloves his claws have gone through
for s in (1, -1):                          # 1 is his own right
    S = 'RL'[s < 0]; A = limb('Arm ' + S, (-s * .743, -.0286, -.143), -s * 46, 10, root); D = digits(s); ang = lambda p: np.arctan2(p[..., 0], p[..., 1])
    crease = lambda p: sum(bell(p[..., 2] + z + .020 * np.sin(ang(p) + o) + .008 * np.sin(ang(p) * 3 + o), .020) for z, o in ((.045, 1.), (.115, 3.2), (.190, .4), (.255, 2.)))
    sculpt('Sleeve ' + S, lambda p: every(.02, cone(p, (0, 0, .03), (0, 0, -.33), .176, .158) + .012 * crease(p) + .003 * lumps(p, .2, 3 + s), -.33 - p[..., 2]) * .92, (-.24, -.24, -.36), (.24, .24, .24), .0068, WOOL.m, parent=A, dip=lambda p: np.clip(crease(p), 0, 1), worn=lambda p: .3 * step(.4, .0, crease(p)), low=lambda p: .7 * step(-.10, -.34, p[..., 2]), u=lambda p: ang(p) * .17, v=lambda p: p[..., 2])
    f, dip = roll(lambda p: (np.hypot(p[..., 0], p[..., 1]) - .132, p[..., 2] + .325), .078, [(.01, 6), (.08, 8), (.15, 7), (.21, 8)], 5 + s, T=.056, amp=.090, span=.14); trim_('Cuff ' + S, f, dip, (-.32, -.32, -.52), (.32, .32, -.17), .0056, A, .17)
    tips = [(at(L), at(L) - at(L * .8), -c, b) for at, d, c, L, a, b, _ in D]; tips = [(q, t / np.linalg.norm(t), n, b) for q, t, n, b in tips]; tips = [(q, t, unit(*(n - (n @ t) * t)), b) for q, t, n, b in tips]
    SEAMS = [([(x * .55, -.425), (x * .85, -.500), (x, -.580)], .0110, -.0095) for x in (-.070, 0, .070)]; seams = lambda p: lines(p[..., 0], p[..., 2], SEAMS) * (p[..., 1] > .02)
    nicks = lambda p: sum(bell(p[..., 2] + z + .016 * np.sin(p[..., 0] * 18 + o), .009) for z, o in ((.428, 0.), (.462, 2.)))
    def hand(p):
        g = some(.014, *[tube(p, [at(m) for m in np.linspace(-.07, L, 6)], lambda t, a=a, b=b: a + (b - a) * t - .006 * math.exp(-((t - .52) / .10) ** 2), 3) for at, d, c, L, a, b, _ in D]); d = su(cone(p, (0, 0, -.24), (0, 0, -.486), .128, .122), ell(p, (0, 0, -.536), (.172, .128, .143)), .086); d = su(d, g, .040)
        d = d + .0050 * nicks(p) + .0040 * lumps(p, .22, 3) + seams(p)
        for q, t, n, b in tips: w = np.arctan2((p - q) @ np.cross(t, n), (p - q) @ n); d = d - .012 * bell((p - q) @ t - b * .62 - .006 * np.sin(w * 5), .012) * bell(ln(p - q - t * b * .62) - .050, .022)   # the leather curls up where a claw came through
        return every(.02, d, p[..., 2] + .25)
    sculpt('Glove ' + S, hand, (-.44, -.34, -1.00), (.44, .30, -.22), .0060 * NEAT, GLOVE.m, parent=A, stitch=lambda p: .62 * np.clip(-seams(p) / .008, 0, 1) * step(-.3, .1, np.sin(p[..., 2] * 150)), dip=lambda p: np.maximum(.7 * np.clip(nicks(p), 0, 1), np.max([bell(ln(p - q - t * b * .95) - .034, .016) for q, t, n, b in tips], 0)), worn=lambda p: np.max([.7 * bell((p - q) @ t - b * .62, .016) * (ln(p - q) < .13) for q, t, n, b in tips], 0))
    for i, (q, t, n, b) in enumerate(tips):
        o = q + t * b * .55; pts = [o - t * .02, o + t * .045 + n * .010, o + t * .090 - n * .002, o + t * .128 - n * .030]; lo, hi = np.min(pts, 0) - .07, np.max(pts, 0) + .07
        sculpt(f'Claw {S}{i}', lambda p: tube(p, pts, lambda u: .046 * (1 - u) ** .7 + .007, 8), lo, hi, .0038, CLAW.m, parent=A, along=lambda p: np.clip((p - o) @ t / .120, 0, 1))

# ---- boots, shaped like the paws inside them
FLOOR = -.664; TOES = (-.164, 0, .164)
for s in (1, -1):
    S = 'RL'[s < 0]; L = limb('Leg ' + S, (-s * .343, 0, MID - .771), 0, 0, ground); ty = lambda x: .345 - abs(x) * .42; ang = lambda p: np.arctan2(p[..., 0], p[..., 1])
    rim = lambda x: V(x * 1.03, ty(x) + .040, -.566)
    wr = lambda p: sum(bell(p[..., 2] + z - .10 * np.maximum(p[..., 1], 0) + .012 * np.sin(ang(p) * 3 + o), .015) * (.45 + .55 * step(-.05, .12, p[..., 1])) for z, o in ((.235, 0.), (.300, 1.6), (.362, 3.1)))
    welt = lambda p: np.abs(p[..., 2] - FLOOR - .062)
    def boot(p):
        d = some(.09, cone(p, (0, 0, .143), (0, 0, -.400), .272, .226), some(.045, ell(p, (0, .060, -.514), (.262, .300, .180)), *[ball(p, (x, ty(x) - .090, -.548), .116) for x in TOES]))
        d = d + .013 * wr(p) + .0035 * lumps(p, .24, 6 + s) - .014 * bell(p[..., 2] - FLOOR - .030, .026) * step(.10, -.02, p[..., 2] - FLOOR - .06)   # a sole that sticks out a little
        for x in TOES: q = rim(x); a = np.arctan2(p[..., 0] - q[0], p[..., 2] - q[2]); d = d - .013 * bell(ln(p - q) - .056 - .005 * np.sin(a * 5 + x * 40), .014)
        return si(d + .007 * bell(p[..., 2] - FLOOR - .064, .007), FLOOR - p[..., 2], .022)
    tack = lambda p: bell(p[..., 2] - FLOOR - .100, .0095) * step(-.35, .15, np.sin(np.arctan2(p[..., 0], p[..., 1] - .06) * 30))
    sculpt('Boot ' + S, lambda p: boot(p) - .005 * tack(p), (-.36, -.36, -.70), (.36, .46, .46), .0068 * NEAT, BOOT.m, parent=L, stitch=tack, dip=lambda p: np.maximum.reduce([np.clip(wr(p), 0, 1) * .8, bell(p[..., 2] - FLOOR - .064, .009)] + [bell(ln(p - rim(x)) - .036, .018) for x in TOES]), worn=lambda p: np.max([.6 * bell(ln(p - rim(x)) - .062, .014) for x in TOES] + [.5 * step(.35, .0, wr(p)) * bell(p[..., 2] + .30, .10) * (p[..., 1] > 0)], 0))
    for i, x in enumerate(TOES):
        o = V(x, ty(x) + .010, -.558); pts = [o - V(0, .03, 0), o + V(x * .06, .055, .006), o + V(x * .11, .105, -.018), o + V(x * .14, .140, -.066)]; lo, hi = np.min(pts, 0) - .08, np.max(pts, 0) + .08
        sculpt(f'Toe claw {S}{i}', lambda p: every(.006, tube(p, pts, lambda u: .056 * (1 - u) ** .7 + .008, 8), FLOOR + .004 - p[..., 2]), lo, hi, .0042, CLAW.m, parent=L, along=lambda p: np.clip((p[..., 1] - o[1]) / .130, 0, 1))

# ---- the same monster for the game. Its limbs hang the right way already; it draws the eyes itself, so that they can look about and blink
if GAME:
    from game import *; import bmesh; HOME = {'Torso': 'body', 'Hat': 'top0', 'Hat tip': 'top1', 'Pompom': 'top1', 'Arm R': 'armR', 'Arm L': 'armL', 'Leg R': 'legR', 'Leg L': 'legL'}; G = {g: [] for g in HOME.values()}
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(('Eye', 'Glint'))]: G[HOME[o.parent.name]].append(o)
    under = lambda p: np.minimum(chin(p), np.where(p[..., 2] < collar(p) - .06, sh(p), 9)) < -.045    # what nobody ever sees is left out
    BURIED = {'Beard': under, 'Moustache': under, 'Long hair': under, 'Hem': lambda p: sh(p) < -.050, 'Belt': lambda p: sh(p) < -.012, 'Coat': lambda p: (sh(p) < -.055) & (p[..., 2] > -.80) & (p[..., 2] < collar(p) - .06), 'Head': lambda p: (p[..., 2] < collar(p) - .13) | (p[..., 2] > .87), 'Hat fur': lambda p: np.hypot(p[..., 0], p[..., 1]) < .50}
    for n, f in BURIED.items(): me = bpy.data.objects[n].data; b = bmesh.new(); b.from_mesh(me); v = list(b.verts); gone = f(np.array([q.co for q in v], float)); bmesh.ops.delete(b, geom=[q for q, g in zip(v, gone) if g], context='VERTS'); b.to_mesh(me); b.free()
    MORPH = {o.name: dict(shut=closing(MX, MY, MW, MH, mid)) for o in G['body'] if o.name.startswith(('Head', 'Tongue', 'Gums', 'Fang', 'Beard', 'Moustache'))}
    for s, g in ((1, 'armR'), (-1, 'armL')): D = digits(s); MORPH |= {o.name: dict(rude=curl(D, (2.7, 0, 2.7), (.8, 1.5, .8)), grip=curl(D, (1.3, 1.7, 1.7))) for o in G[g] if o.name.startswith(('Glove', 'Claw'))}
    LOOK = {'Santa skin': ('skin', .42), 'Red nose': ('skin', .22), 'White hair': ('fur', .6), 'White fur': ('fur', .65), 'Red wool': ('felt', .78), 'Belt leather': ('toy', .34), 'Glove leather': ('toy', .52), 'Boot leather': ('toy', .3), 'Gold': ('toy', .2), 'Golden horn': ('toy', .25), 'Claw': ('teeth', .22), 'Tooth': ('teeth', .2), 'Tongue': ('teeth', .22), 'Gums': ('teeth', .25)}
    K = .70; look = [dict(at=[round(float(v), 3) for v in (-c[0] * K, c[2] * K, c[1] * K)], r=round(r * K, 3), open=o, tilt=t, dot=False) for (_, _, c, r, _), o, t in zip(EYES, (.3, .02), (.2, -.24))]
    bpy.context.view_layer.update(); M = HAT.matrix_world; fold_at, pom_at = M @ Vector(at_fold), M @ Vector(PC)
    game('santa', G, LOOK, K, [(tuple(M.translation), (-.03, .07, 1), .3, 190, .3), (tuple(fold_at), tuple(pom_at - fold_at), .43, 55, .95)], MORPH, warm='#6a3a78', dark=.5, apart=('top1',), eyes=look, lid='#f19c92', arm=[.52, -.1], leg=[.24, HIP], wide=.75)
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'santa.json'); j = json.load(open(f)); j['tops'][1] |= dict(on=0, damp=3.8, most=.8, sink=.03); json.dump(j, open(f, 'w'))   # the tip hangs on the hat (on), is slow to come to rest (damp), swings wide (most) but hardly sinks into the fur (sink)
    f = f[:-5] + '.parts.json'; j = json.load(open(f))
    for q in j['parts']: q['far'] = .15 if q['name'].startswith(('Claw', 'Toe claw', 'Gums', 'Fang', 'Cuff', 'Hem', 'Hat fur', 'Pompom', 'Buckle pin', 'Belt end', 'Belt loop', 'Lower lid')) else 1 if q['name'] == 'Belt' else .4; q['near'] = .4 if q['name'].startswith(('Hem', 'Hat fur', 'Pompom', 'Cuff', 'Long hair')) else 1   # what the light version can do without, and the soft fur in the detailed one
    json.dump(j, open(f, 'w')); sys.exit(0)

# ---- pictures
rig, cam = studio(high=3.05); aim(rig, cam, yaw=-18, look=(0, 0, 1.52), far=9.6)
if os.environ.get('BLEND'): bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.environ['BLEND']), compress=True)
os.makedirs(OUT, exist_ok=True); SZ = float(os.environ.get('SIZE', 1)); px = lambda a: int(a * SZ)
BODY = dict(look=(0, 0, 1.52), far=9.6); ALL = dict(hero=dict(yaw=-18, **BODY), front=dict(yaw=0, **BODY), left34=dict(yaw=35, **BODY), side=dict(yaw=-90, **BODY), back34=dict(yaw=-145, **BODY), back=dict(yaw=180, **BODY),
    face=dict(yaw=-8, look=(0, 0, 1.75), far=4.9, w=1500, h=1200), belt=dict(yaw=10, look=(0, 0, .85), far=4.2, w=1500, h=1200), hat=dict(yaw=-20, look=(-.1, 0, 2.45), far=4.6, up=10, w=1500, h=1200), hands=dict(yaw=0, look=(-1.05, 0, 1.0), far=3.4, w=1200, h=1200), feet=dict(yaw=-14, look=(0, 0, .32), far=4.4, up=8, w=1500, h=1000))
ALL['icon'] = dict(yaw=-15.8, look=(0, 0, 1.70), far=6.4, up=7, w=256, h=256)   # the picture in the locker, see-through round him
if VIEWS == ['icon']: sc = bpy.context.scene; bpy.data.objects['Backdrop'].hide_render = True; sc.render.film_transparent = True; sc.render.image_settings.file_format = 'WEBP'; sc.render.image_settings.color_mode = 'RGBA'
for v in [v for v in VIEWS if v != 'none']: k = dict(ALL[v]); k['w'], k['h'] = px(k.get('w', 1200)), px(k.get('h', 1500)); shoot(rig, cam, os.path.join(os.path.abspath(OUT), v + ('.webp' if v == 'icon' else '.png')), **k)
