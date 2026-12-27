import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
T, TD, C, Y, O = '#2cb7c8', '#1b8ea6', '#ffeccb', '#ffc62e', '#ff971f'
solid = lambda p: ell(p, (0, 0, -.02), (.67, .63, .65))
def bumps(ds, r, h=1.): Q = [(toward(solid, (0, 0, -.02), d), unit(d)) for d in ds]; return lambda p: np.min([cone(p, q - u * .02, q + u * r * .5 * h, r, r * .55) for q, u in Q], 0)
b1 = bumps([(-.5, .8, -.55), (.4, .85, -.6), (.78, .5, -.42), (-.12, .75, -.95), (-.88, .3, -.55), (.5, -.7, -.6), (-.5, -.7, -.5), (0, -.9, -.6), (.9, -.25, -.55), (.55, .3, -1), (-.55, .2, -1), (0, -.35, -1), (-.9, -.3, -.4)], .05)
D2 = [(-.72, .7, .02), (-.75, -.5, .35), (-.62, .5, .78), (.66, .45, .75), (.4, -.9, .25), (-.35, -.9, .3), (.8, -.45, .45), (.3, .8, .75), (-.95, -.05, .35), (.95, .1, .4)]; b2 = bumps(D2, .042); wart = spots(solid, [(d, .062) for d in D2])
my = front(solid, 0, .08); hole = lambda p: ell(p, (0, my + .06, .08), (.075, .24, .09))
line_ = lambda p: p[..., 2] + .13 - .028 * np.cos(np.arctan2(p[..., 0], p[..., 1]) * 10)
def col(p, n): return mix(mix(flat(T)(p, n), rgb(TD), step(.35, .72, p[:, 2]) * .75), rgb('#5fd6dc'), step(.12, -.1, p[:, 2]) * .45)
build('body', lambda p: ss(su(su(solid(p) + .006 * np.exp(-(line_(p) / .012) ** 2), b1(p), .045), b2(p), .03), hole(p), .02), (-.85, -.8, -.85), (.85, .85, .85), .031, col, SKIN, paint=[(line_, lambda p, n: mix(flat(C)(p, n), rgb('#ffcf9a'), step(-.3, -.75, p[:, 2]) * .8)), (wart, TD), (lambda p: np.maximum(hole(p) - .012, solid(p) + .005), '#4a0f35')])
def lips(p): q = p - V(0, my + .045, .08); return np.sqrt((np.sqrt(q[..., 0] ** 2 + (q[..., 2] / 1.15) ** 2) - .125) ** 2 + q[..., 1] ** 2) - .066
def pucker(p): q = p.copy(); q[:, 0] *= .78; q[:, 2] = .08 + (p[:, 2] - .08) * .72; q[:, 1] = p[:, 1] + .03; return q
build('lips', lips, (-.25, my - .1, -.15), (.25, my + .2, .32), .02, lambda p, n: mix(flat('#ff8a93')(p, n), rgb('#ff6a80'), step(.1, .02, np.hypot(p[:, 0], p[:, 2] - .08) - .06)), ('skin', .28), shut=pucker)
# a crest of rounded spines joined by a web, from the forehead to the tail
def crest(p):
    y, z = p[..., 1], p[..., 2] + .02; th = np.arctan2(z, y); r = np.hypot(y, z); r0 = .63 * .65 / np.sqrt((.65 * np.cos(th)) ** 2 + (.63 * np.sin(th)) ** 2); u = np.clip((th - .95) / (2.75 - .95), 0, 1); lobe = np.abs(np.cos(u * math.pi * 6.5)); H = .19 * np.sin(np.clip(u * .92 + .08, 0, 1) * math.pi) ** .6 * (.42 + .58 * lobe ** .7)
    k = np.clip((r - r0) / .2, 0, 1); d = -su(-(np.abs(p[..., 0]) - (.052 - .034 * k) * (.62 + .38 * lobe)), -(r - r0 - H), .03); return np.maximum(d, np.maximum(.95 - th, th - 2.75) * r * .9) * .75
build('crest', crest, (-.12, -.95, -.05), (.12, .75, 1.0), .021, lambda p, n: mix(flat(Y)(p, n), rgb(O), step(.09, .0, solid(p))), SKIN)
def fan(w, L, ribs): # a ribbed fin with a wavy edge
    def f(p):
        a = np.arctan2(p[..., 0], p[..., 2] + .1); r = np.hypot(p[..., 0], p[..., 2] + .1); c = np.cos(a * ribs); return -smin([-(np.abs(p[..., 1]) - .02 - .02 * step(-.4, 1, c) * step(L, .1, r)), -(r - L - .03 * c), -((np.abs(a) - w) * r)], .022) * .8
    return f
rib = lambda ribs, i=0: lambda p, n: mix(mix(flat(Y)(p, n), rgb(O), step(.2, .0, p[:, 2])), rgb(O), step(.2, -1, np.cos(np.arctan2(p[:, i], p[:, 2] + .1) * ribs)) * .55)
for i in (0, 1): build('fin', fan(.8, .45, 13), (-.45, -.1, -.15), (.45, .1, .45), .02, rib(13), SKIN, top(i))
build('tail', lambda p: su(fan(.72, .52, 12)(p[..., [1, 0, 2]]), ell(p, (0, 0, 0), (.07, .09, .1)), .03), (-.12, -.45, -.15), (.12, .45, .52), .021, rib(12, 1), SKIN, 'top2')
for (x, z, r) in ((-.03, .22, .12), (.15, .02, .07), (-.16, .0, .04)): build('bubble', lambda p: ball(p, (x, 0, z), r), (x - .15, -.15, z - .15), (x + .15, .15, z + .15), .022, flat('#bff0ff'), ('glass', .05, 0, .35), 'top3')
arms(T, thick=.09)
finish('puff', [eye(solid, s * .31, .24, .19, open=1.15, out=.6) for s in (-1, 1)], [tops_at((s * .6, -.08, .0), (s, -.3, .15), .3, 70) for s in (-1, 1)] + [tops_at((0, -.56, -.05), (0, -1, .3), .3, 70), tops_at((-.52, .1, .62), (-.3, 0, 1), .3, 30)], lid='#2499ab', armat=(.58, -.12), warm='#2a6a8a', wide=0.45, hover=.16)
