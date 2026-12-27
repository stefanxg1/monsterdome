import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
W, W2, P, PD, D = '#eaeefb', '#b9c5ee', '#8d5fd8', '#6a3fb8', '#2b1450'
solid = lambda p: su(ell(p, (0, 0, -.16), (.57, .53, .49)), ell(p, (0, 0, .24), (.52, .48, .45)), .2)
FZ = .2; face = lambda p: np.sqrt((p[..., 0] / .36) ** 2 + ((p[..., 2] - FZ) / .245) ** 2)
fy = front(solid, 0, FZ); m = Mouth(solid, .1, .115, .05, 1.7)
off = lambda p: 1 - step(1.28, 1.0, face(p)) * step(0, .2, p[..., 1])
base = lambda p: solid(p) - .02 * off(p)
rows = [(.2, 5), (.56, 7), (.92, 9), (1.28, 10), (1.62, 11), (1.96, 10), (2.3, 9), (2.6, 7)]
fur_ = shag(base, rows, polar(.05), T=.085, amp=.2, span=.6, drop=.07, q=2.1, wild=.3, amount=off, seed=11)
rim = lambda p: np.sqrt(((face(p) - 1.07) * .29) ** 2 + (np.maximum(np.abs(solid(p) - .02), 0)) ** 2) - .045 * step(0, .2, p[..., 1])
def body(p):
    d = su(fur_(p), np.where(p[..., 1] > .05, rim(p) * .8, .5), .05); return m.carve(d, p)
def col(p, n): return mix(flat(W)(p, n), rgb(W2), step(.1, -.75, p[:, 2]) * .7)
build('body', body, (-.8, -.75, -.8), (.8, .8, .88), .028, col, SKIN, shut=m.shut, paint=[(lambda p: np.maximum((face(p) - 1.0) * .29, .1 - p[:, 1]), lambda p, n: mix(flat(P)(p, n), rgb('#a57bea'), step(.0, .42, p[:, 2]) * .5)), m.paint()])
# a curly quiff on top
build('quiff', lambda p: smin([tube(p, q, r, .035) for q, r in (([(0, -.12, .55), (0, -.02, .76), (.02, .14, .82), (.05, .23, .74)], .14), ([(-.12, -.06, .54), (-.2, .0, .72), (-.29, .07, .72)], .12), ([(.12, -.06, .54), (.2, .0, .72), (.29, .06, .74)], .12), ([(0, -.16, .54), (-.02, -.26, .72), (-.02, -.36, .7)], .13))], .035), (-.46, -.5, .36), (.46, .42, 1.02), .024, flat(W), SKIN)
m.fit(ups=(), downs=[(-.07, .06, .026), (.07, .06, .026)], tongue=True)
for s in (-1, 1):
    build('lash', line(solid, arc(s * .165, .27, .1, .085), .021), (-.4, .2, .1), (.4, .7, .45), .018, flat(D), TOY)
    horn_part('horn', [(s * .36, 0, .46), (s * .57, 0, .58), (s * .67, 0, .77), (s * .55, .02, .97)], .15, (-.95, -.25, .25), (.95, .25, 1.12), P, '#c3a0f5', PD)
ck = [on(solid, s * .255, .115) for s in (-1, 1)]
build('blush', lambda p: np.where(p[..., 1] > 0, np.maximum(np.abs(solid(p)) - .006, np.min([ln((p - q) * V(1, 1, 1.5)) - .05 for q in ck], 0)), .3), (-.4, .2, 0), (.4, .7, .25), .016, flat('#c07be8'), SKIN)
arms(W, P, thick=.11, sleeve=W)
def leg(s, g):
    b = lambda p: cone(p, (0, 0, .12), (0, 0, -.24), .19, .185); build(g, shag(b, [(.0, 5), (.11, 6), (.22, 6)], lambda p: -p[..., 2], T=.055, amp=.075, span=.16, drop=.03, q=2.1, seed=3 + s), (-.34, -.34, -.45), (.34, .34, .36), .03, flat(W), SKIN, g)
    build(g + 'f', lambda p: flatfoot(smin([ell(p, (0, .05, -.36), (.185, .22, .12))] + [ball(p, (x, .235 - abs(x) * .35, -.385), .078) for x in (-.115, 0, .115)], .018), p), *LB, .026, flat(P), SKIN, g, paint=[(lambda p: np.min([ell(p, (x, .3 - abs(x) * .35, -.372), (.036, .04, .03)) for x in (-.115, 0, .115)], 0), '#c3a0f5')])
legs(leg)
finish('yeti', [], [], calm=True, warm='#7f93dd', wide=0.75)
