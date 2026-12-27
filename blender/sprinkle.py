import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
K, L = '#ff9fd0', '#b48cf0'; BOW = ['#ff5fa8', '#ffc83a', '#39c0f5', '#9a63ea']
solid = lambda p: su(ell(p, (0, 0, -.18), (.55, .52, .49)), ell(p, (0, .02, .28), (.47, .46, .45)), .2)
m = Mouth(solid, .03, .15, .085, 1.1, x=.06)
build('body', lambda p: m.carve(solid(p), p), (-.7, -.7, -.8), (.7, .75, .85), .034, lambda p, n: m.paint(p, mix(flat(K)(p, n), rgb('#ff86c0'), step(-.1, -.65, p[:, 2]) * .6)), SKIN, shut=m.shut)
m.fit(tongue=False, out=.03)
build('wink', line(solid, arc(-.19, .28, .11, .085), .021), (-.4, .2, .15), (.05, .7, .45), .017, flat('#3a1238'), TOY)
build('cheek', decal(solid, -.32, .05, star(.1), .03, .018), (-.5, .05, -.12), (-.15, .7, .22), .016, flat('#ffcf3a'), TOY)
HN = [(0, .2, .66), (0, .27, 1.02)]
def hornf(p): a, b = map(V, *[HN]) if False else (V(*HN[0]), V(*HN[1])); t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return cone(p, a, b, .11, .02) + .008 * np.cos(t * 30 + np.arctan2(p[..., 0], p[..., 1] - .2 - .07 * t))
build('horn', hornf, (-.2, .0, .5), (.2, .45, 1.1), .021, lambda p, n: mix(flat('#ffd24a')(p, n), rgb('#ffeaa0'), step(.8, 1.05, p[:, 2])), TOY)
for s in (-1, 1):
    build('ear', lambda p: ss(cone(p, (s * .3, .02, .58), (s * .39, .02, .84), .1, .025), ell(p, (s * .345, .13, .69), (.05, .07, .1)), .02), (-.55, -.15, .4), (.55, .2, .95), .025, lambda p, n: mix(flat(K)(p, n), rgb('#ff6fae'), (p[:, 1] > .04) * (np.abs(p[:, 0]) > .28) * step(.03, .0, np.abs(ell(p, (s * .345, .13, .69), (.05, .07, .1))))), SKIN)
def lock(pts, r, i, grp, n=4, axis=(1, 0, 0)): # a lock of hair made of coloured strands side by side
    for j in range(n):
        off = V(*axis) * (j - (n - 1) / 2) * r * 1.25; q = [V(*a) + off * w for a, w in zip(pts, np.interp(np.linspace(0, 1, len(pts)), [0, .5, 1], [.75, 1.15, .45]))]; lo = np.min(q, 0) - r * 1.6; hi = np.max(q, 0) + r * 1.6
        build('lock', lambda p, q=q: tube(p, q, r * 1.05, r * .55), lo, hi, .03, flat(BOW[(j + i) % 4]), SKIN, grp)
lock([(-.02, .3, .7), (-.1, .18, .82), (-.12, -.05, .86), (-.1, -.3, .74)], .062, 0, 'body')
lock([(0, 0, -.1), (0, .06, .12), (0, .0, .32), (0, -.14, .42), (0, -.2, .32)], .072, 1, 'top0'); lock([(0, 0, -.1), (0, .07, .12), (0, .0, .34), (0, -.15, .43), (0, -.21, .33)], .076, 2, 'top1'); lock([(0, 0, -.12), (0, .08, .14), (0, .02, .38), (0, -.14, .5), (0, -.22, .4)], .07, 3, 'top2')
limbs(K, K, K, L, .1)
finish('sprinkle', [eye(solid, .21, .3, .15, open=1.1, out=.55)], [tops_at((-.24, -.24, .6), (-1, -.55, .45), .38, 50), tops_at((-.3, -.32, .22), (-1, -.6, .1), .38, 50), tops_at((-.18, -.44, -.32), (-.75, -1, .25), .45, 45)], lid='#ff86c0', warm='#b0408a', wide=0.25)
