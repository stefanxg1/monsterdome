"""Candy Sprint: every piece of the first race. Only what hits you is striped."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import soft; from soft import *

for name, w, d, c in (('blue_14x54', 14, 54, BLUE), ('yellow_14x7.8', 14, 7.8, YELLOW), ('yellow_4.6x28', 4.6, 28, YELLOW), ('blue_16x28', 16, 28, BLUE), ('yellow_14x9', 14, 9, YELLOW), ('blue_16x17.4', 16, 17.4, BLUE), ('blue_14x30', 14, 30, BLUE)): slab(Shape(), w, d, c, z=.75).done(name)
r = Shape(); LEN = math.hypot(30, 9); slab(r, 13, LEN + .6, MINT, z=.75)
for k in (-1, 1): r.tube([(k * 6.5, y, 1.32) for y in np.linspace(-LEN / 2 + .1, LEN / 2 - .1, 14)], .46, CREAM, 28, seams=(.25, .5, .75), step=1.6, pinch=.12)
r.done('ramp')

for w, tag, c in ((13, 'blue', BLUE), (13, 'orange', ORANGE), (14, 'orange', ORANGE), (13, 'gold', GOLD)): # gates: a soft arch on two round feet
    g = Shape(); g.tube([(-w / 2 * math.cos(t), 0, 3.4 + 4.2 * math.sin(t) ** .9) if True else 0 for t in np.linspace(0, math.pi, 400)], .64, c, 36, caps=False, seams=(.14, .38, .62, .86), step=.5)
    for k in (-1, 1): g.tube([(k * w / 2, 0, z) for z in np.linspace(.3, 3.4, 5)], .54, CREAM, 32, seams=(.1,), step=.4); g.lathe(foot, c, (k * w / 2, 0, 0), 32); g.lathe([(.5, -.3), (.7, -.24), (.76, 0), (.7, .24), (.5, .3)], CREAM, (k * w / 2, 0, 3.45), 32)
    g.done(f'gate_{w}_{tag}')
for arms in (1, 2): # spinning canes on a gumdrop
    g = Shape(); g.lathe(drop(.98, 1.62), YELLOW, n=40)
    for i in range(arms): a = i * math.pi / arms; g.tube([(math.cos(a) * x, math.sin(a) * x, .55) for x in np.linspace(-6.2, 6.2, 71)], .33, cane, 24, twist=1.5, ribs=8, puff=.07)
    g.done(f'spinner{arms}')
Shape().tube([(0, 0, z) for z in np.linspace(-3, 2.9, 6)], .5, CREAM, 28).tube([(0, y, 3.05) for y in np.linspace(-2.6, 2.6, 6)], .3, CREAM, 18).done('post')
slab(Shape(), 12, 6, ORANGE, z=.25, edge=lip + [(x, -.5 - y) for x, y in lip[-2::-1]], base=[], pipes=(3, 13), R=.62).done('board')
g = Shape() # the frame a hammer hangs from
for k in (-1, 1): g.tube([(k * 8.4, 0, z) for z in np.linspace(-9, 9.3, 8)], .42, CREAM, 28, seams=(.5,), step=1.6, pinch=.12); g.ball((k * 8.4, 0, 9.4), .85, ORANGE, 26, 14)
g.tube([(x, 0, 9.4) for x in np.linspace(-8.2, 8.2, 6)], .36, CREAM, 28, seams=(.25, .75), step=1.4, pinch=.12).ball((0, 0, 9.4), .62, ORANGE, 26, 14).done('frame')
Shape().tube([(0, 0, z) for z in np.linspace(-6.9, -.2, 4)], .17, WHITE, 14).ball((0, 0, -7.9), 1.27, lambda i, j: PINK if j // 3 % 2 else WHITE, 48, 24, turn=1.1).done('hammer')
g = Shape() # wall with four openings, the middle of the beam at 0
for i in range(5): g.block((-7.6 + i * 3.8, 0, -2.25), (.42, .34, 2.4), .3, CREAM); 
g.block((0, 0, .1), (8.15, .55, .72), .5, BLUE, 6).done('wall')
Shape().block((0, 0, 0), (1.42, .2, 1.9), .16, ORANGE).block((0, .17, .0), (1.02, .12, 1.45), .11, ORANGE).block((0, -.17, .0), (1.02, .12, 1.45), .11, ORANGE).done('door')
Shape().lathe([(r_, z - .85) for r_, z in drop(.92, 1.95)], PINK, n=36).done('bumper')
Shape().ball((0, 0, 0), 1.15, lambda i, j: WHITE if 9 <= i <= 12 else BLUE, 36, 23).done('gumball')
for tag, c in (('white', CREAM), ('pink', PINK)): # turntables: a big biscuit, so its wavy rim shows how it turns
    g = Shape(); wave = lambda a: 1 + .035 * abs(math.cos(a * 7)) ** .8; g.lathe([(0.001, -.55), (3.5, -.55), (3.95, -.42), (4.1, -.16), (4.12, 0), (4.06, .14), (4.0, .19), (4.05, .25), (4.03, .33), (3.95, .385), (3.85, .395), (3.78, .37), (3.7, .392), (3.6, .4), (1.7, .4), (1.05, .4), (.7, .4), (.001, .4)], YELLOW, n=168, wave=wave, seams=(6, 11)); g.lathe([(r_, .38 + z) for r_, z in drop(.8, 1.7)], c, n=36).done(f'table_{tag}')
g = Shape(); n = 100; star_ = lambda a: 1.08 + .5 * (abs(((a / TAU * 5) % 1) - .5) * 2) ** 1.25 # a puffy star
rows = [[(math.sin(a) * star_(a) * t, sgn * .5 * (1 - t ** 3) ** .5, math.cos(a) * star_(a) * t) for a in np.arange(n) / n * TAU] for sgn, ts in ((-1, np.linspace(.03, 1, 12)), (1, np.linspace(1, .03, 12)[1:])) for t in ts]; g.rows(rows, GOLD, ends=(True, True)).done('star')
for tag, c in (('rose', ROSE), ('lilac', LILAC), ('cream', CREAM)): Shape().lathe([(r_, z) for r_, z in drop(1, 1.25)], c, n=56).done(f'drop_{tag}')
for tag, c in (('rose', ROSE), ('lilac', LILAC)): # lollipops in the distance
    g = Shape(); g.tube([(0, 0, z) for z in np.linspace(0, 13, 6)], .34, WHITE, 14); g.rows([[(math.cos(a) * r_, y, 16 + math.sin(a) * r_) for a in np.arange(56) / 56 * TAU] for r_, y in ((.01, -.95), (1.6, -.93), (3, -.8), (3.7, -.5), (3.95, 0), (3.7, .5), (3, .8), (1.6, .93), (.01, .95))], c, ends=(True, True)).done(f'lolly_{tag}')
for k in (0, 1): r2 = np.random.default_rng(k + 9); melt(f'cloud{k}', [(x + r2.uniform(-.4, .4), r2.uniform(-.8, .8), R * .62 + r2.uniform(-.2, .3), R) for x, R in ((-5.2, 1.9), (-2.4, 2.9), (.9, 3.5), (3.9, 2.5), (6.2, 1.6))], (1, 1, 1))
# Bouncy domes that stand in the slime. Mint is always what throws you up, like the pads of Punch Alley
g = Shape(); g.tube([(0, 0, z) for z in np.linspace(-18, -.8, 8)], .5, CREAM, 28, seams=(.25, .5, .75), step=1.8, pinch=.12); g.lathe([(.5, -1.15), (1.1, -1.12), (1.6, -.98), (1.86, -.72), (1.94, -.45), (1.9, -.22)], YELLOW, n=64); g.lathe([(1.9, -.22), (1.86, -.16), (1.72, -.1), (1.5, 0), (1.15, .09), (.7, .15), (.3, .17), (.001, .175)], MINT, n=64, seams=(1,)).done('hop')
for tag, c in (('go', CREAM), ('back', PINK)): Shape().put(Shape().tube([(-1.25, -.55, 0), (-.6, -.05, 0), (-.18, .24, 0), (0, .3, 0), (.18, .24, 0), (.6, -.05, 0), (1.25, -.55, 0)], .24, c, 20), lambda x, y, z: (x, y, z * .22)).done(f'arrow_{tag}') # they ride on the moving floor and show where it goes
ship('candy')

# The sugar on the gumdrops far away: a fine even grain that repeats without a seam. Red and green tilt the surface, blue is how rough it is
n = 512; f = np.hypot(np.fft.fftfreq(n)[:, None] * n, np.fft.fftfreq(n)[None] * n); band = lambda lo, hi, seed: (lambda q: q / q.std())(np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(n, n))) * np.exp(-((np.log(f + 1e-6) - math.log(math.sqrt(lo * hi))) / math.log(hi / lo) * 2) ** 2)).real)
h = band(38, 110, 1) * .75 + band(10, 26, 2) * .5; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)), (np.roll(h, -1, 0) - np.roll(h, 1, 0)); k = .16 / np.std(np.r_[gx, gy]); tex = np.stack([.5 + gx * k, .5 + gy * k, .5 + band(16, 60, 3) * .16, np.ones((n, n))], -1)
i = canvas('sugar', n, n, False); i.pixels.foreach_set(np.clip(tex, 0, 1).astype(np.float32).ravel()); i.update(); save(i, f'{OUT}/sugar.webp', 90)

show('look1', {'blue_14x54': (0, 0, -.75), 'spinner1': (0, -8, 0), 'gate_13_blue': (0, 12, 0), 'spinner2': (0, 4, 0), 'gumball': (4, -20, 1.2), 'bumper': (-4, -19, .85), 'door': (0, -18, 2), 'drop_rose': (-14, 0, -3), 'lolly_rose': (-16, 14, -6), 'cloud0': (18, 30, 8), 'star': (0, 12, 5), 'table_white': (13, -14, 0), 'hammer': (13, 6, 9)}, (3, -36, 9), (0, -6, 1))
show('look2', {'yellow_14x9': (0, 0, -.75), 'wall': (0, 1, 4.6), 'door': (-1.9, 1, 1.95), 'yellow_4.6x28': (-15, 0, -.75), 'ramp': (0, 26, 2), 'frame': (22, 6, 0), 'hammer': (22, 6, 9.4), 'table_pink': (13, -10, -.4), 'board': (-10, -14, -.2), 'post': (-10, -14, -3.4), 'gate_14_orange': (0, -3, 0), 'lolly_lilac': (-26, 10, -5), 'drop_lilac': (-20, -8, -1), 'cloud1': (-12, 40, 12)}, (4, -36, 11), (1, 0, 1.5)); print('PROBE done', round(time.time() - T0, 1))
