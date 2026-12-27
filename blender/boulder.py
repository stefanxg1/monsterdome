import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
# the golem: a pile of rocks held together by blue light
G, G2, G3, D, CY, CY2 = '#8580a3', '#544f7a', '#b6b0d4', '#231f33', '#3fe4ff', '#b9f8ff'; STONE = ('stone', .92); LIT = ('lit', .4)
torso = rock((0, 0, -.27), (.55, .5, .46), 3, 26, .014, .1); head = rock((0, .04, .2), (.47, .44, .34), 8, 24, .014, .08)
solid = lambda p: su(torso(p), head(p), .05)
brow = rock((0, .2, .43), (.42, .3, .15), 12, 18, .012, .08); jaw = rock((0, .3, -.02), (.3, .2, .12), 21, 16, .012, .08)
FZ = .21; slot = lambda p: np.maximum(np.maximum(np.abs(p[..., 0]) - .33, np.abs(p[..., 2] - FZ + .02) - .135), .1 - p[..., 1])
def body(p): return ss(su(su(solid(p), brow(p), .02), jaw(p), .02), np.maximum(slot(p), -(ln(p * V(1, 1, .6) - V(0, 0, .1)) - .37)), .012)
face_n = lambda n: np.clip(n @ unit((-.25, .45, 1)), -1, 1)
def stone(base=G): return lambda p, n: mix(mix(flat(base)(p, n), rgb(G3), step(.35, 1, face_n(n)) * .7), rgb(G2), step(.25, -.6, face_n(n)) * .85)
build('body', body, (-.75, -.75, -.82), (.75, .8, .75), .024, stone(), STONE, paint=[(lambda p: np.maximum(slot(p) - .004, ln(p * V(1, 1, .6) - V(0, 0, .1)) - .42), D)])
# rocks on the head, the shoulders and the back
def pile(name, L, group='body', base=G):
    R = [rock(c, r, s, 18, .011, .12) for c, r, s in L]; c = np.array([c for c, _, _ in L], float); q = np.array([r for _, r, _ in L], float); build(name, lambda p: np.min([f(p) for f in R], 0), (c - q * 1.15 - .03).min(0), (c + q * 1.15 + .03).max(0), .022, stone(base), STONE, group)
pile('rocks', [((-.08, -.12, .56), (.23, .22, .2), 31), ((.24, -.2, .5), (.17, .18, .15), 32), ((-.5, -.06, .13), (.22, .25, .23), 33), ((.5, -.06, .13), (.22, .25, .23), 34), ((-.4, -.3, .36), (.16, .17, .17), 35), ((.44, -.3, .33), (.15, .16, .16), 36), ((0, -.42, .1), (.3, .2, .26), 37), ((-.24, -.42, -.3), (.22, .18, .2), 38), ((.26, -.4, -.27), (.2, .18, .2), 39)], base='#7c779b')
SH = [rock(c, r, s, 18, .011, .12) for c, r, s in (((-.5, -.06, .13), (.22, .25, .23), 33), ((.5, -.06, .13), (.22, .25, .23), 34))]
# eyes: two angry glowing shapes
ey = V(0, .355, FZ - .005)
def eyes_(p):
    out = []
    for s in (-1, 1): u, v = s * (p[..., 0]) - .165, p[..., 2] - ey[2]; d = poly(u, v, [(-.085, .012), (.1, .085), (.095, -.03), (.03, -.07), (-.055, -.055)]) - .012; out.append(np.sqrt(np.maximum(d, 0) ** 2 + np.maximum(np.abs(p[..., 1] - ey[1]) - .02, 0) ** 2) - .008 + np.minimum(d, 0) * .1)
    return np.min(out, 0) * .8
