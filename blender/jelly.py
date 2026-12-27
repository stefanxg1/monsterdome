import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
# a jelly with one big eye, eight wobbly tentacles and a crown it gave itself
P, P2, L, D = '#ff4fa8', '#e0207f', '#ff9fd4', '#c4126e'; GEL = ('gel', .08)
ang = lambda p: np.arctan2(p[..., 0], p[..., 1]); rho = lambda p: np.hypot(p[..., 0], p[..., 1])
dome = lambda p: ell(p, (0, 0, .1), (.6, .57, .58)); K = 11
hem = lambda p: -.36 - .075 * np.abs(np.cos(ang(p) * K / 2)) ** .8
def bell(p): # a dome with a scalloped skirt that flares out
    fl = step(-.02, -.42, p[..., 2]); w = 1 + .13 * fl * (1 + .28 * np.cos(ang(p) * K)); q = p / np.stack([w, w, np.ones_like(w)], -1); d = -smin([-(np.where(q[..., 2] < .1, ln(q[..., :2] / V(1.05, 1)) - .575, dome(q))), -(hem(p) - p[..., 2])], .05)
    return su(d, dome(p), .05) * .82
solid = dome
TA = [(a, .74 if i % 2 else .8) for i, a in enumerate((math.radians(38), math.radians(-38), math.radians(180), math.radians(148), math.radians(-148)))]
def limb(p, a, R): # one tentacle, fat at the end and turned up
    u = V(math.sin(a), math.cos(a), 0); z = V(0, 0, 1); return tube(p, [u * .2 + z * -.2, u * .31 + z * -.5, u * .42 + z * -.76, u * (R - .16) + z * -.85, u * R + z * -.77], .15, .13)
def body(p): return su(bell(p), smin([limb(p, a, R) for a, R in TA], .05), .06)
def col(p, n):
    c = mix(flat(P)(p, n), rgb(L), step(.3, 1, n[:, 2]) * .45); c = mix(c, rgb(P2), step(.0, -.5, p[:, 2]) * .5 + step(-.2, -1, n[:, 2]) * .4); return mix(c, rgb('#ff9ed6'), step(.055, .0, np.abs(p[:, 2] - hem(p) - .03)) * .6 * step(.4, .5, rho(p)))
build('body', body, (-1, -1, -1.02), (1, 1, .78), .03, col, GEL)
# suckers and see-through bubbles
build('bubbles', lambda p: np.min([ball(p, toward(solid, (0, 0, .1), d), r) for d, r in (((-.8, .5, .35), .045), ((-.72, .6, .6), .028), ((.6, .5, .75), .04), ((.75, .45, .5), .024), ((.7, -.6, .5), .055), ((-.5, -.8, .55), .06), ((-.1, -1, .15), .04), ((-.65, -.7, .2), .03), ((.25, -.9, .8), .045))], 0), (-.8, -.8, -.2), (.8, .8, .9), .022, flat(L), GEL)
# side tentacles on springs
for i, s in enumerate((-1, 1)):
    q = [(0, 0, -.12), (0, .0, .14), (s * .03, .02, .33), (s * .14, .05, .43), (s * .25, .06, .4)]
    build('side', lambda p: tube(p, q, .155, .125), (-.48, -.28, -.34), (.48, .28, .66), .026, lambda p, n: mix(flat(P)(p, n), rgb(P2), step(.25, -.1, p[:, 2]) * .5), GEL, top(i + 1))
# the crown
CR, CH = .24, 5
def crown(p): a = np.arctan2(p[..., 0], p[..., 1]); r = np.hypot(p[..., 0], p[..., 1]); f = 1 + .22 * p[..., 2]; tz = .1 + .15 * (1 - np.abs(((a / (2 * math.pi) * CH) % 1) * 2 - 1)) ** .9; return -smin([-(np.abs(r - CR * f) - .022), -(p[..., 2] - tz), p[..., 2] + .06], .014) * .7
build('crown', crown, (-.36, -.36, -.1), (.36, .36, .34), .016, lambda p, n: mix(flat('#ffc61f')(p, n), rgb('#ff9a10'), step(.08, -.06, p[:, 2]) * .7), ('toy', .2), 'top0')
pk = [(math.sin(a) * CR * 1.06, math.cos(a) * CR * 1.06, .27) for a in (np.arange(CH) + .5) * 2 * math.pi / CH]
build('pearls', lambda p: np.min([ball(p, q, .042) for q in pk], 0), (-.36, -.36, .2), (.36, .36, .34), .014, flat('#ffd64a'), ('toy', .16), 'top0')
build('band', lambda p: ring(p, (0, 0, -.045), CR * .99, .034), (-.32, -.32, -.1), (.32, .32, .02), .014, flat('#ffb81c'), ('toy', .2), 'top0')
gm = [(math.sin(a) * CR * 1.12, math.cos(a) * CR * 1.12, .06) for a in np.arange(CH) * 2 * math.pi / CH]
build('gems', lambda p: np.min([ell(p, q, (.036, .036, .036)) for q in gm], 0), (-.36, -.36, .0), (.36, .36, .12), .012, flat('#5fe0ff'), ('teeth', .1), 'top0')
arms(lambda p, n: mix(flat(P)(p, n), rgb(P2), step(.0, -.5, p[:, 2]) * .45), thick=.1, rough=.08, mat='gel')
def leg(s, g): # the two tentacles it walks on
    build(g, lambda p: flatfoot(tube(p, [(0, 0, .14), (s * .0, .0, -.12), (s * .02, .05, -.32), (s * .05, .2, -.375), (s * .06, .31, -.3)], .165, .13), p, k=.03), *LB, .027, lambda p, n: mix(flat(P)(p, n), rgb(P2), step(.05, -.4, p[:, 2]) * .4), GEL, g)
legs(leg)
finish('jelly', [eye(solid, 0, .2, .27, open=1.05, out=.5)], [tops_at((0, 0, .7), (0, .04, 1), .22, 200, .35)] + [tops_at((s * .3, .02, -.36), (s * .8, .05, -1), .45, 60) for s in (-1, 1)], lid='#ff62b2', armat=(.55, -.08), warm='#a01070', wide=.45, pic=(.13, 1.13))
