import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
K, K2, L, LD = '#ff9fd0', '#ff7ab8', '#b48cf0', '#8a5fd6'; BOW = ['#ff5fa8', '#ffc83a', '#39c0f5', '#9a63ea', '#5fdc9a']
solid = lambda p: su(ell(p, (0, 0, -.18), (.55, .52, .49)), ell(p, (0, .02, .28), (.47, .46, .45)), .2)
m = Mouth(solid, .015, .15, .082, 1.1, x=.04); ck = [on(solid, s * .33, .06) for s in (-1, 1)]
bel = lambda p: np.maximum((np.sqrt((p[:, 0] / .33) ** 2 + ((p[:, 2] + .38) / .25) ** 2) - 1) * .25, .1 - p[:, 1])
def col(p, n):
    c = mix(flat(K)(p, n), rgb(K2), step(-.1, -.7, p[:, 2]) * .6); return mix(c, rgb('#ff6fae'), (1 - step(.02, .09, ln((p - ck[1]) * V(1, 1, 1.35)))) * .7)
build('body', lambda p: m.carve(solid(p), p), (-.7, -.7, -.8), (.7, .75, .85), .031, col, SKIN, shut=m.shut, paint=[(bel, lambda p, n: mix(flat('#ffd3ea')(p, n), rgb('#ffb3da'), step(-.35, -.62, p[:, 2]))), m.paint()]); m.fit(tongue=False, out=.03)
build('wink', line(solid, arc(-.19, .28, .11, .085), .023), (-.4, .2, .15), (.05, .7, .45), .017, flat('#3a1238'), TOY)
for x, z, r, c in ((-.33, .04, .11, '#ffd23f'), (.3, -.36, .065, '#ffd23f'), (.17, -.5, .045, '#8fe3ff'), (-.24, -.42, .05, '#c79bff')): build('star', pillow(solid, x, z, star(r), .014, .75, .06), (x - .18, .05, z - .18), (x + .18, .75, z + .18), .015, lambda p, n: flat(c)(p, n), TOY)
# a proper spiral horn
H0, H1 = V(0, .2, .62), V(0, .29, 1.08); ax = (H1 - H0) / ln(H1 - H0); e1 = V(1, 0, 0); e2 = np.cross(ax, e1)
def tw(p): q = p - H0; t = np.clip(q @ ax / ln(H1 - H0), 0, 1); return t, np.cos(np.arctan2(q @ e1, q @ e2) + t ** .85 * 26)
def hornf(p): t, w = tw(p); return cone(p, H0, H1, .118, .016) - .013 * (1 - t) ** .6 * (np.abs(w * .5 + .5) ** .5 - .6)
build('horn', hornf, (-.2, .0, .48), (.2, .5, 1.14), .018, lambda p, n: (lambda t, w: mix(mix(flat('#ffd24a')(p, n), rgb('#fff1b0'), step(.4, 1, t)), rgb('#f0982a'), step(-.55, -1, w) * .8))(*tw(p)), ('toy', .25))
for s in (-1, 1):
    inner = lambda p: ell(p, (s * .345, .115, .7), (.05, .075, .115))
    build('ear', lambda p: ss(smin([ell(p, (s * .335, .02, .68), (.1, .065, .16)), cone(p, (s * .36, .02, .76), (s * .4, .01, .88), .06, .02)], .05), inner(p), .02), (-.55, -.15, .4), (.55, .2, .98), .022, flat(K), SKIN, paint=[(lambda p: inner(p) - .012, '#ff6fae')])
def lock(pts, r, i, grp, n=4, axis=(1, 0, 0), curl=0): # a lock of hair: coloured strands side by side, pinched at the ends
    for j in range(n):
        off = V(*axis) * (j - (n - 1) / 2) * r * 1.3; c = [V(*a) + off * w for a, w in zip(pts, np.interp(np.linspace(0, 1, len(pts)), [0, .5, 1], [.8, 1.15, .32]))]; lo = np.min(c, 0) - r * 1.9; hi = np.max(c, 0) + r * 1.9; S_ = spline(c, 9)
        rad = lambda t: r * (1.08 * np.sin(np.clip(t * .86 + .14, 0, 1) * math.pi) ** .5 * (1 - .25 * t) + .12)
        build('lock', lambda p: np.min([cone(p, S_[k], S_[k + 1], rad(k / (len(S_) - 1)), rad((k + 1) / (len(S_) - 1))) for k in range(len(S_) - 1)], 0), lo, hi, .024, lambda p, n: flat(BOW[(j + i) % 5])(p, n), ('skin', .32), grp)
lock([(-.02, .33, .66), (-.13, .27, .83), (-.17, .02, .9), (-.13, -.25, .8), (-.1, -.42, .6)], .066, 0, 'body')
lock([(.1, .36, .62), (.2, .4, .74), (.3, .34, .7), (.34, .36, .6)], .05, 2, 'body', 3)
def flow(L, W, r, i, g): lock([(0, 0, -.12), (0, .1 * W, .08 * L), (0, .1 * W, .3 * L), (0, -.05 * W, .47 * L), (0, -.26 * W, .5 * L), (0, -.43 * W, .4 * L), (0, -.56 * W, .42 * L), (0, -.6 * W, .54 * L), (0, -.52 * W, .58 * L)], r, i, g, 5)
flow(1, 1, .058, 1, 'top0'); flow(1.02, 1, .06, 3, 'top1'); flow(.95, .95, .06, 0, 'top2')
arms(K, K2, thick=.105)
def leg(s, g): # pony legs: narrow at the shin, wide shiny hoofs
    f = lambda p: flatfoot(smin([cone(p, (0, 0, .1), (0, 0, -.16), .195, .145), cone(p, (0, .0, -.16), (0, .02, -.45), .14, .2)], .06), p, k=.03)
    build(g, f, *LB, .028, lambda p, n: mix(flat(K)(p, n), rgb(K2), step(.0, -.3, p[:, 2]) * .5), SKIN, g)
    hoof = lambda p: ss(f(p) - .02, -.31 + .024 * np.cos(np.arctan2(p[..., 0], p[..., 1]) * 7) - p[..., 2], .02)
    build(g + 'h', hoof, *LB, .024, lambda p, n: mix(flat('#c9a6ff')(p, n), rgb(LD), step(-.3, -.47, p[:, 2])), ('toy', .25), g)
legs(leg)
finish('sprinkle', [eye(solid, .21, .3, .155, open=1.1, out=.55)], [tops_at((-.24, -.24, .6), (-1, -.55, .45), .38, 50), tops_at((-.3, -.32, .22), (-1, -.6, .1), .38, 50), tops_at((-.18, -.44, -.26), (-.75, -1, .55), .45, 45)], lid='#ff86c0', warm='#b0408a', wide=0.25)
