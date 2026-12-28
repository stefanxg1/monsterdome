import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winter import *
# the master of snow, and not amused: a tall hat, arms and legs of real sticks, ice growing out of him and snowflakes that do as he says
W, W2, P, P2, P3, M, M2, B, B2, B3, O, O2, INK = '#fbfaff', '#aebbf2', '#6f2bd6', '#43149a', '#9d63f5', '#d765f7', '#a636d6', '#8b532f', '#4f2a1a', '#bb8152', '#ff8a1c', '#e2560e', '#2a2038'; SNOWY, LIGHT = ('felt', .6), ('glow', .15); ang = lambda p: np.arctan2(p[..., 0], p[..., 1]); rho = lambda p: np.hypot(p[..., 0], p[..., 1])
soft_ = lambda p: .007 * np.sin(p[..., 0] * 9 + 1) * np.sin(p[..., 1] * 8 + 2) * np.sin(p[..., 2] * 10)
solid = lambda p: su(ell(p, (0, 0, -.29), (.6, .56, .45)), ell(p, (0, .01, .36), (.47, .45, .4)), .05) + soft_(p)
m = Mouth(solid, .225, .145, .05, -1.5, x=.0)
build('body', lambda p: m.carve(solid(p), p), (-.75, -.7, -.85), (.75, .72, .85), .027, lambda p, n: mix(mix(flat(W)(p, n), rgb(W2), step(-.1, -.7, p[:, 2]) * .75), rgb('#d5dcff'), step(.0, -.9, n[:, 2]) * .4), SNOWY, shut=m.shut, paint=[m.paint()])
m.fit(ups=[(-.03, .035, .024), (.04, .035, .024)], downs=[(-.09, .08, .034), (.09, .08, .034)], tongue=False, bone='#fffaf0')
for s in (-1, 1): # eyebrows of twigs, one pulled down further than the other
    q = [on(solid, s * x, z, d) for x, z, d in (((.07, .575, .07), (.18, .635, .075), (.31, .615, .05)) if s > 0 else ((.055, .54, .08), (.18, .565, .09), (.31, .575, .055)))]
    build('brow', lambda p: smin([tube(p, q, .034, .024), cone(p, q[1], q[1] + V(s * .05, .01, .06), .02, .014)], .014) + .003 * np.cos(p[..., 0] * 90), (-.42, .1, .4), (.42, .75, .8), .014, under('#8b532f', '#4f2a1a'), ('skin', .7))
cy = front(solid, 0, .38); horn_part('carrot', [(0, cy - .06, .38), (-.03, cy + .1, .39), (-.09, cy + .23, .415), (-.18, cy + .34, .47)], .085, (-.3, cy - .18, .22), (.15, cy + .45, .6), O, '#ffb04a', O2, rings=(.3, .46, .6, .74), vox=.018, mat=('skin', .4), deep=.12)
for z, r in ((-.22, .066), (-.41, .072)): c = on(solid, -.04, z, .012); build('coal', rock(c, (r, r * .75, r), int(-z * 100), 26, .012, .1), c - .11, c + .11, .012, under('#3a2f4d', INK), ('toy', .3))
# the scarf, pinned with a splinter of magic ice
knit = plaid(P3, P2, 9, .8, .01, .1); neck = lambda p: su(ell(p, (0, 0, -.29), (.6, .56, .45)), ell(p, (0, .01, .36), (.47, .45, .4)), .1)
build('scarf', lambda p: smin([loop(neck, .055, .066, .1, .06)(p), loop(neck, -.035, .076, .12, -.05)(p)], .008), (-.8, -.75, -.24), (.8, .8, .22), .02, knit, CLOTH)
at = on(neck, .17, -.03, .11); build('knot', lambda p: ell(p, at, (.118, .08, .105)), at - .18, at + .18, .016, under(P3, P, .8), CLOTH)
tail('tail', solid, at + V(.0, .015, -.01), -.54, .13, under(P3, P, .4), 'top0', (.12, .2, -1), stripes=(P2, .155, .7), fringe=5, cuts=.07)
tail('tail', solid, at + V(.07, -.02, -.01), -.32, .1, under(P, P2, .4), 'top1', (.32, .1, -1), stripes=(P2, .155, .6), fringe=4, cuts=.06)
gem = at + V(0, .078, .0); build('pin', lambda p: np.maximum(flake((p - gem)[..., 0], (p - gem)[..., 2], .078, .0105), np.abs((p - gem)[..., 1]) - .022) * .8, gem - .12, gem + .12, .011, flat('#c4f3ff'), LIGHT)
# ice growing out of the snow
A = lambda d, inn=.05, c=(0, 0, -.26): grown(solid, d, inn, c)
cluster('ice', [(A(d), u, L, r) for d, u, L, r in (((.55, 1, -.42), (.5, 1, .1), .2, .075), ((.75, .85, -.5), (.9, .8, .25), .26, .09), ((.45, .95, -.75), (.3, 1, -.1), .15, .06), ((-.85, .75, -.3), (-1, .7, .3), .22, .078), ((-.98, .5, -.42), (-1, .4, .1), .17, .062), ((-.62, .95, -.62), (-.5, 1, .1), .14, .055),
    ((.3, -1, .1), (.25, -1, .7), .3, .1), ((-.05, -1, .22), (-.1, -1, .8), .36, .115), ((-.4, -1, .02), (-.5, -1, .55), .26, .088), ((.62, -.9, -.2), (.8, -.9, .3), .22, .075), ((-.2, -1, -.35), (-.2, -1, .2), .2, .07))])
