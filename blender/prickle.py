import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
G, L, D, K, H = '#46a83e', '#86d63e', '#1f7030', '#ff5f9e', '#6cc648'; RB = 14
base = lambda p: ell(p, (0, 0, .02), (.63, .59, .66))
angle = lambda p: np.arctan2(p[..., 0], p[..., 1]); rho = lambda p: np.hypot(p[..., 0], p[..., 1])
smooth_face = lambda p: 1 - .85 * step(.1, .4, p[..., 1]) * step(.46, .3, np.abs(p[..., 0])) * step(-.3, -.16, p[..., 2]) * step(.55, .42, p[..., 2])
wave = lambda p: np.abs(np.cos(angle(p) * RB / 2)) # 1 on a rib, 0 in a groove
def solid(p): return (base(p) - (.05 * wave(p) ** .55 - .036) * step(.04, .34, rho(p)) * smooth_face(p)) * .8
m = Mouth(base, -.06, .125, .06, -2.4)
warts = [(.2, .6, -.42, .045), (-.27, .6, -.36, .035), (-.36, .4, .43, .04), (.45, .4, .02, .035), (-.47, .4, -.1, .04), (.05, .6, .5, .035)]
W = [(toward(base, (0, 0, 0), (x, y, z)), r) for x, y, z, r in warts]
def body(p):
    d = m.carve(solid(p), p)
    for q, r in W: d = su(d, ell(p, q, (r, r, r * .8)), .02)
    return d
def col(p, n):
    v = wave(p); f = step(.04, .34, rho(p)) * smooth_face(p); c = mix(flat(G)(p, n), rgb(D), step(.55, .0, v) * f * .85); c = mix(c, rgb(H), step(.86, 1, v) * f * .7); return mix(c, rgb(L), step(-.25, -.7, p[:, 2]) * .45)
build('body', body, (-.8, -.75, -.8), (.8, .8, .85), .03, col, SKIN, shut=m.shut, paint=[(lambda p: np.min([ball(p, q, r * 1.02) for q, r in W], 0), '#9be04a'), m.paint()]); m.fit(tongue=True)
# little cream cushions with thorns, in rows along the ribs
AR = []
for j in range(RB):
    a = (j) * 2 * math.pi / RB
    for i, th in enumerate((.5, .85, 1.2, 1.55, 1.9, 2.25)):
        th += .17 * (j % 2); u = (math.sin(a) * math.sin(th), math.cos(a) * math.sin(th), math.cos(th))
        if u[1] > .3 and abs(u[0]) < .72 and -.5 < u[2] < .78: continue
        AR.append((toward(solid, (0, 0, 0), u), unit(u)))
build('pads', lambda p: np.min([ball(p, q - u * .008, .024) for q, u in AR], 0), (-.8, -.8, -.8), (.8, .8, .8), .022, flat('#fff3c9'), SKIN)
def tilt(u, k, a): e = unit(np.cross(u, (0, .3, 1))); f = np.cross(u, e); return unit(u + k * (math.cos(a) * e + math.sin(a) * f))
spines('thorn', [(q, tilt(u, .55, a)) for q, u in AR for a in (.5, 2.6, 4.7)], flat('#fffbe6'), SKIN, r=.0095, L=.075, sides=6)
# big pink ones with a ring at the root
PK = [(toward(base, (0, 0, 0), d), unit(d)) for d in ((-.8, .15, .55), (.8, .15, .48), (-1, .12, -.1), (1, .16, -.12), (-.5, -.7, .5), (.55, -.65, .4), (.05, -1, -.1), (-.8, -.7, -.3), (.8, -.7, -.35))]
def pink(p): return np.min([su(cone(p, c - u * .03, c + u * .16, .062, .012), cone(p, c, c + u * .012, .07, .066), .015) for c, u in PK], 0)
build('pink', pink, (-1, -1, -.6), (1, 1, 1), .024, lambda p, n: mix(flat(K)(p, n), rgb('#ffc9de'), step(.05, .16, base(p))), SKIN)
build('buds', lambda p: smin([cone(p, (-.24, -.02, .55), (-.33, -.02, .74), .065, .085), cone(p, (-.31, -.02, .68), (-.44, .02, .74), .045, .05)], .03) - .006 * np.cos(np.arctan2(p[..., 0] + .29, p[..., 1]) * 8), (-.56, -.2, .45), (-.1, .16, .9), .02, flat(L), SKIN)
spines('budthorn', [((-.36, .06, .76), (-.3, .8, .4)), ((-.29, .055, .8), (.3, .7, .7)), ((-.4, -.05, .8), (-.6, -.3, .8)), ((-.45, .06, .77), (-.7, .6, .6))], flat('#fffbe6'), SKIN, r=.009, L=.06, sides=6)
# the flower: two rings of plump petals, each with a fold
def petals(n, R, w, z, lift, turn=0):
    def f(p):
        a = np.arctan2(p[..., 0], p[..., 1]) + turn; k = np.round(a / (2 * math.pi / n)); b = a - k * 2 * math.pi / n; r = rho(p); x, y = r * np.sin(b), r * np.cos(b)
        return ell(np.stack([x, y, p[..., 2] - z - lift * y * y + .012 * np.exp(-(x / .018) ** 2) * step(.3, .1, y)], -1), (0, R, 0), (w, R * .78, .045)) * .8
    return f
