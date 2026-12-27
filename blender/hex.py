import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
# the witch: a floppy hat with a spider on it, wild hair, a nose with a wart, and green slime in a bottle
K, K2, H, H2, D, D2, O, O2, GOLD = '#6fd3c0', '#3da79c', '#3c2f66', '#231a44', '#4a3380', '#2b1d55', '#ff8a24', '#e25212', '#ffc83a'
rho = lambda p: np.hypot(p[..., 0], p[..., 1]); ang = lambda p: np.arctan2(p[..., 0], p[..., 1])
solid = lambda p: su(ell(p, (0, 0, -.25), (.55, .51, .45)), ell(p, (0, .01, .2), (.47, .45, .42)), .18)
m = Mouth(solid, -.115, .19, .08, 1.25, x=.0)
ny = front(solid, 0, .12); NQ = [(0, ny - .06, .185), (0, ny + .07, .185), (0, ny + .165, .145), (0, ny + .195, .085)]
nose = lambda p: su(tube(p, NQ, .085, .046), ball(p, (0, ny + .05, .16), .088), .05)
wart = lambda p: ball(p, (.05, ny + .14, .2), .031)
E = [(-.2, .23, .165), (.2, .23, .165)]; ck = [on(solid, s * .33, .015) for s in (-1, 1)]
def body(p): return su(m.carve(su(su(solid(p), nose(p), .045), ell(p, (0, front(solid, 0, -.23) - .03, -.235), (.1, .09, .06)), .06), p), wart(p), .014)
def col(p, n):
    c = mix(flat(K)(p, n), rgb(K2), step(.05, -.6, p[:, 2]) * .6); c = mix(c, rgb('#b4f5df'), step(ny + .06, ny + .22, p[:, 1]) * .7)
    for q in ck: c = mix(c, rgb('#ff8fa8'), (1 - step(.02, .1, ln((p - q) * V(1, 1, 1.3)))) * .7)
    for x, z, r in E: c = mix(c, rgb('#b45fe0'), (1 - step(r * 1.05, r * 1.32, ln((p - on(solid, x, z + .03)) * V(1, 1, 1)))) * step(z - .03, z + .06, p[:, 2]) * .85) # eye shadow
    return c
