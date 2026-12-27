import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
G, L, D = '#76dc1c', '#d4ff6a', '#46b010'; GOO = ('skin', .1)
solid = lambda p: su(ell(p, (0, 0, .14), (.5, .47, .55)), ell(p, (0, 0, -.42), (.66, .6, .24)), .26)
m = Mouth(solid, -.02, .125, .062, 1.2)
def run_(a, th0, th1, n=9): # a line down the outside, as angles from the top
    return [toward(solid, (0, 0, .1), (math.sin(a) * math.sin(t), math.cos(a) * math.sin(t), math.cos(t))) for t in np.linspace(th0, th1, n)]
DR = [(run_(a, t0, t1), r) for a, t0, t1, r in ((-1.05, .5, 1.75, .062), (-.62, 1.95, 2.35, .05), (.62, 1.9, 2.3, .055), (1.0, .6, 1.55, .055), (1.5, .8, 1.95, .068), (2.05, .4, 1.5, .06), (2.6, .7, 1.9, .07), (3.2, .3, 1.35, .062), (3.75, .8, 2.0, .066), (4.3, .4, 1.6, .06), (4.8, .9, 1.85, .064), (.15, .08, .42, .05), (-.3, .05, .3, .045))]
def drips(p): # thin at the top, a fat bead at the end
    out = []
    for q, r in DR:
        d = np.full(p.shape[:-1], 9.)
        for i in range(len(q) - 1): k = i / (len(q) - 1); d = np.minimum(d, cone(p, q[i], q[i + 1], r * (.35 + .3 * k), r * (.35 + .3 * (k + .12))))
        out.append(su(d, ball(p, q[-1] * 1.015, r), .05))
    return smin(out, .02)
folds = [(math.sin(a) * R, math.cos(a) * R * .92, z, r) for a, R, z, r in [(i * 2 * math.pi / 9 + .3, .6 + .035 * (i % 2), -.5 - .02 * (i % 2), .15 + .03 * (i % 3 == 0)) for i in range(9)]]
def body(p):
    d = su(solid(p), drips(p), .045)
    for x, y, z, r in folds: d = su(d, ball(p, (x, y, z), r), .085)
    return m.carve(-su(-d, -(-.7 - p[..., 2]), .06), p)
bub = spots(lambda p: solid(p), [((-.75, .55, -.55), .045), ((.8, .6, -.6), .035), ((.5, .85, -.8), .03), ((-.9, .1, .4), .04), ((.95, -.2, .3), .05), ((.3, -1, .1), .055), ((-.4, -.95, -.3), .045)])
build('body', body, (-.95, -.9, -.8), (.95, .9, .85), .03, lambda p, n: mix(mix(flat(G)(p, n), rgb(L), step(.35, 1, n[:, 2]) * .65), rgb(D), step(-.1, -1, n[:, 2]) * .5 + step(-.2, -.6, p[:, 2]) * .25), GOO, shut=m.shut, paint=[m.paint()])
m.fit(tongue=False, out=.02)
build('bubbles', lambda p: np.min([ball(p, toward(solid, (0, 0, .1), d) * 1.0, r) for d, r in (((-.8, .45, .5), .05), ((-.7, .5, .75), .03), ((.55, .55, 1), .045), ((.9, .3, .35), .03), ((.6, -.7, .6), .055), ((-.5, -.8, .7), .05), ((-.2, -1, .2), .035))], 0), (-.8, -.8, -.4), (.8, .8, .9), .024, flat(L), GOO)
for i, (x, y, L1, r) in enumerate([(-.28, 0, .2, .08), (.24, .02, .24, .115)]):
    build('stalk', lambda p: su(cone(p, (0, 0, -.08), (0, 0, L1), .066, .026), ball(p, (0, 0, L1 + r * .8), r), .04), (-.2, -.2, -.18), (.2, .2, .5), .022, lambda p, n: mix(flat(G)(p, n), rgb(L), step(.05, .28, p[:, 2])), GOO, top(i))
build('drop', lambda p: ball(p, (.0, 0, .57), .085), (-.12, -.12, .45), (.12, .12, .69), .02, flat(L), GOO, 'top1'); build('drop2', lambda p: ball(p, (.12, 0, .44), .04), (.05, -.08, .36), (.19, .08, .52), .016, flat(L), GOO, 'top0')
arms(G, thick=.1, rough=.1)
def leg(s, g): # a melting stump in its own puddle
    P = [(math.sin(a) * .13, .03 + math.cos(a) * .14, .085 + .02 * (i % 2)) for i, a in enumerate(np.arange(7) * 2 * math.pi / 7 + s)]
    build(g, lambda p: flatfoot(smin([cone(p, (0, 0, .1), (0, 0, -.35), .125, .15)] + [ell(p, (x, y, -.44), (r, r, r * .75)) for x, y, r in P] + [cone(p, (.1 * s, .1, -.08), (.125 * s, .13, -.27), .02, .04)], .055), p, k=.025), *LB, .028, lambda p, n: mix(flat(G)(p, n), rgb(D), step(-.05, -.4, p[:, 2]) * .4), GOO, g)
legs(leg)
finish('goo', [eye(solid, s * .185, .24, .16, open=.12) for s in (-1, 1)], [tops_at((-.28, 0, .54), (-.35, 0, 1), .3, 60), tops_at((.2, .02, .6), (.25, 0, 1), .4, 45)], lid='#62c91a', warm='#1f7a2a', wide=0.25)
