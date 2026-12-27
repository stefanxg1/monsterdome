"""The survival maps: Boom Lagoon (raft, cannons and what they shoot), Hop Or Flop (floor in eight pieces and two arms) and Mind The Gap (deck and the blocks its walls are made of). Only what hits you is striped."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soft; from soft import *
VIOLET, SEA, HOT, RED, DARK = map(rgb, ('#7a55e6', '#1fb5c9', '#e8307e', '#f4503f', '#3a1a5e'))
def donut(g, R, r, colour, f, n=72, m=16, flat=1): return g.rows([[f(math.cos(t) * (R + r * math.cos(q)), math.sin(t) * (R + r * math.cos(q)), r * flat * math.sin(q)) for t in np.arange(n) / n * TAU] for q in np.linspace(0, TAU, m + 1)], colour)
def round_(prof, times=3): # cuts the corners off a profile, keeping its ends
    for _ in range(times): p = np.array(prof, float); prof = [tuple(p[0])] + [tuple(q) for a, b in zip(p[:-1], p[1:]) for q in (a * .75 + b * .25, a * .25 + b * .75)] + [tuple(p[-1])]
    return prof
line = EDGE + BASE; lift = lambda h: lambda a, b, c: (a, b, c + h)

# ── Boom Lagoon: a round raft with a fat tube round it. Its floor is at .75, like all floors
g = Shape().lathe([(8.75 + x, .75 + y) for x, y in line][::-1], lambda i, j: YELLOW if i >= len(BASE) - 1 else CREAM, n=120, seams=[len(line) - 1 - k for k in PIPED])
donut(g, 9.15, .62, ORANGE, lift(.1), n=120, m=22).done('raft')
# A toy cannon on a float: the float with two cheeks, and the barrel that turns in it, pointing forward from its pivot
g = donut(Shape(), 2.6, .85, ORANGE, lift(-2.1), n=64, m=20); g.lathe([(2.3, -2.5), (2.35, -1.7), (2.2, -1.45), (1.9, -1.35), (.001, -1.35)], CREAM, n=56)
for k in (-1, 1): g.block((k * 1.72, 0, -.55), (.3, .95, 1.15), .28, YELLOW, 6).ball((k * 2.05, 0, 0), .42, ORANGE, 24, 14)
g.done('cannon_foot')
barrel = [(.001, -1.75), (.55, -1.68), (1.02, -1.42), (1.3, -.95), (1.38, -.3), (1.32, .6), (1.2, 1.5), (1.16, 2.3), (1.2, 2.75), (1.42, 2.95), (1.62, 3.2), (1.66, 3.45), (1.56, 3.7), (1.36, 3.78), (1.2, 3.7), (1.12, 3.4), (1.08, 2.2), (.001, 2.1)]
o = Shape().lathe(barrel, lambda i, j: DARK if i >= 14 else YELLOW if 8 <= i else BLUE, n=56, seams=(8,)); donut(o, 1.33, .15, YELLOW, lift(-.35), n=56, m=12).ball((0, 0, -1.85), .36, YELLOW, 24, 14)
Shape().put(o, lambda x, y, z: (x, z, -y)).done('cannon_barrel')
# What it shoots: a ball, a ring and a star, all rolling about x
Shape().ball((0, 0, 0), 1.25, lambda i, j: PINK if j // 5 % 2 else WHITE, 40, 24, turn=.55).done('shot_ball')
donut(Shape(), .88, .42, lambda i, j: PINK if j // 6 % 2 else WHITE, lambda a, b, c: (c, a, b), n=72, m=20, flat=1.15).done('shot_ring')
n = 100; reach = lambda a: .86 + .46 * (abs(((a / TAU * 5) % 1) - .5) * 2) ** 1.25; g = Shape()
g.rows([[(math.sin(q) * .52 * (1.15 - .35 * reach(a)), math.cos(a) * reach(a) * math.cos(q) ** .8, math.sin(a) * reach(a) * math.cos(q) ** .8) for a in np.arange(n) / n * TAU] for q in np.linspace(-1.5, 1.5, 17)], lambda i, j: WHITE if i in (6, 7, 8, 9) else PINK, ends=(True, True)).done('shot_star')
# Far out: blown up palms and buoys
g = Shape(); t = np.linspace(0, 1, 60); g.tube(np.stack([1.6 * t ** 2, t * 0, t * 11], 1), (.95 - .3 * t) * (.86 + .18 * np.abs(np.sin(t * math.pi * 5)) ** .5), ORANGE, 30)
for k in range(7):
    a = k * TAU / 7 + .2; q = np.linspace(0, 1, 9); r = 5 * q; z = 11.2 + 1.5 * np.sin(q * 2.2) - 2.9 * q ** 2.4; leaf = Shape().tube(np.stack([r, r * 0, z], 1), .22 + .82 * np.sin(np.clip(q * .93 + .07, 0, 1) * math.pi) ** .8, MINT, 20)
    g.put(leaf, lambda x, y, z: (1.6 + math.cos(a) * x - math.sin(a) * y, math.sin(a) * x + math.cos(a) * y, z))
for k in range(3): g.ball((1.6 + math.cos(k * 2.1) * .8, math.sin(k * 2.1) * .8, 10.5), .62, GOLD, 24, 14)
g.done('palm')
float_ = round_([(.001, -1.2), (1.5, -1.2), (2.3, -.5), (2.3, .4), (1.7, .9), (1.1, 1.0)]); Shape().lathe(float_ + [(1.0, 1.2), (.8, 2.4), (.62, 3.7), (.001, 3.8)], lambda i, j: RED if i < len(float_) else WHITE, n=56, seams=(len(float_),)).ball((0, 0, 4.5), .62, YELLOW, 24, 14).done('buoy')

# ── Hop Or Flop: an eighth of the floor, lying along +x, and the same piece in the colour that says it is about to go
def eighth(R=.45, half=TAU / 16, inner=1.15, outer=9.0, slit=.03):
    d = R + slit; r1, r0 = outer - R, inner + R; a1, a0 = half - math.asin(d / r1), half - math.asin(min(.95, d / r0)); on = lambda r, a: V(math.cos(a) * r, math.sin(a) * r); out = []
    bend = lambda p, a, b, k=7: [(p, V(math.cos(t), math.sin(t))) for t in np.linspace(a, b, k, endpoint=False)]
    out += [(on(r1, a), V(math.cos(a), math.sin(a))) for a in np.linspace(-a1, a1, 15, endpoint=False)]; out += bend(on(r1, a1), a1, half + math.pi / 2)
    A, B = on(r1, a1), on(r0, a0); m = V(math.cos(half + math.pi / 2), math.sin(half + math.pi / 2)); out += [(A + (B - A) * k / 8, m) for k in range(8)]; out += bend(B, half + math.pi / 2, math.pi)
    C, D = on(r0, -a0), on(r1, -a1); out += bend(C, math.pi, 1.5 * math.pi - half); m = V(math.cos(1.5 * math.pi - half), math.sin(1.5 * math.pi - half)); out += [(C + (D - C) * k / 8, m) for k in range(8)]; out += bend(D, 1.5 * math.pi - half, TAU - a1)
    return out
def mat_of(outline, colour, z, edge=EDGE, base=BASE, pipes=PIPED, R=.45):
    prof = edge + base; prof = [(max(x, -R + .02), y) for x, y in prof]; pos = np.array([c + n * R for c, n in outline]); along = np.r_[0, np.cumsum(ln(np.diff(np.r_[pos, pos[:1]], axis=0)))]; L = np.r_[0, np.cumsum(ln(np.diff(np.array(prof), axis=0)))]; gap = [min(abs(l - L[k]) for k in pipes) for l in L]
    return Shape().rows([[(*(c + n * (R + p[0])), z + p[1]) for c, n in outline] for p in prof], lambda i, j: colour if i < len(edge) else CREAM, ends=(True, True), flip=True, seam=lambda i, j: (along[j], gap[i] + .5))
for tag, c in (('', VIOLET), ('_hot', PINK)): mat_of(eighth(), c, .75, edge=[(x - .06, y) for x, y in EDGE], base=[(x - .12, y) for x, y in BASE]).done('petal' + tag)
Shape().lathe([(.95, -8.4), (.95, -1.2), (1.3, -.4), (1.34, 0), (1.3, .5), (1.1, .95), (.8, 1.2), (.55, 1.45), (.5, 2.1), (.7, 2.3), (.95, 2.6), (.98, 2.95), (.8, 3.3), (.45, 3.5), (.001, 3.55)], lambda i, j: CREAM if i < 2 or 6 <= i < 9 else YELLOW, n=56, seams=(6, 9)).done('hub')
Shape().tube([(x, 0, .55) for x in np.linspace(-8.6, 8.6, 99)], .33, cane, 24, twist=1.5, ribs=8, puff=.07).done('arm_low')
Shape().tube([(x, 0, 2.6) for x in np.linspace(-8.6, 8.6, 99)], .33, lambda i, j: BLUE if cane(i, j) is PINK else WHITE, 24, twist=-1.5, ribs=8, puff=.07).done('arm_high')
# Far out: soft toadstools in plain colours
for tag, c in (('rose', ROSE), ('gold', GOLD), ('sea', SEA)):
    Shape().lathe(round_([(.001, 0), (1.5, 0), (1.35, 1.2), (1.05, 3.5), (1.0, 5.6), (1.2, 6.5)], 2), CREAM, n=40).lathe(round_([(.001, 6.9), (1.3, 6.6), (3.5, 5.7), (4.3, 6.3), (4.0, 8.0), (2.6, 9.7), (.001, 9.8)]), c, n=64).done(f'shroom_{tag}')

# ── Mind The Gap: the deck, a block you can not get past and one you can jump
slab(Shape(), 12.9, 14.6, BLUE, z=.75).done('deck')
def stripes(g, half, r, at): return g.put(cushion(half, r, bands=2), lambda x, y, z: (x + at[0], y + at[1], z + at[2]))
g = Shape().block((0, 0, -.42), (1.235, .5, 1.68), .3, VIOLET, 6); stripes(g, (1.235, .56, .46), .3, (0, 0, 1.64)).done('brick_tall')
stripes(Shape(), (1.235, .52, .5), .3, (0, 0, 0)).done('brick_low')
# Far out: a giant's building blocks
Shape().block((0, 0, 0), (3, 3, 3), .7, RED, 8).done('cube'); Shape().lathe([(.001, -3), (2.5, -3), (2.9, -2.8), (3.05, -2.3)] + [(3.05, z) for z in np.linspace(-1.6, 1.6, 6)] + [(3.05, 2.3), (2.9, 2.8), (2.5, 3), (.8, 3), (.001, 3)], GOLD, n=64).done('barrel')
a = np.linspace(0, math.pi, 25); Shape().tube([(-3.4, 0, -3), (-3.4, 0, -1.5)] + [(-3.4 * math.cos(q), 0, 3.4 * math.sin(q)) for q in a] + [(3.4, 0, -1.5), (3.4, 0, -3)], 1.35, SEA, 36, seams=(.28, .5, .72), pinch=.08).done('arch')
Shape().lathe([(.001, -3), (3.0, -3), (3.3, -2.75), (3.25, -2.3)] + [(3.25 - 2.63 * k, -2.3 + 5.2 * k) for k in np.linspace(.1, 1, 8)] + [(.3, 3.2), (.001, 3.25)], ROSE, n=64).done('cone')
ship('survive')
show('survive1', {'raft': (0, 0, -.75), 'cannon_foot': (-13, 10, 1), 'cannon_barrel': (-13, 10, 1), 'shot_ball': (-3, 0, 1.25), 'shot_ring': (0, 0, 1.3), 'shot_star': (3, 0, 1.3), 'palm': (15, 14, -3), 'buoy': (13, 0, -1)}, (4, -28, 12), (0, 4, 1))
show('survive2', {'petal': (0, 0, -.75), 'petal_hot': (-10.5, 0, -.75), 'hub': (0, 0, 0), 'arm_low': (0, 1, 0), 'arm_high': (0, 2, 0), 'shroom_rose': (-14, 16, -4), 'shroom_gold': (14, 18, -4)}, (4, -20, 11), (0, 2, 1))
show('survive3', {'deck': (0, 0, -.75), 'brick_tall': (-2.5, 3, 2.1), 'brick_low': (0, 3, .5), 'cube': (-15, 14, 0), 'barrel': (-8, 22, 0), 'arch': (2, 24, 0), 'cone': (13, 16, 0)}, (5, -24, 11), (0, 4, 1)); print('PROBE done', round(time.time() - T0, 1))
