import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
Y, P = '#ffc91f', '#8d4fd0'
solid = lambda p: su(ell(p, (0, 0, -.12), (.6, .56, .53)), ell(p, (0, 0, .22), (.53, .5, .47)), .2)
m = Mouth(solid, -.02, .27, .13, .75)
f = fur(solid, [.6, .45, .25, .05, -.15, -.32, -.46, -.57], L=.11, r=.08, gap=.26, out=.045, tip=.03, skip=lambda x, y, z: y > .1 and abs(x) < .44 and z > -.36, seed=8)
SP = [((-.62, .72, -.38), .1), ((-.25, .8, -.68), .075), ((.72, .62, -.3), .085), ((-.9, -.4, .1), .12), ((.5, -.85, .15), .13), ((-.3, -.95, -.35), .1), ((.95, -.1, .25), .08)]
C = [(toward(solid, (0, 0, 0), d), r) for d, r in SP]
def col(p, n):
    c = mix(flat(Y)(p, n), rgb('#ff9d1a'), step(-.3, -.7, p[:, 2]) * .6)
    for q, r in C: c = mix(c, rgb(P), 1 - step(r - .01, r + .012, ln(p - q)))
    return m.paint(p, c)
build('body', lambda p: m.carve(f(p), p), (-.85, -.8, -.85), (.85, .85, .9), .032, col, SKIN, shut=m.shut)
m.fit(ups=[(-.17, .07, .034), (.17, .07, .034)])
for s in (-1, 1): build('horn', horn([(s * .34, 0, .48), (s * .53, 0, .58), (s * .6, 0, .76), (s * .5, .02, .95)], .13, 4), (-.85, -.25, .3), (.85, .25, 1.1), .03, lambda p, n: mix(flat(P)(p, n), rgb('#b47cf0'), step(.75, 1, p[:, 2])), SKIN)
build('tuft', lambda p: smin([cone(p, (x, 0, 0), (x * 2.2, -.02, h), .06, .016) for x, h in ((-.09, .13), (0, .2), (.09, .13))], .03), (-.35, -.15, -.12), (.35, .15, .3), .026, lambda p, n: mix(flat(Y)(p, n), rgb('#ff8f5a'), step(.02, .16, p[:, 2])), SKIN, 'top0')
limbs(Y, P, Y, P, .1, toes=True, fuzzy=True)
finish('blink', [eye(solid, 0, .31, .255, open=1.05, out=.6)], [tops_at((0, 0, .66), (0, 0, 1), .22, 90)], lid='#e8a90f', warm='#a0481a', wide=0.7)
