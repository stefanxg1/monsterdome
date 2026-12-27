import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
W, P, K, CY = '#f7f5ff', '#6a3cc0', '#ff3fa8', '#5cf0ff'
HC = (0, 0, .3); head = lambda p: rbox(p, HC, (.55, .42, .36), .17); torso = lambda p: ell(p, (0, 0, -.38), (.45, .41, .33))
build('body', lambda p: su(torso(p), ell(p, (0, 0, -.12), (.3, .28, .12)), .05), (-.6, -.6, -.8), (.6, .6, .1), .036, lambda p, n: mix(flat(W)(p, n), rgb(P), step(-.17, -.155, p[:, 2])), TOY)
build('head', lambda p: ss(head(p), rbox(p, (0, .45, .3), (.45, .1, .27), .1), .02), (-.7, -.6, -.2), (.7, .6, .8), .034, flat(W), TOY)
build('screen', lambda p: rbox(p, (0, .33, .3), (.47, .06, .29), .05), (-.55, .2, -.05), (.55, .45, .65), .032, flat('#1f1830'), ('screen', .12))
hat = lambda s: [(s * .2 - .1, .3), (s * .2 - .05, .37), (s * .2, .43), (s * .2 + .05, .37), (s * .2 + .1, .3)]
build('pixels', lambda p: np.min([rbox(p, (x, .395, z), (.032, .012, .032), .008) for s in (-1, 1) for x, z in hat(s)], 0), (-.4, .35, .2), (.4, .45, .5), .014, flat(CY), ('glow', .4))
build('grin', lambda p: np.max([ell(p, (0, .39, .2), (.1, .022, .075)), p[..., 2] - .2], 0), (-.15, .35, .1), (.15, .43, .23), .013, flat(CY), ('glow', .4), shut=lambda p: np.c_[p[:, :2], .19 + (p[:, 2] - .19) * .3])
for s in (-1, 1):
    ax = lambda p, x0, x1, r, k=.03: ss(np.hypot(p[..., 1], p[..., 2] - .3) - r, -(np.abs(p[..., 0] - s * (x0 + x1) / 2) - (x1 - x0) / 2), k)
    build('pad', lambda p: ax(p, .53, .66, .215), (-.85, -.4, -.05), (.85, .4, .65), .03, flat(P), TOY); build('cup', lambda p: ax(p, .6, .73, .165), (-.85, -.4, 0), (.85, .4, .6), .026, flat(K), TOY); build('dot', lambda p: ax(p, .7, .75, .09, .02), (-.85, -.2, .1), (.85, .2, .5), .02, flat('#39c5ff'), TOY)
build('band', lambda p: ss(np.sqrt((np.hypot(p[..., 0] / .62, (p[..., 2] - .3) / .47) - 1) ** 2 * .27 + p[..., 1] ** 2) - .05, -(.4 - p[..., 2]), .02), (-.8, -.15, .3), (.8, .15, .95), .028, flat(P), TOY)
BOLT = [(.035, .13), (-.09, -.015), (-.01, -.015), (-.035, -.13), (.09, .025), (.012, .025)]
build('bolt', decal(torso, .0, -.36, lambda u, v: poly(u, v, BOLT) - .012, .03), (-.2, .2, -.6), (.2, .6, -.15), .015, flat('#ffc81f'), TOY)
for i, s in enumerate((-1, 1)):
    build('rod', lambda p: near(cone(p, (0, 0, -.05), (0, 0, .24), .024, .02), ell(p, (0, 0, -.02), (.06, .06, .04))), (-.1, -.1, -.1), (.1, .1, .3), .018, flat(P), TOY, top(i)); build('bulb', lambda p: ball(p, (0, 0, .3), .088), (-.12, -.12, .18), (.12, .12, .42), .024, flat('#ffc21f'), TOY, top(i))
limbs(W, P, P, P, .1, cuff=P)
finish('byte', [], [tops_at((s * .16, 0, .72), (s * .45, 0, 1), .32, 75) for s in (-1, 1)], armat=(.44, -.2), wide=.7, warm='#4a3a8a')
