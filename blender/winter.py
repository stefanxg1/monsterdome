"""What the five Frostfall monsters share: scarves, snowflakes, antlers, wool, claws and ice."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
CLAW, CLOTH, WOOL, ICE = '#f3ecff', ('felt', .8), ('fur', .65), ('ice', .1); SNOW, SNOW2 = '#f6f7ff', '#b9c4f2'
def ground(c, c2, hi=.1, lo=-.7, k=.65): return lambda p, n: mix(flat(c)(p, n), rgb(c2), step(hi, lo, p[:, 2]) * k) # darker towards the ground
def under(c, c2, k=.55): return lambda p, n: mix(flat(c)(p, n), rgb(c2), step(.3, -.9, n[:, 2]) * k) # darker underneath
def box2(a, b, A, B, r): return np.hypot(np.maximum(np.abs(a) - A + r, 0), np.maximum(np.abs(b) - B + r, 0)) - r # a rounded strip, seen from its end
def flake(u, v, r, t=.012): # a flat six-armed snowflake
    a = np.arctan2(u, v); a = a - np.round(a / (math.pi / 3)) * math.pi / 3; R = np.hypot(u, v); x, y = np.abs(R * np.sin(a)), R * np.cos(a)
    def seg(x0, y0, x1, y1): dx, dy = x1 - x0, y1 - y0; h = np.clip(((x - x0) * dx + (y - y0) * dy) / (dx * dx + dy * dy), 0, 1); return np.hypot(x - x0 - h * dx, y - y0 - h * dy)
    return np.minimum(seg(0, 0, 0, r), np.minimum(seg(0, r * .5, r * .26, r * .78), seg(0, r * .24, r * .16, r * .42))) - t
def hung(at, d): # for something that hangs on a spring: from its own upright space (along +z) to where it is when at rest
    q = Vector((0, 0, 1)).rotation_difference(Vector(tuple(d)).normalized()); R = np.array(q.to_matrix()); at = V(*at); return lambda p: at + p @ R.T
def loop(solid, z, h, t, tilt=0, out=0): # a soft band round the body, t thick
    return lambda p: box2(solid(p) - t * .5 - out + .03, p[..., 2] - z - tilt * p[..., 0], t * .5 + .03, h, min(t * .5 + .03, h) * .95) * .85
def plaid(c, c2, n=9, k=.55, z0=0, dz=.075): # a woven check
    return lambda p, nn: mix(flat(c)(p, nn), rgb(c2), (step(-.1, .25, np.cos(np.arctan2(p[:, 0], p[:, 1]) * n)) * .5 + step(-.1, .25, np.cos((p[:, 2] - z0) * math.pi / dz)) * .5) * k)
def tail(name, solid, at, end, w, c, group, d, stripes=None, mark=None, fringe=5, t=.034, cuts=.05): # the loose end of a scarf, lying on the belly; it widens a little and ends in tassels
    T = hung(at, d); L = at[2] - end; wide = lambda q: w * (.8 + .28 * np.clip((at[2] - q[..., 2]) / L, 0, 1)); lean = lambda q: (at[2] - q[..., 2]) * (d[0] / -d[2])
    slope = d[1] / -d[2]; X = lambda q: q[..., 0] - at[0] - lean(q)
    def f(p):
        q = T(p); x, dn = X(q), at[2] - q[..., 2]; W = wide(q); y = q[..., 1] - at[1] - slope * dn + 1.1 * x * x - .012 * np.sin(dn * 16)
        gap = np.abs((x / W * fringe / 2 + .5 * ((fringe + 1) % 2) + .5) % 1 - .5) * 2 # 0 in the middle of a tassel, 1 between two
        slit = np.maximum((1 - gap) * W / fringe - .009, L - cuts - dn); return ss(np.maximum(box2(x, y, W, t, t * .9), dn - L), slit, .012) * .75
    m = max(w * 1.6, .22); pts = np.array([(-m, -m, -.09), (m, m, L * 1.2)])
    col = lambda p, n: (lambda q: mix(c(q, n), rgb(stripes[0]), step(-.15, .15, np.cos((at[2] - q[:, 2]) / stripes[1] * 2 * math.pi)) * stripes[2]) if stripes else c(q, n))(T(p))
    paint = [(lambda p: (lambda q: np.maximum(flake(X(q), q[..., 2] - at[2] + L * mark[0], mark[1], mark[2]), -(q[..., 1] - at[1] - slope * (at[2] - q[..., 2]) + 1.1 * X(q) ** 2)))(T(p)), '#ffffff')] if mark else ()
    build(name, f, pts.min(0), pts.max(0), .016, col, CLOTH, group, paint=paint)
def wool(places, k=.02): return lambda p: np.min([ball(p, c, r) for c, r in places], 0) if k == 0 else smin([ball(p, c, r) for c, r in places], k) # soft lumps grown together
def trim(at, n, r, seed=0, rough=.16, rows=((0, 1),)): # lumps along a closed line: at(angle) gives a point
    rng = np.random.default_rng(seed); return [(at(2 * math.pi * (i + .5 * (j % 2)) / n) + V(0, 0, dz) + rng.normal(size=3) * r * .08, r * k * rng.uniform(1 - rough, 1 + rough)) for j, (dz, k) in enumerate(rows) for i in range(n)]
def ringwool(name, at, n, r, group='body', c=SNOW, c2=SNOW2, seed=0, vox=.02, **k): # a woolly edge
    P = trim(at, n, r, seed, **k); C = np.array([c_ for c_, _ in P]); build(name, wool(P), C.min(0) - r * 1.5, C.max(0) + r * 1.5, vox, under(c, c2), WOOL, group)
def cuffs(c=SNOW, c2=SNOW2, z=-.235, R=.088, r=.062, n=9): # wool round the wrists
    for s, nm in ((1, 'armR'), (-1, 'armL')): ringwool('cuff', lambda a: V(math.sin(a) * R, math.cos(a) * R, z), n, r, nm, c, c2, 3 + s, .018, rows=((.028, .92), (-.028, 1)))
CURLED = dict(rude=lambda s: (lambda p: curl(p, s, (2.7, 0, 2.7), (.8, 1.5, .8))), grip=lambda s: (lambda p: curl(p, s, (1.3, 1.7, 1.7))))
def talons(c=CLAW, L=.075, r=.034): # a claw on every finger, going along when the hand makes a fist
    for s, nm in ((1, 'armR'), (-1, 'armL')):
        D = [(k + u * (l + .03) - b * -.004, k + u * (l + .035 + L) + b * .012) for k, u, b, l, _, _ in digits(s)]
        build('claw', lambda p: np.min([cone(p, a, b, r, .009) for a, b in D], 0), (-.3, -.16, -.75), (.3, .16, -.42), .014, flat(c), ('teeth', .25), nm, shut={k: f(s) for k, f in CURLED.items()}, pose=lambda p: curl(p, s, (.2, .34, .42)))
TOES = (-.115, 0, .115)
def paw(s, g, c, claw=CLAW, y=.05, mat=SKIN, c2=None): # a foot with three toes and a claw on each
    build(g + 'f', lambda p: flatfoot(smin([ell(p, (0, y, -.36), (.185, .22, .125))] + [ball(p, (x, y + .185 - abs(x) * .35, -.385), .08) for x in TOES], .018), p), *LB, .026, under(c, c2 or c), mat, g)
    build(g + 'k', lambda p: np.maximum(np.min([cone(p, (x, y + .235 - abs(x) * .35, -.39), (x * 1.08, y + .315 - abs(x) * .35, -.425), .04, .013) for x in TOES], 0), SOLE + .004 - p[..., 2]), (-.25, .1, -.5), (.25, .46, -.28), .015, flat(claw), ('teeth', .25), g)
def antler(name, s, at, beams, c, c2, group): # fat rods grown together; beams: (points, thickness at the root, at the tip), seen from the root
    B = [([(s * x, y, z) for x, y, z in p], a, b) for p, a, b in beams]; f = lambda p: smin([tube(p, q, a, b) for q, a, b in B], .035); P = np.array([q for b in B for q in b[0]]); r = max(b[1] for b in B) + .05
    build(name, f, P.min(0) - r, P.max(0) + r, .024, lambda p, n: mix(mix(flat(c)(p, n), rgb(c2), step(.22, -.05, p[:, 2]) * .7), rgb('#c58a5c'), step(.35, 1, n[:, 2]) * .28), SKIN, group); return f
def shut_eye(solid, x, z, w=.105, h=.095, r=.022, c='#241238'): build('lash', line(solid, arc(x, z, w, h), r), (x - .2, .1, z - .2), (x + .2, .85, z + .2), .015, flat(c), ('toy', .3))
def cheeks(solid, places, c='#ff9dbb', r=.055):
    ck = [on(solid, x, z) for x, z in places]; build('blush', lambda p: np.where(p[..., 1] > 0, np.maximum(np.abs(solid(p)) - .006, np.min([ln((p - q) * V(1, 1, 1.5)) - r for q in ck], 0)), .3), (-.55, .1, -.3), (.55, .8, .4), .014, flat(c), SKIN)
def icy(b, u, L, c=('#a8dcff', '#6cb9ff', '#3a86ee')): # frosty at the root, clear in the middle, deep at the tip
    u = unit(u); b = V(*b); return lambda p, n: mix(mix(mix(flat(c[0])(p, n), rgb(c[1]), step(.5, -.6, n @ unit((-.3, .5, 1))) * .8), rgb('#ffffff'), step(.35 * L, .0, (p - b) @ u) * .75), rgb(c[2]), step(.6 * L, L, (p - b) @ u) * .5)
def cluster(name, list_, group='body', vox=.016, mat=ICE, **k): # ice crystals: (root, direction, length, thickness)
    for i, (b, u, L, r) in enumerate(list_): b = V(*b); c = b + unit(u) * L * .5; R = L * .62 + r; build(name, crystal(b, u, L, r, turn=i * .37 + .2, tip=.62, lean=.09), c - R, c + R, vox, icy(b, u, L, **k), mat, group)
def grown(solid, d, inn=.05, c=(0, 0, 0)): return toward(solid, c, d) - unit(d) * inn # a root for a crystal, a little under the skin
def fangs(m, ups, bone='#fffaf0', **k): m.fit(ups=ups, tongue=True, bone=bone, **k)
def pom(name, c, r, group='body', c1=SNOW, c2=SNOW2, n=26): # a woolly ball
    i = np.arange(n) + .5; z = 1 - 2 * i / n; a = math.pi * (1 + 5 ** .5) * i; D = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1); c = V(*c)
    build(name, wool([(c, r * .8)] + [(c + d * r * .68, r * .36) for d in D], .02), c - r * 1.25, c + r * 1.25, .018, under(c1, c2), WOOL, group)
