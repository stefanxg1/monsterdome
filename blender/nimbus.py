import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
W, L, D = '#fbf4ff', '#d9c8fb', '#2b1d3a'
main = lambda p: ell(p, (0, .04, .06), (.56, .5, .52))
PF = [(-.5, 0, -.1, .27), (.5, 0, -.1, .27), (-.46, -.02, .22, .24), (.46, -.02, .22, .24), (-.24, -.02, .48, .26), (.22, -.02, .5, .27), (0, -.05, .58, .22), (-.34, .12, -.36, .27), (.34, .12, -.36, .27), (0, .16, -.42, .27), (0, -.34, .1, .32), (-.3, -.3, -.2, .3), (.3, -.3, -.2, .3), (0, -.3, .4, .28), (0, -.3, -.4, .27)]
solid = lambda p: smin([main(p)] + [ball(p, c[:3], c[3]) for c in PF], .05)
m = Mouth(solid, .05, .12, .085, 1.2)
ck = [V(s * .33, front(solid, s * .33, .06), .07) for s in (-1, 1)]
def col(p, n):
    c = mix(flat(W)(p, n), rgb(L), np.clip(step(.35, -.7, p[:, 2]) * .9 - n[:, 2] * .15, 0, 1))
    for q in ck: c = mix(c, rgb('#ff9fc4'), (1 - step(.03, .12, ln((p - q) * V(1, 1, 1.4)))) * .8)
    return m.paint(p, c)
build('body', lambda p: m.carve(solid(p), p), (-.95, -.85, -.85), (.95, .8, .95), .036, col, ('skin', .6), shut=m.shut)
m.fit(tongue=True)
for s in (-1, 1): build('lash', line(solid, arc(s * .2, .25), .02), (-.4, .2, .1), (.4, .75, .42), .017, flat(D), TOY)
for x, z, r in ((-.42, -.12, .11), (.4, -.24, .1)): build('star', decal(solid, x, z, star(r), .035, .02), (x - .2, 0, z - .2), (x + .2, .7, z + .2), .017, flat('#ffcf3a'), TOY)
for i, s in enumerate((-1, 1)): # feathers fan out from the shoulder; along s*x is down once the wing points sideways
    FE = [((0, 0, 0), (-s * .1, 0, .52), .085), ((s * .03, 0, 0), (s * .05, 0, .49), .085), ((s * .08, 0, 0), (s * .18, 0, .41), .08), ((s * .1, 0, -.02), (s * .27, 0, .3), .075), ((0, 0, 0), (-s * .13, 0, .3), .08)]
    build('wing', lambda p: smin([cone(p * V(1, 1.7, 1), a, b, r, r * .95) for a, b, r in FE], .012) * .75, (-.45, -.15, -.15), (.45, .15, .7), .028, lambda p, n: mix(flat('#ffffff')(p, n), rgb('#e6d8ff'), step(.1, -.1, p[:, 2]) * .5), ('skin', .6), top(i))
build('halo', lambda p: ring(p, (0, 0, .2), .25, .045), (-.35, -.35, .1), (.35, .35, .3), .024, flat('#ffd75a'), ('halo', .3), 'top2')
limbs(L, '#e6d8ff', L, '#c9b2f5', .1)
finish('nimbus', [], [tops_at((s * .5, -.2, .2), (s, -.25, .75), .4, 55) for s in (-1, 1)] + [tops_at((0, 0, .7), (0, 0, 1), .25, 60)], armat=(.58, -.08), warm='#9a7fd8', wide=0.75)
