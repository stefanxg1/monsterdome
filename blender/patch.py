import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
# the patchwork panda: sewn together from what was left over
C, C2, P, P2, PK, INK, Y = '#fbeedd', '#e0c6ac', '#8a4fd6', '#5f2fa6', '#ff4d8d', '#4a3040', '#ffb21f'; FELT = ('felt', .95)
solid = lambda p: su(ell(p, (0, 0, -.25), (.56, .52, .45)), ell(p, (0, .01, .22), (.51, .48, .41)), .15)
snout = lambda p: ell(p, (0, .38, .1), (.17, .15, .125)); full = lambda p: su(solid(p), snout(p), .07)
seam = lambda p: .016 * np.exp(-((p[..., 0] - .012 * np.sin(p[..., 2] * 9)) / .012) ** 2) * (step(.24, .34, p[..., 2]) + step(-.05, -.1, p[..., 2]) * step(-.16, -.1, -p[..., 2] * 0 + p[..., 2]) + step(.0, -.1, p[..., 1])) # where the two halves meet
def body(p): return full(p) + seam(p)
neckl = lambda p: step(.05, .01, np.abs(full(p)))
patchA = lambda u, v: poly(u, v, [(-.13, .1), (.02, .13), (.14, .07), (.11, -.08), (-.02, -.12), (-.14, -.06)])
def col(p, n): c = mix(flat(C)(p, n), rgb(C2), step(-.05, -.7, p[:, 2]) * .7); return mix(c, rgb('#fff8ee'), step(.3, 1, n[:, 2]) * .5)
build('body', body, (-.75, -.7, -.8), (.75, .75, .75), .026, col, FELT)
# ears, one torn and mended
for s in (-1, 1):
    e = V(s * .4, -.03, .56); f = lambda p: ss(ell(p, e, (.21, .12, .21)), ell(p, e + V(0, .11, .0), (.13, .075, .13)), .03) if s < 0 else ss(ss(ell(p, e, (.21, .12, .21)), ell(p, e + V(0, .11, .0), (.13, .075, .13)), .03), cone(p * V(1, .3, 1), (e + V(.13, 0, .2)) * V(1, .3, 1), (e + V(.08, 0, .1)) * V(1, .3, 1), .035, .008), .015)
    build('ear', f, e - .28, e + .28, .02, lambda p, n: mix(flat(P)(p, n), rgb(P2), step(.3, -.8, n[:, 2]) * .6), FELT, paint=[(lambda p: ell(p, e + V(0, .11, .0), (.14, .095, .14)), '#d99cf0' if s > 0 else PK)])
def patch(name, x, z, shape, c, up=.02, sol=solid): build(name, pillow(sol, x, z, shape, up, .22, .03), (x - .26, .05, z - .26), (x + .26, .8, z + .26), .013, flat(c), FELT)
def back_patch(name, x, z, shape, c): build(name, (lambda f: lambda p: f(p * V(1, -1, 1)))(pillow(lambda q: solid(q * V(1, -1, 1)), x, z, shape, .02, .22, .03)), (x - .26, -.8, z - .26), (x + .26, -.05, z + .26), .013, flat(c), FELT)
thread = lambda pts, sgn=1, r=.0095: [((lambda y: V(a[0], sgn * (y + .022), a[1]))(front(lambda q: solid(q * V(1, sgn, 1)), *a)), (lambda y: V(b[0], sgn * (y + .022), b[1]))(front(lambda q: solid(q * V(1, sgn, 1)), *b))) for a, b in pts]
def sew(name, x, z, pts, c, sgn=1, n=3, out=.03): # little stitches over the edge of a patch
    B = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        a, b = np.array(a, float), np.array(b, float); d = b - a; nn = np.array([d[1], -d[0]]) / np.hypot(*d); k = max(1, round(np.hypot(*d) / .065))
        for t in (np.arange(k) + .5) / k: q = a + d * t + (x, z); B.append((tuple(q - nn * out), tuple(q + nn * out)))
    T = thread(B, sgn); q = np.array([w for t in T for w in t]); build(name, lambda p: np.min([cone(p, a, b, .0095, .0095) for a, b in T], 0), q.min(0) - .04, q.max(0) + .04, .011, flat(c), ('toy', .6))
HP_ = [(-.12, .09), (.02, .115), (.13, .06), (.1, -.09), (-.03, -.11), (-.13, -.05)]; hp = lambda u, v: poly(u, v, HP_) - .012
back_patch('back1', -.17, -.25, hp, '#59c7e8'); sew('bs1', -.17, -.25, HP_, '#ffffff', -1); back_patch('back2', .2, .15, hp, P); sew('bs2', .2, .15, HP_, Y, -1)
heart = lambda u, v: su(np.min([np.hypot(u - s * .052, v - .03) - .062 for s in (-1, 1)], 0), poly(u, v, [(-.104, .008), (0, .05), (.104, .008), (0, -.118)]) , .02)
patch('heart', -.215, -.31, heart, PK, .024)
# a button for an eye, sewn on with a cross
bx, bz = .215, .245; by = front(solid, bx, bz); t = unit(grad(solid, V(bx, by, bz)[None])[0]); Bc = V(bx, by, bz) + t * .03; bu, be, bf = frame(t)
def button(p):
    q = p - Bc; h, x, y = q @ bu, q @ be, q @ bf; r = np.hypot(x, y); d = -su(-(r - .155), -(np.abs(h) - .03), .02); d = su(d, np.sqrt((r - .13) ** 2 + (h - .03) ** 2) - .024, .012)
    for sx in (-1, 1):
        for sy in (-1, 1): d = ss(d, np.hypot(x - sx * .038, y - sy * .038) - .015, .008)
    return d
