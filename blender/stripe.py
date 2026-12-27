import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
# the tiger: laughs with its whole face
O, O2, B, C, PK = '#ff9d1f', '#ef6f0a', '#5a2a1c', '#ffe9c4', '#ff8f8f'; FURRY = ('fur', .6)
solid = lambda p: smin([ell(p, (0, 0, -.24), (.56, .52, .46)), ell(p, (0, .0, .22), (.5, .47, .41))], .14)
muz = lambda p: smin([ell(p, (s * .1, .4, .08), (.15, .15, .115)) for s in (-1, 1)] + [ell(p, (0, .36, -.06), (.19, .16, .16))], .05)
full = lambda p: su(solid(p), muz(p), .05)
m = Mouth(full, -.02, .21, .13, .7, tuck=.36)
ears = [(s * .37, -.02, .56) for s in (-1, 1)]
def body(p):
    d = full(p)
    for x, y, z in ears: d = su(d, ss(ell(p, (x, y, z), (.2, .11, .2)), ell(p, (x, y + .1, z + .005), (.125, .07, .125)), .03), .03)
    ch = np.min([cone(p, (s * .44, .1, z), (s * .6, .05, z - .06), .07, .015) for s in (-1, 1) for z in (.12, .0)], 0) # tufts on the cheeks
    return m.carve(su(d, ch, .04), p)
c0 = (0, 0, .1); st = lambda *q, r=.05, e=(.2, .2): streak(solid, q, r, c0, e)
ST = [st((0, .75, .62), (0, .5, .9), (0, .1, 1), r=.042, e=(.1, 1)), st((-.02, .62, .78), (-.17, .6, .76), (-.27, .66, .68), r=.034), st((.02, .62, .78), (.17, .6, .76), (.27, .66, .68), r=.034), st((-.02, .45, .95), (-.16, .4, .95), (-.26, .42, .86), r=.032), st((.02, .45, .95), (.16, .4, .95), (.26, .42, .86), r=.032)]
for s in (-1, 1):
    for z, a0, a1, r in ((.33, .95, 1.7, .052), (.02, 1.0, 1.75, .055), (-.42, .95, 1.8, .06), (-.72, .9, 1.7, .06), (-1.05, .85, 1.7, .06)): ST.append(st(*[(s * math.sin(a), math.cos(a), z - .12 * abs(a - 1.6)) for a in np.linspace(a0, a1, 4)], r=r, e=(.08, .5)))
    for z, r in ((.7, .055), (.3, .06), (-.1, .06), (-.55, .06), (-1.0, .06)): ST.append(st(*[(s * math.sin(a), math.cos(a), z - .1 * abs(a - 2.6)) for a in np.linspace(3.0, 2.0, 4)], r=r, e=(.6, .08)))
stripes = lambda p: np.min([f(p) for f in ST], 0)
belly = lambda p: np.maximum((np.sqrt((p[:, 0] / .36) ** 2 + ((p[:, 2] + .43) / .27) ** 2) - 1) * .27, .1 - p[:, 1])
inear = lambda p: np.min([ell(p, (x, y + .1, z + .005), (.135, .09, .135)) for x, y, z in ears], 0)
earb = lambda p: np.maximum(np.min([ell(p, (x, y, z), (.24, .16, .24)) for x, y, z in ears], 0), -solid(p) + .05)
def col(p, n):
    c = mix(flat(O)(p, n), rgb(O2), step(-.1, -.7, p[:, 2]) * .5); return mix(c, rgb('#ffb84a'), step(.1, .7, n[:, 2]) * step(-.2, .3, p[:, 1]) * .5)
build('body', body, (-.8, -.7, -.8), (.8, .8, .85), .029, col, FURRY, shut=m.shut, paint=[(stripes, B), (earb, '#8a4526'), (inear, PK), (lambda p: np.maximum(muz(p) - .012, .2 - p[:, 1]), C), (belly, lambda p, n: mix(flat(C)(p, n), rgb('#ffcf94'), step(-.35, -.7, p[:, 2]))), m.paint()])
m.fit(ups=[(-.125, .095, .04), (.125, .095, .04)], downs=[(-.1, .065, .032), (.1, .065, .032)], tongue=True)
nz = front(full, 0, .175); build('nose', lambda p: smin([ell(p, (0, nz + .015, .185), (.062, .045, .036)), ell(p, (0, nz + .02, .165), (.03, .035, .034))], .02), (-.12, nz - .08, .08), (.12, nz + .12, .27), .013, flat('#5a2230'), ('teeth', .2))
for s in (-1, 1): build('lash', line(solid, arc(s * .235, .315, .092, .09), .024), (-.42, .1, .18), (.42, .65, .5), .016, flat('#3a1a14'), ('toy', .3))
# a stripy tail
TL = [(0, 0, -.12), (0, 0, .12), (0, .04, .32), (0, .17, .46), (0, .35, .46), (0, .45, .34)]; tc = np.array(spline(TL, 14)); nt = len(tc) - 1; al = lambda p: np.argmin(np.stack([ln(p - c) for c in tc], -1), -1) / nt
tb = [(tc[int(k * nt)], unit(tc[int(k * nt) + 1] - tc[int(k * nt)])) for k in (.3, .48, .66)]
build('tail', lambda p: tube(p, TL, .1, .095), (-.2, -.25, -.3), (.2, .65, .62), .024, flat(O), FURRY, 'top0', paint=[(lambda p: np.min([np.maximum(np.abs((p - b) @ d) - .034, ln(p - b) - .16) for b, d in tb], 0), B), (lambda p: ball(p, tc[-1], .155), B)])
def pads(s): return lambda p: np.min([ell(p, (0, -.1, -.375), (.062, .06, .05))] + [ball(p, k + u * (L * .55) + V(0, -.065, 0), .038) for k, u, _, L, a, b in digits(s)], 0)
for s, nm in ((1, 'armR'), (-1, 'armL')): arm(nm, s, lambda p, n: mix(flat(O)(p, n), rgb(O2), step(-.05, -.4, p[:, 2]) * .4), .12, rough=.6, mat='fur', paint=[(lambda p: np.maximum(np.min([np.abs(p[:, 2] - z - .25 * np.abs(p[:, 0]) * 1) - .021 for z in (-.06, -.16, -.26)], 0), -s * p[:, 0] * .8 + p[:, 1] * .2 - .01), B), (pads(s), '#8a3f3a')])
def leg(s, g):
    toes = [(x, .25 - abs(x) * .5) for x in (-.12, 0, .12)]
    build(g, lambda p: flatfoot(su(cone(p, (0, 0, .12), (0, 0, -.33), .205, .17), su(ell(p, (0, .06, -.385), (.19, .2, .1)), np.min([ball(p, (x, y, -.4), .076) for x, y in toes], 0), .022), .05), p, k=.02), *LB, .027, lambda p, n: mix(flat(O)(p, n), rgb(O2), step(-.05, -.45, p[:, 2]) * .5), FURRY, g, paint=[(lambda p: np.maximum(np.min([np.abs(p[:, 2] + z) - .026 * step(.12, -.02, p[:, 1]) for z in (.02, .13)], 0), p[:, 1] - .06), B)])
legs(leg)
finish('stripe', [], [tops_at((0, -.44, -.38), (.25, -1, .3), .45, 55)], lid=O, armat=(.54, -.1), warm='#8a2a1a', wide=.35, pic=(.14, 1.03))
