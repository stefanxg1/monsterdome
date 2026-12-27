"""The podium at the end of a show: one round vinyl mat and three plain foam blocks with a soft number on the front."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soft; from soft import *

line = EDGE + BASE; Shape().lathe([(12 + x, .75 + y) for x, y in line][::-1], lambda i, j: BLUE if i >= len(BASE) - 1 else CREAM, n=144, seams=[len(line) - 1 - k for k in PIPED]).done('stage')

arc = lambda cx, cz, r, a, b, n=14: [(cx + math.cos(t) * r, cz + math.sin(t) * r) for t in np.radians(np.linspace(a, b, n))]
DIGITS = [[[(-.2, .27), (.02, .46), (.02, -.46)], [(-.22, -.46), (.26, -.46)]], [arc(0, .2, .27, 165, -35) + [(-.27, -.46), (.3, -.46)]], [arc(-.02, .22, .24, 150, -80), arc(-.02, -.21, .27, 80, -150)]] # 1, 2 and 3
for i, (h, size, c) in enumerate(((2.4, 1.25, GOLD), (1.5, .95, PINK), (.9, .56, ORANGE))):
    side = lip + [(.035, z) for z in np.linspace(-.5, -h + .5, max(2, int(h / .4)))] * (h > 1.2) + [(x, -h - y) for x, y in lip[::-1]]
    g = slab(Shape(), 3, 3, c, z=h / 2, edge=side, base=[], pipes=(3, len(side) - 4), R=.66)
    for path in DIGITS[i]:
        p = np.array(path) * size; l = np.r_[0, np.cumsum(ln(np.diff(p, axis=0)))]; at = np.linspace(0, l[-1], 40); p = np.stack([np.interp(at, l, p[:, k]) for k in (0, 1)], 1); g.tube([(x, -1.52, z) for x, z in p], .115 * size, WHITE, 18)
    g.done(f'step_{i}')
ship('podium')
show('podium1', {'stage': (0, 2, -.75), 'step_0': (0, 4, 1.2), 'step_1': (-3.2, 4, .75), 'step_2': (3.2, 4, .45)}, (3, -15, 6), (0, 3, .8)); print('PROBE done', round(time.time() - T0, 1))
