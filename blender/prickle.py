import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
G, L, D, K = '#3f9f3a', '#7ed03a', '#1f6b2a', '#ff5f9e'
base = lambda p: ell(p, (0, 0, .02), (.63, .59, .66))
solid = lambda p: base(p) + .016 * np.cos(np.arctan2(p[..., 0], p[..., 1]) * 11 + math.pi) * step(.1, .4, np.hypot(p[..., 0], p[..., 1])) * (1 - step(.0, .5, p[..., 1]) * step(.5, .3, np.abs(p[..., 0])))
m = Mouth(base, -.04, .12, .06, -2.2)
build('body', lambda p: m.carve(solid(p), p), (-.8, -.75, -.8), (.8, .8, .85), .034, lambda p, n: m.paint(p, mix(mix(flat(G)(p, n), rgb(D), step(.2, 1, np.cos(np.arctan2(p[:, 0], p[:, 1]) * 11)) * .55 * step(.1, .4, np.hypot(p[:, 0], p[:, 1])) * (1 - step(.0, .5, p[:, 1]) * step(.5, .3, np.abs(p[:, 0])))), rgb(L), step(-.3, -.7, p[:, 2]) * .7)), SKIN, shut=m.shut)
m.fit(tongue=True)
def thorns(ds, r=.055, L=.13):
    C = [(toward(base, (0, 0, 0), d), unit(d)) for d in ds]; return lambda p: np.min([cone(p, c - u * .04, c + u * L, r, .014) for c, u in C], 0)
build('pink', thorns([(-.8, .1, .55), (.8, .1, .45), (-1, .1, -.12), (1, .15, -.1), (-.55, -.6, .5), (.55, -.6, .5), (0, -1, .1), (-.75, -.7, -.2), (.75, -.7, -.2)]), (-1, -1, -.6), (1, 1, 1), .026, lambda p, n: mix(flat(K)(p, n), rgb('#ffc0d8'), step(.02, .14, base(p))), SKIN)
build('buds', thorns([(-.35, .55, .85), (-.75, .7, -.4), (.7, .75, -.5), (.62, .85, .55), (.3, -.9, -.5), (-.3, -.9, .4)], .05, .03), (-1, -1, -.8), (1, 1, 1), .026, flat(L), SKIN)
build('arm3', lambda p: su(cone(p, (-.2, -.05, .6), (-.27, -.05, .75), .06, .07), ball(p, (-.27, -.05, .78), .075), .02), (-.42, -.2, .5), (-.1, .1, .95), .026, flat(L), SKIN)
def petals(p):
    d = None
    for i in range(7):
        a = i * 2 * math.pi / 7; q = p @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); e = ell(np.stack([q[..., 0], q[..., 1], q[..., 2] - .12 - .5 * q[..., 0] ** 2], -1), (.19, 0, 0), (.15, .1, .05)); d = e if d is None else su(d, e, .012)
    return d
build('flower', petals, (-.42, -.42, -.05), (.42, .42, .35), .026, lambda p, n: mix(flat('#ff7fb4')(p, n), rgb('#ff4f93'), step(.18, .05, np.hypot(p[:, 0], p[:, 1]))), SKIN, 'top0'); build('eye', lambda p: ell(p, (0, 0, .15), (.095, .095, .07)), (-.15, -.15, .03), (.15, .15, .27), .022, flat('#ffc62a'), SKIN, 'top0')
build('stem', lambda p: cone(p, (0, 0, -.08), (0, 0, .1), .05, .05), (-.1, -.1, -.15), (.1, .1, .18), .024, flat(L), SKIN, 'top0')
limbs(L, L, L, L, .1)
finish('prickle', [eye(base, s * .2, .2, .155, open=.5, tilt=-s * .4) for s in (-1, 1)], [tops_at((.17, .06, .62), (.25, .35, 1), .3, 80)], lid='#2f8a30', calm=True, warm='#1f5a3a', wide=0.45)
