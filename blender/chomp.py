import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
SKIN, TOY, GLASS = ('skin', .42), ('toy', .4), ('glass', .05, 0, .55)
blue, deep, pale, orange, bone, dark, red = map(rgb, ['#3d86f0', '#1f55c4', '#d5ecff', '#ffa52e', '#fff6e2', '#4a0f35', '#ff6f8f'])
yellow, beak, white, pink, teal, sky = map(rgb, ['#ffd21f', '#ff8a1f', '#ffffff', '#ff3d8b', '#17c3b2', '#bff2ff'])
EYES = [(s * .205, .4, .36, .165) for s in (-1, 1)]
def solid(p):
    d = su(ell(p, (0, 0, -.17), (.6, .56, .5)), ell(p, (0, .02, .3), (.49, .46, .46)), .14)
    d = su(d, ell(p, (0, .32, -.0), (.56, .42, .27)), .1) # the jaw
    for s in (-1, 1): d = su(d, ball(p, (s * .205, .3, .37), .185), .07); d = ss(d, ball(p, (s * .085, .735, .135), .024), .03) # brows, nostrils
    return d
mz = lambda x: .0 + .5 * x * x
def mouth(p): return ell(np.stack([p[..., 0], p[..., 1], p[..., 2] - mz(p[..., 0])], -1), (0, .68, 0), (.42, .36, .125))
RZ, C = -.37, (0, .03)
def ringd(p, r=.17): x, y = p[..., 0], p[..., 1] - C[1]; a = np.arctan2(x, y); return a, np.sqrt((np.hypot(x, y) - .68) ** 2 + (p[..., 2] - RZ) ** 2) - r
def body(p): return ss(ss(solid(p), mouth(p), .035), ringd(p, .2)[1], .03)
def shut(p): # squeeze the mouth nearly closed; lips, teeth and tongue go together
    x = np.clip(p[:, 0], -.4, .4); z = mz(x); far = np.sqrt((p[:, 0] / .43) ** 2 + ((p[:, 2] - z) / .15) ** 2); w = (1 - step(.9, 1.75, far)) * step(.12, .42, p[:, 1]); q = p.copy(); q[:, 2] = z + (p[:, 2] - z) * (1 - .84 * w); return q
SPOTS = spots(solid, [((-.62, -.4, .35), .095), ((.6, -.45, .28), .075), ((-.3, -.85, .1), .085), ((.4, -.8, .5), .07), ((-.8, .1, .15), .055), ((.8, -.05, .05), .06), ((-.1, -.7, .75), .05), ((-.62, .25, .62), .04), ((.68, .2, .55), .035)])
bel = lambda p: np.maximum((np.sqrt((p[:, 0] / .42) ** 2 + ((p[:, 2] + .5) / .3) ** 2) - 1) * .3, .05 - p[:, 1])
def skin(p, n):
    c = mix(np.broadcast_to(blue, p.shape), deep, step(.25, -1.1, n[:, 1] * .8 + n[:, 2] * -.2) * .5); c = mix(c, rgb('#5da2ff'), step(.2, .8, p[:, 2]) * .4); return mix(c, deep, step(-.2, -.7, p[:, 2]) * .4)
inmouth = lambda p: np.maximum(solid(p) + .014, mouth(p) - .05)
build('body', body, (-.8, -.75, -.8), (.8, .9, .9), .032, skin, SKIN, shut=shut, paint=[(SPOTS, '#2459cf'), (bel, lambda p, n: mix(flat('#d5ecff')(p, n), rgb('#8fc0f5'), step(-.45, -.7, p[:, 2]))), (lambda p: ringd(p, .2)[1] - .004, '#17429c'), (inmouth, lambda p, n: mix(flat('#6b1540')(p, n), rgb('#2c0a22'), step(.62, .4, p[:, 1])))])
TT = []
for x in (-.31, -.19, -.064, .064, .19, .31): z = mz(x) + .125 * math.sqrt(1 - (x / .42) ** 2) + .035; y0, y1 = (toward(solid, (x, .1, q), (0, 1, 0))[1] for q in (z, mz(x) + .05)); TT.append(((x, min(y0, y1) - .1, z - .01), (x, min(y0, y1) - .06, z - .115), .044, .017))
for x in (-.25, -.127, .127, .25): z = mz(x) - .125 * math.sqrt(1 - (x / .42) ** 2) - .035; y0, y1 = (toward(solid, (x, .1, q), (0, 1, 0))[1] for q in (z, mz(x) - .04)); TT.append(((x, min(y0, y1) - .1, z + .01), (x, min(y0, y1) - .065, z + .095), .038, .015))
teeth = lambda p: np.min([cone(p, *q) for q in TT], 0)
flat = lambda c: lambda p, n: np.broadcast_to(rgb(c) if isinstance(c, str) else c, p.shape).copy()
build('teeth', teeth, (-.4, .3, -.3), (.4, .85, .3), .017, flat(bone), ('teeth', .25), shut=shut)
build('tongue', lambda p: su(ell(p, (-.055, .52, -.085), (.15, .2, .055)), ell(p, (.055, .52, -.085), (.15, .2, .055)), .03), (-.3, .2, -.2), (.3, .8, .05), .035, flat(red), ('teeth', .25), shut=shut)
def spikes(p):
    d = 9
    for deg, s in [(14, .8), (76, 1)]:
        a = math.radians(deg); u = V(0, -math.sin(a), math.cos(a)); b = toward(solid, (0, 0, .1), u); d = np.minimum(d, cone(p, b - u * .05, b + u * .15 * s + V(0, -.03, .02), .1 * s, .022))
    for s in (-1, 1): b = toward(solid, (0, 0, .2), (s * .62, -.12, .55)); d = np.minimum(d, cone(p, b - V(s * .03, 0, .03), b + V(s * .09, -.02, .13), .07, .02))
    return d
