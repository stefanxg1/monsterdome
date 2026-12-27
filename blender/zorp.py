import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
P, P2, PD, W, G = '#6b38d8', '#a24be8', '#4a22a8', '#f6f3ff', '#cdc4e6'
solid = lambda p: ell(p, (0, 0, .27), (.49, .45, .42)); suit = lambda p: su(ell(p, (0, 0, -.35), (.54, .5, .35)), ring(p, (0, 0, -.15), .42, .06), .08)
m = Mouth(solid, .1, .145, .068, 1.3); rng = np.random.default_rng(5); dr = rng.normal(size=(110, 3)); dr = dr[(dr[:, 1] < .2 * ln(dr)) | (np.abs(dr[:, 0]) > .75 * ln(dr)) | (dr[:, 2] > .8 * ln(dr))]
ST = [(toward(solid, (0, 0, .27), d), r) for d, r in zip(dr, rng.uniform(.007, .017, len(dr)))]
neb = lambda p: np.sin(p[:, 0] * 8 + 1 + np.sin(p[:, 2] * 6)) * np.sin(p[:, 2] * 7 + p[:, 1] * 3) + .5 * np.sin(p[:, 1] * 7)
def space(p, n): return mix(mix(flat(P)(p, n), rgb(P2), step(-.1, 1, neb(p)) * .75), rgb('#3f63e8'), step(-.3, -1.1, neb(p)) * .55)
build('body', lambda p: m.carve(solid(p), p), (-.65, -.6, -.3), (.65, .65, .8), .028, space, SKIN, shut=m.shut, paint=[(lambda p: np.min([ball(p, q, r) for q, r in ST], 0), '#f4e6ff'), m.paint()]); m.fit(tongue=True)
seams = lambda p: np.minimum(np.abs(np.abs(p[..., 0]) - .3 - .25 * (p[..., 2] + .35) ** 2), 9)
build('suit', lambda p: suit(p) + .009 * np.exp(-(seams(p) / .012) ** 2), (-.7, -.65, -.8), (.7, .65, .1), .03, lambda p, n: mix(flat(W)(p, n), rgb(G), step(-.35, -.72, p[:, 2]) * .75), TOY, paint=[(lambda p: seams(p) - .009, '#b3a6dc'), (lambda p: p[:, 2] + .6, '#d9d0f0')])
build('collar', lambda p: smin([ring(p, (0, 0, -.045), .555, .062), ring(p, (0, 0, -.125), .53, .045)], .012) + .006 * np.exp(-((p[..., 2] + .045) / .012) ** 2), (-.7, -.7, -.22), (.7, .7, .05), .026, flat('#ffffff'), TOY, paint=[(lambda p: np.abs(p[:, 2] + .125) - .02, P)])
bol = [(math.sin(a) * .612, math.cos(a) * .612, -.045) for a in np.arange(14) * 2 * math.pi / 14 + .22]; build('bolts', lambda p: np.min([ball(p, q, .022) for q in bol], 0), (-.7, -.7, -.12), (.7, .7, .03), .014, flat('#b3a6dc'), TOY)
build('dome', lambda p: ss(ln((p - V(0, 0, .27)) * V(1, 1, .98)) - .655, p[..., 2] + .06, .02), (-.75, -.75, -.12), (.75, .75, 1), .044, flat('#bfe6ff'), ('dome', .06, 0, .22))
build('glint', lambda p: np.min([ss(np.abs(ln((p - V(0, 0, .27)) * V(1, 1, .98)) - .655) - .004, -(tube(p, q, r) - .0), .006) for q, r in (([toward(lambda x: ln(x - V(0, 0, .27)) - .655, (0, 0, .27), (.75 + t * .0, .5 - .1 * t, .1 + t * .6)) for t in np.linspace(0, 1, 5)], .034), ([toward(lambda x: ln(x - V(0, 0, .27)) - .655, (0, 0, .27), (.75, .36, .86 + t * .06)) for t in np.linspace(0, 1, 3)], .03))], 0), (.2, .0, .1), (.75, .6, .85), .013, flat('#ffffff'), ('dome', .06, 0, .22))
build('rim', lambda p: ring(p, (0, 0, .012), .605, .026), (-.75, -.75, -.05), (.75, .75, .07), .02, flat('#cfe6ff'), TOY)
flatf = lambda x, z, h, r, y0: (lambda p: rbox(p, (x, y0, z), h, r)); y0 = front(suit, 0, -.38)
build('panel', flatf(0, -.385, (.175, .04, .115), .035, y0), (-.25, y0 - .1, -.54), (.25, y0 + .1, -.22), .018, flat('#ded6f2'), TOY); build('glassp', flatf(-.045, -.385, (.09, .02, .078), .02, y0 + .034), (-.2, y0 - .05, -.5), (.1, y0 + .1, -.27), .014, flat('#2b1d5a'), ('screen', .08))
RAIN = ['#ff5f6e', '#ffb52e', '#6fdc5a', '#39c5ff']
build('planetp', lambda p: ell(p, (-.045, y0 + .05, -.385), (.052, .016, .052)), (-.15, y0, -.47), (.08, y0 + .1, -.3), .011, flat(RAIN[0]), TOY, paint=[(lambda p, i=i: p[:, 2] + .385 - .026 + i * .026, c) for i, c in enumerate(RAIN[1:])])
for i, (z, c) in enumerate(((-.335, '#ff5f9e'), (-.385, '#ffc83a'), (-.435, '#5fdc7a'))): build('knob', lambda p: ell(p, (.095, y0 + .04, z), (.024, .022, .02)), (.05, y0, z - .04), (.14, y0 + .08, z + .04), .01, flat(c), TOY)
build('planet', pillow(suit, .37, -.35, lambda u, v: np.hypot(u, v) - .062, .012, .7, .06), (.24, .1, -.48), (.5, .6, -.22), .013, lambda p, n: mix(flat('#ffb04a')(p, n), rgb('#ff8330'), step(-.34, -.4, p[:, 2])), TOY)
build('orbit', pillow(suit, .37, -.35, lambda u, v: np.abs(np.hypot((u * .94 + v * .34) / 1, (v * .94 - u * .34) / .34) - .1) * .5 - .008 + 9 * np.maximum(-(np.hypot(u, v) - .058), 0) * (v * .94 - u * .34 > 0), .016, .6, .05, .006), (.2, .1, -.5), (.54, .6, -.2), .012, flat('#c9a2ff'), TOY)
build('star', pillow(suit, -.36, -.35, star(.085), .014, .7, .05), (-.5, .1, -.5), (-.2, .6, -.18), .014, flat('#ffd23f'), TOY)
# an air pack with two tanks and hoses
build('tanks', lambda p: np.min([cone(p, (s * .125, -.55, -.48), (s * .125, -.53, -.2), .1, .1) for s in (-1, 1)], 0), (-.3, -.7, -.65), (.3, -.4, -.05), .024, flat('#ffffff'), TOY, paint=[(lambda p: np.abs(p[:, 2] + .34) - .04, P2), (lambda p: -.17 - p[:, 2], '#ff9f3f')]); build('frame', lambda p: rbox(p, (0, -.47, -.36), (.23, .06, .18), .05), (-.3, -.6, -.6), (.3, -.35, -.1), .022, flat('#b3a6dc'), TOY)
build('hoses', lambda p: np.min([tube(p, [(s * .125, -.55, -.12), (s * .2, -.62, .0), (s * .33, -.56, .0), (s * .4, -.44, -.08)], .026) + .004 * np.cos(p[..., 0] * 150) for s in (-1, 1)], 0), (-.5, -.72, -.2), (.5, -.35, .08), .014, flat('#ff9f3f'), TOY)
for i, s in enumerate((-1, 1)):
    build('rod', lambda p: np.min([cone(p, (0, 0, -.03), (0, 0, .15), .026, .02), ell(p, (0, 0, -.01), (.075, .075, .035)), ell(p, (0, 0, .035), (.045, .045, .02))], 0), (-.1, -.1, -.08), (.1, .1, .22), .016, flat(PD), TOY, top(i)); build('ball', lambda p: ball(p, (0, 0, .22), .098), (-.13, -.13, .1), (.13, .13, .34), .02, lambda p, n: mix(flat('#8a4be8')(p, n), rgb('#b57bff'), step(.2, .32, p[:, 2])), TOY, top(i))
