"""The big monster heads in the arena wall, slime pouring from their mouths. Faces +y, about 10 wide"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carve import *
import time
clean(); T0 = time.time()
C = {k: rgb(v) for k, v in dict(skin='#ff5fbd', belly='#ffb0dd', spot='#d93aa0', horn='#ffc531', tip='#fff0c0', tooth='#fff8e6', eye='#ffffff', iris='#ffb300', pupil='#1c0b3a', lid='#d43c9d', mouth='#5a0f55', goo='#8fe01c').items()}
sx = lambda p: np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)
E, ER = (1.72, 2.5, 1.75), 1.28
def parts(p):
    q = sx(p); o = {}
    d = su(ell(q, (0, 0, .7), (4.55, 3.5, 4.0)), ell(q, (0, 1.5, -1.5), (4.3, 2.9, 2.5)), .9); d = su(d, ell(q, (2.9, 2.6, -.75), (1.35, 1.1, 1.0)), .5); d = su(d, ell(q, (0, 4.0, .35), (.95, .75, .6)), .35) # cheeks, nose
    d = su(d, ell(q, (0, 3.2, -3.7), (3.1, 2.1, .85)), .5); open_ = ell(q, (0, 4.6, -2.05), (2.75, 4.2, 1.5)); d = smax(d, -open_, .3); d = smax(d, -(ln(q - V(*E)) - ER * 1.02), .1)
    for x in (.42,): d = smax(d, -(ell(q, (x, 4.75, .3), (.2, .3, .17))), .08)
    o['skin'] = d; h = tube(q, [(3.0, .4, 3.2), (4.5, 1.1, 4.4), (5.0, 1.6, 6.0), (4.3, 2.0, 7.3)], 1.05, .16); o['horn'] = h + .06 * np.cos(p[..., 2] * 5.2 + q[..., 0] * 2) * step(7.2, 5.5, p[..., 2])
    t = np.full(p.shape[:-1], 1e3)
    for x, L, r in ((.62, 1.0, .42), (1.62, 1.35, .46), (2.45, .8, .34)): t = np.minimum(t, cone(q, (x, 4.1 - x * .28, -.62 - x * .1), (x, 4.25 - x * .28, -.7 - L - x * .1), r, .07))
    o['tooth'] = np.minimum(t, cone(q, (2.25, 3.75, -3.3), (2.4, 3.95, -1.95), .42, .08)); o['eye'] = ln(q - V(*E)) - ER
    n = V(.18, -.35, .93); n = n / np.linalg.norm(n); shell = np.abs(ln(q - V(*E)) - ER * 1.07) - .13; o['lid'] = smax(shell, -((q - V(*E)) @ (n * V(-1, 1, 1)) - .28), .08) # heavy, grumpy lids
    o['brow'] = tube(q, [(.75, 3.55, 2.65), (1.9, 3.5, 3.15), (3.2, 2.6, 3.5)], .42, .3); o['goo'] = ell(q, (0, 2.9, -3.0), (2.5, 2.4, .55)); return o
NAMES = ['skin', 'horn', 'tooth', 'eye', 'lid', 'brow', 'goo']
f = lambda p: np.min(np.stack([parts(p)[k] for k in NAMES] if False else list(parts(p).values()), 0), 0)
def colour(p, N):
    o = parts(p); q = sx(p); which = np.argmin(np.stack([o[k] for k in NAMES], -1), -1); inside = step(.45, .1, ell(q, (0, 4.6, -2.05), (2.75, 4.2, 1.5))) * step(4.4, 3.2, p[:, 1])
    s = mix(C['skin'], C['belly'], step(-.8, -3.4, p[:, 2]) * step(0, 2.4, p[:, 1]) * .8); 
    for x, y, z, r in ((3.6, 1.6, 1.9, .55), (4.1, .9, .8, .38), (2.9, 1.2, 3.5, .42), (.0, 2.6, 4.2, .5), (3.9, 2.0, -2.3, .4)): s = mix(s, C['spot'], step(r + .05, r - .05, ln((q - V(x, y, z)) * V(1, .7, 1))) * .8)
    s = mix(s, C['mouth'], inside); c = {'skin': s, 'horn': mix(C['horn'], C['tip'], step(5.4, 7.2, p[:, 2])), 'tooth': C['tooth'], 'lid': C['lid'], 'brow': C['spot'], 'goo': C['goo']}
    e = (q - V(*E)) / ER; g = V(-.2, .93, -.3); g = g / np.linalg.norm(g); a = np.arccos(np.clip(e @ g, -1, 1)); ey = mix(mix(C['eye'], C['iris'], step(.62, .58, a)), C['pupil'], step(.36, .32, a)); w = (p - V(1, 1, 1) * 0); gl = V(.12, .9, .12); gl = gl / np.linalg.norm(gl); ey = mix(ey, C['eye'], step(.17, .14, np.arccos(np.clip(((p - V(*E) * np.c_[np.sign(p[:, 0]), np.ones(len(p)), np.ones(len(p))]) / ER) @ gl, -1, 1)))); c['eye'] = ey
    out = np.zeros((len(p), 3)); 
    for i, k in enumerate(NAMES): m = which == i; v = c[k]; out[m] = v[m] if getattr(v, 'ndim', 1) == 2 else v
    pt = painted(f, p, N, out, .4, edge=.35, dirt=.6, seed=3, grain=.1); flat = np.isin(which, [3]); pt[flat] = out[flat]; return pt
hi = dense('headhi', f, (-6.3, -.6, -5.2), (6.3, 5.9, 7.8), .06, colour); print('PROBE t', round(time.time() - T0, 1), flush=True)
lo = lighten(hi, 'head', 7000, 1024, .12); hi.hide_render = True; textured(lo, 'head'); look(f'{OUT}/look_head.jpg', (6, 26, 3), (0, 0, 1), 60, 800, 800); lo.data.materials.clear(); export([lo], f'{OUT}/head.glb'); print('PROBE done', round(time.time() - T0, 1))