build('spikes', spikes, (-.7, -.95, -.2), (.7, .3, 1.05), .027, lambda p, n: mix(np.broadcast_to(orange, p.shape), rgb('#ffe08a'), step(0, .15, solid(p))), SKIN)
# Costume: duck ring
# plain yellow tube, with separate white bands wrapped round it so that every edge is sharp
flat = lambda c: lambda p, n: np.broadcast_to(rgb(c) if isinstance(c, str) else c, p.shape).copy()
BANDS = [s * math.radians(k) for k in (48, 132) for s in (-1, 1)]
def ring(p): return np.minimum(ringd(p)[1], cone(p, (0, -.83, -.3), (0, -.98, -.13), .085, .02))
def band(p): a, d = ringd(p); return np.min([np.abs((a - b + math.pi) % (2 * math.pi) - math.pi) * np.maximum(np.hypot(p[..., 0], p[..., 1] - C[1]), .3) - .135 for b in BANDS], 0)
seam = lambda p: np.hypot(np.hypot(p[..., 0], p[..., 1] - C[1]) - .68 - .12, p[..., 2] - RZ - .12)
build('ring', lambda p: ring(p) + .007 * np.exp(-(band(p) / .01) ** 2) * (p[..., 1] > -.8), (-.95, -1.08, -.65), (.95, .95, .0), .03, lambda p, n: mix(flat('#ffd21f')(p, n), rgb('#ffab12'), step(.1, -1, n[:, 2]) * .7), ('toy', .28), paint=[(lambda p: np.maximum(band(p), ringd(p)[1] - .03), '#ffffff')])
build('valve', lambda p: np.minimum(cone(p, (.42, -.5, -.24), (.45, -.54, -.17), .034, .03), cone(p, (.45, -.54, -.165), (.455, -.545, -.15), .042, .038)), (.3, -.65, -.3), (.6, -.4, -.08), .014, flat(white), TOY)
build('duck', lambda p: smin([cone(p, (0, .82, -.36), (0, .96, -.28), .1, .09), ell(p, (0, 1.01, -.225), (.145, .15, .135)), cone(p, (0, .97, -.1), (0, .93, -.045), .03, .012), cone(p, (.02, .98, -.1), (.04, .97, -.055), .022, .01)], .03), (-.25, .65, -.55), (.25, 1.25, -.02), .026, flat(rgb('#ffdb3d')), TOY)
build('beak', lambda p: su(ell(p, (0, 1.14, -.24), (.075, .085, .022)), ell(p, (0, 1.125, -.272), (.06, .07, .02)), .012), (-.15, 1, -.35), (.15, 1.3, -.15), .017, flat(beak), TOY)
build('duckeyes', lambda p: np.min([ball(p, (s * .088, 1.08, -.185), .03) for s in (-1, 1)], 0), (-.15, 1, -.25), (.15, 1.15, -.13), .013, flat('#23102b'), ('teeth', .25), paint=[(lambda p: np.min([ball(p, (s * .1 + .008, 1.108, -.172), .013) for s in (-1, 1)], 0), '#ffffff')])
# Costume: mask pushed up on the forehead, with strap and snorkel
MN = V(0, .5, .86) / math.hypot(.5, .86); MC = toward(solid, (0, .05, .25), MN) + MN * .035; MT = V(0, MN[2], -MN[1])
def local(p): q = p - MC; return q[..., 0], q @ MT, q @ MN
def rect(u, v, a=.265, b=.115, r=.1): x, y = np.abs(u) - a + r, np.abs(v) - b + r; return np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - r
def frame(p): u, v, w = local(p); d = rect(u, v); return np.minimum(np.hypot(d, w - .02) - .042, np.hypot(d, w + .03) - .05)
build('mask', frame, (-.45, -.1, .4), (.45, .75, 1.1), .024, flat(pink), TOY)
build('glass', lambda p: np.maximum(rect(*local(p)[:2]), np.abs(local(p)[2] - .025) - .014), (-.4, -.1, .4), (.4, .75, 1.1), .024, flat(sky), GLASS)
back = V(0, -.47, .3); along = back - MC; SN = V(0, -along[2], along[1]) / np.linalg.norm(along)
build('strap', lambda p: np.maximum(np.hypot((solid(p) - .004) / .55, (p - MC) @ SN) * .62 - .03, -rect(*local(p)[:2]) - .02), (-.75, -.75, .0), (.75, .75, 1.05), .026, flat(rgb('#6a35a0')), TOY)
SP = [(-.4, .5, .19), (-.545, .34, .2), (-.585, .15, .42), (-.575, .04, .75), (-.55, 0, 1.06)]
def snorkel(p): return np.minimum(tube(p, SP, .048), cone(p, (-.553, .005, .99), (-.549, 0, 1.08), .066, .066))
build('snorkel', snorkel, (-.75, -.15, .05), (-.25, .65, 1.25), .022, flat('#17c3b2'), TOY, paint=[(lambda p: .84 - p[:, 2], '#ffffff'), (lambda p: .945 - p[:, 2], '#ff8a1f')])
# Moving parts, each with its own origin
def tail(p): return tube(p, [(0, 0, -.1), (0, 0, .1), (0, -.03, .32), (0, -.12, .52)], .2, .05)
build('tail1', tail, (-.35, -.4, -.4), (.35, .35, .7), .03, lambda p, n: mix(np.broadcast_to(blue, p.shape), deep, step(-.3, .9, -n[:, 1]) * .1 + step(.1, .5, p[:, 2]) * .45), SKIN, 'top0', paint=[(lambda p: np.minimum(ball(p, (.13, .02, .14), .06), ball(p, (-.12, 0, .26), .045)), '#2459cf')])
build('tail2', lambda p: np.min([cone(p, (0, .13, .08), (0, .28, .15), .085, .022), cone(p, (0, .07, .28), (0, .2, .37), .068, .02), cone(p, (0, -.03, .43), (0, .06, .53), .05, .016)], 0), (-.2, -.15, 0), (.2, .4, .62), .02, lambda p, n: mix(flat('#ff9a22')(p, n), rgb('#ffe08a'), step(.12, .26, p[:, 1])), SKIN, 'top0')
arms('#3d86f0', '#2f6fdc', thick=.108)
def leg(s, g): # short shins in big rubber flippers
    build(g, lambda p: su(cone(p, (0, 0, .1), (0, .0, -.28), .195, .12), ell(p, (0, .04, -.35), (.13, .16, .09)), .06), (-.35, -.3, -.6), (.35, .4, .45), .03, lambda p, n: mix(np.broadcast_to(blue, p.shape), deep, step(-.0, -.35, p[:, 2]) * .5), SKIN, g)
    fx = lambda p: p[..., 0] - s * .2 * np.maximum(p[..., 1], 0); rays = lambda p: np.cos(np.arctan2(fx(p), p[..., 1] + .28) * 17)
    def fin(p):
        x, y = fx(p), p[..., 1]; w = .125 + .2 * step(.0, .62, y); end = .6 + .05 * np.cos(np.arctan2(x, y + .28) * 17) - 1.1 * x * x
        plate = -smin([-(np.abs(x) - w), -(y - end), -(np.abs(p[..., 2] + .43) - .03 - .02 * step(-.2, 1, rays(p)) * step(.12, .3, y) + .015 * step(.3, .62, y)), y + .12], .035)
        cup = ss(cone(p, (0, -.01, -.29), (0, .13, -.4), .15, .125), -.27 - p[..., 2], .02); return flatfoot(su(plate * .8, cup, .05), p, k=.015) * .85
    build(g + 'f', fin, (-.5, -.3, -.55), (.55, .75, -.2), .024, lambda p, n: mix(flat('#ff8a1f')(p, n), rgb('#ffbe2a'), step(.25, .6, p[:, 1])), ('toy', .3), g, paint=[(lambda p: np.abs(p[:, 2] + .305) - .012 + 9 * np.maximum(p[:, 1] - .2, 0), '#ffd84a')])
legs(leg)
finish('chomp', [dict(p=[x, y, z], r=r, open=.95, tilt=0, dot=False) for x, y, z, r in EYES], [tops_at((0, -.42, -.06), (0, -1, .35), .5, 60)], lid='#3273d2', wide=0.35)
