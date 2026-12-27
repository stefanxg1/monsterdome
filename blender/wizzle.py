import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
# the wizard: nobody has seen the face under the hat, only two eyes that shine
P, P2, V1, V2, H, H2, L, GOLD = '#8f4fe6', '#6a2fc0', '#7a36d8', '#4a1a9c', '#6a34c4', '#421a90', '#e6dcfb', '#ffc62e'; VELVET = ('felt', .85)
rho = lambda p: np.hypot(p[..., 0], p[..., 1]); ang = lambda p: np.arctan2(p[..., 0], p[..., 1])
solid = lambda p: su(ell(p, (0, 0, -.25), (.52, .49, .45)), ell(p, (0, .01, .2), (.47, .45, .4)), .16)
FZ = .16
hole = lambda u, v: su(np.sqrt(((np.abs(u) - .14) / 1.25) ** 2 + (v - .0) ** 2) - .135, np.sqrt((u / 2.1) ** 2 + (v + .055) ** 2) - .1, .05) # a wide opening with a dip in the middle
def body(p): u, v = p[..., 0], p[..., 2] - FZ; h = np.where(p[..., 1] > .05, hole(u, v), .4); return su(ss(solid(p) - .02 * step(.09, .02, np.abs(h)), np.maximum(h, -(solid(p) + .085)), .03), ell(p, (0, .3, -.045), (.36, .2, .06)), .05)
belly = lambda p: np.maximum((np.sqrt((p[:, 0] / .3) ** 2 + ((p[:, 2] + .42) / .25) ** 2) - 1) * .25, .1 - p[:, 1])
build('body', body, (-.7, -.7, -.8), (.7, .8, .7), .028, lambda p, n: mix(flat(P)(p, n), rgb(P2), step(.0, -.65, p[:, 2]) * .6), SKIN, paint=[(belly, lambda p, n: mix(flat(L)(p, n), rgb('#c3aef0'), step(-.3, -.68, p[:, 2]))), (lambda p: np.where(p[:, 1] > .05, np.maximum(hole(p[:, 0], p[:, 2] - FZ), solid(p) + .012), .4), lambda p, n: mix(flat('#1d0b45')(p, n), rgb('#3a1a78'), step(.05, .32, p[:, 2]) * .5))])
ey = front(solid, .17, FZ)
def shape(p, k=1, g=0): q = [(p - V(s * .165, ey - .055, FZ + .0)) * V(1, 1, 1) for s in (-1, 1)]; return np.min([ell(np.stack([w[..., 0] * .97 + s * w[..., 2] * .24, w[..., 1], w[..., 2] * .97 - s * w[..., 0] * .24], -1), (0, 0, 0), (.062 + g, .034 + g * .3, .09 + g)) for w, s in zip(q, (-1, 1))], 0)
build('eyes', shape, (-.35, ey - .2, FZ - .2), (.35, ey + .08, FZ + .2), .012, lambda p, n: mix(flat('#ffffff')(p, n), rgb('#f3b8ff'), step(.045, .085, np.min([ln((p - V(s * .165, ey - .055, FZ)) * V(1.3, .3, 1)) for s in (-1, 1)], 0))), ('lit', .4))
# the cape: open at the front, pointed at the ends, with a high collar
gap = lambda p: .62 + .5 * step(.0, -.6, p[..., 2])
cut_ = lambda p: -.66 - .055 * np.cos(ang(p) * 7 + math.pi)
flare = lambda p: .035 + .2 * step(-.1, -.72, p[..., 2]) * (1 + .3 * np.cos(ang(p) * 7 + math.pi))
def cape(p): d = solid(np.stack([p[..., 0], p[..., 1], np.maximum(p[..., 2], -.35)], -1)) - flare(p); return -smin([-d, d + .05, -(p[..., 2] - .0), -(cut_(p) - p[..., 2]), -((gap(p) - np.abs(ang(p))) * rho(p))], .02) * .7
build('cape', cape, (-.98, -.95, -.86), (.98, .7, .1), .026, lambda p, n: mix(mix(flat(V1)(p, n), rgb(V2), step(.0, -.7, p[:, 2]) * .7), rgb('#3a1580'), step(.1, -.7, np.cos(ang(p) * 7 + math.pi)) * step(-.2, -.6, p[:, 2]) * .6), VELVET, paint=[(lambda p: p[:, 2] - cut_(p) - .03, GOLD)])
build('neck', lambda p: ring(p * V(1, 1.06, 1), (0, 0, -.03), .485, .055), (-.62, -.6, -.12), (.62, .6, .07), .02, flat(V1), VELVET)
bz = front(solid, 0, -.05); build('clasp', lambda p: ell(p, (0, bz + .06, -.05), (.062, .035, .062)), (-.1, bz - .02, -.14), (.1, bz + .13, .05), .012, flat(GOLD), ('toy', .2))
# the hat: a wide wavy brim, a tall bent tip and a golden star
HP = [(0, 0, -.06), (0, 0, .17), (.03, -.01, .36), (.13, -.03, .53), (.29, -.04, .61), (.43, -.03, .55), (.47, -.02, .45)]; HC = np.array(spline(HP, 10)); HN = len(HC) - 1
def hatd(p):
    d = np.full(p.shape[:-1], 9.)
    for i in range(HN): a, b = HC[i], HC[i + 1]; ab = b - a; h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); t = (i + h) / HN; d = np.minimum(d, ln(p - a - h[..., None] * ab) - .41 * (1 - t) ** .95 - .045 + .018 * sum(np.exp(-((t - q) / .02) ** 2) for q in (.46, .58, .72)))
    return d
