"""Punch Alley: the pieces the second race has for itself; gates, spinners, hammers and clouds come from candy.py. Only what hits you is striped."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soft; from soft import *
CORAL, HOT, RED = map(rgb, ('#ff5537', '#d81e6c', '#ee3d3a'))

for name, w, d, c in (('coral_14x20', 14, 20, CORAL), ('coral_14x71', 14, 7.1, CORAL), ('yellow_6x28', 6, 28, YELLOW), ('coral_14x6', 14, 6, CORAL), ('coral_18x25', 18, 25, CORAL), ('coral_14x92', 14, 9.2, CORAL), ('yellow_42x16', 4.2, 16, YELLOW), ('coral_16x174', 16, 17.4, CORAL), ('yellow_14x24', 14, 24, YELLOW)): slab(Shape(), w, d, c, z=.75).done(name)
thin = lambda t: lip + [(x, -t - y) for x, y in lip[::-1]]
slab(Shape(), 5, 5, ORANGE, z=.4, edge=thin(.8), base=[], pipes=(3, 14), R=.62).done('slide')
foam = [(-.4, 0), (-.16, 0), (-.08, -.018), (-.02, -.07), (0, -.15), (0, -.45), (-.02, -.53), (-.08, -.582), (-.16, -.6), (-.4, -.6)] # a plain foam tile with round edges
for tag, c in (('', MINT), ('_hot', PINK)): slab(Shape(), 3, 3, c, z=.3, edge=foam, base=[], pipes=(0,), R=.42).done('tile' + tag)

# A padded punch comes out of a hard plastic box on the right; side -1 is the box on the left
for side, tag in ((1, 'r'), (-1, 'l')):
    cushion((1.5, .9, .95), .34, side=side).tube([(side * x, 0, 0) for x in np.linspace(1.3, 3.4, 4)], .42, CREAM, 24, seams=(.45,), step=.6, pinch=.12).done(f'punch_{tag}')
    g = Shape().block((0, 0, 0), (1.8, 1.35, 1.7), .42, BLUE, 6).block((side * -1.72, 0, .62), (.26, 1.16, 1.18), .24, HOT, 5).tube([(side * x, 0, .65) for x in np.linspace(1.5, 2.6, 4)], .82, BLUE, 32); g.tube([(0, 0, z) for z in np.linspace(-9, -1.6, 5)], .5, CREAM, 28).done(f'house_{tag}')

# A bounce pad: a blown up ring round a soft cushion
g = Shape(); a = np.linspace(-.5 * math.pi, 1.5 * math.pi, 17)[:-1]; g.rows([[(math.cos(t) * (1.34 + .24 * math.cos(q)), math.sin(t) * (1.34 + .24 * math.cos(q)), .02 + .2 * math.sin(q)) for t in np.arange(56) / 56 * TAU] for q in np.r_[a, a[0] + TAU]], YELLOW); g.lathe([(1.2, -.1), (1.2, .08), (1.08, .1), (.8, .135), (.45, .15), (.001, .155)], MINT, n=56, seams=(1,)).done('pad')
# The bar over your head, on a mast that stands on the spinner below
g = Shape(); g.tube([(0, 0, z) for z in np.linspace(1.3, 2.4, 3)], .24, CREAM, 20).ball((0, 0, 2.5), .62, YELLOW, 32, 18); g.tube([(x, 0, 2.5) for x in np.linspace(-6.2, 6.2, 71)], .33, cane, 24, twist=1.5, ribs=8, puff=.07).done('spinner_high')

# A turnstile: four padded wings round a post. And the block that pops up out of the floor
g = Shape(); wing = Shape().block((0, 0, 0), (.95, .21, .94), .2, BLUE, 6) # it only pushes, so no stripes
for i in range(4): a = i * math.pi / 2; g.put(wing, lambda x, y, z: (math.cos(a) * (x + 1.13) - math.sin(a) * y, math.sin(a) * (x + 1.13) + math.cos(a) * y, z + 1.12))
g.tube([(0, 0, z) for z in np.linspace(.1, 2.1, 5)], .3, CREAM, 28).ball((0, 0, 2.35), .5, YELLOW, 32, 18).done('turnstile')
cushion((1.6, .72, .9), .3).done('popup')

# Far away in the slime: boxing gloves for the red and the blue corner, and tall blown up bags
fist = [(0, .1, 6.2, 2.9), (0, -.05, 7.2, 3.05), (0, -.3, 8.0, 2.85), (0, 0, 4.9, 2.55), (0, 0, 3.7, 2.35), (0, 0, 2.9, 2.2), (2.2, -1.3, 5.0, 1.25), (2.7, -1.7, 5.8, 1.3), (2.85, -1.9, 6.6, 1.3), (2.7, -2.1, 7.4, 1.2)]
for tag, c in (('red', RED), ('blue', BLUE)): melt(f'glove_{tag}', fist, c, voxel=.16, smooth=16, ratio=.09)
Shape().lathe([(0.001, -3), (2.0, -3), (2.2, -1), (2.25, .6), (2.35, 1.2), (2.3, 1.5), (2.2, 1.62), (2.42, 1.75), (2.62, 2.05), (2.66, 2.4), (2.55, 2.75), (2.3, 2.95), (1.6, 3.0)], CREAM, n=64, seams=(6,)).done('cuff')
for tag, c in (('lilac', LILAC), ('gold', GOLD)): Shape().tube([(0, 0, z) for z in np.linspace(0, 11, 6)], 2.1, c, 44, seams=(.3, .56, .82), step=.8, pinch=.1).done(f'bag_{tag}')
ship('punch')
show('punch1', {'coral_14x20': (0, 0, -.75), 'yellow_6x28': (0, 26, -.75), 'house_r': (5.9, 16, .5), 'punch_r': (1.5, 16, 1.15), 'house_l': (-5.9, 22, .5), 'punch_l': (-5.2, 22, 1.15), 'pad': (-4, -5, .08), 'tile': (2, -6, -.1), 'tile_hot': (5.4, -6, -.1), 'slide': (12, 0, -.4), 'spinner_high': (0, 2, 0), 'glove_red': (-16, 22, -3), 'cuff': (-16, 22, -3), 'bag_lilac': (17, 26, -5)}, (4, -28, 10), (0, 4, 1)); print('PROBE done', round(time.time() - T0, 1))
