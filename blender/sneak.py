import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
# the ninja: you did not see it
N, N2, N3, R, R2, S_ = '#3d3568', '#231d45', '#574d8a', '#f0353a', '#b3162a', '#2a2350'; CLOTH = ('felt', .85)
solid = lambda p: su(ell(p, (0, 0, -.24), (.53, .5, .47)), ell(p, (0, .01, .22), (.5, .48, .42)), .16); FZ = .17
hole = lambda p: np.where(p[..., 1] > .05, np.maximum(np.sqrt((p[..., 0] / .4) ** 2 + ((p[..., 2] - FZ) / .135) ** 2) - 1, -9) * .13, .3)
wraps = lambda p: sum(np.exp(-(((p[..., 2] - z) - k * p[..., 0] - .12 * p[..., 0] ** 2) / .017) ** 2) for z, k in ((-.02, .16), (-.13, -.1), (-.24, .2))) * step(.02, .12, p[..., 1] + .5) # folds in the cloth round the neck
def body(p): h = hole(p); return su(ss(solid(p) + .013 * wraps(p) * step(.02, .06, h) - .022 * step(.1, .02, np.abs(h - .03)), np.maximum(h, -(solid(p) + .05)), .02), ell(p, (0, -.03, .6), (.17, .17, .13)), .06)
build('body', body, (-.75, -.7, -.8), (.75, .75, .85), .025, lambda p, n: mix(mix(flat(N)(p, n), rgb(N2), step(.05, -.7, p[:, 2]) * .7), rgb(N3), step(.3, 1, n[:, 2]) * .5), CLOTH, paint=[(lambda p: np.maximum(hole(p) - .002, solid(p) + .008), lambda p, n: mix(flat('#171233')(p, n), rgb('#2c2458'), step(.05, .3, p[:, 2]) * .6))])
# the bun, tied up
kn = V(.12, -.16, .66)
build('bun', lambda p: su(cone(p, (.05, -.08, .55), kn, .12, .07), smin([ell((p - kn - V(.12, -.05, .09)) @ np.array([[.7, 0, -.7], [0, 1, 0], [.7, 0, .7]]).T, (0, 0, 0), (.1, .085, .17)), ell((p - kn - V(-.06, -.05, .1)) @ np.array([[.9, 0, .43], [0, 1, 0], [-.43, 0, .9]]).T, (0, 0, 0), (.08, .075, .13))], .03), .03), (-.3, -.45, .4), (.55, .2, 1.05), .02, lambda p, n: mix(flat(N)(p, n), rgb(N2), step(.3, -.8, n[:, 2]) * .6), CLOTH, 'body')
build('tie', lambda p: ln((p - kn - V(0, .01, .02)) * V(1, 1, 1.5)) - .083, kn - .15, kn + .15, .016, flat(R), CLOTH)
# the headband
hb = lambda p: p[..., 2] - .385 + .06 * p[..., 0]
build('band', lambda p: -smin([-(solid(p) - .036), solid(p) + .03, -(np.abs(hb(p)) - .072)], .022) * .85 + .005 * np.cos(hb(p) * 90) * .5, (-.68, -.65, .2), (.68, .65, .57), .02, lambda p, n: mix(flat(R)(p, n), rgb(R2), step(.035, .07, np.abs(hb(p))) * .6), CLOTH)
bk = toward(solid, (0, 0, .36), (1, -.55, 0)); build('knot', lambda p: ell(p, bk + V(.03, -.02, 0), (.09, .08, .085)), bk - .15, bk + .15, .016, flat(R2), CLOTH)
def ribbon(q, w0, w1, t=.02, flat_=(0, 1, 0)): # a flat band along z, widening to the end
    c = np.array(spline(q, 10)); n = len(c) - 1
    def f(p):
        d = np.full(p.shape[:-1], 9.)
        for i in range(n): a, b = c[i], c[i + 1]; ab = b - a; e = unit(np.cross(ab, flat_)); h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); q_ = p - a - h[..., None] * ab; x = q_ @ e; w = w0 + (w1 - w0) * (i + h) / n; d = np.minimum(d, np.sqrt(np.maximum(np.abs(x) - w, 0) ** 2 + ln(q_ - x[..., None] * e) ** 2) - t)
        return d * .85
    return f