build('button', button, Bc - .2, Bc + .2, .013, lambda p, n: mix(flat('#7a3fd0')(p, n), rgb('#4d2196'), step(.085, .1, np.hypot((p - Bc) @ be, (p - Bc) @ bf)) * step(.13, .115, np.hypot((p - Bc) @ be, (p - Bc) @ bf)) * .8), ('toy', .22))
xs = [(Bc + bu * .042 + be * (.048 * a) + bf * (.048 * b), Bc + bu * .042 - be * (.048 * a) - bf * (.048 * b)) for a, b in ((1, 1), (1, -1))]; build('cross', lambda p: np.min([cone(p, a, b, .0165, .0165) for a, b in xs], 0), Bc - .13, Bc + .13, .011, flat(Y), ('toy', .5))
# nose, smile and seams
nz = front(full, 0, .16); build('nose', lambda p: smin([ell(p, (0, nz + .012, .165), (.058, .04, .036)), ell(p, (0, nz + .012, .145), (.026, .03, .03))], .02), (-.12, nz - .08, .06), (.12, nz + .1, .25), .012, flat('#3a2430'), ('teeth', .25))
build('smile', lambda p: np.minimum(line(full, [(0, .125), (0, .09)], .0115)(p), np.minimum(line(full, [(0, .09), (-.035, .062), (-.08, .066), (-.105, .092)], .0115)(p), line(full, [(0, .09), (.035, .062), (.08, .066), (.105, .092)], .0115)(p))), (-.2, .3, 0), (.2, .7, .2), .011, flat('#3a2430'), ('toy', .5))
stitches(solid, [(-.02, -.06), (.02, -.2), (-.04, -.34), (-.13, -.5)], 6, .042, .0115, '#7a5a5a')
stitches(solid, [(.05, .43), (.1, .5), (.12, .56)], 2, .04, .012, P2, 'stitch2'); stitches(solid, [(-.06, .5), (-.14, .46), (-.24, .45)], 3, .034, .011, '#7a5a5a', 'stitch3')
# arms and legs in other colours, sewn on with a torn edge
jag = lambda p, z, k=7: p[..., 2] - z - .03 * np.abs(((np.arctan2(p[..., 0], p[..., 1]) / (2 * math.pi) * k) % 1) * 2 - 1)
for s, nm in ((1, 'armR'), (-1, 'armL')):
    arm(nm, s, lambda p, n: mix(flat(P)(p, n), rgb(P2), step(-.15, -.5, p[:, 2]) * .5), .125, rough=.95, mat='felt')
    build('cuff', lambda p: -smin([-(cone(p, (0, 0, .06), (0, 0, -.1), .15, .14)), -(-.07 - .028 * np.abs(((np.arctan2(p[..., 0], p[..., 1]) / (2 * math.pi) * 9) % 1) * 2 - 1) - p[..., 2])], .01) * .85, (-.2, -.2, -.16), (.2, .2, .24), .017, lambda p, n: mix(flat(P)(p, n), rgb('#a874ea'), .5 * np.ones(len(p))), FELT, nm)
    B = [((math.sin(a) * .15, math.cos(a) * .15, -.035), (math.sin(a) * .137, math.cos(a) * .137, -.115)) for a in np.arange(9) * 2 * math.pi / 9]; build('sew', lambda p: np.min([cone(p, a, b, .0095, .0095) for a, b in B], 0), (-.18, -.18, -.15), (.18, .18, .0), .011, flat(Y if s > 0 else '#ffffff'), ('toy', .6), nm)
def leg(s, g):
    build(g, lambda p: flatfoot(smin([cone(p, (0, 0, .12), (0, 0, -.33), .2, .165), ell(p, (0, .08, -.385), (.185, .22, .1))], .06), p, k=.02) + .012 * np.exp(-((p[..., 2] + .16) / .012) ** 2), *LB, .026, lambda p, n: mix(flat(P)(p, n), rgb(P2), step(-.1, -.45, p[:, 2]) * .6), FELT, g, paint=[(lambda p: -(p[:, 2] + .16), lambda p, n: mix(flat(C)(p, n), rgb(C2), step(.05, -.16, p[:, 2]) * .8))] if s > 0 else ())
    if s > 0: B = [((math.sin(a) * .193, math.cos(a) * .193, -.12), (math.sin(a) * .188, math.cos(a) * .188, -.2)) for a in np.arange(11) * 2 * math.pi / 11]; build(g + 's', lambda p: np.min([cone(p, a, b, .0095, .0095) for a, b in B], 0), (-.22, -.22, -.24), (.22, .22, -.08), .011, flat(INK), ('toy', .6), g)
legs(leg)
build('stub', lambda p: ball(p, (0, 0, .06), .13), (-.18, -.18, -.12), (.18, .18, .24), .018, lambda p, n: mix(flat(P)(p, n), rgb(P2), step(.3, -.8, n[:, 2]) * .5), FELT, 'top0')
finish('patch', [eye(solid, -.205, .245, .085, dot=True, out=.45)], [tops_at((0, -.5, -.36), (0, -1, .2), .2, 120)], armat=(.55, -.12), warm='#6a3050', wide=.5, pic=(.13, 1.03))
