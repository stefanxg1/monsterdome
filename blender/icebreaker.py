import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winter import *
# the penguin that breaks the ice, and takes some of it along
K, K2, K3, W, O, O2 = '#3d3560', '#241d3f', '#5d5288', '#f3effb', '#ffa51c', '#e87410'; DOWN = ('fur', .6)
solid = lambda p: su(ell(p, (0, 0, -.23), (.61, .55, .47)), ell(p, (0, 0, .2), (.48, .46, .47)), .24)
belly = lambda p: np.maximum((np.sqrt((p[..., 0] / .37) ** 2 + ((p[..., 2] + .33) / .29) ** 2) - 1) * .28, .05 - p[..., 1]); face = lambda p: np.sqrt((p[..., 0] / .42) ** 2 + ((p[..., 2] - .24) / .24) ** 2)
off = lambda p: (1 - step(1.35, .95, face(p)) * step(0, .2, p[..., 1])) * step(-.01, .07, belly(p)); base = lambda p: solid(p) + .012 * step(.03, -.01, belly(p))
down_ = shag(base, [(.3, 6), (.62, 9), (.95, 12), (1.28, 14), (1.6, 15), (1.92, 14), (2.24, 12), (2.56, 9)], polar(.05), T=.05, amp=.16, span=.5, drop=.05, q=1.6, wild=.35, amount=off, seed=9)
build('body', down_, (-.8, -.75, -.8), (.8, .8, .85), .027, lambda p, n: mix(mix(flat(K)(p, n), rgb(K2), step(.1, -.7, p[:, 2]) * .7), rgb(K3), step(.2, 1, n[:, 2]) * .45), DOWN, paint=[(belly, lambda p, n: mix(flat(W)(p, n), rgb('#cdc3ea'), step(-.25, -.62, p[:, 2]) * .7))])
E = [(-.185, .265, .17, .36), (.185, .265, .17, -.36)]
for s in (-1, 1): # a frown that means business
    q = [on(solid, s * .035, .3, .12), on(solid, s * .16, .37, .135), on(solid, s * .29, .455, .1), on(solid, s * .39, .52, .03)]
    build('brow', lambda p: smin([tube(p, q, .072, .04), cone(p, q[0] - V(0, .07, 0), q[1] - V(0, .09, -.03), .09, .1), cone(p, q[1] - V(0, .09, -.03), q[2] - V(0, .09, -.02), .1, .07)], .05), (-.5, .1, .15), (.5, .75, .66), .018, lambda p, n: mix(under(K, K2, .7)(p, n), rgb(K3), step(.2, 1, n[:, 2]) * .45), DOWN)
# the beak: the lower half drops when he shouts
by = front(solid, 0, .12); hook = lambda p: p[..., 2] - .125 + .9 * np.maximum(p[..., 1] - by, 0) ** 2 + .5 * p[..., 0] ** 2
upper_ = lambda p: np.maximum(smin([ell(p, (0, by + .0, .15), (.205, .13, .085)), ell(p, (0, by + .1, .13), (.12, .15, .07)), ball(p, (0, by + .225, .085), .034)], .07), -(hook(p) + .032))
build('beak', upper_, (-.3, by - .2, -.02), (.3, by + .33, .3), .016, under(O, O2), ('skin', .3))
close = lambda p: p + V(0, 0, 1) * (.052 * step(by - .05, by + .06, p[:, 1]))[:, None] - V(0, .0, 0)
build('jaw', lambda p: smin([ell(p, (0, by + .0, .02), (.15, .11, .05)), ell(p, (0, by + .085, .015), (.085, .1, .04))], .05), (-.22, by - .18, -.08), (.22, by + .24, .12), .015, under(O, O2), ('skin', .3), shut=close)
build('gape', lambda p: ell(p, (0, by + .0, .07), (.15, .1, .055)), (-.2, by - .15, -.02), (.2, by + .15, .16), .015, flat('#7a1f3a'), ('teeth', .25), shut=close)
# ice: a crest on the head, a row down the back
A = lambda d, inn=.06: grown(solid, d, inn, (0, 0, .05))
cluster('crest', [(A((0, .12, 1)), (.02, .08, 1), .4, .1), (A((-.24, .05, 1)), (-.4, .05, 1), .25, .072), (A((.26, .05, 1)), (.5, .05, 1), .27, .078), (A((.02, -.3, 1)), (0, -.4, 1), .31, .09), (A((-.1, .42, 1)), (-.1, .65, 1), .15, .05)])
cluster('spine', [(A(d), u, L, r) for d, u, L, r in (((.05, -.75, .85), (0, -.8, .9), .27, .085), ((-.18, -1, .45), (-.2, -1, .7), .2, .065), ((.16, -1, .25), (.15, -1, .6), .24, .078), ((-.05, -1, -.12), (0, -1, .5), .2, .07), ((.68, -.5, .75), (.7, -.4, .8), .19, .062), ((-.68, -.5, .75), (-.7, -.4, .8), .19, .062))])
for s, nm in ((1, 'armR'), (-1, 'armL')):
    arm(nm, s, lambda p, n: mix(flat(K)(p, n), rgb(K2), step(-.1, -.5, p[:, 2]) * .6), .125, mat='fur', rough=.6)
    b = lambda p: cone(p, (0, 0, .02), (0, 0, -.25), .145, .125); build('sleeve', shag(b, [(-.02, 6), (.07, 7), (.16, 8), (.23, 8)], lambda p: -p[..., 2], T=.042, amp=.075, span=.13, drop=.022, q=1.6, seed=5 + s, amount=lambda p: step(.12, .0, p[..., 2])), (-.32, -.32, -.45), (.32, .32, .24), .024, lambda p, n: mix(flat(K)(p, n), rgb(K2), step(.05, -.3, p[:, 2]) * .5), DOWN, nm)
    cluster('shard', [((s * .06, .05, .02), (s * .75, .35, .75), .27, .088), ((s * .08, .0, -.06), (s * 1, .15, .15), .22, .072), ((s * .02, .1, -.04), (s * .2, 1, .3), .18, .06), ((s * .03, -.08, .02), (s * .5, -.8, .6), .19, .064)], nm)
talons()
def leg(s, g):
    b = lambda p: cone(p, (0, 0, .12), (0, 0, -.2), .2, .18); build(g, shag(b, [(.0, 6), (.1, 7), (.19, 8)], lambda p: -p[..., 2], T=.045, amp=.075, span=.16, drop=.026, q=1.6, seed=3 + s), (-.34, -.34, -.42), (.34, .34, .36), .028, flat(K2), DOWN, g); paw(s, g, O, c2=O2)
legs(leg)
finish('icebreaker', [eye(solid, x, z, r, open=.5, out=.5, tilt=t) for x, z, r, t in E], [], lid=K, warm='#241a55', wide=.75, pic=(.13, 1.02), armat=(.52, -.08))
