import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
# the dragon: hot inside. The lava shows through the cracks, on its head and at the end of its tail
R, R2, R3, C, D, O = '#ef4a34', '#b81f22', '#ff7a55', '#ffe3a8', '#7a1420', '#ff9a26'; LAVA = ('lava', .5)
solid = lambda p: smin([ell(p, (0, 0, -.24), (.53, .5, .46)), ell(p, (0, .02, .22), (.45, .43, .37)), ell(p, (0, .32, .06), (.33, .3, .19))], .13)
m = Mouth(solid, .0, .235, .115, .85, tuck=.38)
nos = [on(solid, s * .1, .165) for s in (-1, 1)]
bel = lambda p: (np.sqrt((p[..., 0] / .345) ** 2 + ((p[..., 2] + .43) / .285) ** 2) - 1) * .27
fold = lambda p: .013 * sum(np.exp(-((p[..., 2] - z - .25 * p[..., 0] ** 2) / .013) ** 2) for z in (-.29, -.38, -.47, -.56)) * step(.0, -.03, bel(p)) * step(.1, .2, p[..., 1])
def body(p):
    d = su(solid(p), np.min([ell(p, (s * .1, .5, .14), (.075, .08, .06)) for s in (-1, 1)], 0), .05); d = m.carve(d + fold(p), p)
    for q in nos: d = ss(d, ell(p, q + V(0, .03, .0), (.024, .06, .024)), .02)
    return d
# cracks where the lava shines through, on the sides and the back
rng = np.random.default_rng(4); CK = []
def crackle(z0, a0, k, L=5):
    a, z = a0, z0; q = [(a, z)]
    for i in range(L): a += k * rng.uniform(.1, .2); z += rng.uniform(-.17, .17); q.append((a, z))
    return q
for s in (-1, 1):
    for z0, a0, L in ((.1, 1.25, 5), (-.5, 1.15, 5), (-.95, 1.5, 4), (.5, 1.7, 4)):
        q = crackle(z0, a0, 1, L); CK.append([(s * math.sin(a), math.cos(a), z) for a, z in q]); a, z = q[2]; CK.append([(s * math.sin(a), math.cos(a), z), (s * math.sin(a + .03), math.cos(a + .03), z - .16), (s * math.sin(a + .12), math.cos(a + .12), z - .3)])
CQ = [[toward(solid, (0, 0, -.05), d) for d in q] for q in CK]
def cracks(p): return np.min([cone(p, a, b, .017 * (1 - .6 * i / len(q)), .017 * (1 - .6 * (i + 1) / len(q))) for q in CQ for i, (a, b) in enumerate(zip(q, q[1:]))], 0)
def col(p, n):
    c = mix(flat(R)(p, n), rgb(R2), step(-.05, -.7, p[:, 2]) * .65); return mix(c, rgb(R3), step(.1, .7, n[:, 2]) * step(.0, .4, p[:, 1]) * .55)
build('body', body, (-.75, -.7, -.8), (.75, .85, .75), .027, col, SKIN, shut=m.shut, paint=[(lambda p: cracks(p) - .017, D), (lambda p: np.maximum(bel(p), .1 - p[:, 1]), lambda p, n: mix(flat(C)(p, n), rgb('#ffb568'), step(-.3, -.68, p[:, 2]))), m.paint(near='#ff5a1a', far='#7a1208')])
m.fit(ups=[(-.16, .05, .03), (.16, .05, .03)], downs=[(-.12, .045, .026), (.12, .045, .026)], tongue=True)
build('cracks', lambda p: np.maximum(cracks(p), solid(p) - .008), (-.75, -.7, -.8), (.75, .45, .6), .012, lambda p, n: mix(flat('#ff7a10')(p, n), rgb('#ffc02e'), step(.0, -.014, cracks(p))), LAVA)
# horns at the back of the head, dark red with hot tips
for s in (-1, 1):
    for q, r in (([(s * .27, -.05, .45), (s * .42, -.16, .56), (s * .55, -.3, .62), (s * .64, -.45, .62)], .12), ([(s * .38, -.08, .24), (s * .53, -.17, .28), (s * .66, -.3, .28)], .095), ([(s * .4, -.1, .05), (s * .53, -.18, .05), (s * .63, -.28, .02)], .075)):
        a = np.array(q); horn_part('horn', q, r, a.min(0) - .16, a.max(0) + .16, R, O, R2, rings=(), vox=.022)
