import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
# the lizard: a frill that flaps, eyes on turrets, a tongue that won't stay in and a fly that won't go away
O, O2, C, T, T2, Y, R = '#ff8f2b', '#e8590f', '#ffe9b5', '#17b9a8', '#0c8a86', '#ffd440', '#f5365c'
solid = lambda p: smin([ell(p, (0, 0, -.22), (.53, .5, .47)), ell(p, (0, .03, .2), (.45, .43, .37)), ell(p, (0, .3, .06), (.37, .32, .19))], .13)
EY = [(s * .245, .27, .475, .185) for s in (-1, 1)]
full = lambda p: su(solid(p), np.min([ball(p, (x, y - .055, z - .02), r * 1.1) for x, y, z, r in EY], 0), .07)
m = Mouth(solid, .025, .27, .085, 1.0, tuck=.36)
nos = [on(solid, s * .085, .17) for s in (-1, 1)]
belly = lambda p: np.maximum((np.sqrt((p[:, 0] / .36) ** 2 + ((p[:, 2] + .42) / .29) ** 2) - 1) * .27, .1 - p[:, 1])
fold = lambda p: .01 * sum(np.exp(-((p[..., 2] - z + .3 * p[..., 0] ** 2) / .014) ** 2) for z in (-.27, -.36, -.45, -.54)) * step(.33, .24, np.abs(p[..., 0])) * step(.1, .2, p[..., 1])
def body(p):
    d = m.carve(full(p) + fold(p), p)
    for q in nos: d = ss(d, ell(p, q, (.026, .05, .019)), .02)
    return d
SP = spots(full, [((-.75, .35, .12), .06), ((-.62, .62, -.12), .038), ((.8, .3, .05), .055), ((.6, .6, -.18), .042), ((-.8, -.3, .3), .09), ((-.5, -.75, .1), .1), ((.55, -.75, .32), .085), ((.85, -.25, .45), .07), ((.7, -.6, -.25), .08), ((-.75, -.5, -.35), .07)])
def col(p, n):
    c = mix(flat(O)(p, n), rgb(O2), step(-.05, -.7, p[:, 2]) * .55); return mix(c, rgb('#ffb63f'), step(.1, .8, n[:, 2]) * step(.0, .3, p[:, 1]) * .5)
build('body', body, (-.75, -.7, -.8), (.75, .85, .8), .029, col, SKIN, shut=m.shut, paint=[(SP, T), (belly, lambda p, n: mix(flat(C)(p, n), rgb('#ffc98a'), step(-.35, -.68, p[:, 2]))), m.paint()])
m.fit(ups=[(-.18, .045, .026), (-.105, .055, .029), (.105, .055, .029), (.18, .045, .026)], downs=[(-.15, .04, .024), (.19, .045, .025)], tongue=False, back=.085)
# a long tongue with a curl at the end
tx, tz = .07, m.mid(.07) - .035; ty = front(solid, tx, tz)
TQ = [(tx, ty - .25, tz), (tx, ty - .03, tz + .01), (tx + .01, ty + .12, tz - .01), (tx + .03, ty + .22, tz - .1), (tx + .06, ty + .22, tz - .22), (tx + .14, ty + .21, tz - .31), (tx + .245, ty + .2, tz - .28), (tx + .26, ty + .2, tz - .17), (tx + .185, ty + .2, tz - .135), (tx + .15, ty + .2, tz - .19)]
build('lick', lambda p: tube(p * V(.72, 1, 1), [(x * .72, y, z) for x, y, z in TQ], .044, .03), (-.12, ty - .35, tz - .56), (.48, ty + .42, tz + .12), .018, lambda p, n: mix(flat('#ff5f86')(p, n), rgb('#ff8fa6'), step(.2, .9, n[:, 2])), ('teeth', .2))
# spikes down the back
def spikes(p):
    d = 9.
    for deg, s in ((-28, .7), (-4, .95), (22, 1.1), (48, 1.15), (76, 1.1), (104, .9)):
        a = math.radians(deg); u = V(0, -math.sin(a), math.cos(a)); b = toward(solid, (0, 0, .05), u); d = np.minimum(d, cone(p * V(1, 1, 1), b - u * .05, b + u * .17 * s + V(0, -.05, .02), .085 * s, .018))
    return d
build('spikes', spikes, (-.2, -.9, -.4), (.2, .5, .95), .022, lambda p, n: mix(flat(T)(p, n), rgb('#7df0c8'), step(.02, .15, solid(p))), SKIN)
# the frill: two halves on springs, scalloped, with ribs
RIB, W, L = 9, 1.5, .6
def frill(p):
    a = np.arctan2(p[..., 0], p[..., 2] + .1); r = np.hypot(p[..., 0], p[..., 2] + .1); c = np.cos(a * RIB); bend = p[..., 1] - .5 * np.maximum(r - .2, 0) ** 2
    return -smin([-(np.abs(bend) - .017 - .02 * step(.2, 1, c) * step(L + .05, .1, r)), -(r - L - .045 * c), -((np.abs(a) - W) * r)], .02) * .75
def frillc(p, n):
    a = np.arctan2(p[:, 0], p[:, 2] + .1); r = np.hypot(p[:, 0], p[:, 2] + .1); c = mix(flat(Y)(p, n), rgb('#ff8a2e'), step(.28, .43, r)); c = mix(c, rgb(R), step(.4, .56, r)); return mix(c, rgb('#a81d50'), step(.55, 1, np.cos(a * RIB)) * step(.25, .5, r) * .5)
