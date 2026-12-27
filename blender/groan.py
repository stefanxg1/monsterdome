import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
# the zombie: an office worker with an open skull, a fork in the brain and one hand down to the bone
G, G2, S, S2, BONE, INK = '#a9cc8c', '#74a068', '#dfe6fb', '#a9b4dd', '#fff3d6', '#43533f'
rho = lambda p: np.hypot(p[..., 0], p[..., 1]); ang = lambda p: np.arctan2(p[..., 0], p[..., 1])
tri = lambda t: np.abs((t % 1) * 2 - 1)
solid = lambda p: su(ell(p, (0, 0, -.24), (.55, .51, .45)), rbox(p, (0, 0, .2), (.47, .44, .44), .3), .16)
lidz = lambda p: p[..., 2] - .455 - .1 * p[..., 0] # the skull is cut open, a little askew
m = Mouth(solid, -.045, .2, .085, -.35, x=.02)
E = [(-.205, .205, .2), (.215, .185, .14)]
sock = [(on(solid, x, z), r) for x, z, r in E]
bz, bx = -.42, -.3; by = front(solid, bx, bz); hole = lambda p: ell(p, (bx, by, bz), (.125, .13, .125)) # ribs show here
def body(p): return ss(m.carve(-su(-su(solid(p), smin([ell(p, (x, front(solid, x, z) - .05, z + r * .8), (r * 1.05, .1, .06)) for x, z, r in E], .05), .07), -lidz(p), .035), p), hole(p), .02)
def col(p, n):
    c = mix(flat(G)(p, n), rgb(G2), step(.0, -.7, p[:, 2]) * .7)
    for q, r in sock: c = mix(c, rgb('#8a7fae'), (1 - step(r * .95, r * 1.55, ln(p - q))) * .75) # tired rings round the eyes
    return c
build('body', body, (-.75, -.7, -.8), (.75, .75, .7), .03, col, SKIN, shut=m.shut, paint=[(spots(solid, [((-.8, -.3, .4), .08), ((.5, -.8, .35), .1), ((-.2, -.9, .2), .07), ((.85, .1, .12), .055), ((.62, .62, -.08), .04)]), '#8bb574'), (lambda p: np.maximum(-(lidz(p) + .055 + .03 * tri(ang(p) * 7 / 6.283)), .3 - rho(p)), BONE), (lambda p: np.maximum(hole(p) - .012, solid(p) + .008), '#5a1740'), m.paint()])
m.fit(ups=[(-.125, .07, .036), (.045, .05, .032)], downs=[(.11, .1, .042), (-.05, .055, .032)], tongue=True)
rib = lambda p: np.min([tube(p, [(bx - .15, by - .19, bz + z + .03), (bx - .03, by - .07, bz + z), (bx + .14, by - .035, bz + z - .025)], .021) for z in (.055, -.015, -.085)], 0)
build('ribs', rib, (-.55, .1, -.62), (-.1, .7, -.24), .016, flat(BONE), ('teeth', .25))
def stitches(solid, pts, n=5, L=.045, r=.011, name='stitch'): # a scar with little crossbars
    c = spline(pts, 12); q = [V(x, front(solid, x, z) + .003, z) for x, z in c]; B = []
    for t in np.linspace(.08, .92, n): i = int(t * (len(q) - 2)); d = q[i + 1] - q[i]; d /= np.linalg.norm(d); a = V(-d[2], 0, d[0]) * L; o = q[i] + a; e = q[i] - a; B.append(((o[0], front(solid, o[0], o[2]) + .004, o[2]), (e[0], front(solid, e[0], e[2]) + .004, e[2])))
    lo, hi = np.min(q, 0) - .09, np.max(q, 0) + .09; build(name, lambda p: np.min([tube(p, q[::4], r)] + [cone(p, a, b, r * 1.15, r * 1.15) for a, b in B], 0), lo, hi, .014, flat(INK), TOY)
