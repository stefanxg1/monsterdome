import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
P, D, R = '#5b3f86', '#3c2860', '#f0385f'
solid = lambda p: su(ell(p, (0, 0, -.16), (.59, .54, .51)), ell(p, (0, 0, .25), (.52, .48, .48)), .18)
m = Mouth(solid, .0, .2, .07, .9, x=.03)
build('body', lambda p: m.carve(solid(p), p), (-.75, -.7, -.8), (.75, .75, .85), .034, lambda p, n: m.paint(p, mix(flat(P)(p, n), rgb(D), step(.1, -.65, p[:, 2]) * .7), '#2a0f35'), SKIN, shut=m.shut)
m.fit(ups=[(-.12, .08, .032), (.12, .08, .032)])
for s in (-1, 1): build('horn', horn([(s * .3, 0, .52), (s * .47, 0, .66), (s * .49, 0, .84), (s * .38, .02, .99)], .125), (-.7, -.25, .35), (.7, .25, 1.15), .03, lambda p, n: mix(flat(R)(p, n), rgb('#ff7f95'), step(.7, 1, p[:, 2])), SKIN)
for i, s in enumerate((-1, 1)):
    B = [(-.12, .0), (-.2, .22), (-.17, .42), (-.07, .62), (.02, .5), (.12, .52), (.17, .37), (.3, .33), (.27, .17), (.33, .05), (.14, .02), (.03, -.06)]; pts = [(s * a, b) for a, b in B]; pts = pts if s > 0 else pts[::-1]
    build('skin2', lambda p: -su(-(poly(p[..., 0], p[..., 2], pts) - .01), -(np.abs(p[..., 1]) - .016), .012), (-.45, -.08, -.15), (.45, .08, .72), .022, flat('#d8345f'), SKIN, top(i))
    bones = [[(0, 0, -.08), (-s * .14, 0, .2), (-s * .15, 0, .42), (-s * .07, 0, .63)], [(-s * .15, 0, .42), (0, 0, .46), (s * .12, 0, .52)], [(-s * .14, 0, .3), (s * .1, 0, .3), (s * .3, 0, .33)], [(-s * .04, 0, .02), (s * .15, 0, .05), (s * .33, 0, .05)]]
    build('bone', lambda p: np.min([tube(p, b, .036, .02) for b in bones], 0), (-.45, -.1, -.2), (.45, .1, .75), .022, flat(D), SKIN, top(i))
TL = [(0, 0, -.12), (0, -.03, .1), (0, -.02, .28), (0, .1, .4), (0, .27, .4)]
build('tail', lambda p: tube(p, TL, .055, .035), (-.15, -.2, -.25), (.15, .4, .55), .026, flat(P), SKIN, 'top2')
build('barb', lambda p: -su(-(poly(p[..., 0], p[..., 1] - .28, [(0, .2), (-.12, -.03), (-.04, .0), (.04, .0), (.12, -.03)]) - .025), -(np.abs(p[..., 2] - .4) - .045), .04), (-.25, .15, .28), (.25, .6, .52), .024, flat(R), SKIN, 'top2')
limbs(P, P, P, D, .105)
finish('imp', [eye(solid, s * .2, .24, .155, open=.3, tilt=-s * .12) for s in (-1, 1)], [tops_at((s * .42, -.34, .12), (s, -.35, .55), .45, 60) for s in (-1, 1)] + [tops_at((0, -.48, -.35), (.45, -1, .35), .45, 50)], lid='#4a3272', calm=True, warm='#2a1050', wide=0.75)