build('body', body, (-.7, -.7, -.8), (.7, .9, .72), .029, col, SKIN, shut=m.shut, paint=[(lambda p: wart(p) - .002, '#f27aa6'), m.paint()])
m.fit(ups=[(-.125, .065, .036)], downs=[(.085, .07, .034)], tongue=True)
# the dress
neck = lambda p: -.255 + .27 * step(.12, .5, np.abs(p[..., 0])) + .14 * step(.1, -.3, p[..., 1]); hem = lambda p: -.56 - .035 * np.abs(np.cos(ang(p) * 5.5))
flare = lambda p: .03 + .085 * step(-.34, -.6, p[..., 2]) * (1 + .22 * np.cos(ang(p) * 11))
def dress(p): d = solid(p * V(1, 1, 1)) - flare(p); return -smin([-d, d + .16, -(p[..., 2] - neck(p)), -(hem(p) - p[..., 2])], .016) * .8
build('dress', dress, (-.85, -.8, -.8), (.85, .85, .15), .026, lambda p, n: mix(flat(D)(p, n), rgb(D2), step(-.25, -.68, p[:, 2]) * .8), ('skin', .5), paint=[(lambda p: p[:, 2] - hem(p) - .042, O)])
BZ = -.4; sh = lambda p: solid(p) - flare(p)
build('belt', lambda p: rbox(np.stack([sh(p) * .9 - .008, p[..., 2] - BZ, 0 * p[..., 0]], -1), (0, 0, 0), (.022, .042, 1), .018), (-.75, -.7, -.52), (.75, .75, -.32), .018, flat('#2a1b38'), TOY)
def buckle(x, z, w, h, t, solid_, up): return lambda p: np.where(p[..., 1] > 0, np.maximum(np.maximum(np.abs(p[..., 0] - x) - w, np.abs(p[..., 2] - z) - h), -np.maximum(np.abs(p[..., 0] - x) - w + t, np.abs(p[..., 2] - z) - h + t)), .3)
by = front(sh, 0, BZ)
def buck(p): q = p - V(0, by + .025, BZ); d = np.maximum(np.abs(q[..., 0]) - .078, np.abs(q[..., 2]) - .066); return np.sqrt(np.maximum(np.abs(d) - .006, 0) ** 2 + np.maximum(np.abs(q[..., 1] + .5 * q[..., 0] ** 2) - .006, 0) ** 2) - .013
build('buckle', buck, (-.13, by - .08, BZ - .12), (.13, by + .1, BZ + .12), .012, flat(GOLD), ('toy', .2))
# a round bottle of green slime on the belt
fx, fz = .335, -.515; fy = front(sh, fx, -.5) + .055; F = V(fx, fy, fz)
build('potion', lambda p: -su(-ball(p, F, .098), -(p[..., 2] - F[2] - .03 - .012 * np.cos(p[..., 0] * 40)), .01), F - .16, F + .16, .015, flat('#8fe81f'), ('skin', .1))
build('fizz', lambda p: np.min([ball(p, F + V(*q), r) for q, r in (((-.035, .035, .045), .02), ((.03, .05, .04), .015), ((.005, .03, .075), .013))], 0), F - .1, F + .13, .011, flat('#d8ff70'), ('skin', .1))
build('flask', lambda p: su(ball(p, F, .118), cone(p, F + V(0, 0, .08), F + V(0, 0, .155), .045, .04), .03), F - .17, F + .24, .018, flat('#d6f6ff'), ('glass', .05, 0, .22))
build('cork', lambda p: np.minimum(cone(p, F + V(0, 0, .165), F + V(0, 0, .2), .038, .044), ring(p, F + V(0, 0, .135), .046, .013)), F + V(-.1, -.1, .08), F + V(.1, .1, .28), .013, flat('#c98a4e'), TOY, paint=[(lambda p: p[:, 2] - F[2] - .15, GOLD)])
# hair: fat wavy locks that end in a curl
def locks(L): # (points, thickness)
    Q = [(spline(p, 16), r) for p, r in L]; size = lambda r, t: r * (1.12 * (1 - t) ** .6 * min(1, .75 + t) + .1)
    def f(p):
        d = None
        for c, r in Q:
            n = len(c) - 1; e = np.min([cone(p, c[i], c[i + 1], size(r, i / n), size(r, (i + 1) / n)) for i in range(n)], 0); d = e if d is None else su(d, e, .018)
        return d * .9
    return f
hair = lambda k=0: lambda p, n: mix(flat(O)(p, n), rgb(O2), step(.5, -.9, n[:, 2]) * .75)
BACK = []
for i, a in enumerate(np.linspace(math.radians(95), math.radians(265), 11)):
    x, y = math.sin(a), math.cos(a); L = .06 * (i % 2); w = .05 * (1 if i % 2 else -1); BACK.append(([(x * .33, y * .3, .27), (x * .49, y * .47, .11), (x * .55 + w, y * .53, -.03), (x * .58 - w, y * .57, -.2 - L), (x * .7 - w * .4, y * .7, -.32 - L), (x * .8 + w, y * .8, -.28 - L)], .135))
build('hair', locks(BACK), (-.95, -.95, -.5), (.95, .3, .65), .026, hair(), ('skin', .36))
build('fringe', locks([([(-.1, .2, .58), (-.17, .42, .5), (-.3, .43, .42), (-.36, .4, .47)], .078), ([(.02, .2, .6), (.05, .46, .51), (-.04, .52, .43), (-.1, .5, .47)], .075), ([(.16, .2, .58), (.25, .41, .49), (.36, .36, .41), (.41, .33, .46)], .075)]), (-.55, .05, .3), (.55, .7, .75), .02, hair(), ('skin', .36))
for i, s in enumerate((-1, 1)): # bunches at the sides; here z runs outwards
    B = [([(0, 0, -.08), (s * .06, .06, .1), (s * .2, .08, .17), (s * .33, .1, .13), (s * .42, .1, .22)], .12), ([(0, 0, -.08), (-s * .02, .08, .13), (s * .06, .11, .27), (s * .2, .1, .3), (s * .27, .1, .4)], .125), ([(0, -.05, -.08), (-s * .1, -.02, .12), (-s * .1, .0, .28), (s * .02, .02, .4), (s * .04, .04, .5)], .12)]
    build('bunch', locks(B), (-.55, -.25, -.2), (.55, .3, .62), .024, hair(), ('skin', .36), top(i + 1))