def rings(s, g): build('sleeve', lambda p: cone(p, (0, 0, .02), (0, 0, -.2), .125, .108) + .008 * np.cos((p[..., 2] + .06) * 75) * step(.05, -.02, p[..., 2]), (-.2, -.2, -.35), (.2, .2, .2), .024, lambda p, n: mix(flat(W)(p, n), rgb(G), step(0, 1, np.cos((p[:, 2] + .06) * 75)) * .5), TOY, g)
arms(P, thick=.1, cuff='#ffffff', extra=rings)
def leg(s, g): # moon boots
    bell = lambda p: cone(p, (0, 0, .1), (0, 0, -.2), .185, .17) + .012 * np.cos((p[..., 2] + .02) * 62)
    build(g, bell, *LB, .026, lambda p, n: mix(flat(W)(p, n), rgb(G), step(0, 1, np.cos((p[:, 2] + .02) * 62)) * .6), TOY, g)
    boot = lambda p: flatfoot(smin([cone(p, (0, 0, -.27), (0, 0, -.38), .185, .18), ell(p, (0, .1, -.38), (.2, .235, .13))], .06), p, k=.02)
    build(g + 'b', lambda p: boot(p) + .009 * np.exp(-((p[..., 2] + .405) / .01) ** 2) - .012 * step(-.405, -.425, p[..., 2]) * (.6 + .4 * np.cos(np.arctan2(p[..., 0], p[..., 1] - .06) * 22)), *LB, .023, flat(W), TOY, g, paint=[(lambda p: p[:, 2] + .405, P), (lambda p: np.maximum(np.abs(p[:, 2] + .285) - .03, p[:, 1] * 0 - 1), '#ff9f3f')])
legs(leg)
finish('zorp', [eye(solid, 0, .37, .145, open=1.05, out=.55)] + [eye(solid, s * .26, .3, .115, open=.95, out=.55) for s in (-1, 1)], [tops_at((s * .42, 0, .77), (s * .75, 0, .8), .25, 80) for s in (-1, 1)], lid='#5227b0', calm=True, armat=(.52, -.18), warm='#2a1a6a', wide=0.7)
