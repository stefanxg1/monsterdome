import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winter import *
# the reindeer: a red nose, snow on the antlers and hooves with woolly cuffs
T, T2, C, C2, D, D2, R, R2, B, B2 = '#c97a35', '#9a4f22', '#ffe3c2', '#e8b98e', '#5a2b26', '#3a1a1c', '#ee2230', '#a81330', '#74402c', '#4c2620'; FURRY = ('fur', .55)
solid = lambda p: su(ell(p, (0, 0, -.29), (.52, .49, .4)), su(ell(p, (0, 0, .28), (.5, .46, .4)), ell(p, (0, .25, .14), (.33, .28, .18)), .12), .07)
m = Mouth(solid, .09, .165, .088, 1.15)
face = lambda p: np.maximum(smin([np.hypot((np.abs(p[..., 0]) - .165) / .85, p[..., 2] - .31) - .17, np.hypot(p[..., 0] / 1.9, (p[..., 2] - .11) / 1.05) - .18], .05), .05 - p[..., 1])
belly = lambda p: np.maximum((np.sqrt((p[..., 0] / .3) ** 2 + ((p[..., 2] + .37) / .27) ** 2) - 1) * .25, .05 - p[..., 1])
SPOT = [((-.35, -1, -.32), .062), ((.3, -1, -.22), .055), ((.62, -.85, -.5), .05), ((-.72, -.75, -.55), .055), ((-.05, -1, -.02), .045)]
build('body', lambda p: m.carve(solid(p), p), (-.7, -.7, -.8), (.7, .75, .8), .027, ground(T, T2, .1, -.7, .6), FURRY, shut=m.shut, paint=[(belly, C), (face, ground(C, C2, .1, -.2, .35)), (spots(solid, SPOT), C), m.paint()])
fangs(m, [(-.095, .075, .034), (.095, .075, .034)])
ny = front(solid, 0, .23); build('nose', lambda p: ell(p, (0, ny + .045, .25), (.098, .085, .083)), (-.15, ny - .1, .12), (.15, ny + .18, .38), .014, flat(R), ('skin', .12))
cheeks(solid, [(-.31, .2), (.31, .2)], '#ffa48f', .05)
build('quiff', lambda p: smin([tube(p, q, r, .022) for q, r in (([(0, .02, .6), (.0, .1, .72), (.02, .2, .76)], .075), ([(-.07, .02, .6), (-.12, .09, .7), (-.18, .16, .69)], .062), ([(.07, .02, .6), (.12, .09, .7), (.18, .16, .69)], .062))], .02), (-.28, -.12, .48), (.28, .32, .88), .017, under(C, C2), WOOL)
# a mane of cream tufts down the back
stripe = lambda p: step(.15, .1, np.abs(p[..., 0])) * step(.0, -.12, p[..., 1]); MANE = shag(lambda p: solid(p) + .035, [(.35, 17), (.62, 19), (.9, 21), (1.18, 22), (1.46, 22), (1.72, 22)], polar(.28), T=.135, amp=.2, span=.42, drop=.07, q=1.7, wild=.25, amount=stripe, seed=4)
build('mane', MANE, (-.24, -.7, .02), (.24, .05, .8), .019, under(C, C2), WOOL)
build('scarf', lambda p: smin([loop(solid, -.05, .062, .1, -.06)(p), loop(solid, -.135, .072, .115, .05)(p)], .008), (-.8, -.75, -.34), (.8, .85, .12), .02, plaid(R, R2, 9, .55, -.1, .1), CLOTH)
at = on(solid, -.16, -.13, .11); build('knot', lambda p: ell(p, at, (.112, .075, .098)), at - .17, at + .17, .016, under(R, R2), CLOTH)
tail('tail', solid, at + V(0, .01, 0), -.58, .13, under(R, R2, .3), 'top0', (-.1, .12, -1), mark=(.52, .082, .012))
BEAMS = [([(-.02, 0, -.12), (.07, 0, .08), (.17, 0, .25), (.17, .0, .42), (.07, .02, .54)], .085, .085), ([(.12, 0, .16), (.29, .02, .18), (.38, .03, .31)], .07, .075)]
for i, s in enumerate((-1, 1)):
    g = top(i + 1); A = antler('antler', s, None, BEAMS, B, B2, g)
    low = lambda p: .37 - .15 * step(.2, .29, s * p[..., 0]) + .022 * np.cos(p[..., 0] * 48 + 1) + .018 * np.cos(p[..., 1] * 44) # where the snow ends, in drips
    build('snow', lambda p: -smin([-(A(p) - .034 - .012 * np.cos(p[..., 0] * 24) * np.cos(p[..., 1] * 22)), p[..., 2] * -1 * -1 - low(p)], .03) * .8, (-.55, -.18, .12), (.55, .22, .72), .02, under(SNOW, SNOW2), WOOL, g)
    ear = lambda p: ell(p, (0, 0, .15), (.12, .065, .2)); dish = lambda p: ell(p, (0, .075, .16), (.082, .062, .15))
    build('ear', lambda p: ss(ear(p), dish(p), .02), (-.18, -.14, -.12), (.18, .16, .42), .016, flat(T), FURRY, top(i + 3), paint=[(lambda p: dish(p) - .008, '#ffc9b0')])
build('puff', wool([(V(0, .0, .06), .105)] + [(V(math.sin(a) * .07, math.cos(a) * .07, .08 + .05 * (k % 2)), .06) for k, a in enumerate(np.linspace(0, 6.283, 8)[:7])] + [(V(0, 0, .17), .06)], .025), (-.2, -.2, -.1), (.2, .2, .3), .018, under(C, C2), WOOL, 'top5')
arms(T, D, thick=.105, wrist=-.27); cuffs(C, C2)
def leg(s, g):
    build(g, lambda p: cone(p, (0, 0, .12), (0, 0, -.3), .18, .15), *LB, .026, ground(T, T2, .0, -.4), FURRY, g)
    ringwool(g + 'c', lambda a: V(math.sin(a) * .15, math.cos(a) * .15, -.215), 11, .07, g, C, C2, 5 + s, rows=((.03, .9), (-.03, 1)))
    hoof = lambda p: flatfoot(smin([cone(p, (x * .5, .0, -.3), (x, .1, -.4), .12, .115) for x in (-.075, .075)], .022), p, k=.02)
    build(g + 'h', hoof, *LB, .022, under(D, D2), ('toy', .3), g)
legs(leg)
finish('reindeer', [eye(solid, s * .175, .375, .135, open=1.05, out=.45) for s in (-1, 1)], [tops_at(tuple(at + V(0, .01, 0)), (-.1, .12, -1), .4, 55, .5)] + [tops_at((s * .2, -.03, .55), (0, 0, 1), .5, 150, .5) for s in (-1, 1)] + [tops_at((s * .43, -.02, .34), (s, .05, .16), .32, 70) for s in (-1, 1)] + [tops_at((0, -.47, -.4), (0, -1, .35), .25, 70)], lid='#e0a878', warm='#7a3a3a', wide=.45, pic=(.22, 1.14), armat=(.48, -.2))