# the hat: a wide wavy brim, a bent top with creases, a ribbon with a buckle, a patch and a spider
HP = [(0, 0, -.06), (0, 0, .16), (.02, -.01, .34), (.1, -.03, .5), (.25, -.05, .6), (.4, -.05, .56)]; HC = np.array(spline(HP, 10)); HN = len(HC) - 1
def hatd(p):
    d = np.full(p.shape[:-1], 9.); T = np.zeros(d.shape)
    for i in range(HN):
        a, b = HC[i], HC[i + 1]; ab = b - a; h = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); t = (i + h) / HN; r = .4 * (1 - t) ** .95 + .035 - .016 * sum(np.exp(-((t - q) / .018) ** 2) for q in (.5, .6, .72, .82)); e = ln(p - a - h[..., None] * ab) - r; k = e < d; d = np.where(k, e, d); T = np.where(k, t, T)
    return d, T
wavez = lambda p: .045 * np.cos(ang(p) * 2 + .5) * step(.3, .66, rho(p)) + .03 * np.cos(ang(p) * 5) * step(.4, .66, rho(p)) - .03
def hat(p):
    brim = np.sqrt(np.maximum(rho(p) - .64, 0) ** 2 + (p[..., 2] - wavez(p)) ** 2) - .03 - .012 * step(.58, .66, rho(p)); return su(np.maximum(hatd(p)[0], -.05 - p[..., 2]), brim, .05) * .8
band = lambda p: np.abs(p[..., 2] - .075) - .045
build('hat', hat, (-.75, -.75, -.18), (.75, .75, .75), .026, lambda p, n: mix(flat(H)(p, n), rgb(H2), step(.3, -.8, n[:, 2]) * .8), ('skin', .5), 'top0')
build('ribbon', lambda p: np.maximum(hatd(p)[0] - .016, band(p)) * .9, (-.5, -.5, .0), (.5, .5, .16), .018, flat(O), ('skin', .4), 'top0')
hy = toward(lambda p: hatd(p)[0], (0, 0, .075), (0, 1, 0))[1]
def hbuck(p): q = p - V(-.0, hy + .02, .078); d = np.maximum(np.abs(q[..., 0]) - .082, np.abs(q[..., 2]) - .068); return np.sqrt(np.maximum(np.abs(d) - .007, 0) ** 2 + np.maximum(np.abs(q[..., 1] + 1.1 * q[..., 0] ** 2 + .3 * q[..., 2]) - .007, 0) ** 2) - .014
build('hbuckle', hbuck, (-.14, hy - .1, -.04), (.14, hy + .1, .2), .012, flat(GOLD), ('toy', .2), 'top0')
hs = lambda p: hatd(p)[0]; pc = (.155, .245)
build('patch', pillow(hs, *pc, lambda u, v: poly(u * .97 + v * .25, v * .97 - u * .25, [(-.055, -.05), (.05, -.055), (.055, .045), (-.045, .055)]) - .01, .006, .3, .03), (.03, .05, .1), (.3, .45, .4), .013, flat('#8fe02a'), ('skin', .6), 'top0')
# a spider on a thread from the tip
tip = HC[-1] + V(.02, 0, 0); sp = tip + V(.02, .02, -.27)
build('thread', lambda p: cone(p, tip, sp, .0065, .0065), sp - V(.05, .05, .02), tip + V(.05, .05, .02), .009, flat('#ffffff'), TOY, 'top0')
LEG = [tuple(sp + V(*o) for o in ((s * .03, 0, 0), (s * .085, .03 * k, .045 - .012 * abs(k)), (s * .115, .045 * k, -.035))) for s in (-1, 1) for k in (-1, .2, 1.3)]
build('spider', lambda p: np.minimum(su(ball(p, sp, .058), ball(p, sp + V(0, .035, -.02), .036), .02), np.min([np.minimum(cone(p, a, b, .009, .009), cone(p, b, c, .009, .006)) for a, b, c in LEG], 0)), sp - .15, sp + .15, .012, flat('#2b1d3f'), ('skin', .4), 'top0')
build('spidereyes', lambda p: np.min([ball(p, sp + V(s * .024, .056, .008), .021) for s in (-1, 1)], 0), sp - .09, sp + .1, .009, flat('#ffffff'), ('teeth', .25), 'top0', paint=[(lambda p: np.min([ball(p, sp + V(s * .021, .078, .007), .0105) for s in (-1, 1)], 0), '#23102b')])
# a broom across the back
b0, b1 = V(.62, -.66, .42), V(-.42, -.72, -.36); bd = unit(b1 - b0)
build('stick', lambda p: tube(p, [b0, b0 * .6 + b1 * .4 + V(0, -.02, .02), b1], .032, .032), (-.6, -.85, -.5), (.75, -.5, .55), .018, lambda p, n: flat('#b06a3a')(p, n), TOY)
def bristle(p):
    q = p - b1; t = q @ bd; e = unit(np.cross(bd, (0, 1, 0))); f = np.cross(bd, e); u, w = q @ e, q @ f; a = np.arctan2(u, w); r = np.hypot(u, w); R = .05 + .1 * step(-.02, .2, t) - .03 * step(.2, .42, t); return -smin([-(r - R + .012 * np.abs(np.cos(a * 7))), t + .03, -(t - .34 - .035 * np.cos(a * 7))], .02) * .8
