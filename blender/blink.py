import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
Y, Y2, P, PD = '#ffc91f', '#ff9d1a', '#8d4fd0', '#6930ab'
solid = lambda p: su(ell(p, (0, 0, -.12), (.59, .55, .52)), ell(p, (0, 0, .22), (.52, .49, .46)), .2)
m = Mouth(solid, -.03, .255, .125, .75)
clear = lambda p: 1 - step(.0, .3, p[..., 1]) * step(.56, .4, np.abs(p[..., 0])) * step(-.5, -.36, p[..., 2]) # no fur over the face
SP = dabs([((-.62, .66, -.36), .092), ((-.3, .8, -.62), .062), ((.66, .66, -.34), .078), ((.46, .72, -.6), .045), ((-.9, -.4, .1), .12), ((.5, -.85, .15), .13), ((-.3, -.95, -.35), .1), ((.95, -.1, .25), .08), ((-.1, -.9, .6), .085)])
f = shag(solid, [(.2, 6), (.55, 8), (.9, 10), (1.24, 11), (1.58, 12), (1.92, 12), (2.24, 11), (2.52, 8)], polar(.02), T=.085, amp=.25, span=.6, drop=.06, q=1.45, amount=lambda p: clear(p) * step(.0, .05, SP(p)), seed=21)
def col(p, n): return mix(flat(Y)(p, n), rgb(Y2), np.clip(step(-.25, -.7, p[:, 2]) * .65 + step(.2, -.8, n[:, 2]) * .25, 0, 1))
build('body', lambda p: m.carve(f(p), p), (-.85, -.8, -.85), (.85, .85, .9), .029, col, SKIN, shut=m.shut, paint=[(SP, lambda p, n: mix(flat(P)(p, n), rgb('#a66ae6'), step(-.03, -.08, SP(p)) * .5)), m.paint()])
m.fit(ups=[(-.165, .07, .034), (.165, .07, .034)], downs=[(-.09, .035, .024), (.1, .035, .024)])
for s in (-1, 1): horn_part('horn', [(s * .33, 0, .46), (s * .54, 0, .57), (s * .62, 0, .77), (s * .5, .02, .97)], .145, (-.92, -.25, .25), (.92, .25, 1.12), P, '#c79bf7', PD)
build('tuft', lambda p: smin([tube(p, [(x, y, -.03), (x * 1.5, y - .01, h * .55), (x * 2.3, y + .03, h)], .062, .014) for x, y, h in ((-.1, 0, .16), (0, .02, .24), (.1, 0, .16), (-.05, -.07, .18), (.06, -.07, .17))], .018), (-.35, -.2, -.14), (.35, .2, .34), .02, lambda p, n: mix(flat(Y)(p, n), rgb('#ff7a4d'), step(.02, .17, p[:, 2])), SKIN, 'top0')
arms(Y, P, thick=.105, sleeve=Y)
def leg(s, g): # shaggy shorts and big paws with claws
    b = lambda p: cone(p, (0, 0, .12), (0, 0, -.2), .185, .16); build(g, shag(b, [(.02, 6), (.12, 6), (.2, 7)], lambda p: -p[..., 2], T=.055, amp=.11, span=.2, drop=.03, q=1.45, seed=7 + s), (-.34, -.34, -.42), (.34, .34, .36), .028, col, SKIN, g)
    TO = [(x, .24 - abs(x) * .5, -.39) for x in (-.12, 0, .12)]
    build(g + 'f', lambda p: flatfoot(smin([cone(p, (0, 0, -.2), (0, .02, -.36), .115, .13), ell(p, (0, .07, -.4), (.18, .19, .085))] + [ball(p, t, .082) for t in TO], .025), p), *LB, .026, flat(P), SKIN, g)
    build(g + 'c', lambda p: np.min([cone(p, (x, y + .055, z - .01), (x * 1.1, y + .12, z - .04), .026, .008) for x, y, z in TO], 0), *LB, .016, flat('#fff6e2'), TOY, g)
legs(leg)
finish('blink', [eye(solid, 0, .31, .255, open=1.05, out=.6)], [tops_at((0, 0, .64), (0, 0, 1), .22, 90)], lid='#e8a90f', warm='#a0481a', wide=0.7)
