import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
C, R, B = '#fff0d8', '#f0443f', '#8a5230'
solid = lambda p: su(ell(p, (0, 0, -.27), (.52, .48, .42)), ell(p, (0, 0, .12), (.42, .4, .42)), .18)
m = Mouth(solid, -.06, .1, .075, 1.5)
build('body', lambda p: m.carve(solid(p), p), (-.7, -.7, -.8), (.7, .7, .7), .034, lambda p, n: m.paint(p, mix(flat(C)(p, n), rgb('#f3d3a8'), step(-.2, -.65, p[:, 2]) * .6)), SKIN, shut=m.shut)
m.fit(tongue=True)
capd = lambda p: ss(su(ell(p, (0, 0, .06), (.74, .71, .48)), ring(p, (0, 0, .02), .625, .095), .06), ell(p, (0, 0, -.2), (.645, .61, .29)), .05)
build('cap', capd, (-1, -1, -.25), (1, 1, .7), .046, lambda p, n: mix(flat(R)(p, n), mix(flat('#d9a878')(p, n), rgb('#b98252'), .5 + .5 * np.cos(np.arctan2(p[:, 0], p[:, 1]) * 26)), (n[:, 2] < -.25) * (np.hypot(p[:, 0], p[:, 1]) < .66)), SKIN, 'top0')
S = [((0, .1, 1), .17), ((.75, .6, .62), .15), ((-.7, .7, .5), .15), ((.1, 1, .5), .13), ((-.85, -.3, .6), .16), ((.5, -.7, .7), .17), ((-.25, -.95, .45), .14), ((.95, -.1, .3), .11), ((-.95, .3, .15), .1)]
build('spots', dots(lambda p: ell(p, (0, 0, .06), (.74, .71, .48)), S, .032), (-1, -1, -.1), (1, 1, .7), .03, flat('#fff8ee'), SKIN, 'top0')
sn = unit((.62, 0, .72)); band = lambda p: np.maximum(np.hypot((solid(p) - .004) / .5, (p - V(0, 0, -.2)) @ V(-sn[2], 0, sn[0])) * .6 - .024, p[..., 2] - .45)
build('strap', band, (-.7, -.65, -.75), (.7, .65, .5), .026, flat(B), TOY)
by = front(solid, -.24, -.38) + .02
build('bag', lambda p: rbox(p, (-.24, by, -.38), (.17, .075, .12), .05), (-.5, by - .15, -.6), (0, by + .15, -.2), .024, flat('#9c5f38'), TOY)
build('flap', lambda p: rbox(p, (-.24, by + .012, -.33), (.18, .08, .075), .04), (-.5, by - .15, -.5), (0, by + .15, -.2), .022, flat(B), TOY)
build('badge', lambda p: np.maximum(ell(p, (-.24, by + .085, -.37), (.062, .03, .055)), -(p[..., 2] + .38)), (-.35, by, -.45), (-.15, by + .15, -.28), .013, flat(R), TOY)
build('stem', lambda p: ell(p, (-.24, by + .08, -.4), (.032, .03, .04)), (-.35, by, -.47), (-.15, by + .15, -.33), .013, flat('#fff8ee'), TOY)
limbs(C, C, C, C, .1)
finish('shroom', [eye(solid, s * .15, .07, .078, dot=True, out=.45) for s in (-1, 1)], [tops_at((0, 0, .5), (0, 0, 1), .22, 240)], warm='#8a4a5a', wide=0.95)