H = lambda d, inn=.045: grown(solid, d, inn, (0, 0, .36)); cluster('frost', [(H((s * 1, .12, .1)), (s * 1, .1, .35), .2, .066) for s in (-1, 1)] + [(H((s * 1, -.2, -.08)), (s * 1, -.25, .05), .15, .055) for s in (-1, 1)] + [(H((.25, -1, .1)), (.2, -1, .4), .2, .07), (H((-.25, -1, -.05)), (-.25, -1, .2), .17, .06)])
# the hat: snowflakes shimmer in the cloth, ice and a big glowing flake sit on the ribbon, snow lies on top
HB = .305; side = lambda z: HB + .075 * step(.1, .5, z) - .012 * np.sin(np.clip(z / .48, 0, 1) * math.pi); bend_ = lambda p: np.stack([p[..., 0] - .16 * np.maximum(p[..., 2], 0) ** 2, p[..., 1] + .06 * np.maximum(p[..., 2], 0) ** 2, p[..., 2]], -1)
def hat(p):
    q = bend_(p); R = rho(q); pipe = np.hypot(np.maximum(R - side(q[..., 2]) + .04, 0), np.maximum(np.abs(q[..., 2] - .22) - .23, 0)) - .04 + np.minimum(np.maximum(R - side(q[..., 2]) + .04, np.abs(q[..., 2] - .22) - .23), 0)
    lift = .085 * np.abs(np.sin(ang(p))) ** 2 * step(.28, .56, rho(p)) - .025 * step(.3, .55, rho(p)); brim = np.hypot(np.maximum(rho(p) - .5, 0), p[..., 2] - lift) - .032 - .014 * step(.44, .52, rho(p)); return su(pipe, brim, .045) * .8
