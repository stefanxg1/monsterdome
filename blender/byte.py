import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
W, G, P, PD, K, CY = '#f8f6ff', '#cfc8e6', '#6f3fc9', '#4a2596', '#ff3fa8', '#5cf0ff'
HC = (0, 0, .3); head = lambda p: rbox(p, HC, (.56, .42, .37), .19); torso = lambda p: su(ell(p, (0, 0, -.38), (.45, .41, .33)), ell(p, (0, 0, -.2), (.36, .33, .16)), .08)
seam = lambda f: (lambda p: np.abs(f(p)) - .0075)
side = lambda p: np.hypot(p[..., 0] * 0 + (p[..., 1]) / .3, (p[..., 2] + .34) / .26) - 1
def body(p): return torso(p) + .008 * np.exp(-(side(p) * .28 / .014) ** 2) * step(.25, .33, np.abs(p[..., 0])) + .009 * np.exp(-((p[..., 2] + .2) / .012) ** 2)
build('body', body, (-.6, -.6, -.8), (.6, .6, .1), .028, lambda p, n: mix(flat(W)(p, n), rgb(G), step(-.35, -.75, p[:, 2]) * .7), TOY, paint=[(lambda p: np.maximum(side(p) * .28, .3 - np.abs(p[:, 0])), P), (lambda p: np.abs(p[:, 2] + .2) - .009, '#b9aede'), (lambda p: -.62 - p[:, 2] + 0 * p[:, 0] if False else p[:, 2] + .635, G)])
build('neck', lambda p: np.min([ring(p, (0, 0, z), R, .034) for z, R in ((-.115, .27), (-.07, .25))], 0), (-.4, -.4, -.2), (.4, .4, .0), .022, flat(PD), TOY)
well = lambda p: rbox(p, (0, .46, .3), (.475, .12, .29), .1)
build('head', lambda p: ss(head(p), well(p), .025) + .008 * np.exp(-((p[..., 1] - .12) / .012) ** 2), (-.7, -.6, -.2), (.7, .6, .8), .03, lambda p, n: mix(flat(W)(p, n), rgb(G), step(.1, -.08, p[:, 2]) * .6), TOY, paint=[(lambda p: np.abs(p[:, 1] - .12) - .008, '#b9aede'), (lambda p: np.maximum(well(p) - .016, .3 - p[:, 1]), '#3a2c5c')])
build('screen', lambda p: rbox(p, (0, .325 - .0, .3), (.468, .05, .283), .05) - .02 * step(.6, 0, np.hypot(p[..., 0], p[..., 2] - .3)), (-.55, .2, -.05), (.55, .47, .65), .03, lambda p, n: mix(flat('#1c1530')(p, n), rgb('#33285a'), step(.35, .0, np.hypot(p[:, 0] * .7, p[:, 2] - .3))), ('screen', .08))
hat = lambda s: [(s * .2 - .105, .285), (s * .2 - .053, .35), (s * .2, .41), (s * .2 + .053, .35), (s * .2 + .105, .285)]
glow = lambda c, h, r: (lambda p: np.min([rbox(p, (x, .402 + (.0 if abs(x) > .2 else .005), z), (h, .014, h), r) for x, z in c], 0))
build('pixels', glow([q for s in (-1, 1) for q in hat(s)], .031, .009), (-.4, .35, .2), (.4, .45, .5), .013, flat(CY), ('glow', .4))
build('grin', lambda p: np.min([rbox(p, (x, .405, z), (.029, .014, .024), .008) for x, z in ((-.09, .165), (-.03, .13), (.03, .13), (.09, .165))], 0), (-.16, .35, .08), (.16, .45, .22), .012, flat(CY), ('glow', .4), shut=lambda p: np.c_[p[:, 0], p[:, 1], .15 + (p[:, 2] - .15) * .45])
for s in (-1, 1):
    ax = lambda p, x0, x1, r, k=.03: ss(np.hypot(p[..., 1], p[..., 2] - .3) - r, -(np.abs(p[..., 0] - s * (x0 + x1) / 2) - (x1 - x0) / 2), k)
    build('pad', lambda p: ax(p, .53, .645, .225, .05) + .008 * np.exp(-((np.abs(p[..., 0]) - .59) / .01) ** 2), (-.85, -.4, -.05), (.85, .4, .65), .026, flat(P), TOY, paint=[(lambda p: np.abs(np.abs(p[:, 0]) - .59) - .009, PD)])
    cup = lambda p: ax(p, .6, .735, .175, .045); rr = lambda p: np.hypot(p[..., 1], p[..., 2] - .3)
    build('cup', lambda p: cup(p) + .014 * np.exp(-((rr(p) - .112) / .012) ** 2) * step(.68, .7, np.abs(p[..., 0])), (-.85, -.4, 0), (.85, .4, .6), .022, flat(K), TOY, paint=[(lambda p: np.maximum(rr(p) - .108, .69 - np.abs(p[:, 0])), '#39c5ff'), (lambda p: np.maximum(rr(p) - .045, .69 - np.abs(p[:, 0])), '#c8f4ff')])
    build('screw', lambda p: np.min([ell(p, (s * .42, y, z), (.03, .03, .03)) for y, z in ((-.36, .53), (-.36, .07))], 0), (-.5, -.5, 0), (.5, -.3, .6), .013, flat('#b9aede'), TOY)
