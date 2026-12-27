import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
# the triceratops: a bony collar with golden spikes, three horns and a very loud beak
T, T2, C, Y, Y2, R = '#2bbfae', '#128a86', '#ffe7ab', '#ffc02e', '#ff8f1f', '#17a397'
solid = lambda p: smin([ell(p, (0, 0, -.24), (.54, .5, .46)), ell(p, (0, .02, .2), (.46, .44, .38)), ell(p, (0, .27, .02), (.36, .31, .23))], .13)
m = Mouth(solid, -.045, .215, .12, .9, tuck=.36)
nos = [on(solid, s * .085, .135) for s in (-1, 1)]
belly = lambda p: np.maximum((np.sqrt((p[:, 0] / .37) ** 2 + ((p[:, 2] + .46) / .24) ** 2) - 1) * .24, .1 - p[:, 1])
# the collar: a fan behind the head, scalloped, with ribs
CZ = .2; N = 7; A = [i * .52 for i in range(-3, 4)]; ra = lambda p: (np.arctan2(p[..., 0], p[..., 2] - CZ), np.hypot(p[..., 0], p[..., 2] - CZ))
back = lambda r: -.13 - .42 * np.maximum(r - .3, 0)
def collar(p):
    a, r = ra(p); c = np.cos(a * 2 * math.pi / .52); return -smin([-(np.abs(p[..., 1] - back(r)) - .05 - .02 * c * step(.3, .55, r)), -(r - .74 - .035 * c), -((np.abs(a) - 1.86) * r)], .04) * .8
def body(p):
    d = m.carve(su(solid(p), collar(p), .05), p)
    for q in nos: d = ss(d, ell(p, q, (.026, .05, .02)), .02)
    return d
SP = spots(solid, [((-.8, -.3, .1), .08), ((-.6, -.75, -.1), .1), ((.55, -.75, .1), .09), ((.85, -.25, -.1), .07), ((.1, -1, .25), .085), ((.7, -.6, -.45), .07), ((-.2, -1, -.35), .08)])
def col(p, n):
    a, r = ra(p); c = mix(flat(T)(p, n), rgb(T2), step(-.05, -.7, p[:, 2]) * .55); f = step(.42, .6, r) * step(-.02, -.1, p[:, 1]) * step(-.05, .1, p[:, 2]); c = mix(c, rgb('#0f8f8e'), f * step(.6, -1, np.cos(a * 2 * math.pi / .52)) * .8); c = mix(c, rgb('#6fe3cf'), f * step(.2, 1, np.cos(a * 2 * math.pi / .52)) * .35)
    return mix(c, rgb('#5fdcc8'), step(.15, .5, p[:, 1]) * step(-.02, .25, p[:, 2]) * .4)
build('body', body, (-.9, -.75, -.8), (.9, .85, 1.05), .029, col, SKIN, shut=m.shut, paint=[(SP, R), (belly, lambda p, n: mix(flat(C)(p, n), rgb('#ffcf8a'), step(-.35, -.68, p[:, 2]))), m.paint()])
m.fit(ups=[(-.12, .055, .032), (.12, .055, .032)], downs=[(.09, .05, .028)], tongue=True)
spk = [(V(math.sin(a) * .71, back(.71), CZ + math.cos(a) * .71), V(math.sin(a), -.35, math.cos(a))) for a in A]
build('spikes', lambda p: np.min([cone(p, b - unit(u) * .03, b + unit(u) * .14, .098, .03) for b, u in spk], 0), (-1.05, -.65, -.2), (1.05, .1, 1.2), .022, lambda p, n: mix(flat(Y)(p, n), rgb(Y2), step(.84, .7, ra(p)[1]) * .7), ('skin', .3))
for s in (-1, 1): horn_part('horn', [(s * .2, .2, .48), (s * .27, .26, .6), (s * .34, .27, .72), (s * .36, .31, .81)], .125, (0 if s > 0 else -.55, 0, .35), (.55 if s > 0 else 0, .6, 1.08), Y2, '#ffd65c', '#e0730c', rings=(.2, .38), mat=('skin', .3), vox=.024)
ny = front(solid, 0, .16); build('nosehorn', lambda p: cone(p, (0, ny - .05, .17), (0, ny + .07, .28), .066, .024), (-.12, ny - .16, .05), (.12, ny + .18, .38), .018, lambda p, n: mix(flat('#fff1d0')(p, n), rgb('#ffd08a'), step(.26, .16, p[:, 2])), ('skin', .3))
# a fat tail with golden knobs
TL = [(0, 0, -.14), (0, .0, .08), (0, .04, .26), (0, .16, .42), (0, .32, .5)]; tc = np.array(spline(TL, 14)); nt = len(tc) - 1
build('tail', lambda p: np.min([cone(p, tc[i], tc[i + 1], .22 * (1 - i / nt) ** .7 + .05, .22 * (1 - (i + 1) / nt) ** .7 + .05) for i in range(nt)], 0), (-.32, -.32, -.4), (.32, .5, .66), .026, lambda p, n: mix(flat(T)(p, n), rgb(T2), step(.4, -.8, n[:, 1]) * .5), SKIN, 'top0')
kn = [tc[int(k * nt)] + V(0, -.02, 0) + unit(np.cross(tc[int(k * nt) + 1] - tc[int(k * nt)], (-1, 0, 0))) * (.22 * (1 - k) ** .7 + .04) for k in (.3, .52, .74)]
build('knobs', lambda p: np.min([ball(p, k, r) for k, r in zip(kn, (.07, .06, .048))], 0), (-.12, -.4, -.1), (.12, .75, .85), .02, flat(Y), ('skin', .3), 'top0')
for s, nm in ((1, 'armR'), (-1, 'armL')): arm(nm, s, lambda p, n: mix(flat(T)(p, n), rgb(T2), step(-.12, -.42, p[:, 2]) * .45), .112, paint=[(lambda p: np.min([ball(p, k + u * (L + .045), .068) for k, u, _, L, a, b in digits(s)], 0), Y)])
def leg(s, g):
    toes = [(x, .26 - abs(x) * .5) for x in (-.125, 0, .125)]
    build(g, lambda p: flatfoot(smin([cone(p, (0, 0, .12), (0, 0, -.33), .205, .16), ell(p, (0, .06, -.385), (.19, .2, .1))], .06), p, k=.02), *LB, .028, lambda p, n: mix(flat(T)(p, n), rgb(T2), step(-.05, -.45, p[:, 2]) * .55), SKIN, g)
    build(g + 't', lambda p: np.maximum(np.min([ell(p, (x, y - .02, -.405), (.062, .075, .062)) for x, y in toes], 0), SOLE - p[..., 2]), (-.3, 0, -.5), (.3, .4, -.28), .018, flat(Y), ('skin', .3), g)
legs(leg)
finish('rumble', [eye(solid, -.225, .275, .172, open=1.05, out=.6), eye(solid, .225, .275, .172, open=.9, out=.6)], [tops_at((0, -.4, -.38), (0, -1, .22), .45, 55)], lid='#38d2bf', armat=(.52, -.14), warm='#1a3a6a', wide=.35, pic=(.2, 1.16))