pc = lambda a, b: lambda p, n: mix(flat(a)(p, n), rgb(b), step(.2, .06, rho(p)))
build('petals', petals(7, .22, .112, .1, .35), (-.45, -.45, -.02), (.45, .45, .32), .022, pc('#ff86b8', '#f2407f'), SKIN, 'top0'); build('petals2', petals(5, .135, .085, .15, 1.1, .4), (-.32, -.32, .02), (.32, .32, .36), .02, pc('#ffa3cb', '#ff5f98'), SKIN, 'top0')
build('heart', lambda p: ell(p, (0, 0, .175), (.088, .088, .06)) - .006 * np.cos(p[..., 0] * 110) * np.cos(p[..., 1] * 110), (-.13, -.13, .08), (.13, .13, .27), .016, flat('#ffc62a'), SKIN, 'top0')
build('stem', lambda p: su(cone(p, (0, 0, -.08), (0, 0, .1), .05, .045), ell(p, (0, 0, .07), (.11, .11, .035)), .03), (-.16, -.16, -.15), (.16, .16, .18), .022, flat(L), SKIN, 'top0')
def armspines(s, g): spines('sp', [((math.sin(a) * .098, math.cos(a) * .098, z), (math.sin(a), math.cos(a), .1)) for z, o in ((-.06, 0), (-.16, .6), (-.25, 0)) for a in (o + .3, o + 1.9, o + 3.4, o + 5)], flat('#fffbe6'), SKIN, g, r=.009, L=.055, sides=6)
arms(L, thick=.105, extra=armspines)
def leg(s, g): # stumpy cactus trunks
    f = lambda p: flatfoot(su(cone(p, (0, 0, .12), (0, .01, -.3), .175, .2) - .03 * np.abs(np.cos(angle(p) * 4.5)) ** .6 + .015, ell(p, (0, .05, -.4), (.19, .2, .08)), .05), p) * .85
    v = lambda p: np.abs(np.cos(angle(p) * 4.5)); build(g, f, *LB, .03, lambda p, n: mix(mix(flat('#6cc540')(p, n), rgb('#2f8a30'), step(.5, 0, v(p)) * step(-.44, -.3, p[:, 2]) * .8), rgb('#a5e858'), step(.85, 1, v(p)) * .6), SKIN, g)
    spines('ls', [((math.sin(a) * (.165 - z * .06), math.cos(a) * (.165 - z * .06), z), (math.sin(a), math.cos(a), .15)) for z in (-.1, -.24) for a in np.arange(9) * 2 * math.pi / 9], flat('#fffbe6'), SKIN, g, r=.009, L=.055, sides=6)
legs(leg)
finish('prickle', [eye(base, s * .2, .2, .16, open=.5, tilt=-s * .4) for s in (-1, 1)], [tops_at((.17, .08, .6), (.32, .5, 1), .3, 80)], lid='#3a9636', calm=True, warm='#1f5a3a', wide=0.45)
