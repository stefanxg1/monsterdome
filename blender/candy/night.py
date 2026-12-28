"""Midnight Mayhem: the pieces the third race has for itself; gates, ramp, balls and clouds come from candy.py, the tiles from punch.py. Only what hits you is striped."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soft; from soft import *
VIOLET, AQUA, MOON = map(rgb, ('#6a40e0', '#23b9d6', '#ffd257'))

for name, w, d, c in (('violet_14x18', 14, 18, VIOLET), ('violet_14x76', 14, 7.6, VIOLET), ('violet_14x7', 14, 7, VIOLET), ('violet_14x94', 14, 9.4, VIOLET), ('violet_14x8', 14, 8, VIOLET), ('violet_16x174', 16, 17.4, VIOLET), ('aqua_96x26', 9.6, 26, AQUA), ('aqua_32x24', 3.2, 24, AQUA), ('aqua_12x28', 12, 28, AQUA)): slab(Shape(), w, d, c, z=.75).done(name)

# A rolling log: one plain colour, sewn from eight long pieces with cream piping between them, so you see which way it turns. It stands upright here, the game lays it down
def log(L, R=3, gores=8):
    near = [0, .025, .05, .075, .11, .16, .24, .36]; part = TAU * R / gores; line = [k * part + q for k in range(gores) for q in near + list(np.linspace(.6, part - .6, 7)) + [part - q for q in near[:0:-1]]]
    gap = [min(q % part, part - q % part) for q in line]; dip = lambda q: .035 * math.exp(-((q - .075) / .05) ** 2) - (.02 if q < .05 else 0) # a groove on both sides of the piping
    prof = [(1.4, -L / 2 + .02), (2.3, -L / 2), (2.62, -L / 2 + .03), (2.84, -L / 2 + .13), (2.96, -L / 2 + .31), (3, -L / 2 + .56)]; prof += [(3, z) for z in np.linspace(-L / 2 + 1.2, L / 2 - 1.2, int(L / 1.3))] + [(r, -z) for r, z in prof[::-1]]
    return Shape().rows([[(math.cos(l / R) * (r - dip(g)), math.sin(l / R) * (r - dip(g)), z) for l, g in zip(line, gap)] for r, z in prof], lambda i, j: CREAM if min(gap[j], gap[(j + 1) % len(gap)]) < .03 and max(gap[j], gap[(j + 1) % len(gap)]) < .06 or prof[i][0] < 2.2 or prof[i + 1][0] < 2.2 else ORANGE, ends=(True, True), seam=lambda i, j: (prof[i][1], max(0, gap[j % len(gap)] - .05)))
log(15.7).done('log_0'); g = log(15.6)
for k in (1, -1): g.tube([(k * 3.02, 0, -k * 3.9 + z) for z in np.linspace(-3.05, 3.05, 40)], .3, cane, 24, twist=1.5, ribs=8, puff=.07) # these sweep you off your feet
g.done('log_2')

# A windmill: four striped paddles on a soft hub, in a frame that stands in the slime
g = Shape(); wing = cushion((1.95, .27, .46), .2, bands=2)
for i in range(4): a = i * math.pi / 2; g.put(wing, lambda x, y, z: (-math.sin(a) * (x + 2.1) + math.cos(a) * z, y, math.cos(a) * (x + 2.1) + math.sin(a) * z))
g.ball((0, 0, 0), .84, YELLOW, 36, 20).done('sails')
g = Shape()
for k in (-1, 1): g.tube([(k * 5.4, 0, z) for z in np.linspace(-9, 7.9, 8)], .4, CREAM, 28, seams=(.3, .6), step=1.6, pinch=.12).ball((k * 5.4, 0, 8.1), .74, ORANGE, 26, 14).ball((k * 5.4, .3, 4.5), .66, ORANGE, 26, 14)
g.tube([(x, .8, 4.5) for x in np.linspace(-5.4, 5.4, 6)], .26, CREAM, 24).tube([(0, y, 4.5) for y in (0, .4, .8)], .3, CREAM, 24).done('mill')

# A turntable without a gumdrop, and the shorter cane that spins on it
wave = lambda a: 1 + .035 * abs(math.cos(a * 7)) ** .8
Shape().lathe([(0.001, -.55), (3.5, -.55), (3.95, -.42), (4.1, -.16), (4.12, 0), (4.06, .14), (4.0, .19), (4.05, .25), (4.03, .33), (3.95, .385), (3.85, .395), (3.78, .37), (3.7, .392), (3.6, .4), (1.7, .4), (.7, .4), (.001, .4)], YELLOW, n=168, wave=wave, seams=(6, 11)).done('table_plain')
Shape().lathe(drop(.98, 1.62), CREAM, n=40).tube([(x, 0, .55) for x in np.linspace(-3.7, 3.7, 43)], .33, cane, 24, twist=1.5, ribs=8, puff=.07).done('spinner_short')

# A fan of smooth hard plastic: the ring on its pole, and the blades
def donut(g, R, r, colour, f, n=72, m=16, flat=1): return g.rows([[f(math.cos(t) * (R + r * math.cos(q)), math.sin(t) * (R + r * math.cos(q)), r * flat * math.sin(q)) for t in np.arange(n) / n * TAU] for q in np.linspace(0, TAU, m + 1)], colour)
g = donut(Shape(), 2.55, .34, BLUE, lambda a, b, c: (c, a, 5 + b), flat=1.7); g.tube([(0, 0, z) for z in np.linspace(-6, 2.2, 6)], .3, CREAM, 24).lathe([(.3, -.35), (.52, -.28), (.6, 0), (.52, .24), (.3, .3)], BLUE, (0, 0, 2.05), 28)
for k in (0, 1, 2): a = k * TAU / 3 + math.pi / 2; g.tube([(-.34, math.cos(a) * q, 5 + math.sin(a) * q) for q in np.linspace(0, 2.5, 4)], .09, CREAM, 12)
g.done('fan'); g = Shape(); petal = Shape().ball((0, 0, 0), 1, YELLOW, 24, 16)
for k in range(5):
    a = k * TAU / 5
    def turn(x, y, z): x, y, z = x * .09, y * .5 * (1 + .25 * z), z * .98 + 1.18; x, y = x * .85 - y * .5, y * .85 + x * .5; return x, y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    g.put(petal, turn)
g.ball((0, 0, 0), .46, ORANGE, 28, 16).done('blades')

# Rolls that come towards you, a long one and one for half the width; and a lift on its mast
for tag, h in (('', 5.5), ('_half', 2.6)): Shape().tube([(x, 0, 0) for x in np.linspace(-h, h, int(h * 11))], .5, cane, 24, twist=1, ribs=8, puff=.06).done('roller' + tag)
lift = lip + [(x, -.8 - y) for x, y in lip[::-1]]; slab(Shape(), 5, 5, LILAC, z=.4, edge=lift, base=[], pipes=(3, 14), R=.62).tube([(0, 0, z) for z in np.linspace(-15, -.45, 8)], .5, CREAM, 28, seams=(.3, .6), step=1.6, pinch=.12).done('lift')

# Far away in the slime: lanterns in the shape of a moon and a ringed planet, on masts
t = np.linspace(0, 1, 64); a = math.radians(52) + t * math.radians(256); R = 3.3 - .35 * np.sin(t * math.pi)
Shape().tube(np.stack([np.cos(a) * R, a * 0, np.sin(a) * R], 1), .1 + 1.75 * np.sin(t * math.pi) ** .85, MOON, 36).done('moon')
g = Shape().ball((0, 0, 0), 2.9, LILAC, 56, 32); donut(g, 4.4, .42, ROSE, lambda a, b, c: (a, b * .94 - c * .34, c * .94 + b * .34), flat=.45).done('planet')
Shape().tube([(0, 0, z) for z in np.linspace(0, 13, 8)], .42, CREAM, 24, seams=(.5,), step=1.8, pinch=.12).done('mast')
ship('night')
show('night1', {'violet_14x18': (0, 0, -.75), 'log_0': (-13, 6, 0), 'log_2': (13, 6, 0), 'aqua_96x26': (0, 24, -.75), 'sails': (0, 14, 4.5), 'mill': (0, 14, 0), 'table_plain': (-3, -4, .5), 'spinner_short': (-3, -4, .9), 'fan': (4.5, -3, 0), 'blades': (4.5, -3, 5), 'moon': (-19, 26, 9), 'planet': (20, 26, 9)}, (5, -34, 12), (0, 4, 2.5)); print('PROBE done', round(time.time() - T0, 1))
