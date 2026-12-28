import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winter import *
# Santa, with fangs, golden horns and claws in his gloves. He has had a few too many: heavy lids, one lower than the other
R, R2, F, F2, K, K2, GOLD = '#e8202c', '#9c0f28', '#ffc7b8', '#f09a94', '#3b3044', '#221a2c', '#ffbe1c'; rho = lambda p: np.hypot(p[..., 0], p[..., 1]); ang = lambda p: np.arctan2(p[..., 0], p[..., 1])
solid = lambda p: su(ell(p, (0, 0, -.23), (.6, .56, .46)), ell(p, (0, 0, .24), (.49, .46, .42)), .17)
chin = lambda p: su(solid(p), ell(p, (0, .28, -.08), (.37, .27, .27)), .1); m = Mouth(chin, .015, .165, .09, 1.1)
build('body', lambda p: m.carve(chin(p), p), (-.75, -.72, -.8), (.75, .8, .8), .028, ground(R, R2), SKIN, shut=m.shut, paint=[(lambda p: np.maximum(-.2 - p[:, 2], .02 - p[:, 1]), lambda p, n: mix(flat(F)(p, n), rgb(F2), step(.32, .1, p[:, 2]) * .4)), m.paint()])
fangs(m, [(-.095, .085, .037), (.095, .085, .037)]); m.fit(downs=[(.045, .05, .026)], tongue=False, bone='#fffaf0')
# the beard: thick locks fanning out from the mouth, a long layer and a short one on top
def lock(a, r0, L, r, dy): # a: 0 is straight down
    o = V(0, 0, .04); u = V(math.sin(a), 0, -math.cos(a)); side = V(u[2], 0, -u[0]) * (-.06 if a > 0 else .06); q = []
    for t in (0, .35, .7, 1): c = o + u * (r0 + (L - r0) * t) + side * (t * t - .6 * t) - V(0, 0, .2 * abs(math.sin(a)) * t * t); x = float(np.clip(c[0], -.45, .45)); q.append(V(c[0] if abs(c[0]) < .45 else x + np.sign(x) * .03, max(front(chin, x, c[2]), .02) + dy * (1 - .4 * t) + .02 * t, c[2]))
    return q, r
LOCKS = [lock(math.radians(a), .2, .53 - .06 * abs(a / 130), .14, -.01) for a in np.linspace(-142, 142, 15)] + [lock(math.radians(a), .2, .4 - .02 * abs(a / 100), .115, .05) for a in np.linspace(-118, 118, 12)]
hollow = lambda p: ell(np.stack([p[..., 0], p[..., 1], p[..., 2] - m.mid(p[..., 0])], -1), (0, m.y, .0), (m.w * 1.12, .5, m.h * 1.2)); eyes_free = lambda p: ell(p, (0, .5, .31), (.31, .5, .16))
build('beard', lambda p: ss(ss(smin([tube(p, q, r, .062) for q, r in LOCKS], .03), hollow(p), .03), eyes_free(p), .05), (-.78, -.15, -.7), (.78, .85, .5), .022, lambda p, n: mix(under(SNOW, SNOW2, .5)(p, n), rgb(SNOW2), step(-.15, -.5, p[:, 2]) * .35), WOOL, shut=m.shut)
HAIR = [([V(math.sin(a) * k * .5, math.cos(a) * k * .47, z) for k, z in ((.8, .44), (1.0, .26), (1.02, .08), (1.17, -.07 - .05 * (i % 2)))], .125) for i, a in enumerate(np.linspace(math.radians(84), math.radians(276), 11))]
build('hair', lambda p: smin([tube(p, q, r, .06) for q, r in HAIR], .045), (-.8, -.8, -.3), (.8, .25, .6), .024, under(SNOW, SNOW2, .5), WOOL)
for s in (-1, 1):
    q = [on(chin, s * .02, .15, .05), on(chin, s * .13, .145, .055), on(chin, s * .25, .135, .05), on(chin, s * .34, .185, .05)]
    build('tash', lambda p: smin([tube(p, q, .078, .026), tube(p, [q[0] + V(0, 0, -.02), q[1] + V(0, .01, -.04), q[2] + V(s * -.01, .01, -.05)], .06, .022)], .015), (-.5, .2, -.02), (.5, .85, .36), .018, under(SNOW, SNOW2, .4), WOOL)
    h = .02 * s; b = [on(solid, s * .08, .435 + h, .05), on(solid, s * .185, .44 + h * 1.5, .06), on(solid, s * .305, .37 + h, .04)]; build('brow', lambda p: smin([tube(p, b, .048, .03), ball(p, b[1] + V(0, .01, .012), .05)], .015), (-.45, .1, .25), (.45, .65, .55), .016, under(SNOW, SNOW2, .4), WOOL)