build('eyes', eyes_, (-.32, ey[1] - .09, .05), (.32, ey[1] + .09, .37), .011, lambda p, n: mix(flat(CY)(p, n), rgb(CY2), .45 * np.ones(len(p))), LIT)
# a rune on the chest and cracks that glow
full = lambda p: np.minimum(solid(p), jaw(p)); hexa = lambda u, v, r: np.max([u * math.cos(a) + v * math.sin(a) for a in np.arange(6) * math.pi / 3 + math.pi / 6], 0) - r
rz = -.33; rune = lambda u, v: np.minimum(np.abs(hexa(u, v, .118)) - .015, np.minimum(np.abs(hexa(u, v, .055)) - .012, np.hypot(u, v) - .0))
build('plate', decal(torso, 0, rz, lambda u, v: hexa(u, v, .16), .02, .012), (-.24, .2, rz - .24), (.24, .7, rz + .24), .014, flat('#4a4660'), STONE)
build('rune', decal(torso, 0, rz, rune, .032, .005), (-.2, .2, rz - .2), (.2, .75, rz + .2), .009, lambda p, n: mix(flat(CY2)(p, n), rgb(CY), step(.06, .13, np.hypot(p[:, 0], p[:, 2] - rz))), LIT)
def crack(name, L, sol, group='body', w=.017): # jagged lines on a rock: directions from c
    for c, dirs in L:
        q = [toward(sol, c, d) for d in dirs]; build(name, lambda p: np.min([cone(p, a, b, w, w) for a, b in zip(q, q[1:])], 0), np.min(q, 0) - .04, np.max(q, 0) + .04, .01, lambda p, n: mix(flat(CY)(p, n), rgb(CY2), .3 * np.ones(len(p))), LIT, group)
allr = lambda p: np.min([solid(p), brow(p), jaw(p)] + [f(p) for f in SH], 0)
crack('crack', [((0, 0, -.27), [(-.35, 1, .28), (-.6, .95, .22), (-.72, .8, .42), (-1, .6, .3)]), ((0, 0, -.27), [(.36, 1, -.2), (.58, .95, -.1), (.7, .8, -.36), (1, .6, -.25)]), ((0, 0, -.27), [(-.3, 1, -.3), (-.5, 1, -.5), (-.55, .8, -.8)]), ((0, 0, -.27), [(.32, 1, .3), (.6, .8, .5), (.85, .6, .42)]), ((0, 0, -.27), [(-.5, -1, .5), (-.1, -1, .55), (.1, -1, .4), (.5, -1, .5)])][1:3], allr)
# heavy forearms with three stone fingers
for s, nm in ((1, 'armR'), (-1, 'armL')):
    arm(nm, s, lambda p, n: mix(flat('#76719a')(p, n), rgb(G2), step(-.38, -.55, p[:, 2]) * .4), .12, rough=.92, mat='stone')
    fr = rock((s * .02, 0, -.2), (.185, .18, .165), 50 + s, 20, .012, .1); build('fore', fr, (-.26, -.24, -.42), (.28, .24, .02), .02, stone(), STONE, nm); build('up', rock((0, 0, .02), (.15, .15, .13), 60 + s, 18, .012, .1), (-.2, -.2, -.15), (.2, .2, .2), .02, stone('#736e94'), STONE, nm)
    crack('vein', [((s * .02, 0, -.2), [(s * .2, 1, .55), (s * .45, 1, .15), (s * .3, 1, -.15), (s * .8, .8, -.4)]), ((s * .02, 0, -.2), [(s * .45, 1, .15), (s * 1, .5, .25), (s * 1, -.3, .1)]), ((s * .02, 0, -.2), [(-.3, -1, .5), (.0, -1, .1), (.2, -1, -.4)])], fr, nm, .016)
def leg(s, g):
    ft = rock((0, .06, -.35), (.22, .25, .135), 70 + s, 20, .012, .1); build(g, rock((0, 0, -.08), (.2, .2, .24), 80 + s, 20, .012, .1), *LB, .022, stone('#736e94'), STONE, g); build(g + 'f', lambda p: np.maximum(ft(p), SOLE - p[..., 2]), *LB, .022, stone(), STONE, g)
legs(leg)
finish('boulder', [], [], calm=True, warm='#2a2350', armat=(.6, -.1), wide=.9, pic=(.09, 1.08))