FS = [(math.sin(k * 2 * math.pi / RIB + math.pi / RIB) * .43, math.cos(k * 2 * math.pi / RIB + math.pi / RIB) * .43 - .1) for k in range(-3, 2)]
for i in (0, 1): build('frill', frill, (-.72, -.12, -.2), (.72, .32, .62), .021, frillc, SKIN, top(i), paint=[(lambda p: np.min([np.hypot(p[:, 0] - x, p[:, 2] - z) - .036 for x, z in FS], 0), T)])
# a tail that rolls up
TL = [(0, 0, -.12), (0, 0, .1), (0, .0, .3), (0, .1, .47), (0, .28, .52), (0, .41, .42), (0, .4, .28), (0, .29, .25), (0, .24, .33)]
tc = np.array(spline(TL, 16))
def tail(p): n = len(tc) - 1; return np.min([cone(p, tc[i], tc[i + 1], .185 * (1 - i / n) ** .8 + .045, .185 * (1 - (i + 1) / n) ** .8 + .045) for i in range(n)], 0)
along = lambda p: np.argmin(np.stack([ln(p - c) for c in tc], -1), -1) / (len(tc) - 1)
tb = [tc[int(k * (len(tc) - 1))] for k in (.36, .5, .64, .78)]; td = [unit(tc[int(k * (len(tc) - 1)) + 1] - tc[int(k * (len(tc) - 1))]) for k in (.36, .5, .64, .78)]
build('tail', tail, (-.3, -.3, -.4), (.3, .6, .72), .026, lambda p, n: mix(flat(O)(p, n), rgb(O2), step(.4, -.8, n[:, 1]) * .4), SKIN, 'top2', paint=[(lambda p: np.min([np.maximum(np.abs((p - b) @ d) - .026, ln(p - b) - .19) for b, d in zip(tb, td)], 0), T)])
# a fly, buzzing about on its own spring
build('fly', lambda p: su(ell(p, (0, 0, .2), (.05, .066, .046)), ball(p, (0, .062, .205), .04), .015), (-.12, -.12, .1), (.12, .16, .3), .012, flat('#3a2c60'), ('skin', .3), 'top3')
build('flyeyes', lambda p: np.min([ball(p, (s * .028, .085, .222), .027) for s in (-1, 1)], 0), (-.09, .02, .16), (.09, .15, .28), .009, flat('#ff4f6a'), ('teeth', .2), 'top3')
build('wings', lambda p: np.min([ell((p - V(s * .062, -.03, .262)) @ np.array([[1, 0, -s * .5], [0, 1, 0], [s * .5, 0, 1]]).T, (0, 0, 0), (.068, .04, .01)) for s in (-1, 1)], 0) * .8, (-.2, -.12, .18), (.2, .08, .38), .012, flat('#e4f6ff'), ('glass', .05, 0, .55), 'top3')
# arms with sticky round fingertips
for s, nm in ((1, 'armR'), (-1, 'armL')): arm(nm, s, lambda p, n: mix(flat(O)(p, n), rgb(O2), step(-.15, -.42, p[:, 2]) * .4), .1, paint=[(lambda p: np.min([ball(p, k + u * (L_ + .02), .062) for k, u, _, L_, a, b in digits(s)], 0), C), (lambda p: np.min([ball(p, (s * .1, -.02, -.02), .04), ball(p, (s * .06, .08, -.13), .03), ball(p, (-s * .02, -.1, -.1), .035)], 0), T)])
def leg(s, g): # big feet with three round toes
    build(g, lambda p: cone(p, (0, 0, .12), (0, 0, -.36), .195, .125), *LB, .028, lambda p, n: mix(flat(O)(p, n), rgb(O2), step(-.0, -.4, p[:, 2]) * .5), SKIN, g, paint=[(lambda p: np.minimum(ball(p, (s * .17, .06, -.05), .05), ball(p, (s * .12, .1, -.17), .032)), T)])
    toes = [(x, .25 - abs(x) * .45) for x in (-.15, 0, .15)]
    build(g + 'f', lambda p: flatfoot(smin([ell(p, (0, .02, -.39), (.145, .17, .085))] + [su(cone(p, (x * .4, .05, -.405), (x, y, -.41), .055, .05), ell(p, (x, y + .02, -.405), (.075, .075, .06)), .02) for x, y in toes], .02), p, k=.02), *LB, .024, lambda p, n: mix(flat(O)(p, n), rgb(O2), step(-.3, -.47, p[:, 2]) * .5), SKIN, g, paint=[(lambda p: np.min([ball(p, (x, y + .04, -.375), .045) for x, y in toes], 0), C)])
legs(leg)
finish('frill', [dict(p=[x, y, z], r=r, open=1.0, tilt=0, dot=False) for x, y, z, r in EY], [tops_at((s * .3, -.13, .14), (s, -.12, .18), .5, 38) for s in (-1, 1)] + [tops_at((0, -.4, -.3), (0, -1, .12), .5, 50), tops_at((-.36, .1, .72), (-.2, .1, 1), .3, 22)], lid='#e06a12', warm='#7a2a3a', wide=.25, pic=(.17, 1.1))
