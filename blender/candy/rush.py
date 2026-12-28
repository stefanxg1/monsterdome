"""Turbo Tumble and Sticky Situation: the pieces the two longest races have for themselves; gates, bumpers and clouds come from candy.py and punch.py.
Blue is what makes you fast, purple belts carry you back, green slime sticks, and only what hits you is striped."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soft; from soft import *
TANG, PURPLE, AQUA, ICE, GOOEY, SEA, RED, DARK = map(rgb, ('#f58a2c', '#7a55e6', '#1fb0d0', '#9fe2f8', '#72cf1c', '#1fb5c9', '#f4503f', '#3a1a5e'))
tag = lambda *q: 'x'.join(str(k).replace('.', '') for k in q)
def donut(g, R, r, colour, f, n=72, m=16, flat=1): return g.rows([[f(math.cos(t) * (R + r * math.cos(q)), math.sin(t) * (R + r * math.cos(q)), r * flat * math.sin(q)) for t in np.arange(n) / n * TAU] for q in np.linspace(0, TAU, m + 1)], colour)
lift = lambda h: lambda a, b, c: (a, b, c + h)

# ── Floors
for w, ds, name, c in ((14, (46, 9, 8, 11), 'tang', TANG), (16, (17.4,), 'tang', TANG), (7, (10,), 'blue', BLUE), (14, (58, 9, 7, 8, 8.4, 11), 'lilac', LILAC), (10, (7,), 'lilac', LILAC), (16, (17.4,), 'lilac', LILAC), (8, (30,), 'yellow', YELLOW), (14, (34,), 'ice', ICE)):
    for d in ds: slab(Shape(), w, d, c, z=.75).done(f'{name}_{tag(w, d)}')

# ── Belts: a mat between two rails, and the arrows that ride on it
for kind, w, d, c in (('fast', 5.6, 13, AQUA), ('slow', 5.6, 13, PURPLE), ('slow', 12.6, 26, PURPLE)):
    g = slab(Shape(), w, d, c, z=.75)
    for k in (-1, 1): g.tube([(k * (w / 2 - .06), y, .78) for y in np.linspace(-d / 2 + .3, d / 2 - .3, 8)], .17, CREAM, 14)
    g.done(f'belt_{kind}_{tag(w, d)}')
def chevron(g, y, z, colour, way=1, wide=.82, r=.2, flat=.42):
    c = Shape().tube([(-wide, -.36 * way, 0), (-wide * .5, 0, 0), (-.12, .3 * way, 0), (0, .37 * way, 0), (.12, .3 * way, 0), (wide * .5, 0, 0), (wide, -.36 * way, 0)], r, colour, 14); return g.put(c, lambda a, b, h: (a, b + y, h * flat + z))
chevron(Shape(), 0, .02, CREAM).done('tip_fast'); chevron(Shape(), 0, .02, LILAC, -1).done('tip_slow')

# ── Things that make you fast: arrows on the floor, a turngate, a slide
g = Shape().block((0, 0, .02), (1.75, 1.55, .13), .13, AQUA, 6)
for k in (-1, 0, 1): chevron(g, k * .88 - .02, .13, WHITE if k < 1 else YELLOW, wide=1.05, r=.2, flat=.5)
g.done('boost')
g = Shape().lathe([(.001, 0), (.78, 0), (.8, .12), (.62, .3), (.5, .6), (.5, 1.35), (.62, 1.6), (.74, 1.8), (.7, 2.05), (.45, 2.25), (.001, 2.32)], YELLOW, n=44); wing = cushion((1.27, .25, .62), .22, bands=3)
for i in range(4): a = i * math.pi / 2; g.put(wing, lambda x, y, z: (math.cos(a) * (x + 1.69) - math.sin(a) * y, math.sin(a) * (x + 1.69) + math.cos(a) * y, z + .95))
g.done('turngate')
L = math.hypot(46, 12); g = slab(Shape(), 12.6, L + .5, AQUA, z=.75)
for k in (-1, 1): g.tube([(k * 6.3, y, 1.2) for y in np.linspace(-L / 2 + .4, L / 2 - .4, 12)], .62, YELLOW, 24, seams=tuple(np.linspace(.12, .88, 6)), step=1.6, pinch=.12)
g.done('chute')
Shape().tube([(x, 0, .46) for x in np.linspace(-5.6, 5.6, 65)], .33, cane, 24, twist=1.5, ribs=8, puff=.07).done('hurdle')

# ── Things that make you slow: slime in three shapes (the same blobs as GOO in index.html), and geysers of it
GOO = [[(0, 0, 1.7), (1.7, .5, 1.15), (-1.6, -.7, 1.2), (.5, -1.7, .8)], [(0, 0, 1.35), (.9, 1.3, .95), (-1, -1.2, 1)], [(-1.7, .2, 1.25), (0, -.3, 1.45), (1.8, .3, 1.3), (3, -.4, .8)]]
for k, blobs in enumerate(GOO):
    melt(f'goo_{k}', [(x, -z, 0, r * 1.06) for x, z, r in blobs], GOOEY, voxel=.13, smooth=10, ratio=.2); me = pieces[-1].data
    for v in me.vertices: v.co.z *= .1
    me.update()
wob = lambda a: 1 + .05 * math.sin(a * 3)
Shape().lathe([(.001, -.1), (1.4, -.1), (1.42, .06), (1.3, .26), (1.0, .44), (.55, .55), (.001, .58)], GOOEY, n=52).ball((.55, .3, .42), .26, GOOEY, 18, 12).ball((-.5, -.42, .42), .32, GOOEY, 18, 12).ball((-.2, .62, .4), .18, GOOEY, 16, 10).done('geyser')
donut(Shape(), 1.5, .24, CREAM, lift(.06), n=60, m=14).done('geyser_rim')
g = Shape().lathe([(.001, 0), (1.35, 0), (1.1, .4), (.86, 1.1), (.78, 2.1), (.84, 3.0), (1.05, 3.6), (1.12, 4.0), (.85, 4.4), (.4, 4.55), (.001, 4.58)], GOOEY, n=44, wave=wob)
for a, z, r in ((.3, 4.2, .42), (2.4, 4.35, .38), (4.4, 4.1, .45), (1.4, 3.2, .3), (3.5, 2.9, .26)): g.ball((math.cos(a) * 1.02, math.sin(a) * 1.02, z), r, GOOEY, 18, 12)
g.done('spout')

# ── Things that carry you: a fan that blows up out of the slime, and a trampoline
g = donut(Shape(), 2.75, .42, YELLOW, lift(.1), n=80, m=18, flat=1.2)
for k in range(3): a = k * TAU / 3 + .5; g.tube([(math.cos(a) * 2.75, math.sin(a) * 2.75, z) for z in np.linspace(-5, -.2, 4)], .26, CREAM, 18)
for k in (0, 1): a = k * math.pi / 2 + .25; g.tube([(math.cos(a) * q, math.sin(a) * q, -.42) for q in np.linspace(-2.6, 2.6, 5)], .1, CREAM, 12)
g.done('vent'); g = Shape(); petal = Shape().ball((0, 0, 0), 1, ORANGE, 24, 16)
for k in range(4):
    a = k * TAU / 4
    def turn(x, y, z): x, y, z = x * 1.12 + 1.28, y * .55 * (1 + .25 * x), z * .1; z, y = z * .9 + y * .38, y * .92 - z * .38; return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z
    g.put(petal, turn)
g.ball((0, 0, 0), .5, CREAM, 28, 16, squash=.7).done('vent_blades')
g = Shape().lathe([(.001, -7), (.6, -7), (.6, -1.6), (.75, -1.1), (1.5, -.6), (2.2, -.35), (2.3, -.1)], CREAM, n=56).lathe([(2.3, .2), (2.25, .42), (1.2, .47), (.001, .48)], BLUE, n=64)
donut(g, 2.42, .44, YELLOW, lift(.16), n=80, m=18).done('trampoline')
# A round bumper that kicks
g = Shape().lathe([(.001, 0), (1.08, 0), (1.14, .12), (1.05, .3), (1.0, .42)], CREAM, n=48).lathe([(1.0, .4), (1.12, .5), (1.16, .8), (1.12, 1.1), (1.0, 1.2)], lambda i, j: PINK if (j // 6) % 2 else WHITE, n=48)
g.lathe([(1.0, 1.18), (1.2, 1.24), (1.26, 1.38), (1.16, 1.56), (.8, 1.75), (.35, 1.84), (.001, 1.86)], YELLOW, n=48).done('popper')

# ── Far out. Turbo Tumble: a toy rocket, a hoop on a stand and an arrow that points the way
body = [(.001, 0), (.9, 0), (1.7, .9), (2.15, 2.6), (2.2, 4.6), (1.95, 6.6)]
g = Shape().lathe(body, CREAM, n=56).lathe([(1.95, 6.6), (1.55, 8.0), (.85, 9.3), (.25, 10.0), (.001, 10.1)], RED, n=56, seams=(0,)); donut(g, 2.02, .2, YELLOW, lift(6.5), n=56, m=12)
g.ball((0, -2.05, 4.6), .85, BLUE, 28, 18, squash=1); g2 = donut(Shape(), .92, .2, YELLOW, lambda a, b, c: (a, -2.2 - c, 4.6 + b), n=48, m=12); g.put(g2, lambda x, y, z: (x, y, z))
for k in range(3):
    a = k * TAU / 3 + math.pi / 2; fin = Shape().tube([(1.7, 0, 3.0), (2.6, 0, 2.2), (3.3, 0, 1.0), (3.4, 0, -.4)], [.35, .62, .66, .45], RED, 22); g.put(fin, lambda x, y, z: (math.cos(a) * x - math.sin(a) * y, math.sin(a) * x + math.cos(a) * y, z))
g.lathe([(.001, -2), (.5, -1.6), (.95, -.7), (.9, .1), (.001, .15)], GOLD, n=36).done('rocket')
g = donut(Shape(), 4.4, .8, SEA, lambda a, b, c: (a, c, 6.6 + b), n=90, m=22); g.tube([(0, 0, z) for z in (-2, 0, 1.6)], .5, CREAM, 24).lathe([(.001, -.3), (1.3, -.2), (1.2, .5), (.5, 1.0)], CREAM, n=40).done('hoop')
g = Shape().tube([(0, 0, z) for z in np.linspace(-2, 5.4, 6)], .42, CREAM, 24).tube([(0, -2.4, 6.4), (0, 1.6, 6.4)], .85, YELLOW, 30); g.tube([(0, .4, 9.0), (0, 1.9, 7.8), (0, 3.2, 6.6), (0, 3.3, 6.4), (0, 3.2, 6.2), (0, 1.9, 5.0), (0, .4, 3.8)], .85, YELLOW, 30)
Shape().put(g, lambda x, y, z: (y, -x, z)).done('pointer')
# Sticky Situation: a snail and a flower
def snail(shell, name):
    g = Shape().tube([(-3.4, 0, .25), (-2.2, 0, .5), (0, 0, .75), (2, 0, .85), (3.1, 0, 1.4), (3.6, 0, 2.6), (3.75, 0, 3.5)], [.25, .6, .95, 1.0, .95, .85, .85], CREAM, 28); t = np.linspace(0, 1, 90); a = t * TAU * 2.1 - .6; R = 2.35 * (1 - t) ** .8 + .02
    g.tube(np.stack([np.cos(a) * R - .5, t * 0, np.sin(a) * R + 3.3], 1), 1.25 * (1 - t) ** .6 + .3, shell, 28)
    for k in (-1, 1): g.tube([(3.8, k * .4, 4.1), (4.1, k * .55, 4.9), (4.2, k * .62, 5.4)], .16, CREAM, 14).ball((4.2, k * .62, 5.6), .42, WHITE, 24, 16).ball((4.52, k * .68, 5.64), .19, DARK, 16, 10)
    g.done(name)
snail(ROSE, 'snail_rose'); snail(SEA, 'snail_sea')
def flower(petals, heart, name):
    g = Shape().tube([(0, 0, -1), (.3, 0, 3), (.1, 0, 6), (0, -.3, 8.4)], .45, MINT, 24); leaf = Shape().ball((0, 0, 0), 1, MINT, 24, 14)
    for k in (-1, 1): g.put(leaf, lambda x, y, z: (k * (1.7 + 1.6 * x) + .2, y * .75, 3.4 + z * .22 + (1.6 * x + 1.6) * .4))
    pet = Shape().ball((0, 0, 0), 1, petals, 24, 16)
    for q in range(7): a = q * TAU / 7; g.put(pet, lambda x, y, z: (math.cos(a) * (2.3 + 1.25 * x) - math.sin(a) * 1.05 * z, -.5 + y * .5, 8.8 + math.sin(a) * (2.3 + 1.25 * x) + math.cos(a) * 1.05 * z))
    g.put(Shape().ball((0, 0, 0), 1, heart, 32, 20), lambda x, y, z: (x * 1.45, y * .8 - .75, 8.8 + z * 1.45)).done(name)
flower(GOLD, ORANGE, 'flower_gold'); flower(WHITE, GOLD, 'flower_white')
ship('rush')
show('rush1', {'tang_14x11': (0, 0, -.75), 'boost': (-3.6, -2, 0), 'turngate': (2.6, 1, 0), 'belt_fast_56x13': (-2.9, 13, -.75), 'belt_slow_56x13': (2.9, 13, -.75), 'tip_fast': (-2.9, 9, 0), 'tip_slow': (2.9, 9, 0), 'hurdle': (0, 17, 0), 'rocket': (-14, 16, -4), 'hoop': (13, 20, -4), 'pointer': (13, 4, -4)}, (3, -24, 12), (0, 6, 1))
show('rush2', {'lilac_14x9': (0, 0, -.75), 'goo_0': (-3, -1, 0), 'goo_1': (3.6, -2, 0), 'goo_2': (2, 2.4, 0), 'geyser': (-4, 2.6, 0), 'geyser_rim': (-4, 2.6, 0), 'spout': (-.8, 3.2, 0), 'trampoline': (0, 9, -.5), 'popper': (5.6, 0, 0), 'vent': (7.5, 9, -1), 'vent_blades': (7.5, 9, -1), 'snail_rose': (-13, 14, -4), 'flower_gold': (-6, 20, -5), 'flower_white': (13, 20, -5), 'chute': (0, 60, -4)}, (3, -22, 12), (0, 4, 1)); print('PROBE done', round(time.time() - T0, 1))
