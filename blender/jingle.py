import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winter import *
# the party yeti: antlers with fairy lights, a wink and a red scarf
P, P2, P3, R, R2, B, B2, Y = '#7a38dd', '#5a22b4', '#a877f2', '#ee2f3d', '#a81330', '#8a4a2c', '#5c2c1c', '#ffc21f'
solid = lambda p: su(ell(p, (0, 0, -.27), (.57, .53, .42)), ell(p, (0, 0, .27), (.52, .48, .42)), .08)
FZ = .27; face = lambda p: np.sqrt((p[..., 0] / .365) ** 2 + ((p[..., 2] - FZ) / .235) ** 2)
m = Mouth(solid, .16, .125, .062, 1.5, x=.01)
off = lambda p: 1 - step(1.28, 1.0, face(p)) * step(0, .2, p[..., 1]); base = lambda p: solid(p) - .02 * off(p)
fur_ = shag(base, [(.2, 5), (.5, 8), (.8, 10), (1.1, 12), (1.42, 13), (1.74, 13), (2.04, 12), (2.34, 10), (2.62, 7)], polar(.05), T=.088, amp=.16, span=.5, drop=.07, q=2.2, wild=.32, amount=lambda p: off(p) * (1 - .9 * np.exp(-((p[..., 2] + .085) / .1) ** 4)), seed=23)
rim = lambda p: np.sqrt(((face(p) - 1.07) * .29) ** 2 + np.maximum(np.abs(solid(p) - .02), 0) ** 2) - .045 * step(0, .2, p[..., 1])
build('body', lambda p: m.carve(su(fur_(p), np.where(p[..., 1] > .05, rim(p) * .8, .5), .05), p), (-.8, -.75, -.8), (.8, .8, .9), .028, ground(SNOW, SNOW2), WOOL, shut=m.shut, paint=[(lambda p: np.maximum((face(p) - 1.0) * .29, .1 - p[:, 1]), lambda p, n: mix(flat(P)(p, n), rgb(P3), step(.1, .46, p[:, 2]) * .45)), m.paint()])
build('quiff', lambda p: smin([tube(p, q, r, .032) for q, r in (([(0, -.1, .58), (.0, .06, .78), (.02, .22, .8), (.05, .32, .7)], .135), ([(-.11, -.06, .56), (-.18, .06, .73), (-.26, .16, .7)], .11), ([(.11, -.06, .56), (.19, .06, .73), (.28, .14, .7)], .11), ([(0, -.16, .56), (-.02, -.26, .74), (-.02, -.38, .7)], .125))], .03), (-.45, -.52, .38), (.45, .5, 1.0), .024, flat(SNOW), WOOL)
m.fit(ups=[(.062, .068, .03)], tongue=True, bone='#fffaf0')
shut_eye(solid, .165, .335, .095, .082)
cheeks(solid, [(-.27, .19), (.275, .19)], '#b06cf0', .045)
# the scarf: twice round the neck, one end hanging down with a snowflake on it
shaggy = lambda p: solid(p) - .02
knit = plaid(R, R2, 9, .6, -.1, .1)
build('scarf', lambda p: smin([loop(shaggy, -.055, .072, .1, .07)(p), loop(shaggy, -.145, .078, .12, -.05)(p)], .008), (-.85, -.82, -.36), (.85, .85, .12), .021, knit, CLOTH)
at = on(shaggy, .15, -.13, .12); build('knot', lambda p: ell(p, at + V(0, .0, .0), (.115, .075, .1)), at - .18, at + .18, .016, under(R, R2), CLOTH)
tail('tail', solid, at + V(0, .015, .0), -.58, .135, under(R, R2, .3), 'top0', (.1, .12, -1), mark=(.52, .085, .0125))
# antlers, wound with lights
BEAMS = [([(-.02, 0, -.12), (.1, 0, .1), (.17, 0, .3), (.13, .0, .5), (.03, .02, .62)], .1, .085), ([(.12, 0, .12), (.28, .02, .13), (.37, .03, .25)], .075, .07), ([(.16, 0, .33), (.29, .02, .38), (.33, .03, .48)], .068, .062)]
for i, s in enumerate((-1, 1)):
    g = top(i + 1); A = antler('antler', s, None, BEAMS, B, B2, g)
    main = np.array(spline(BEAMS[0][0], 14)) * V(s, 1, 1); arm_ = np.array(spline(BEAMS[1][0], 14)) * V(s, 1, 1); W, L = [], []
    for c, q, tilt in ((main, .36, .25), (main, .56, -.2), (main, .79, .25), (arm_, .62, .2)):
        j = int(q * (len(c) - 1)); u = unit(c[j + 1] - c[j - 1]); u, e, f_ = frame(u + V(0, tilt, 0)); t = np.linspace(0, 2 * math.pi, 25); W.append([c[j] + (e * math.cos(a) + f_ * math.sin(a)) * .3 for a in t]); L += [(c[j], e * math.cos(a) + f_ * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 5)[:4] + q * 5]
    skin = lambda c, d: c + d * np.linspace(0, .3, 300)[np.argmax(A(c + np.linspace(0, .3, 300)[:, None] * d) > 0)]
    rings_ = [[skin(o, unit(q - o)) + unit(q - o) * .008 for q in w] for w in W for o in [np.mean(w[:-1], 0)]]; allp = np.concatenate(rings_)
    build('wire', lambda p: np.min([cone(p, w[k], w[k + 1], .017, .017) for w in rings_ for k in range(len(w) - 1)], 0), allp.min(0) - .06, allp.max(0) + .06, .014, flat('#ffb21c'), TOY, g)
    bulbs = [skin(c, d) + d * .022 for c, d in L]; build('bulbs', lambda p: np.min([ball(p, b, .042) for b in bulbs], 0), allp.min(0) - .1, allp.max(0) + .1, .014, flat('#ffc928'), ('lit', .25), g)
arms(P, thick=.112, sleeve=SNOW, mat='skin'); talons(L=.05, r=.03)
def leg(s, g):
    b = lambda p: cone(p, (0, 0, .12), (0, 0, -.24), .195, .19); build(g, shag(b, [(.0, 6), (.1, 7), (.2, 8)], lambda p: -p[..., 2], T=.058, amp=.075, span=.16, drop=.03, q=2.1, seed=3 + s), (-.34, -.34, -.45), (.34, .34, .36), .03, ground(SNOW, SNOW2, .0, -.4), WOOL, g); paw(s, g, P, c2=P2)
legs(leg)
finish('jingle', [eye(solid, -.165, .32, .135, open=1.05, out=.42)], [tops_at(tuple(at + V(0, .015, 0)), (.1, .12, -1), .4, 55, .5)] + [tops_at((s * .3, -.02, .56), (0, 0, 1), .5, 150, .5) for s in (-1, 1)], lid=P2, calm=False, warm='#6f7fd8', wide=.75, pic=(.24, 1.16), armat=(.53, -.15))