STARS = [(a, z, r) for a, z, r in ((.45, .3, .06), (-.55, .36, .075), (1.45, .37, .07), (-1.6, .27, .06), (2.45, .29, .075), (-2.55, .37, .065), (3.2, .2, .045), (-.05, .4, .04), (.98, .22, .038), (-1.08, .2, .04))]
def shimmer(p): q = bend_(p); a = ang(q); return np.maximum(np.min([flake(((a - b + math.pi) % (2 * math.pi) - math.pi) * .34, q[..., 2] - z, r, .008) for b, z, r in STARS], 0), .3 - rho(q) + .0)
build('hat', hat, (-.64, -.64, -.1), (.68, .64, .58), .024, lambda p, n: mix(mix(flat(P)(p, n), rgb(P2), step(.3, -.8, n[:, 2]) * .85), rgb(P3), step(.4, .02, p[:, 2]) * step(.4, .52, rho(p)) * .35), CLOTH, 'top2', paint=[(shimmer, '#b58cff')])
def ribbon(p): q = bend_(p); return box2(rho(q) - side(q[..., 2]) - .004, q[..., 2] - .1, .02, .058, .018) * .85
build('ribbon', ribbon, (-.42, -.42, .0), (.42, .42, .2), .017, under(M, M2), CLOTH, 'top2')
fy = HB + .03; emblem = lambda p: np.maximum(flake(p[..., 0] - .0, p[..., 2] - .125, .12, .0135), np.abs(p[..., 1] - fy + .9 * p[..., 0] ** 2) - .02) * .8
build('emblem', emblem, (-.17, fy - .1, -.03), (.17, fy + .06, .28), .012, flat('#c4f3ff'), LIGHT, 'top2')
rim_ = lambda a, z=.09, r=HB: V(math.sin(a) * r, math.cos(a) * r, z); cluster('hatice', [(rim_(a, z, r_), (math.sin(a) * o, math.cos(a) * o, 1), L, r) for a, z, r_, o, L, r in ((.95, .03, .33, .35, .28, .075), (1.25, .02, .36, .7, .2, .058), (.68, .02, .36, .5, .17, .05), (-1.0, .02, .35, .5, .21, .062), (-1.28, .02, .36, .8, .15, .048), (3.0, .02, .34, .4, .24, .07), (2.7, .02, .36, .7, .16, .052))], 'top2')
topc = V(.16 * .23, -.06 * .23, .47); drift = lambda p: smin([ell(p, topc + V(0, 0, -.01), (.3, .3, .055)), ell(p, topc + V(-.06, .03, .03), (.2, .19, .07)), ell(p, topc + V(.12, -.05, .02), (.17, .17, .05))] + [ball(p, topc + V(math.sin(a) * .3, math.cos(a) * .3, -.02 - .02 * (i % 3)), .05 + .012 * (i % 2)) for i, a in enumerate(np.linspace(0, 6.283, 14)[:13])], .04)
build('drift', drift, topc - V(.45, .45, .18), topc + V(.45, .45, .2), .021, under(W, W2), WOOL, 'top2')
# snowflakes that float round him, each on its own spring
def crystalflake(p, r): q = p - V(0, 0, .24); d = flake(q[..., 0], q[..., 2], r, .005 + r * .07); return np.maximum(d, np.abs(q[..., 1]) - .016) * .8
FLOAT = [((.7, -.02, .5), (.18, 0, 1), .125), ((-.68, .02, .66), (-.15, 0, 1), .105), ((-.78, -.1, .2), (-.3, 0, 1), .07), ((.52, -.3, .98), (.1, 0, 1), .075)]
for i, (a_, u, r) in enumerate(FLOAT): build('flake', lambda p: crystalflake(p, r), (-r - .05, -.06, .24 - r - .05), (r + .05, .06, .24 + r + .05), .011, flat('#c4f3ff'), LIGHT, top(i + 3))
# arms: knobbly brown sticks with three twigs for fingers, which curl like any other hand
for s, nm in ((1, 'armR'), (-1, 'armL')):
    D = digits(s); palm = V(0, 0, -.37); twist = lambda p: np.arctan2(p[..., 0], p[..., 1]) + p[..., 2] * 5
    def stick(p):
        d = tube(p, [(0, 0, .06), (s * .018, .008, -.08), (-s * .016, -.006, -.2), (s * .006, .0, -.3), palm], .062, .052)
        d = smin([d, ball(p, (s * .012, .004, -.1), .07), ball(p, (-s * .01, 0, -.245), .063), ball(p, palm + V(0, 0, -.01), .066)], .03) # knots
        t = [su(cone(p, palm, k, .046, .04), cone(p, k, k + u * L * 1.35, .041, .029), .012) for k, u, _, L, _, _ in D]
        twig = smin([cone(p, (s * .03, .01, -.13), (s * .15, .03, -.2), .032, .024), cone(p, (s * .15, .03, -.2), (s * .2, .035, -.17), .024, .018)], .01)
        return (smin([d, *t, twig], .02) + .0055 * np.cos(twist(p) * 5) * np.cos(p[..., 2] * 9 + 1)) * .85
    bark = lambda p, n: mix(mix(flat(B)(p, n), rgb(B2), step(-.1, .9, np.cos(twist(p) * 5 + 1.5 * np.sin(p[:, 2] * 22))) * .65), rgb(B3), step(.2, 1, np.cos(twist(p) * 5 + 3.1)) * .35)
    ends = [k + u * L * 1.37 for k, u, _, L, _, _ in D]
    build(nm, stick, (-.34, -.2, -.72), (.34, .2, .16), .017, bark, ('skin', .7), nm, shut={k: f(s) for k, f in CURLED.items()}, pose=lambda p: curl(p, s, (.2, .34, .42)))
    build('heap', wool([(V(0, 0, .02), .105), (V(s * .05, .05, -.02), .06), (V(-s * .04, .06, -.03), .055), (V(s * .03, -.07, -.03), .06), (V(-s * .05, -.04, -.02), .055)], .03), (-.2, -.2, -.14), (.2, .2, .18), .018, under(W, W2), SNOWY, nm)