bandR = lambda p: np.hypot(p[..., 0] / .62, (p[..., 2] - .3) / .47) - 1
build('band', lambda p: ss((lambda a, b: np.hypot(np.maximum(np.abs(a) - .012, 0), np.maximum(np.abs(b) - .05, 0)) - .03)(bandR(p) * .52, p[..., 1]), -(.42 - p[..., 2]), .02), (-.8, -.15, .3), (.8, .15, .95), .025, flat(P), TOY, paint=[(lambda p: np.abs(p[:, 1]) - .02, K)])
BOLT = [(.04, .15), (-.105, -.018), (-.012, -.018), (-.042, -.15), (.105, .03), (.014, .03)]
build('bolt', pillow(torso, .0, -.4, lambda u, v: poly(u, v, BOLT) - .014, .014, .5, .05), (-.2, .2, -.62), (.2, .6, -.2), .014, flat('#ffc81f'), TOY)
vent = lambda p: np.min([rbox(p, (0, -.42, z), (.2, .03, .014), .013) for z in (.2, .26, .32, .38)], 0)
build('vents', vent, (-.3, -.5, .14), (.3, -.35, .44), .014, flat(PD), TOY)
build('pack', lambda p: rbox(p, (0, -.38, -.36), (.2, .09, .17), .07), (-.3, -.55, -.6), (.3, -.2, -.1), .024, flat(P), TOY); build('lamp', lambda p: np.min([ell(p, (x, -.47, -.3), (.035, .02, .035)) for x in (-.09, 0, .09)], 0), (-.2, -.52, -.38), (.2, -.4, -.22), .012, flat(CY), ('glow', .4))
for i, s in enumerate((-1, 1)):
    build('rod', lambda p: np.min([cone(p, (0, 0, -.05), (0, 0, .24), .024, .018), ell(p, (0, 0, -.02), (.07, .07, .045)), ell(p, (0, 0, .03), (.042, .042, .02))], 0), (-.1, -.1, -.1), (.1, .1, .3), .016, flat(P), TOY, top(i)); build('bulb', lambda p: ball(p, (0, 0, .3), .092), (-.12, -.12, .18), (.12, .12, .42), .02, flat('#ffc21f'), TOY, top(i))
def joint(s, g):
    build('shoulder', lambda p: ring(p, (0, 0, -.035), .098, .032), (-.2, -.2, -.1), (.2, .2, .05), .02, flat(P), TOY, g); build('elbow', lambda p: ring(p, (0, 0, -.165), .082, .016), (-.2, -.2, -.2), (.2, .2, -.12), .014, flat(G), TOY, g)
arms(W, P, thick=.105, cuff=PD, extra=joint)
def leg(s, g): # a jointed shin in a chunky boot
    build(g, lambda p: ss(np.hypot(p[..., 0], p[..., 1]) - .125 + .012 * (.5 + .5 * np.cos(p[..., 2] * 90)) * step(-.0, -.04, p[..., 2]), -(np.abs(p[..., 2] + .08) - .2), .03), (-.25, -.25, -.32), (.25, .25, .16), .024, flat(W), TOY, g, paint=[(lambda p: np.cos(p[:, 2] * 90) * -.01 + 100 * np.maximum(p[:, 2] + .03, 0), G)])
    boot = lambda p: su(rbox(p, (0, .045, -.375), (.185, .23, .09), .085), ss(np.hypot(p[..., 0], p[..., 1] + .01) - .165, -(np.abs(p[..., 2] + .27) - .075), .03), .04)
    build(g + 'b', lambda p: flatfoot(boot(p), p, k=.015) + .007 * np.exp(-((p[..., 2] + .415) / .009) ** 2), *LB, .024, flat(P), TOY, g, paint=[(lambda p: p[:, 2] + .415, PD), (lambda p: np.maximum(p[:, 2] + .328 + .0 * p[:, 1], .17 - p[:, 1] + 9 * np.maximum(-.415 - p[:, 2], 0)), '#9a70ea')])
    build(g + 'r', lambda p: ring(p, (0, -.01, -.195), .15, .03), (-.25, -.25, -.26), (.25, .25, -.13), .02, flat(K), TOY, g)
legs(leg)
finish('byte', [], [tops_at((s * .16, 0, .74), (s * .45, 0, 1), .32, 75) for s in (-1, 1)], armat=(.44, -.2), warm='#4a3a8a', wide=1)
