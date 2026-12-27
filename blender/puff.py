import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
T, C, Y = '#2fb3c4', '#ffeccb', '#ffc62e'
solid = lambda p: ell(p, (0, 0, .03), (.66, .62, .62))
def bumps(ds, r): Q = [toward(solid, (0, 0, .03), d) for d in ds]; return lambda p: np.min([ball(p, q, r) for q in Q], 0)
b1 = bumps([(-.5, .8, -.55), (.35, .85, -.6), (.75, .55, -.45), (-.15, .75, -.9), (-.85, .3, -.6), (.5, -.7, -.6), (-.5, -.7, -.5), (0, -.9, -.7), (.9, -.2, -.55)], .06); b2 = bumps([(-.7, .75, .1), (.75, -.5, .3), (-.75, -.5, .35), (-.55, .55, .75), (.6, .5, .75), (0, -1, .15)], .05)
my = front(solid, 0, .1)
def hole(p): return ell(p, (0, my + .06, .1), (.075, .22, .09))
build('body', lambda p: ss(su(su(solid(p), b1(p), .04), b2(p), .04), hole(p), .02), (-.85, -.8, -.8), (.85, .85, .85), .034, lambda p, n: mix(mix(flat(C)(p, n), rgb(T), step(-.13, -.1, p[:, 2] + .02 * np.sin(np.arctan2(p[:, 0], p[:, 1]) * 9))), rgb('#4a0f35'), 1 - step(0, .03, hole(p))), SKIN)
def lips(p): q = p - V(0, my + .05, .1); return np.sqrt((np.sqrt((q[..., 0] / 1) ** 2 + (q[..., 2] / 1.15) ** 2) - .125) ** 2 + q[..., 1] ** 2) - .062
def pucker(p): q = p.copy(); q[:, 0] *= .78; q[:, 2] = .1 + (p[:, 2] - .1) * .72; q[:, 1] = p[:, 1] + .03; return q
build('lips', lips, (-.25, my - .1, -.13), (.25, my + .2, .34), .024, flat('#ff8a93'), SKIN, shut=pucker)
def spikes(p):
    d = 9
    for deg, h in ((20, .1), (42, .13), (64, .15), (88, .17), (112, .15), (136, .13), (160, .1), (184, .08)):
        a = math.radians(deg); u = V(0, math.cos(a), math.sin(a)); b = toward(solid, (0, 0, .03), u)
        if deg > 30: d = np.minimum(d, cone(p, b - u * .03, b + u * h, .085, .03))
    for s in (-1, 1):
        for dx, dy, dz in ((.5, .1, .85), (.45, -.55, .7), (.95, -.35, .1)): u = unit((s * dx, dy, dz)); b = toward(solid, (0, 0, .03), u); d = np.minimum(d, cone(p, b - u * .03, b + u * .08, .06, .022))
    return d
build('spikes', spikes, (-.9, -.9, -.2), (.9, .75, .95), .028, lambda p, n: mix(flat(Y)(p, n), rgb('#ff9f1f'), step(.08, .0, solid(p)) * .7), SKIN)
def fan(w, L):
    def f(p):
        a = np.arctan2(p[..., 0], p[..., 2] + .08); r = np.hypot(p[..., 0], p[..., 2] + .08); edge = L + .02 * np.cos(a * 11); return ss(np.maximum(np.abs(p[..., 1]) - .028 - .012 * np.cos(a * 11), r - edge) * .8, w - np.abs(a) + 0 * r if False else -(np.abs(a) - w) * r, .02)
    return f
for i in (0, 1): build('fin', fan(.72, .38), (-.4, -.1, -.15), (.4, .1, .4), .024, lambda p, n: mix(flat(Y)(p, n), rgb('#ff9f1f'), step(.15, .0, p[:, 2])), SKIN, top(i))
build('tail', lambda p: fan(.62, .42)(p[..., [1, 0, 2]]), (-.1, -.4, -.15), (.1, .4, .45), .026, lambda p, n: mix(flat(Y)(p, n), rgb('#ff9f1f'), step(.15, .0, p[:, 2])), SKIN, 'top2')
for (x, z, r) in ((-.03, .2, .11), (.13, .0, .07)): build('bubble', lambda p: ball(p, (x, 0, z), r), (x - .15, -.15, z - .15), (x + .15, .15, z + .15), .026, flat('#bff0ff'), GLASS, 'top3')
limbs(T, T, Y, Y, .09)
finish('puff', [eye(solid, s * .31, .24, .185, open=1.15, out=.6) for s in (-1, 1)], [tops_at((s * .58, -.05, .02), (s, -.3, .15), .3, 70) for s in (-1, 1)] + [tops_at((0, -.55, -.02), (0, -1, .3), .3, 70), tops_at((-.52, .1, .62), (-.3, 0, 1), .3, 30)], lid='#2499ab', armat=(.56, -.08), warm='#2a6a8a', wide=0.45)
