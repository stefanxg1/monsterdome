import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
C, R, B, B2 = '#fff0da', '#f0403c', '#8a4f2c', '#a9683c'
solid = lambda p: su(ell(p, (0, 0, -.27), (.53, .49, .42)), ell(p, (0, 0, .12), (.42, .4, .42)), .2)
m = Mouth(solid, -.045, .1, .072, 1.5)
ck = [on(solid, s * .285, -.03) for s in (-1, 1)]
def col(p, n):
    c = mix(flat(C)(p, n), rgb('#f3cfa2'), step(-.2, -.68, p[:, 2]) * .7)
    for q in ck: c = mix(c, rgb('#ffae9c'), (1 - step(.02, .085, ln((p - q) * V(1, 1, 1.35)))) * .75)
    return c
build('body', lambda p: m.carve(solid(p), p), (-.7, -.7, -.8), (.7, .7, .7), .032, col, SKIN, shut=m.shut, paint=[m.paint()]); m.fit(tongue=True)
# the cap: a dome with a fat rolled rim, gills underneath and slightly raised spots
top_ = lambda p: su(-su(-ell(p, (0, 0, .06), (.76, .73, .5)), p[..., 2] - .0, .05), ring(p, (0, 0, .02), .645, .1), .07)
S = [((0, .35, 1), .15), ((.8, .75, .5), .15), ((-.62, .85, .5), .165), ((.12, 1, .28), .105), ((-1, .1, .5), .13), ((.85, -.35, .7), .15), ((-.35, -.6, .8), .16), ((.3, -1, .42), .15), ((-.75, -.75, .3), .12), ((1, .1, .18), .085), ((-.95, .55, .12), .07), ((.45, .9, .72), .06)]
sp = spots(top_, S); rr = lambda p: np.hypot(p[..., 0], p[..., 1]); gill = lambda p: np.cos(np.arctan2(p[..., 0], p[..., 1]) * 34)
hollow = lambda p: ell(p, (0, 0, -.12), (.56, .54, .22))
def cap(p): return ss(top_(p) - .014 * step(.012, -.045, sp(p)), hollow(p) + .016 * gill(p) * step(.3, .4, rr(p)) * step(.55, .47, rr(p)), .05) * .85
under = lambda p: np.maximum(np.maximum(hollow(p) - .03, p[..., 2] - .13), rr(p) - .53)
build('cap', cap, (-1, -1, -.2), (1, 1, .72), .028, lambda p, n: mix(flat(R)(p, n), rgb('#c81f33'), step(.12, -.08, p[:, 2]) * .55), ('skin', .3), 'top0', paint=[(lambda p: np.maximum(sp(p), -p[..., 2] - .05), '#fffaf0'), (under, lambda p, n: mix(flat('#e8b98a')(p, n), rgb('#a86a42'), step(.5, -1, gill(p))))])
# the bag, worn over the far shoulder and clear of the face
sn = unit((.58, 0, 1)); off = lambda p: (p - V(0, 0, -.235)) @ sn
strap = lambda p: (lambda a, b: np.hypot(np.maximum(np.abs(a) - .012, 0), np.maximum(np.abs(b) - .026, 0)) - .012)(solid(p) - .008, off(p))
build('strap', strap, (-.7, -.7, -.75), (.7, .7, .45), .017, flat(B), TOY, paint=[(lambda p: np.abs(np.abs(off(p)) - .0195) - .0065, '#d99a5c')])
bx, bz = .27, -.4; by = front(solid, bx, bz) + .01; tl = .32 # turned to follow the belly
def loc(p): q = p - V(bx, by, bz); c, s = math.cos(tl), math.sin(tl); return np.stack([q[..., 0] * c - q[..., 1] * s, q[..., 0] * s + q[..., 1] * c, q[..., 2]], -1)
at = lambda x0, x1: ((bx - .3, by - .3, bz - .24), (bx + .3, by + .3, bz + .24))
build('bag', lambda p: rbox(loc(p), (0, 0, -.02), (.175, .08, .125), .055), *at(0, 0), .022, flat(B2), TOY)
flap = lambda p: (lambda q: -su(-rbox(q, (0, .012, .035), (.188, .09, .085), .05), -(np.hypot(q[..., 0], (q[..., 2] - .14) * 1.02) - .215), .02))(loc(p))
build('flap', flap, *at(0, 0), .02, flat(B), TOY, paint=[(lambda p: (lambda q: np.maximum(np.abs(np.hypot(q[..., 0], (q[..., 2] - .14) * 1.02) - .192) - .006, -q[..., 1]))(loc(p)), '#d99a5c')])
build('badge', lambda p: (lambda q: -su(-ell(q, (0, .1, -.035), (.068, .035, .06)), q[..., 2] + .04, .01))(loc(p)), *at(0, 0), .014, flat(R), TOY, paint=[(lambda p: (lambda q: np.min([ln((q - V(x, .1, z)) * V(1, .3, 1)) - r for x, z, r in ((0, .0, .016), (-.04, -.022, .012), (.04, -.02, .012))], 0))(loc(p)), '#ffffff')])
build('stem', lambda p: ell(loc(p), (0, .1, -.063), (.032, .028, .036)), *at(0, 0), .013, flat('#fff8ee'), TOY)
arms(C, thick=.105)
def leg(s, g): build(g, lambda p: flatfoot(su(cone(p, (0, 0, .12), (0, .01, -.32), .175, .165), ell(p, (0, .02, -.4), (.178, .185, .08)), .06), p, k=.05), *LB, .032, lambda p, n: mix(flat(C)(p, n), rgb('#e9b98a'), step(-.25, -.47, p[:, 2]) * .75), SKIN, g)
legs(leg)
finish('shroom', [eye(solid, s * .16, .1, .1, dot=True, out=.45) for s in (-1, 1)], [tops_at((0, 0, .425), (0, 0, 1), .22, 240, .3)], warm='#8a4a5a', wide=0.95)