bc = b1 + bd * .17; build('bristles', bristle, bc - .34, bc + .34, .02, lambda p, n: mix(flat('#ffd27a')(p, n), rgb('#d9903a'), step(.2, .9, np.abs(np.cos(np.arctan2((p - b1) @ unit(np.cross(bd, (0, 1, 0))), (p - b1) @ np.cross(bd, unit(np.cross(bd, (0, 1, 0))))) * 7)) ** 3) * .7), SKIN, paint=[(lambda p: np.abs((p - b1) @ bd - .05) - .028, '#f0385f')])
# sleeves that open wide, and painted nails
for s, nm in ((1, 'armR'), (-1, 'armL')):
    arm(nm, s, flat(K), .095, paint=[(lambda p: np.min([ball(p, k + u * (L + .035) + V(0, .03, 0), .044) for k, u, _, L, a, b in digits(s)], 0), '#c04be8')])
    cut_ = lambda p: -.235 - .016 * np.cos(ang(p) * 6); build('sleeve', lambda p: -smin([-(cone(p, (0, 0, .03), (0, 0, -.27), .12, .185)), -(cut_(p) - p[..., 2]), (cone(p, (0, 0, .0), (0, 0, -.3), .06, .175))], .012) * .85, (-.28, -.28, -.35), (.28, .28, .2), .022, lambda p, n: mix(flat(D)(p, n), rgb(D2), step(.05, -.22, p[:, 2]) * .7), ('skin', .5), nm, paint=[(lambda p: p[:, 2] - cut_(p) - .035, O)])
def leg(s, g): # striped stockings in shoes that curl up at the toes
    build(g, lambda p: cone(p, (0, 0, .1), (0, 0, -.36), .165, .125), *LB, .026, flat('#fff3e2'), SKIN, g, paint=[(lambda p: np.min([np.abs(p[:, 2] + z) - .032 for z in (-.03, .1, .23, .36)], 0), O)])
    T = [(0, .05, -.4), (s * .01, .2, -.4), (s * .015, .33, -.36), (s * .015, .39, -.25), (s * .01, .33, -.19)]
    shoe = lambda p: flatfoot(smin([cone(p, (0, 0, -.385), (0, 0, -.41), .14, .16), tube(p, T, .135, .035)], .04), p, k=.02)
    build(g + 's', shoe, (-.36, -.36, -.52), (.36, .55, .1), .022, flat('#3a2c60'), ('toy', .22), g, paint=[(lambda p: p[:, 2] + .428, '#1f1638')])
    def b(p): q = p - V(0, .175, -.29); q = np.stack([q[..., 0], q[..., 1] * .8 + q[..., 2] * .6, q[..., 2] * .8 - q[..., 1] * .6], -1); d = np.maximum(np.abs(q[..., 0]) - .05, np.abs(q[..., 2]) - .042); return np.sqrt(np.maximum(np.abs(d) - .005, 0) ** 2 + np.maximum(np.abs(q[..., 1] + 2 * q[..., 0] ** 2) - .012, 0) ** 2) - .01
    build(g + 'b', b, (-.12, .05, -.4), (.12, .32, -.16), .011, flat(GOLD), ('toy', .2), g)
legs(leg)
finish('hex', [eye(solid, x, z, r, open=.62, out=.55, tilt=-.0) for x, z, r in E], [tops_at((0, -.03, .5), (.08, -.24, 1), .3, 210, .3)] + [tops_at((s * .4, -.06, .3), (s, -.1, -.35), .4, 45) for s in (-1, 1)], lid='#b45fe0', armat=(.51, -.13), warm='#2a2a6a', wide=.8, pic=(.26, 1.14))
