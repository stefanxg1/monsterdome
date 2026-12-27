import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
# the pineapple: always on holiday
Y, Y2, Y3, B, G, G2 = '#ffcf1a', '#f59a0c', '#ffe667', '#a85a12', '#4dbb2e', '#1f8a34'; WAX = ('skin', .3)
solid = lambda p: ell(p, (0, 0, -.06), (.58, .55, .66)); fz = .05
ZC = -.06; NA = 11
def cells(p): # diamonds that wind round both ways, like on a real one
    a = np.arctan2(p[..., 0], p[..., 1]) / (2 * math.pi) * NA; t = np.arctan2(p[..., 2] - ZC, np.hypot(p[..., 0], p[..., 1]) * 1.12) * 2.6; u, v = a + t, a - t; fu, fv = np.abs(u - np.round(u)), np.abs(v - np.round(v)); return fu, fv, t
smooth = lambda p: step(.42, .3, np.sqrt((p[..., 0] / 1.0) ** 2 + ((p[..., 2] - .09) / .8) ** 2)) * step(.05, .25, p[..., 1]) # the face stays smooth
def keep_(p): return (1 - .85 * smooth(p)) * step(2.9, 2.2, np.abs(cells(p)[2]))
m = Mouth(solid, -.075, .135, .075, 1.6, x=.0)
def body(p):
    fu, fv, t = cells(p); g = np.minimum(.5 - fu, .5 - fv); h = .042 * step(.0, .3, g) ** .6; return m.carve((solid(p) + .02 - h * keep_(p) - .02 * (1 - keep_(p))) * .72, p)
def eyes_mask(p): fu, fv, t = cells(p); return np.where((keep_(p) > .8) & (np.abs(t) < 2.35), (np.hypot(fu, fv) - .13) * .16, .1)
def col(p, n):
    fu, fv, t = cells(p); g = np.minimum(.5 - fu, .5 - fv); k = keep_(p); c = mix(flat(Y)(p, n), rgb(Y2), step(.12, .0, g) * k * .95 + step(-.1, -.72, p[:, 2]) * .45); return mix(c, rgb(Y3), step(.3, .9, n[:, 2]) * .4)