wave = lambda p: .055 * np.cos(ang(p) * 2 + .3) * step(.3, .7, rho(p)) + .02 * np.cos(ang(p) * 5) * step(.4, .7, rho(p)) - .03
def hat(p): brim = np.sqrt(np.maximum(rho(p) - .67, 0) ** 2 + (p[..., 2] - wave(p)) ** 2) - .034 - .014 * step(.6, .7, rho(p)); return su(np.maximum(hatd(p), -.05 - p[..., 2]), brim, .06) * .8
build('hat', hat, (-.8, -.8, -.2), (.8, .8, .78), .026, lambda p, n: mix(flat(H)(p, n), rgb(H2), step(.4, -.8, n[:, 2]) * .8), VELVET, 'top0')
build('ribbon', lambda p: np.maximum(hatd(p) - .018, np.abs(p[..., 2] - .075) - .042) * .9, (-.52, -.52, .0), (.52, .52, .16), .018, flat('#3a1580'), VELVET, 'top0')
sy = toward(hatd, (0, 0, .2), (-.06, 1, 0)); build('star', pillow(hatd, -.03, .2, star(.165), .016, .5, .06), (-.26, .05, .0), (.22, .6, .44), .013, flat(GOLD), ('lit', .3), 'top0')
# a staff that floats along by itself
build('staff', lambda p: tube(p, [(0, 0, -.62), (.015, 0, -.2), (-.012, 0, .2), (0, 0, .5)], .042, .05) + .006 * np.cos(p[..., 2] * 42), (-.12, -.12, -.72), (.12, .12, .62), .016, lambda p, n: mix(flat('#8a4a2c')(p, n), rgb('#5c2c1c'), step(.2, 1, np.cos(p[:, 2] * 42)) * .6), ('toy', .55), 'top1')
build('claws', lambda p: np.min([tube(p, [(0, 0, .46), (math.sin(a) * .1, math.cos(a) * .1, .52), (math.sin(a) * .145, math.cos(a) * .145, .63), (math.sin(a) * .1, math.cos(a) * .1, .73)], .036, .018) for a in np.arange(4) * math.pi / 2 + .5], 0), (-.22, -.22, .38), (.22, .22, .8), .016, flat('#7a3f26'), ('toy', .5), 'top1')
build('orb', lambda p: ball(p, (0, 0, .665), .135), (-.18, -.18, .5), (.18, .18, .84), .018, lambda p, n: mix(flat('#ffc21a')(p, n), rgb('#fff2a0'), step(.0, .9, n[:, 2] * .7 + n[:, 1] * .5)), ('lit', .15), 'top1')
arms(lambda p, n: mix(flat(P)(p, n), rgb(P2), step(.0, -.45, p[:, 2]) * .5), thick=.105)
for s, nm in ((1, 'armR'), (-1, 'armL')): c2 = lambda p: -.2 - .014 * np.cos(ang(p) * 6); build('sleeve', lambda p: -smin([-cone(p, (0, 0, .03), (0, 0, -.24), .125, .175), -(c2(p) - p[..., 2]), cone(p, (0, 0, .0), (0, 0, -.27), .07, .16)], .012) * .85, (-.27, -.27, -.3), (.27, .27, .2), .022, lambda p, n: mix(flat(V1)(p, n), rgb(V2), step(.05, -.2, p[:, 2]) * .6), VELVET, nm, paint=[(lambda p: p[:, 2] - c2(p) - .028, GOLD)])
def leg(s, g): build(g, lambda p: flatfoot(smin([cone(p, (0, 0, .1), (0, 0, -.33), .18, .15), ell(p, (s * .01, .08, -.385), (.18, .23, .1))], .06), p, k=.02), *LB, .027, lambda p, n: mix(flat(P2)(p, n), rgb('#4a1a9c'), step(-.05, -.45, p[:, 2]) * .7), SKIN, g)
legs(leg)
finish('wizzle', [], [tops_at((0, -.02, .385), (.05, -.16, 1), .3, 210, .3), tops_at((-.8, -.12, -.1), (-.08, -.02, 1), .5, 26, .5)], lid=P, calm=True, armat=(.5, -.13), warm='#2a1070', wide=.75, pic=(.2, 1.2))
