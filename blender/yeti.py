import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
W, P, D = '#f6f8ff', '#8d5fd8', '#4b2a86'
solid = lambda p: su(ell(p, (0, 0, -.16), (.58, .54, .5)), ell(p, (0, 0, .24), (.53, .49, .46)), .2)
face = lambda x, z: np.hypot(x / .37, (z - .2) / .25)
m = Mouth(solid, .07, .13, .065, 1.6)
crown = lambda p: smin([solid(p)] + [cone(p, (x, y, .6), (x * 1.9, y * 1.7 + .03, h), .13, .06) for x, y, h in ((0, .1, .8), (-.17, .02, .76), (.17, .02, .76), (0, -.16, .78), (-.1, .2, .7), (.1, .2, .7))], .04)
f0 = fur(solid, [.54, .42, .3, .17, .04, -.1, -.24, -.38, -.52], skip=lambda x, y, z: y > 0 and face(x, z - .1) < 1.05, L=.1, r=.13, gap=.26, out=.05, tip=.07, k=.018)
f = lambda p: su(f0(p), crown(p), .03)
def body(p): return m.carve(ss(f(p), ell(p, (0, front(solid, 0, .2) + .1, .2), (.37, .16, .25)), .04), p)
def col(p, n): return m.paint(p, mix(flat(P)(p, n), rgb(W), np.maximum(step(.88, 1.0, face(p[:, 0], p[:, 2])), p[:, 1] < .2)))
build('body', body, (-.85, -.8, -.85), (.85, .85, .95), .034, col, SKIN, shut=m.shut)
m.fit(ups=(), downs=[(-.085, .07, .03), (.085, .07, .03)], tongue=False)
inner = lambda p: ss(solid(p), ell(p, (0, front(solid, 0, .2) + .1, .2), (.37, .16, .25)), .04)
for s in (-1, 1):
    build('lash', line(inner, arc(s * .16, .24), .02), (-.4, .2, .1), (.4, .7, .4), .017, flat('#2b1450'), TOY)
    build('horn', horn([(s * .36, 0, .5), (s * .57, 0, .6), (s * .66, 0, .78), (s * .56, .02, .95)], .135, 4), (-.9, -.25, .3), (.9, .25, 1.1), .03, lambda p, n: mix(flat(P)(p, n), rgb('#b48cf0'), step(.75, 1, p[:, 2])), SKIN)
limbs(W, P, W, P, .115, toes=True, fuzzy=True)
finish('yeti', [], [], calm=True, warm='#8aa0e0', wide=0.75)
