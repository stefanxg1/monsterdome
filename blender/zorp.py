import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
P, W = '#6b38d8', '#f3f0fa'
solid = lambda p: ell(p, (0, 0, .27), (.49, .45, .42)); suit = lambda p: ell(p, (0, 0, -.33), (.55, .51, .37))
m = Mouth(solid, .1, .15, .07, 1.3); rng = np.random.default_rng(5); ST = rng.normal(size=(150, 3)); ST = np.array([toward(solid, (0, 0, .27), d) for d in ST])
def space(p, n):
    c = mix(flat(P)(p, n), rgb('#a24be8'), step(-.2, .8, np.sin(p[:, 0] * 9 + 1) * np.sin(p[:, 2] * 8) + np.sin(p[:, 1] * 7)) * .6); return m.paint(p, mix(c, rgb('#e9d4ff'), (1 - step(.008, .024, np.min(ln(p[:, None] - ST[None]), 1))) * .9))
build('body', lambda p: m.carve(solid(p), p), (-.65, -.6, -.3), (.65, .65, .8), .028, space, SKIN, shut=m.shut); m.fit(tongue=True)
build('suit', lambda p: su(suit(p), ring(p, (0, 0, -.15), .42, .06), .06), (-.7, -.65, -.8), (.7, .65, .1), .038, flat(W), TOY)
build('collar', lambda p: near(ring(p, (0, 0, -.06), .54, .058), ring(p, (0, 0, -.115), .53, .05)), (-.7, -.7, -.22), (.7, .7, .05), .034, flat('#ffffff'), TOY)
build('dome', lambda p: ss(ln((p - V(0, 0, .27)) * V(1, 1, .98)) - .655, p[..., 2] + .06, .02), (-.75, -.75, -.12), (.75, .75, 1), .05, flat('#d8f0ff'), ('dome', .06, 0, .3))
flatf = lambda x, z, h, r, y0: (lambda p: rbox(p, (x, y0, z), h, r)); y0 = front(suit, 0, -.35)
build('rim', lambda p: ring(p, (0, 0, .0), .6, .03), (-.75, -.75, -.1), (.75, .75, .1), .026, flat('#cfe6ff'), TOY)
build('panel', flatf(0, -.36, (.16, .035, .115), .03, y0 + .005), (-.25, y0 - .1, -.52), (.25, y0 + .1, -.2), .02, flat('#dcd6ea'), TOY); build('glassp', flatf(0, -.36, (.115, .02, .078), .015, y0 + .03), (-.2, y0 - .05, -.48), (.2, y0 + .1, -.25), .016, flat('#ffd75a'), TOY)
for x, c in ((-.045, '#ff5f9e'), (0, '#39c5ff'), (.045, '#6fdc5a')): build('blob', lambda p: ell(p, (x, y0 + .05, -.36), (.03, .014, .05)), (x - .06, y0, -.45), (x + .06, y0 + .1, -.28), .012, flat(c), TOY)
build('planet', decal(suit, .33, -.33, lambda u, v: np.hypot(u, v) - .05, .03), (.2, .1, -.5), (.5, .6, -.18), .016, flat('#ff9f3f'), TOY); build('star', decal(suit, -.33, -.33, star(.075), .03, .015), (-.5, .1, -.5), (-.18, .6, -.18), .016, flat('#c9b2f5'), TOY)
for i, s in enumerate((-1, 1)):
    build('rod', lambda p: near(cone(p, (0, 0, -.03), (0, 0, .15), .026, .022), ell(p, (0, 0, -.01), (.065, .065, .035))), (-.1, -.1, -.08), (.1, .1, .22), .018, flat(P), TOY, top(i)); build('ball', lambda p: ball(p, (0, 0, .22), .095), (-.13, -.13, .1), (.13, .13, .34), .025, flat('#8a4be8'), TOY, top(i))
limbs(P, P, P, P, .1, cuff='#ffffff')
finish('zorp', [eye(solid, 0, .37, .145, open=1.05, out=.55)] + [eye(solid, s * .26, .3, .115, open=.95, out=.55) for s in (-1, 1)], [tops_at((s * .42, 0, .77), (s * .75, 0, .8), .25, 80) for s in (-1, 1)], lid='#5227b0', calm=True, armat=(.52, -.18), warm='#2a1a6a', wide=0.7)