stitches(solid, [(.05, .4), (.14, .375), (.235, .385), (.32, .36)], 4, .034)
stitches(solid, [(.36, .04), (.345, -.03), (.35, -.1), (.33, -.16)], 4, .038)
# slime dribbling from the corner of the mouth
dx = -.15; dz = m.mid(dx) - .05; dq = [(dx, front(solid, dx, dz) - .02, dz + .03), (dx - .004, front(solid, dx, dz - .05) + .006, dz - .05), (dx - .006, front(solid, dx, dz - .11) + .012, dz - .115)]
build('drool', lambda p: su(tube(p, dq, .026, .009), ball(p, dq[-1], .03), .025), (dx - .1, .2, dz - .2), (dx + .1, .8, dz + .1), .014, flat('#8fe02a'), ('skin', .1), shut=m.shut)
# the shirt, torn at the hem
neck = lambda p: -.235 + .25 * np.maximum(step(.1, .5, np.abs(p[..., 0])), step(.1, -.25, p[..., 1])); hem = lambda p: -.515 - .05 * tri(ang(p) * 11 / 6.283) - .035 * np.cos(ang(p) * 3 + 1)
rip = lambda p: ell(p, (bx, by, bz), (.165, .3, .155)) - .016 * np.cos(np.arctan2(p[..., 0] - bx, p[..., 2] - bz) * 7)
fold = lambda p: .008 * np.cos(ang(p) * 9 + 2 * np.sin(p[..., 2] * 9)) * step(-.25, -.5, p[..., 2])
def shirt(p): d = solid(p) - .03 - fold(p); return -smin([-d, d + .045, -(p[..., 2] - neck(p)), -(hem(p) - p[..., 2]), rip(p)], .014) * .85
build('shirt', shirt, (-.75, -.7, -.75), (.75, .75, .15), .024, lambda p, n: mix(flat(S)(p, n), rgb(S2), step(-.2, -.62, p[:, 2]) * .75), ('skin', .6), paint=[(lambda p: np.abs(p[:, 0]) - .006 + 9 * np.maximum(.2 - p[:, 1], 0), S2)])
sh = lambda p: solid(p) - .03
for s in (-1, 1): build('collar', pillow(sh, 0, 0, lambda u, v: poly(u, v, [(s * .012, -.285), (s * .215, -.165), (s * .245, -.245), (s * .12, -.36)][::int(s)]) - .012, .016, .4, .04), (-.32, .2, -.42), (.32, .75, .0), .016, flat('#f4f7ff'), ('skin', .6))
TIE = [(-.036, -.275), (.036, -.275), (.066, -.36), (.105, -.53), (.03, -.62), (-.035, -.545), (-.03, -.36)]
bite = lambda u, v: np.min([np.hypot(u - x, v - z) - r for x, z, r in ((.115, -.47, .04), (.1, -.525, .036), (.13, -.42, .032))], 0) # somebody was hungry
knot = lambda u, v: poly(u, v, [(-.06, -.225), (.06, -.225), (.036, -.3), (-.036, -.3)]) - .012
build('tie', pillow(sh, 0, 0, lambda u, v: np.maximum(poly(u, v, TIE) - .014, -bite(u, v)), .03, .5, .045), (-.15, .2, -.72), (.2, .75, -.2), .015, lambda p, n: mix(flat('#f0385f')(p, n), rgb('#b81f4a'), step(-.4, -.62, p[:, 2]) * .6), TOY, paint=[(lambda p: np.min([np.abs(p[:, 2] + z + .35 * p[:, 0]) - .012 for z in (.38, .46, .54)], 0), '#ffc83a')])
build('knot', pillow(sh, 0, 0, knot, .04, .6, .05), (-.12, .2, -.36), (.12, .75, -.17), .015, flat('#d92c55'), TOY)
# the brain, with a fork in it; it wobbles on its own spring
def folds(p): # fat worms that wind about: 0 in a groove, 1 on top
    x, y, z = p[..., 0] * 15 + 2 * np.sign(p[..., 0]), p[..., 1] * 15, p[..., 2] * 15; return np.clip(np.abs(np.sin(x) * np.cos(y) + np.sin(y) * np.cos(z) + np.sin(z) * np.cos(x)) / .75, 0, 1)
gap = lambda p: np.exp(-(p[..., 0] / .03) ** 2)
def brain(p): return (ell(p, (0, 0, .02), (.375, .36, .265)) - .036 * folds(p) ** .6 + .05 * gap(p)) * .55
build('brain', brain, (-.48, -.46, -.3), (.48, .46, .38), .022, lambda p, n: mix(flat('#ff9db4')(p, n), rgb('#d9487c'), np.clip(step(.5, .05, folds(p)) + gap(p), 0, 1) * .8), ('skin', .26), 'top0')
FO, FA = V(.13, .07, .2), unit((.42, .02, 1)); FX = unit(np.cross((0, 1, 0), FA)); FN = np.cross(FA, FX)
def fork(p):
    q = p - FO; u, w, t = q @ FX, q @ FN, q @ FA; w = w - .05 * step(.02, .2, t) * (1 - step(.2, .34, t)); q = np.stack([u, w, t], -1)
    prong = np.min([cone(q, (x, 0, -.08), (x, 0, .13), .012, .017) for x in (-.066, -.022, .022, .066)], 0)
    return smin([prong, rbox(q, (0, 0, .165), (.084, .017, .05), .017), cone(q, (0, 0, .2), (0, 0, .3), .03, .019), cone(q, (0, 0, .3), (0, 0, .5), .02, .034)], .02) * .85
