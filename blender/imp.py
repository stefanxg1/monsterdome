import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
P, D, R, RD, V2 = '#64459a', '#3a2562', '#f0385f', '#a81d45', '#8362bd'
solid = lambda p: smin([ell(p, (0, 0, -.18), (.58, .53, .49)), ell(p, (0, 0, .24), (.51, .47, .47))], .2)
brow = lambda p: smin([ell(p, (s * .2, front(solid, .2, .34) - .06, .39), (.17, .09, .05)) for s in (-1, 1)], .06)
bellyc = (0, -.36); belly = lambda p: np.maximum((np.sqrt((p[:, 0] / .34) ** 2 + ((p[:, 2] + .42) / .235) ** 2) - 1) * .235, .1 - p[:, 1])
m = Mouth(solid, -.01, .2, .068, .9, x=.02)
full = lambda p: su(solid(p), brow(p), .07)
fold = lambda p: .011 * sum(np.exp(-((p[..., 2] - z + .25 * p[..., 0] ** 2) / .018) ** 2) for z in (-.33, -.42, -.51)) * step(.27, .2, np.abs(p[..., 0])) * step(.1, .2, p[..., 1])
build('body', lambda p: m.carve(full(p) + fold(p), p), (-.75, -.7, -.8), (.75, .75, .85), .031, lambda p, n: mix(flat(P)(p, n), rgb(D), step(.1, -.7, p[:, 2]) * .6), SKIN, shut=m.shut, paint=[(belly, lambda p, n: mix(flat(V2)(p, n), rgb(P), step(-.35, -.62, p[:, 2]) * .6)), (spots(solid, [((-.7, -.5, .3), .07), ((-.4, -.85, .5), .09), ((.3, -.95, .25), .075), ((.75, -.55, .35), .06), ((-.15, -.9, -.1), .055)]), D), m.paint(near='#4a1030', far='#1f0818')])
m.fit(ups=[(-.12, .085, .034), (.12, .085, .034)])
for s in (-1, 1):
    horn_part('horn', [(s * .29, 0, .48), (s * .48, 0, .64), (s * .51, 0, .85), (s * .37, .02, 1.02)], .14, (-.76, -.25, .3), (.76, .25, 1.18), R, '#ff97a8', RD)
    build('ear', lambda p: ss(cone(p * V(1, 1, 1), (s * .44, 0, .26), (s * .7, -.02, .4), .1, .018), ell(p, (s * .57, .09, .335), (.1, .055, .05)), .02), (-.85, -.2, .1), (.85, .2, .55), .022, flat(P), SKIN, paint=[(lambda p: ell(p, (s * .57, .09, .335), (.1, .055, .05)) - .012, '#d8345f')])
for i, s in enumerate((-1, 1)):
    A = [(-.12, .0), (-.2, .22), (-.18, .44), (-.07, .66)]; tips = [(-.07, .66), (.15, .57), (.34, .37), (.36, .08), (.04, -.07)]
    edge = []
    for a, b in zip(tips, tips[1:]): # scallops between the bones
        for t in np.linspace(0, 1, 7, endpoint=False): c = .24 * 4 * t * (1 - t) * .5; mx, mz = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; edge.append((mx + (-.02 - mx) * c, mz + (.24 - mz) * c))
    pts = [(s * a, b) for a, b in A[:-1] + edge]; pts = pts if s > 0 else pts[::-1]
    bend = lambda p: p[..., 1] + .16 * (p[..., 0] * s + .1) ** 2 * 1.2
    build('skin2', lambda p: -su(-(poly(p[..., 0], p[..., 2], pts) - .008), -(np.abs(bend(p)) - .013), .01) * .8, (-.45, -.14, -.15), (.45, .08, .74), .018, lambda p, n: mix(flat('#e8406c')(p, n), rgb('#9c2350'), step(.35, -.05, p[:, 2] + p[:, 0] * s * .3)), SKIN, top(i))
    q = lambda x, z: (s * x, -.19 * (x + .1) ** 2, z)
    bones = [([q(-.02, -.08), q(-.16, .2), q(-.17, .44), q(-.07, .67)], .042, .02), ([q(-.17, .43), q(.0, .5), q(.15, .57)], .028, .013), ([q(-.165, .36), q(.1, .39), q(.34, .37)], .028, .013), ([q(-.15, .25), q(.12, .22), q(.36, .08)], .028, .013)]
    build('bone', lambda p: np.min([tube(p, b, r0, r1) for b, r0, r1 in bones] + [cone(p, q(-.17, .44), q(-.25, .53), .036, .008), ball(p, q(-.17, .43), .046)], 0), (-.45, -.16, -.2), (.45, .1, .78), .019, flat(D), SKIN, top(i))
TL = [(0, 0, -.12), (0, -.03, .1), (0, -.02, .28), (0, .1, .4), (0, .27, .4)]
build('tail', lambda p: tube(p, TL, .06, .034), (-.15, -.2, -.25), (.15, .4, .55), .022, flat(P), SKIN, 'top2')
def barb(p): # a plump arrowhead
    q = (p - V(0, 0, .4)) * V(1, 1, 1.45); return smin([cone(q, (s * .068, .285, 0), (0, .47, 0), .062, .02) for s in (-1, 1)] + [cone(q, (s * .075, .275, 0), (s * .12, .235, 0), .05, .022) for s in (-1, 1)], .035) * .75
build('barb', barb, (-.25, .15, .28), (.25, .62, .52), .02, lambda p, n: mix(flat(R)(p, n), rgb('#ff7a90'), step(.4, .48, p[:, 1])), SKIN, 'top2')
arms(P, D, thick=.115, wrist=-.29)
def leg(s, g): # a goat's leg on a split hoof
    hoof = lambda p: ss(flatfoot(cone(p * V(1, .92, 1), (0, .02, -.26), (0, .05, -.43), .105, .165), p, k=.025), np.hypot(p[..., 0] * 1.15, (p[..., 1] - .24) * .55) - .055, .03)
    build(g, lambda p: smin([cone(p, (0, 0, .1), (0, -.01, -.12), .205, .15), cone(p, (0, -.01, -.1), (0, .02, -.29), .14, .115)], .05), *LB, .03, lambda p, n: mix(flat(P)(p, n), rgb(D), step(.0, -.3, p[:, 2]) * .8), SKIN, g)
    build(g + 't', shag(lambda p: cone(p, (0, .01, -.15), (0, .025, -.25), .115, .135), [(.17, 8), (.24, 9)], lambda p: -p[..., 2], T=.045, amp=.075, span=.13, drop=.02, q=1.5, seed=4 + s), *LB, .022, flat(D), SKIN, g)
    build(g + 'h', hoof, *LB, .024, lambda p, n: mix(flat(R)(p, n), rgb(RD), step(-.3, -.47, p[:, 2])), TOY, g)
legs(leg)
finish('imp', [eye(solid, s * .2, .24, .155, open=.3, tilt=-s * .12) for s in (-1, 1)], [tops_at((s * .42, -.34, .12), (s, -.35, .55), .45, 60) for s in (-1, 1)] + [tops_at((0, -.48, -.35), (.45, -1, .35), .45, 50)], lid='#513883', calm=True, warm='#2a1050', wide=0.75)