def leg(s, g): # sticks too, with three twigs for toes and one behind to stand on
    turn = lambda p: np.arctan2(p[..., 0], p[..., 1]) + p[..., 2] * 5; F = V(0, .01, -.385); T = [((x, y, SOLE + r), r) for x, y, r in ((-.17, .23, .036), (.0, .31, .038), (.17, .22, .035), (.03, -.17, .034))]
    def stick(p):
        d = smin([tube(p, [(0, 0, .1), (s * .02, .012, -.06), (-s * .014, -.008, -.2), (s * .008, .008, -.31), F], .088, .072), ball(p, (s * .012, .006, -.09), .094), ball(p, (-s * .008, 0, -.24), .084), ball(p, F, .086)], .03)
        toes = [su(cone(p, F, V(*e) * V(.5, .5, 1) + V(0, 0, .022), .06, .05), cone(p, V(*e) * V(.5, .5, 1) + V(0, 0, .022), e, .05, r), .015) for e, r in T]; twig = cone(p, (s * .04, .01, -.17), (s * .165, .03, -.1), .034, .022)
        return flatfoot((smin([d, *toes, twig], .022) + .0065 * np.cos(turn(p) * 6) * np.cos(p[..., 2] * 9 + 1)) * .85, p, k=.012)
    build(g, stick, *LB, .017, lambda p, n: mix(mix(flat(B)(p, n), rgb(B2), step(-.1, .9, np.cos(turn(p) * 6 + 1.5 * np.sin(p[:, 2] * 22))) * .65), rgb(B3), step(.2, 1, np.cos(turn(p) * 6 + 3.1)) * .35), ('skin', .7), g)
    ringwool(g + 'c', lambda a: V(math.sin(a) * .1, math.cos(a) * .1, -.03), 9, .08, g, W, W2, 5 + s, rows=((.04, 1), (-.03, .85)))
legs(leg)
finish('snowmancer', [eye(solid, .18, .465, .13, open=.36, out=.5, tilt=-.03), eye(solid, -.18, .465, .13, open=.2, out=.5, tilt=.08)], [tops_at(tuple(at + V(0, .015, -.01)), (.12, .2, -1), .45, 50, .5), tops_at(tuple(at + V(.07, -.02, -.01)), (.32, .1, -1), .3, 60, .5), tops_at((.02, -.02, .67), (.13, -.09, 1), .3, 190, .3)] + [tops_at(a_, u, .3, 26 + 5 * i) for i, (a_, u, r) in enumerate(FLOAT)], lid='#ccd5f8', calm=True, warm='#4a55c8', wide=.7, pic=(.3, 1.24), armat=(.54, -.19))
