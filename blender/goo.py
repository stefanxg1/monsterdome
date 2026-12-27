import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
G, L, D = '#7be01e', '#c6ff5a', '#3f9c12'
solid = lambda p: su(ell(p, (0, 0, .12), (.52, .48, .56)), ell(p, (0, 0, -.44), (.68, .62, .24)), .22)
m = Mouth(solid, -.03, .13, .07, 1.2)
drips = []
for a, z0, z1, r in [(-.95, .35, .0, .07), (-.5, -.1, -.38, .075), (.45, -.12, -.36, .07), (.95, .3, -.08, .075), (1.7, .2, -.2, .08), (2.4, .35, -.05, .075), (3.1, .3, -.25, .085), (3.9, .4, 0, .07), (4.6, .2, -.2, .08), (0, .62, .5, .07)]:
    u = (math.sin(a), math.cos(a), 0); p0 = toward(solid, (0, 0, z0), u); p1 = toward(solid, (0, 0, z1), u); drips.append((p0, p1 + V(*u) * .02, r))
lumps = [(math.sin(a) * .58, math.cos(a) * .52, -.5, .17) for a in np.linspace(0, 2 * math.pi, 9)[:-1] + .3]
def body(p):
    d = solid(p)
    for a, b, r in drips: d = su(d, near(cone(p, a, b, r * .6, r * .75), ball(p, b, r)), .035)
    for x, y, z, r in lumps: d = su(d, ball(p, (x, y, z), r), .06)
    return m.carve(d, p)
build('body', body, (-.95, -.9, -.8), (.95, .9, .85), .036, lambda p, n: m.paint(p, mix(mix(flat(G)(p, n), rgb(L), step(.1, 1, n[:, 2]) * .6), rgb('#58c414'), step(-.2, -.6, p[:, 2]) * .55)), ('skin', .16), shut=m.shut)
m.fit(tongue=False, out=.02)
for i, (x, y, z, L1, r) in enumerate([(-.28, 0, .52, .2, .075), (.24, .02, .56, .24, .11)]):
    build('stalk', lambda p: su(cone(p, (0, 0, -.06), (0, 0, L1), .06, .028), ball(p, (0, 0, L1 + r * .8), r), .03), (-.2, -.2, -.15), (.2, .2, .5), .024, lambda p, n: mix(flat(G)(p, n), rgb(L), step(.1, .3, p[:, 2])), ('skin', .16), top(i))
build('drop', lambda p: ball(p, (.0, 0, .56), .085), (-.12, -.12, .44), (.12, .12, .68), .022, flat(L), ('skin', .16), 'top1')
limbs(G, G, G, G, .1)
finish('goo', [eye(solid, s * .185, .22, .155, open=.12) for s in (-1, 1)], [tops_at((-.28, 0, .52), (-.35, 0, 1), .3, 60), tops_at((.2, .02, .58), (.25, 0, 1), .4, 45)], lid='#5fc21a', warm='#1f7a2a', wide=0.25)