build('fork', fork, (-.05, -.12, .05), (.55, .25, .78), .014, lambda p, n: mix(flat('#eef2fb')(p, n), rgb('#aab4cf'), step(.3, -.8, n[:, 2])), ('toy', .18), 'top0')
# one arm still has its skin; the other hand is only bone
RAG = lambda p: -.115 - .035 * tri(ang(p) * 7 / 6.283)
for s, nm in ((1, 'armR'), (-1, 'armL')):
    bony = s > 0; rag = lambda p: p[:, 2] + .275 + .03 * tri(ang(p) * 5 / 6.283)
    arm(nm, s, lambda p, n: mix(flat(G)(p, n), rgb(G2), step(-.2, -.5, p[:, 2]) * .5), .1, paint=[(rag, BONE)] if bony else [(lambda p: np.min([ball(p, k + u * (L + .035), .042) for k, u, _, L, a, b in digits(s)], 0), '#7f8f5c')])
    build('sleeve', lambda p: -smin([-(cone(p, (0, 0, .02), (0, 0, -.2), .135, .15)), -(RAG(p) - p[..., 2])], .014) * .9, (-.22, -.22, -.3), (.22, .22, .2), .022, lambda p, n: mix(flat(S)(p, n), rgb(S2), step(.0, -.16, p[:, 2]) * .7), ('skin', .6), nm)
def leg(s, g): # torn trousers; one shoe is missing
    cuff = lambda p: -.2 - .06 * tri(ang(p) * 6 / 6.283 + .2 * s)
    build(g + 't', lambda p: -smin([-cone(p, (0, 0, .1), (0, 0, -.28), .205, .195), -(cuff(p) - p[..., 2])], .014) * .9, *LB, .025, lambda p, n: mix(flat('#5b668f')(p, n), rgb('#3f486e'), step(.05, -.25, p[:, 2])), ('skin', .6), g)
    build(g, lambda p: cone(p, (0, 0, -.05), (0, 0, -.38), .13, .115), *LB, .026, lambda p, n: mix(flat(G)(p, n), rgb(G2), step(-.2, -.4, p[:, 2]) * .6), SKIN, g)
    if s > 0:
        shoe = lambda p: flatfoot(smin([cone(p, (0, 0, -.33), (0, 0, -.4), .15, .165), ell(p, (0, .13, -.385), (.165, .2, .1))], .05), p, k=.02)
        build(g + 's', shoe, *LB, .023, flat('#6b4433'), ('toy', .28), g, paint=[(lambda p: p[:, 2] + .425, '#2f2030'), (lambda p: np.min([cone(p, (-.05 * k, .09 + y, -.275 - y * .35), (.05 * k, .125 + y, -.29 - y * .35), .013, .013) for y, k in ((0, 1), (0, -1), (.05, 1), (.05, -1))], 0) - .003, '#f4e6d0')])
    else: build(g + 'f', lambda p: flatfoot(smin([ell(p, (0, .04, -.385), (.165, .2, .095))] + [ball(p, (x, .22 - abs(x) * .35, -.395), .07) for x in (-.11, 0, .11)], .018), p), *LB, .024, lambda p, n: mix(flat(G)(p, n), rgb(G2), step(-.3, -.47, p[:, 2]) * .6), SKIN, g, paint=[(lambda p: np.min([ell(p, (x, .275 - abs(x) * .35, -.375), (.034, .035, .028)) for x in (-.11, 0, .11)], 0), '#e9e0a8')])
legs(leg)
finish('groan', [eye(solid, *E[0], open=1.15, out=.6), eye(solid, *E[1], open=.25, out=.6, tilt=-.15)], [tops_at((0, 0, .46), (.05, 0, 1), .3, 95, carry=True)], lid='#86ab78', armat=(.52, -.13), warm='#3a4a5a', wide=.5, pic=(.24, 1.06))