ny = front(chin, 0, .2); build('nose', lambda p: ell(p, (0, ny + .055, .215), (.085, .075, .07)), (-.13, ny - .06, .1), (.13, ny + .18, .33), .014, flat('#f5404e'), ('skin', .2))
cheeks(solid, [(-.315, .2), (.315, .2)], '#ff6f80', .065)
# the coat, with a belt
flare = lambda p: .03 + .075 * step(-.3, -.62, p[..., 2]); sh = lambda p: solid(p) - flare(p)
build('coat', lambda p: -smin([-sh(p), sh(p) + .15, -(p[..., 2] + .06 + .2 * step(.1, .35, p[..., 1])), p[..., 2] + .62], .02) * .85, (-.85, -.8, -.75), (.85, .85, .05), .026, ground(R, R2, -.1, -.66, .6), CLOTH)
hem = lambda a: toward(sh, (0, 0, -.6), (math.sin(a), math.cos(a), 0)) * V(.97, .97, 1); ringwool('hem', hem, 30, .078, rows=((.03, .95), (-.035, 1)), seed=4)
BZ = -.42; build('belt', lambda p: loop(sh, BZ, .07, .035)(p), (-.8, -.78, -.54), (.8, .8, -.3), .02, under(K, K2), ('toy', .32)); by = front(sh, 0, BZ)
def buck(p): q = p - V(0, by + .045, BZ); d = box2(q[..., 0], q[..., 2], .125, .1, .045); return np.hypot(np.maximum(np.abs(d) - .012, 0), np.maximum(np.abs(q[..., 1] + .8 * q[..., 0] ** 2) - .012, 0)) - .02
build('buckle', buck, (-.2, by - .1, BZ - .18), (.2, by + .16, BZ + .18), .014, flat(GOLD), ('toy', .2)); build('pin', lambda p: cone(p, (-.1, by + .045, BZ), (.03, by + .06, BZ), .017, .015), (-.14, by, BZ - .05), (.08, by + .13, BZ + .05), .011, flat(GOLD), ('toy', .2))
# the hat: it folds over to one side; the horns come through the wool
HP = [(0, 0, -.1), (0, -.02, .1), (.05, -.04, .27), (.2, -.05, .38), (.4, -.05, .36), (.55, -.03, .2)]; HC = np.array(spline(HP, 10)); HN = len(HC) - 1
def hat(p):
    d = np.full(p.shape[:-1], 9.)
    for i in range(HN): t = i / HN; w = lambda t: .445 * (1 - t) ** .8 + .05 - .014 * sum(np.exp(-((t - q) / .02) ** 2) for q in (.42, .54, .68, .8)); d = np.minimum(d, cone(p, HC[i], HC[i + 1], w(t), w(t + 1 / HN)))
    return -smin([-d, p[..., 2] + .0], .02) * .85
build('hat', hat, (-.6, -.65, -.14), (.8, .6, .7), .026, lambda p, n: mix(flat(R)(p, n), rgb(R2), step(.3, -.8, n[:, 2]) * .7), CLOTH, 'top0')
ringwool('brim', lambda a: V(math.sin(a) * .455, math.cos(a) * .425, .0 + .02 * math.cos(a)), 24, .083, 'top0', rows=((.035, .95), (-.035, 1)), seed=6); pom('pom', HC[-1] + V(.03, 0, -.07), .125, 'top0')
for s in (-1, 1): horn_part('horn', [(s * .25, .3, -.02), (s * .33, .4, .1), (s * .385, .42, .2), (s * .35, .4, .32)], .083, (-.55, .15, -.12), (.55, .6, .42), GOLD, '#ffe88a', '#e08a10', rings=(.42, .58), group='top0', vox=.02, mat=('toy', .25))
arms(R, K, thick=.12, wrist=-.24, mat='felt', rough=.8); cuffs(z=-.225, R=.1, r=.07, n=10); talons()
def leg(s, g):
    build(g, lambda p: cone(p, (0, 0, .1), (0, 0, -.3), .2, .175), *LB, .026, flat(K), ('toy', .4), g); paw(s, g, K, mat=('toy', .4), c2=K2)
legs(leg)
finish('santa', [eye(solid, .165, .3, .112, open=.3, out=.55, tilt=.2), eye(solid, -.165, .3, .112, open=.02, out=.55, tilt=-.24)], [tops_at((0, -.03, .5), (.03, -.07, 1), .3, 190, .3)], lid='#f0a39a', warm='#6a3a78', wide=.75, pic=(.18, 1.1), armat=(.52, -.1))