build('body', body, (-.75, -.72, -.85), (.75, .8, .72), .024, col, WAX, shut=m.shut, paint=[(eyes_mask, lambda p, n: mix(flat(B)(p, n), rgb('#d98a1a'), .25 * np.ones(len(p)))), m.paint(near='#7a1a2a', far='#3a0a16')])
m.fit(tongue=True)
# sunglasses
gy = front(solid, .16, .2) + .035; bend = lambda p: p[..., 1] - gy + .62 * np.maximum(np.abs(p[..., 0]) - .1, 0) ** 2 * 1.6
LENS = [(-.135, .088), (.14, .095), (.13, -.045), (.075, -.1), (-.06, -.105), (-.12, -.04)]
def lens(p, g): return np.min([poly(s * p[..., 0] - .185, p[..., 2] - .2, LENS) - g for s in (-1, 1)], 0)
def slab(d, y, t, k=.012): return -su(-d, -(np.abs(y) - t), k)
build('frame', lambda p: np.minimum(slab(lens(p, .034), bend(p), .03, .02), slab(np.maximum(np.abs(p[..., 0]) - .1, np.abs(p[..., 2] - .262) - .026), bend(p), .028)) * .8, (-.45, gy - .4, 0), (.45, gy + .12, .4), .014, flat('#1e1828'), ('toy', .16))
build('lens', lambda p: slab(lens(p, .002), bend(p) - .014, .026, .012) * .8, (-.42, gy - .36, 0), (.42, gy + .12, .4), .012, lambda p, n: mix(mix(flat('#2b2140')(p, n), rgb('#7a5a9e'), step(.14, .3, p[:, 2]) * .85), rgb('#c9b6ee'), step(.014, .008, np.abs(np.abs(((np.abs(p[:, 0]) - .185) * np.sign(p[:, 0]) + (p[:, 2] - .2) * .7 + .035)) - .02)) * .0), ('teeth', .06))
for s in (-1, 1): build('shine', (lambda p: np.min([np.maximum(np.maximum(np.abs((p[..., 0] - s * .185) - (p[..., 2] - .2) * .8 + o) - w, np.abs(p[..., 2] - .215) - .055), np.abs(bend(p) - .038) - .006) for o, w in ((.03, .017), (-.022, .008))], 0) * .7), (s * .185 - .16, gy - .3, .1), (s * .185 + .16, gy + .14, .32), .008, flat('#b9a3e6'), ('teeth', .1))
build('arms_', lambda p: np.min([tube(p, [(s * .35, gy - .11, .255), (s * .5, .22, .25), (s * .56, .0, .24), (s * .53, -.15, .2)], .024, .022) for s in (-1, 1)], 0), (-.65, -.25, .1), (.65, gy + .05, .36), .015, flat('#1e1828'), ('toy', .16))
# a crown of leaves
LV = [(a, .56, .2, .135) for a in (np.arange(5) * 2 * math.pi / 5 + .3)] + [(a, .46, .4, .125) for a in (np.arange(5) * 2 * math.pi / 5 + .93)] + [(a, .26, .52, .115) for a in (np.arange(3) * 2 * math.pi / 3)] + [(0, .02, .6, .11)]
def leaf(a, out, up, w):
    u, sd = V(math.sin(a), math.cos(a), 0), V(math.cos(a), -math.sin(a), 0); c = np.array(spline([u * .02 + V(0, 0, -.08), u * out * .3 + V(0, 0, up * .5), u * out * .72 + V(0, 0, up * .92), u * out * 1.2 + V(0, 0, up * (.7 if out > .3 else 1.12))], 7)); n = len(c) - 1
    def f(p):
        d = np.full(p.shape[:-1], 9.)
        for i in range(n):
            q0, q1 = c[i], c[i + 1]; ab = q1 - q0; h = np.clip(((p - q0) @ ab) / (ab @ ab), 0, 1); t = (i + h) / n; q = p - q0 - h[..., None] * ab; x = q @ sd; y = ln(q - x[..., None] * sd); W = w * np.sin(np.clip(.2 + t * .8, 0, 1) * math.pi) ** .8 + .014; d = np.minimum(d, (np.sqrt(x * x + (2.6 * y) ** 2) - W) * .42)
        return d
    return f
F = [leaf(*q) for q in LV]
build('leaves', lambda p: np.min([f(p) for f in F], 0), (-.85, -.85, -.18), (.85, .85, .85), .021, lambda p, n: mix(mix(flat(G)(p, n), rgb(G2), step(.35, -.1, p[:, 2]) * .8 + step(.2, -.8, n[:, 2]) * .4), rgb('#a6e84a'), step(.3, .75, np.hypot(np.hypot(p[:, 0], p[:, 1]), p[:, 2] * .6)) * .6), ('skin', .35), 'top0')
arms(lambda p, n: mix(flat(Y)(p, n), rgb(Y2), step(-.1, -.5, p[:, 2]) * .45), thick=.112, rough=.3)
def leg(s, g):
    toes = [(x, .24 - abs(x) * .5) for x in (-.115, 0, .115)]; build(g, lambda p: flatfoot(su(cone(p, (0, 0, .1), (0, 0, -.33), .185, .15), su(ell(p, (0, .06, -.39), (.175, .19, .09)), np.min([ball(p, (x, y, -.405), .07) for x, y in toes], 0), .025), .05), p, k=.02), *LB, .027, lambda p, n: mix(flat(Y)(p, n), rgb(Y2), step(-.05, -.45, p[:, 2]) * .6), WAX, g)
legs(leg)
finish('aloha', [], [tops_at((0, 0, .57), (0, -.03, 1), .4, 90, .6)], calm=False, armat=(.55, -.12), warm='#a0400a', wide=.5, pic=(.16, 1.13))