# the crest: a flame of lava
def flame(L): return lambda p: smin([(lambda c, r: np.min([cone(p, c[i], c[i + 1], r * (1 - i / (len(c) - 1)) ** .65 + .012, r * (1 - (i + 1) / (len(c) - 1)) ** .65 + .012) for i in range(len(c) - 1)], 0))(spline(q, 7), r) for q, r in L], .035)
heat = lambda z0, z1: lambda p, n: mix(mix(flat('#ff5a10')(p, n), rgb('#ffb01c'), step(z0, z0 + (z1 - z0) * .55, p[:, 2])), rgb('#fff07a'), step(z0 + (z1 - z0) * .5, z1, p[:, 2]))
build('crest', flame([([(0, .16, -.06), (0, .19, .12), (0, .09, .27), (0, -.07, .36)], .125), ([(0, .0, -.08), (0, -.02, .14), (0, -.14, .27), (0, -.3, .3)], .125), ([(0, -.2, -.14), (0, -.25, .04), (0, -.38, .12), (0, -.5, .1)], .11)]), (-.2, -.62, -.28), (.2, .38, .46), .022, heat(-.1, .36), LAVA, 'top0')
# wings
def wing(s):
    J = V(0, .02, -.05); W = V(0, .02, .3); T = [V(s * -.0, 0, 0)]; tips = [(.6, .68), (.76, .28), (.6, -.1), (.28, -.26)] # seen from behind: out, up
    P2 = lambda o, u: V(0, u, o); root, wrist = P2(-.06, 0), P2(.27, .41); E = [P2(*q) for q in tips]
    bones = lambda p: np.min([cone(p, root, wrist, .05, .042)] + [cone(p, wrist, e, .036, .016) for e in E], 0)
    out = [(-.06, 0), (.27, .41), (.6, .68), (.6, .43), (.76, .28), (.6, .13), (.6, -.1), (.42, -.07), (.28, -.26), (.12, -.15)]
    web = lambda p: np.sqrt(np.maximum(poly(p[..., 2], p[..., 1], out), 0) ** 2 + p[..., 0] ** 2) - .013
    return bones, web
for i, s in enumerate((-1, 1)):
    bones, web = wing(s); lo, hi = (-.1, -.36, -.2), (.1, .8, .86)
    build('bones', bones, lo, hi, .017, lambda p, n: mix(flat(R)(p, n), rgb(R2), step(.1, -.8, n[:, 1]) * .5), SKIN, top(i + 1)); build('web', web, lo, hi, .017, lambda p, n: mix(flat('#ff9a2a')(p, n), rgb('#ffcf5a'), step(.0, .5, p[:, 2]) * .8), ('skin', .5), top(i + 1))
# tail with a flame at the end
TL = [(0, 0, -.14), (0, .0, .1), (0, .07, .3), (0, .22, .45), (0, .38, .5)]; tc = np.array(spline(TL, 14)); nt = len(tc) - 1; tr = lambda t: .19 * (1 - t) ** .75 + .05
build('tail', lambda p: np.min([cone(p, tc[i], tc[i + 1], tr(i / nt), tr((i + 1) / nt)) for i in range(nt)], 0), (-.3, -.3, -.38), (.3, .55, .66), .026, lambda p, n: mix(flat(R)(p, n), rgb(R2), step(.4, -.8, n[:, 1]) * .5), SKIN, 'top3')
build('blaze', flame([([(0, .33, .47), (0, .47, .5), (0, .6, .53), (0, .72, .47)], .105), ([(0, .38, .47), (.08, .5, .55), (.1, .6, .64)], .07), ([(0, .38, .47), (-.08, .48, .43), (-.12, .58, .42)], .065)]), (-.28, .15, .25), (.28, .85, .78), .02, lambda p, n: mix(mix(flat('#ff5a10')(p, n), rgb('#ffb01c'), step(.36, .52, p[:, 1])), rgb('#fff07a'), step(.52, .7, p[:, 1])), LAVA, 'top3')
sp = [tc[int(k * nt)] + unit(np.cross(tc[int(k * nt) + 1] - tc[int(k * nt)], (-1, 0, 0))) * (tr(k) - .03) for k in (.28, .5, .72)]; sd = [unit(np.cross(tc[int(k * nt) + 1] - tc[int(k * nt)], (-1, 0, 0))) for k in (.28, .5, .72)]
build('fins', lambda p: np.min([cone(p, a, a + d * .13 * k, .055 * k, .012) for a, d, k in zip(sp, sd, (1.1, .95, .8))], 0), (-.12, -.5, -.2), (.12, .8, .9), .018, flat(O), SKIN, 'top3')
for s, nm in ((1, 'armR'), (-1, 'armL')): arm(nm, s, lambda p, n: mix(flat(R)(p, n), rgb(R2), step(-.1, -.45, p[:, 2]) * .5), .112, paint=[(lambda p: np.min([ball(p, k + u * (L + .06) + V(0, .02, 0), .05) for k, u, _, L, a, b in digits(s)], 0), C)])
def leg(s, g):
    toes = [(x, .25 - abs(x) * .5) for x in (-.12, 0, .12)]
    build(g, lambda p: flatfoot(su(cone(p, (0, 0, .12), (0, 0, -.33), .2, .16), su(ell(p, (0, .06, -.385), (.185, .2, .1)), np.min([ball(p, (x, y, -.4), .074) for x, y in toes], 0), .022), .05), p, k=.02), *LB, .027, lambda p, n: mix(flat(R)(p, n), rgb(R2), step(-.05, -.45, p[:, 2]) * .55), SKIN, g)
    build(g + 'c', lambda p: np.min([cone(p, (x, y + .04, -.405), (x * 1.08, y + .105, -.435), .034, .014) for x, y in toes], 0), (-.25, .1, -.48), (.25, .42, -.33), .014, flat(C), ('teeth', .3), g)
legs(leg)
finish('ember', [eye(solid, -.2, .3, .165, open=1.05, out=.62), eye(solid, .2, .3, .165, open=.95, out=.62)], [tops_at((0, .03, .53), (0, -.1, 1), .32, 75, .7)] + [tops_at((s * .3, -.36, -.02), (s, -.45, .25), .45, 55) for s in (-1, 1)] + [tops_at((0, -.38, -.38), (0, -1, .15), .5, 50)], lid='#f8604a', armat=(.52, -.14), warm='#6a0a2a', wide=.35, pic=(.2, 1.1))