for i, (q, w1) in enumerate((([(0, 0, -.05), (.02, .01, .12), (.03, .02, .25), (-.01, .02, .38)], .105), ([(0, 0, -.05), (-.02, -.01, .1), (-.03, -.02, .21), (.01, -.02, .32)], .095))):
    build('ribbon', ribbon(q, .012, w1, .034), (-.22, -.18, -.12), (.22, .18, .58), .018, lambda p, n: mix(flat(R)(p, n), rgb(R2), step(.12, -.02, p[:, 2]) * .7), CLOTH, top(i))
# angry eyes
ey = front(solid, .18, FZ) - .02
def eyes_(p):
    out = []
    for s in (-1, 1): u, v = s * p[..., 0] - .19, p[..., 2] - FZ; d = poly(u, v, [(-.13, -.0), (.135, .09), (.13, .0), (.07, -.07), (-.03, -.078), (-.1, -.045)]) - .014; y = p[..., 1] - ey + .5 * (p[..., 0] ** 2 - .032); out.append(np.sqrt(np.maximum(d, 0) ** 2 + np.maximum(np.abs(y) - .022, 0) ** 2) - .012 + np.minimum(d, 0) * .12)
    return np.min(out, 0) * .8
build('eyes', eyes_, (-.38, ey - .16, FZ - .13), (.38, ey + .1, FZ + .15), .011, lambda p, n: mix(flat('#ffffff')(p, n), rgb('#c9c3ea'), step(-.02, -.09, p[:, 2] - FZ)), ('lit', .3))
# a sash round the belly with a loose end
wz = lambda p: p[..., 2] + .4 - .05 * p[..., 0]
build('sash', lambda p: -smin([-(solid(p) - .036), solid(p) + .03, -(np.abs(wz(p)) - .065)], .022) * .85, (-.68, -.65, -.58), (.68, .65, -.22), .02, lambda p, n: mix(flat(R)(p, n), rgb(R2), step(.03, .065, np.abs(wz(p))) * .6), CLOTH)
sk = toward(solid, (0, 0, -.42), (.85, 1, 0)); build('knot2', lambda p: ell(p, sk + V(.015, .035, .0), (.085, .07, .085)), sk - .15, sk + .15, .016, flat(R2), CLOTH)
build('end', ribbon([(0, 0, -.04), (.01, .02, .12), (.02, .03, .26), (0, .0, .38)], .012, .095, .034, (1, 0, 0)), (-.2, -.18, -.1), (.2, .18, .56), .018, lambda p, n: mix(flat(R)(p, n), rgb(R2), step(.1, -.02, p[:, 2]) * .7), CLOTH, 'top2')
# wrapped wrists and ankles
for s, nm in ((1, 'armR'), (-1, 'armL')):
    arm(nm, s, lambda p, n: mix(flat(N)(p, n), rgb(N2), step(-.1, -.5, p[:, 2]) * .5), .118, rough=.85, mat='felt')
    build('wrap', lambda p: np.min([ring(p, (0, 0, z), .083, .024) for z in (-.2, -.235, -.27)], 0), (-.15, -.15, -.31), (.15, .15, -.16), .015, flat(R), CLOTH, nm)
def leg(s, g):
    build(g, lambda p: flatfoot(smin([cone(p, (0, 0, .12), (0, 0, -.33), .2, .15), ell(p, (s * -.045, .1, -.39), (.1, .2, .085)), ell(p, (s * .085, .09, -.39), (.085, .18, .082))], .03), p, k=.02), *LB, .026, lambda p, n: mix(flat(N)(p, n), rgb(N2), step(-.0, -.45, p[:, 2]) * .7), CLOTH, g)
    build(g + 'w', lambda p: np.min([ring(p, (0, .005, z), .155, .024) for z in (-.2, -.24)], 0), (-.22, -.22, -.29), (.22, .22, -.15), .016, flat(R), CLOTH, g)
legs(leg)
finish('sneak', [], [tops_at(tuple(bk + V(.06, -.03, .02)), (1, -.35, .35), .46, 40), tops_at(tuple(bk + V(.05, -.04, -.04)), (1, -.45, -.35), .4, 40), tops_at(tuple(sk + V(.03, .05, -.03)), (.45, .3, -1), .4, 60)], calm=True, armat=(.52, -.14), warm='#1a1040', wide=.6, pic=(.2, 1.08))
