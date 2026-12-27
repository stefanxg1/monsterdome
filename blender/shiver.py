import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
# the ice yeti: thick snow-white fur, a frozen crown and mittens of solid ice
W, W2, F, I, I2, I3, D = '#f4f8ff', '#b4cdf6', '#9fd6fb', '#62b4ff', '#2474e0', '#c9efff', '#1d3a78'; ICE = ('ice', .1); FURRY = ('fur', .65)
solid = lambda p: su(ell(p, (0, 0, -.2), (.57, .53, .49)), ell(p, (0, 0, .2), (.51, .48, .44)), .2)
FZ = .185; face = lambda p: np.sqrt((np.maximum(np.abs(p[..., 0]) - .13, 0) / .22) ** 2 + ((p[..., 2] - FZ) / .175) ** 2)
off = lambda p: 1 - step(1.5, 1.05, face(p)) * step(0, .2, p[..., 1]); base = lambda p: solid(p) - .02 * off(p)
fur_ = shag(base, [(.25, 5), (.6, 8), (.95, 10), (1.3, 11), (1.62, 12), (1.95, 11), (2.28, 9), (2.6, 7)], polar(.05), T=.085, amp=.17, span=.5, drop=.07, q=1.7, wild=.3, amount=off, seed=5); mk = lambda p: np.maximum((face(p) - 1.0) * .18, .1 - p[..., 1])
m = Mouth(solid, .13, .07, .036, 1.9)
build('body', lambda p: m.carve(fur_(p), p), (-.8, -.75, -.8), (.8, .8, .85), .028, lambda p, n: mix(mix(flat(W)(p, n), rgb(W2), step(.15, -.75, p[:, 2]) * .65), rgb('#c8dcfb'), step(.1, -.8, n[:, 2]) * .5), FURRY, shut=m.shut, paint=[m.paint(near='#3a4fae', far='#1d2a68')])
build('face', lambda p: m.carve(-smin([-(solid(p) - .016), solid(p) + .03, -mk(p)], .012), p), (-.45, .1, -.08), (.45, .7, .45), .018, lambda p, n: mix(flat(F)(p, n), rgb('#5fa8f2'), step(.36, .04, p[:, 2]) * .7), ('skin', .35), shut=m.shut)
for s in (-1, 1): build('lash', line(solid, arc(s * .18, .235, .078, .075), .02), (-.4, .2, .1), (.4, .7, .4), .015, flat(D), ('toy', .3))
ck = [on(solid, s * .29, .15) for s in (-1, 1)]; build('blush', lambda p: np.where(p[..., 1] > 0, np.maximum(np.abs(solid(p)) - .006, np.min([ln((p - q) * V(1, 1, 1.5)) - .04 for q in ck], 0)), .3), (-.4, .2, 0), (.4, .7, .3), .014, flat('#ff9fc8'), SKIN)
def icy(b, u, L): # frosty at the root, clear and deep in the middle, bright at the tip
    u = unit(u); b = V(*b); return lambda p, n: mix(mix(mix(flat(I)(p, n), rgb(I2), step(.5, -.6, n @ unit((-.3, .5, 1))) * .8), rgb('#ffffff'), step(.35 * L, .0, (p - b) @ u) * .75), rgb(I3), step(.6 * L, L, (p - b) @ u) * .7)
def cluster(name, list_, group='body', vox=.016):
    for i, (b, u, L, r) in enumerate(list_): b = V(*b); c = b + unit(u) * L * .5; R = L * .62 + r; build(name, crystal(b, u, L, r, turn=i * .37 + .2, tip=.85, lean=.09), c - R, c + R, vox, icy(b, u, L), ICE, group)
A = lambda d, inn=.06: toward(solid, (0, 0, .05), d) - unit(d) * inn
cluster('crown', [(A((0, -.05, 1)), (0, -.06, 1), .52, .15), (A((-.42, -.05, 1)), (-.38, -.06, 1), .38, .118), (A((.42, -.05, 1)), (.38, -.06, 1), .38, .118), (A((-.85, -.12, .8)), (-.75, -.1, .8), .34, .11), (A((.85, -.12, .8)), (.75, -.1, .8), .34, .11), (A((-1, -.35, .35)), (-1, -.35, .5), .28, .088), (A((1, -.35, .35)), (1, -.35, .5), .28, .088), (A((.2, -.6, .9)), (.15, -.55, .9), .3, .09), (A((-.3, -.75, .75)), (-.3, -.75, .8), .26, .08), (A((.45, -.85, .4)), (.4, -.9, .5), .24, .08), (A((-.1, -1, .25)), (-.05, -1, .45), .27, .09)])
for s, nm in ((1, 'armR'), (-1, 'armL')):
    arm(nm, s, lambda p, n: mix(mix(flat(I)(p, n), rgb(I2), step(-.3, -.52, p[:, 2]) * .5), rgb(I3), step(.4, 1, n[:, 2]) * .5), .1, rough=.1, mat='ice')
    b = lambda p: cone(p, (0, 0, .02), (0, 0, -.2), .125, .125); build('sleeve', shag(b, [(-.02, 5), (.07, 6), (.16, 6)], lambda p: -p[..., 2], T=.05, amp=.075, span=.13, drop=.026, seed=5 + s, amount=lambda p: step(.12, .0, p[..., 2])), (-.32, -.32, -.42), (.32, .32, .22), .026, lambda p, n: mix(flat(W)(p, n), rgb(W2), step(.0, -.3, p[:, 2]) * .5), FURRY, nm)
    cluster('shard', [((s * .075, .02, -.27), (s * 1, .25, .1), .27, .115), ((s * .03, .08, -.3), (s * .35, 1, .2), .2, .09), ((s * .02, -.07, -.27), (s * .5, -1, .35), .2, .085)], nm)
def leg(s, g):
    b = lambda p: cone(p, (0, 0, .12), (0, 0, -.22), .19, .18); build(g, shag(b, [(.0, 5), (.11, 6), (.2, 6)], lambda p: -p[..., 2], T=.055, amp=.075, span=.16, drop=.03, q=1.8, seed=3 + s), (-.34, -.34, -.45), (.34, .34, .36), .03, lambda p, n: mix(flat(W)(p, n), rgb(W2), step(.0, -.35, p[:, 2]) * .5), FURRY, g)
    r1 = rock((0, .06, -.36), (.2, .24, .125), 4 + s, 20, .01, .1); build(g + 'f', lambda p: np.maximum(r1(p), SOLE - p[..., 2]), *LB, .02, lambda p, n: mix(flat(I)(p, n), rgb(I2), step(.5, -.4, n[:, 2]) * .8), ICE, g)
    cluster(g + 'c', [((s * .04, .19, -.4), (s * .15, .6, 1), .27, .115), ((s * .14, .1, -.38), (s * .8, .35, .8), .21, .09), ((-s * .09, .17, -.4), (-s * .5, .6, .8), .19, .08)], g)
legs(leg)
finish('shiver', [], [], calm=True, warm='#5f86e0', armat=(.53, -.05), wide=.7, pic=(.17, 1.13))
