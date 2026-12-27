"""Punch Alley: the pieces the second race has for itself; gates, spinners, hammers and clouds come from candy.py. Only what hits you is striped."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soft; from soft import *
CORAL, HOT, RED = map(rgb, ('#ff5537', '#d81e6c', '#ee3d3a'))

for name, w, d, c in (('coral_14x20', 14, 20, CORAL), ('coral_14x71', 14, 7.1, CORAL), ('yellow_6x28', 6, 28, YELLOW), ('coral_14x6', 14, 6, CORAL), ('coral_14x25', 14, 25, CORAL), ('coral_14x92', 14, 9.2, CORAL), ('yellow_42x16', 4.2, 16, YELLOW), ('coral_16x174', 16, 17.4, CORAL)): slab(Shape(), w, d, c, z=.75).done(name)
thin = lambda t: lip + [(x, -t - y) for x, y in lip[::-1]]
slab(Shape(), 5, 5, ORANGE, z=.4, edge=thin(.8), base=[], pipes=(3, 14), R=.62).done('slide')
foam = [(-.4, 0), (-.16, 0), (-.08, -.018), (-.02, -.07), (0, -.15), (0, -.45), (-.02, -.53), (-.08, -.582), (-.16, -.6), (-.4, -.6)] # a plain foam tile with round edges
for tag, c in (('', MINT), ('_hot', PINK)): slab(Shape(), 3, 3, c, z=.3, edge=foam, base=[], pipes=(0,), R=.42).done('tile' + tag)

# A padded punch: danger stripes wind round it slantwise, its front is one plain cushion. It comes out of a hard plastic box on the right; side -1 is the box on the left
def punch(side, half=(1.5, .9, .95), r=.34, n=96, bands=6):
    g = Shape(); L, hy, hz = half; ring = []
    for q, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): ring += [(a * (hy - r) + math.cos(t) * r, b * (hz - r) + math.sin(t) * r) for t in q * math.pi / 2 + np.linspace(0, math.pi / 2, 7)]
    ring = np.array(ring); go = np.r_[0, np.cumsum(ln(np.diff(np.r_[ring, ring[:1]], axis=0)))]; at = np.sort(np.r_[go[:-1], np.setdiff1d(np.round(np.linspace(0, go[-1], n, endpoint=False), 4), np.round(go, 4))]); ring = np.stack([np.interp(at, go, np.r_[ring, ring[:1]][:, k]) for k in (0, 1)], 1); m = len(at); at = np.r_[at, go[-1]]
    flat = L - .3; wide = go[-1] / bands # one turn round the block is a whole number of stripes, so they meet
    puff = lambda x: 1 + .05 * (1 - (x / L) ** 2)
    ends = [(flat + .3 * math.sin(t), 1 - .3 * (1 - math.cos(t)) / .9) for t in np.linspace(0, math.pi / 2, 7)]
    def skin(rows, colour): # rows of (x, y, z) with their own colour, leaving out what has no width
        b = len(g.P); g.P += [p for row in rows for p in row]
        for i in range(len(rows) - 1):
            for j in range(m):
                k = (j + 1) % m; f = [b + i * m + j, b + i * m + k, b + (i + 1) * m + k, b + (i + 1) * m + j]
                if abs(g.P[f[3]][0] - g.P[f[0]][0]) + abs(g.P[f[2]][0] - g.P[f[1]][0]) < 1e-4: continue
                g.F.append(f); g.C.append(colour(i)); g.U += [(at[j], flat - abs(g.P[f[0]][0])), (at[j + 1], flat - abs(g.P[f[1]][0])), (at[j + 1], flat - abs(g.P[f[2]][0])), (at[j], flat - abs(g.P[f[3]][0]))]
    xs = lambda i, j: float(np.clip(-flat + i * wide / 2 - at[j] / go[-1] * wide * 2, -flat, flat))
    count = int((2 * flat + 2 * wide) / (wide / 2)) + 2
    skin([[(side * xs(i, j), ring[j][0] * puff(xs(i, j)), ring[j][1] * puff(xs(i, j))) for j in range(m)] for i in range(count)], lambda i: PINK if i % 2 else WHITE)
    for s in (-1, 1): g.rows([[(side * s * x, y * k * puff(flat), z * k * puff(flat)) for y, z in ring] for x, k in ends] + [[(side * s * (L + .03), y * k, z * k) for y, z in ring] for k in (.4, .1)], PINK, ends=(False, True), seam=lambda i, j: (at[j], i * .08))
    g.tube([(side * x, 0, 0) for x in np.linspace(1.3, 3.4, 4)], .42, CREAM, 24, seams=(.45,), step=.6, pinch=.12); return g
for side, tag in ((1, 'r'), (-1, 'l')):
    punch(side).done(f'punch_{tag}')
    g = Shape().block((0, 0, 0), (1.8, 1.35, 1.7), .42, BLUE, 6).block((side * -1.72, 0, .62), (.26, 1.16, 1.18), .24, HOT, 5).tube([(side * x, 0, .65) for x in np.linspace(1.5, 2.6, 4)], .82, BLUE, 32); g.tube([(0, 0, z) for z in np.linspace(-9, -1.6, 5)], .5, CREAM, 28).done(f'house_{tag}')

# A bounce pad: a blown up ring round a soft cushion
g = Shape(); a = np.linspace(-.5 * math.pi, 1.5 * math.pi, 17)[:-1]; g.rows([[(math.cos(t) * (1.34 + .24 * math.cos(q)), math.sin(t) * (1.34 + .24 * math.cos(q)), .02 + .2 * math.sin(q)) for t in np.arange(56) / 56 * TAU] for q in np.r_[a, a[0] + TAU]], YELLOW); g.lathe([(1.2, -.1), (1.2, .08), (1.08, .1), (.8, .135), (.45, .15), (.001, .155)], MINT, n=56, seams=(1,)).done('pad')
# The bar over your head, on a mast that stands on the spinner below
g = Shape(); g.tube([(0, 0, z) for z in np.linspace(1.3, 2.4, 3)], .24, CREAM, 20).ball((0, 0, 2.5), .62, YELLOW, 32, 18); g.tube([(x, 0, 2.5) for x in np.linspace(-6.2, 6.2, 71)], .33, cane, 24, twist=1.5, ribs=8, puff=.07).done('spinner_high')

# Far away in the slime: boxing gloves for the red and the blue corner, and tall blown up bags
fist = [(0, .1, 6.2, 2.9), (0, -.05, 7.2, 3.05), (0, -.3, 8.0, 2.85), (0, 0, 4.9, 2.55), (0, 0, 3.7, 2.35), (0, 0, 2.9, 2.2), (2.2, -1.3, 5.0, 1.25), (2.7, -1.7, 5.8, 1.3), (2.85, -1.9, 6.6, 1.3), (2.7, -2.1, 7.4, 1.2)]
for tag, c in (('red', RED), ('blue', BLUE)): melt(f'glove_{tag}', fist, c, voxel=.16, smooth=16, ratio=.09)
Shape().lathe([(0.001, -3), (2.0, -3), (2.2, -1), (2.25, .6), (2.35, 1.2), (2.3, 1.5), (2.2, 1.62), (2.42, 1.75), (2.62, 2.05), (2.66, 2.4), (2.55, 2.75), (2.3, 2.95), (1.6, 3.0)], CREAM, n=64, seams=(6,)).done('cuff')
for tag, c in (('lilac', LILAC), ('gold', GOLD)): Shape().tube([(0, 0, z) for z in np.linspace(0, 11, 6)], 2.1, c, 44, seams=(.3, .56, .82), step=.8, pinch=.1).done(f'bag_{tag}')
ship('punch')
show('punch1', {'coral_14x20': (0, 0, -.75), 'yellow_6x28': (0, 26, -.75), 'house_r': (5.9, 16, .5), 'punch_r': (1.5, 16, 1.15), 'house_l': (-5.9, 22, .5), 'punch_l': (-5.2, 22, 1.15), 'pad': (-4, -5, .08), 'tile': (2, -6, -.1), 'tile_hot': (5.4, -6, -.1), 'slide': (12, 0, -.4), 'spinner_high': (0, 2, 0), 'glove_red': (-16, 22, -3), 'cuff': (-16, 22, -3), 'bag_lilac': (17, 26, -5)}, (4, -28, 10), (0, 4, 1)); print('PROBE done', round(time.time() - T0, 1))
