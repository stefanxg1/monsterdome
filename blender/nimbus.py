import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
W, L, D, B = '#efe8fb', '#b59bee', '#3a2450', '#e9dcff'; SOFT = ('skin', .62)
PF = [(-.56, .02, -.16, .25), (.56, .02, -.16, .25), (-.52, 0, .14, .23), (.52, 0, .14, .23), (-.36, 0, .42, .25), (.34, -.02, .44, .26), (-.02, -.02, .56, .27), (-.42, .14, -.42, .23), (.42, .14, -.42, .23), (-.16, .22, -.52, .22), (.16, .24, -.5, .22), (0, .05, -.56, .22), (-.3, -.34, .2, .28), (.3, -.34, .2, .28), (0, -.4, .02, .27), (-.42, -.3, -.24, .26), (.42, -.3, -.24, .26), (0, -.34, -.38, .27), (0, -.28, .46, .26), (-.25, -.2, -.5, .22), (.25, -.2, -.5, .22)]
solid = lambda p: smin([ell(p, (0, .04, .02), (.6, .5, .52))] + [ball(p, c[:3], c[3]) for c in PF], .07)
m = Mouth(solid, .03, .12, .08, 1.2); ck = [on(solid, s * .345, .06) for s in (-1, 1)]
def col(p, n):
    c = mix(flat(W)(p, n), rgb(L), np.clip(step(.3, -.72, p[:, 2]) * .85 - n[:, 2] * .22, 0, 1)); c = mix(c, rgb('#ffd9ec'), step(.1, -.1, np.abs(p[:, 2] - .3)) * step(.2, .7, np.abs(p[:, 0])) * .5)
    for q in ck: c = mix(c, rgb('#ff8fbe'), (1 - step(.02, .1, ln((p - q) * V(1, 1, 1.45)))) * .85)
    return c
build('body', lambda p: m.carve(solid(p), p), (-.95, -.85, -.88), (.95, .8, .95), .032, col, SOFT, shut=m.shut, paint=[m.paint()]); m.fit(tongue=True)
for s in (-1, 1): build('lash', line(solid, arc(s * .2, .25, .115, .09), .023), (-.4, .2, .1), (.4, .75, .44), .018, flat(D), TOY)
for x, z, r in ((-.42, -.16, .125), (.4, -.27, .11), (.12, -.44, .06)): build('star', pillow(solid, x, z, star(r), .014, .75, .06), (x - .2, 0, z - .2), (x + .2, .8, z + .2), .017, lambda p, n: mix(flat('#ffd23f')(p, n), rgb('#ffb01f'), step(z + r * .4, z - r, p[:, 2]) * .6), TOY)
for i, s in enumerate((-1, 1)): # two layers of feathers fanning out from the shoulder
    LONG = [(-s * .16, .54, .078), (-s * .05, .57, .08), (s * .06, .54, .08), (s * .165, .47, .078), (s * .25, .37, .072), (s * .29, .25, .062)]; SHORT = [(-s * .12, .3, .075), (-s * .03, .33, .078), (s * .06, .31, .075), (s * .14, .25, .07)]
    feather = lambda p, x, z, r, y: ell((lambda q, a: np.stack([q[..., 0] * math.cos(a) - q[..., 2] * math.sin(a), q[..., 1] - y, q[..., 0] * math.sin(a) + q[..., 2] * math.cos(a)], -1))(p, math.atan2(x, z)), (0, 0, math.hypot(x, z) * .56), (r, .034, math.hypot(x, z) * .47))
    build('wing', lambda p: smin([feather(p, x, z, r, 0) for x, z, r in LONG] + [ball(p, (0, 0, 0), .07)], .01), (-.45, -.15, -.15), (.45, .15, .72), .021, lambda p, n: mix(flat('#f1eafd')(p, n), rgb('#b9a0f0'), step(.42, .08, p[:, 2]) * .75), SOFT, top(i))
    for y in (-.035, .035): build('covert', lambda p: smin([feather(p, x, z, r, y) for x, z, r in SHORT], .01), (-.35, -.15, -.12), (.35, .15, .5), .019, lambda p, n: mix(flat('#fbf7ff')(p, n), rgb('#cbb6f7'), step(.25, .0, p[:, 2]) * .6), SOFT, top(i))
build('halo', lambda p: ring(p, (0, 0, .2), .26, .046), (-.36, -.36, .1), (.36, .36, .3), .02, flat('#ffd75a'), ('halo', .3), 'top2')
arms('#ddd0fa', thick=.1, rough=.62)
finish('nimbus', [], [tops_at((s * .56, -.2, .2), (s, -.25, .75), .4, 55) for s in (-1, 1)] + [tops_at((0, 0, .72), (.12, .1, 1), .25, 60)], armat=(.62, -.08), warm='#9a7fd8', wide=0.75, hover=.16)
