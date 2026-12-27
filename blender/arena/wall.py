"""One twelfth of the arena wall of The Last Drop, already curved, 33 from the middle. Faces y = 0, away from the middle is +y"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carve import *
import time
clean(); T0 = time.time(); R, W = 33., 33 * math.pi / 12 # the radius, and half the width along the wall
C = {k: rgb(v) for k, v in dict(wall='#7c49ea', dark='#4a22b4', lilac='#ab88ff', deep='#34148a', pink='#ff62c4', cream='#fff0dc', gold='#ffbe1c', slime='#7fd117', bulb='#fff3a8', step='#9468fb').items()}
def flat(p): return np.stack([np.arctan2(p[..., 0], p[..., 1]) * R, np.hypot(p[..., 0], p[..., 1]) - R, p[..., 2]], -1)
def arch(x, z, half, foot, spring): return np.where(z > spring, np.hypot(x, z - spring) - half, np.maximum(np.abs(x) - half, foot - z)) # inside an arched opening
near = lambda x, every: (x / every - np.round(x / every)) * every
def parts(q):
    x, y, z = np.abs(q[..., 0]), q[..., 1], q[..., 2]; X = q[..., 0]; out = {}; big = 1e3
    row = np.floor(z / 2.1); joint = np.minimum(np.abs(near(z, 2.1) if False else (z / 2.1 - np.round(z / 2.1)) * 2.1), np.abs(near(X + (row % 2) * 1.44, 2.88))); groove = .09 * np.exp(-(joint / .075) ** 2) * step(-.1, .3, drip(q))
    body = np.maximum(-y + groove, z - 24.3); A1 = arch(x, z, 5.1, 2.6, 8.8); A2 = arch(np.abs(x - 3.55), z, 2.15, 16.9, 20.2)
    out['wall'] = smax(smax(body, -np.maximum(A1, y - 6.4), .12), -np.maximum(A2, y - 3.6), .1); out['wall'] = np.maximum(out['wall'], y - 7.2)
    st = big # stands inside the big arch
    for i in range(4): st = np.minimum(st, box3(q, (0, 4.2 + 1.35 * i, 0), (5.3, 2.9, 2.9 + 1.15 * i), .1))
    out['step'] = np.maximum(st, x - 5.25)
    out['arch'] = np.maximum(np.hypot(np.abs(A1 - .5) - .3, np.maximum(np.abs(y + .12) - .28, 0)) - .3, 2.4 - z); th = np.arctan2(z - 8.8, x); gap = np.where(z > 8.8, near(th, math.pi / 14 * 1) * 5.6, near(z - 8.8 + .62, 1.24)); out['arch'] = out['arch'] + .07 * np.exp(-((np.abs(gap) - (.628 if False else .62)) / .07) ** 2)
    out['arch2'] = np.maximum(np.hypot(np.abs(A2 - .28) - .1, np.maximum(np.abs(y + .08) - .14, 0)) - .24, 16.9 - z)
    rim = box3(q, (0, -.1, .95), (99, 2.3, 1.0), .18); lip = box3(q, (0, -.1, 2.2), (99, 2.6, .34), .3); out['rim'] = rim; out['lip'] = lip
    out['mold'] = np.minimum(box3(q, (0, .3, 15.35), (99, .95, .42), .25), box3(q, (0, .3, 14.6), (99, .6, .35), .2)); out['bulb'] = np.sqrt(near(X, 1.44) ** 2 + (y + .72) ** 2 + (z - 15.35) ** 2) - .27
    slab = box3(q, (0, .4, 16.45), (7.1, 2.1, .38), .2); rail = box3(q, (0, -1.4, 18.3), (7.0, .24, .17), .14); bal = np.maximum(np.hypot(near(X + .5, 1.0), y + 1.4) - (.17 + .1 * np.cos((z - 17.3) * 3.6)), np.maximum(np.abs(z - 17.4) - .95, x - 6.9)); post = box3(q, (0, 0, 0), (1, 1, 1)) if False else np.minimum(box3(np.stack([x, y, z], -1), (6.95, -1.4, 17.5), (.28, .32, 1.2), .1), np.sqrt((x - 6.95) ** 2 + (y + 1.4) ** 2 + (z - 18.95) ** 2) - .33)
    out['slab'] = np.minimum(slab, rail); out['bal'] = bal; out['post'] = post
    out['disc'] = np.maximum(np.hypot(X, z - 21) - 1.05, np.abs(y + .1) - .3) - .08; pts = [(-.52, -.42), (.52, -.42), (.68, .28), (.3, .02), (0, .52), (-.3, .02), (-.68, .28)]
    out['sign'] = np.maximum(poly(np.stack([X, z - 21.02], -1), pts) - .04, np.abs(y + .42) - .16)
    out['corn'] = box3(q, (0, .5, 24.6), (99, 1.45, .95), .15); out['top'] = np.minimum(box3(q, (0, .5, 25.75), (99, 1.75, .3), .25), box3(np.stack([near(X + 1.08, 2.16), y, z], -1), (0, .6, 26.7), (.68, .75, .95), .42)); out['top2'] = box3(q, (0, .5, 23.55), (99, 1.7, .24), .2)
    cx = W - x; r = np.hypot(cx, y + .35); col = np.maximum(r - 1.35, np.maximum(2.4 - z, z - 23.4)); out['col'] = col
    tor = lambda R0, h, t: np.hypot(np.maximum(r - R0, 0) if False else r - R0, z - h) - t
    out['cap'] = np.minimum(np.minimum(np.minimum(tor(1.4, 3.0, .38), tor(1.4, 22.9, .34)), tor(1.42, 22.2, .22)), np.minimum(tor(1.38, 15.4, .3), box3(np.stack([cx, y + .35, z], -1), (0, 0, 23.2), (1.75, 1.75, .25), .15)))
    out['cap'] = np.minimum(out['cap'], np.sqrt(cx ** 2 + (y + .2) ** 2 + (z - 27.1) ** 2) - 1.15) # a ball to carry the rib
    oz = np.full(x.shape, big) # slime oozing over the ledge
    for i, (cx0, L, r0) in enumerate([(-6.9, 1.5, .34), (-6.15, 2.9, .42), (-5.4, 1.1, .3), (3.3, 1.0, .3), (3.95, 2.3, .4), (4.7, 3.4, .44), (5.5, 1.7, .36), (6.15, .9, .28)]):
        a, b = V(cx0, -2.62, 2.35), V(cx0, -2.42, 2.35 - L); s = q * V(1, 1, 1) - a; h = np.clip((s @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d = ln((s - h[..., None] * (b - a)) * V(1, 1.35, 1)) - r0 * (.8 + .35 * h ** 3); oz = su(oz, d, .28)
    for cx0, w0 in ((-6.15, 1.5), (4.75, 2.1)): oz = su(oz, ell(q, (cx0, -1.5, 2.5), (w0, 1.35, .3)), .3)
    out['ooze'] = oz
    return out
NAMES = ['wall', 'step', 'arch', 'arch2', 'rim', 'lip', 'mold', 'bulb', 'slab', 'bal', 'post', 'disc', 'sign', 'corn', 'top', 'top2', 'col', 'cap', 'ooze']
def drip(q): # where slime clings to the foot of the wall
    u = q[..., 0] * math.pi / W; return q[..., 2] + 4.9 - .75 * np.sin(u * 3 + .6) - .45 * np.sin(u * 7 + 2)
def f(p):
    q = flat(p); o = parts(q); d = o['wall']
    for k in NAMES[1:]: d = np.minimum(d, o[k])
    return np.maximum(d - .16 * step(.25, -.25, drip(q)) * step(.9, .2, q[..., 1]), -11.5 - q[..., 2])
def colour(p, N):
    q = flat(p); o = parts(q); x, y, z = q[:, 0], q[:, 1], q[:, 2]; which = np.argmin(np.stack([o[k] for k in NAMES], -1), -1); c = np.zeros((len(p), 3)); put = lambda k, v: c.__setitem__(which == NAMES.index(k), v[which == NAMES.index(k)] if getattr(v, 'ndim', 1) == 2 else v)
    row = np.floor(z / 2.1); shade = hashed(np.stack([np.round((np.abs(x) if False else x + (row % 2) * 1.44) / 2.88), row, row * 0], -1).astype(np.int64) % 6, 3); w = mix(C['wall'], C['lilac'], shade * .32); w = mix(w, C['dark'], step(4, -9, z) * .55); inside = step(.4, 1.6, y); w = mix(w, C['deep'], inside * .75); put('wall', w)
    put('step', mix(C['step'], C['dark'], step(.5, -.3, N[:, 2]) * .8)); th = np.arctan2(z - 8.8, np.abs(x)); i = np.where(z > 8.8, np.round(th / (math.pi / 14)), np.round((z - 8.8 + .62) / 1.24) + 1); put('arch', np.where((i % 2 == 0)[:, None], C['pink'], C['cream'])); put('arch2', C['gold'])
    check = lambda u, v: ((np.floor(u) + np.floor(v)) % 2 == 0)[:, None]
    put('rim', np.where((np.floor(x / (W / 5) + 50) % 2 == 0)[:, None], C['cream'], C['wall'])); put('lip', C['lilac']); put('mold', C['pink']); put('bulb', C['bulb']); put('slab', C['lilac']); put('bal', C['cream']); put('post', C['gold']); put('disc', C['gold']); put('sign', C['dark'])
    put('corn', np.where(check(x / (W / 9) + 90, (z - 23.65) / .95), C['cream'], C['wall'])); put('top', C['lilac']); put('top2', C['gold']); a = np.arctan2(W - np.abs(x), y + .35); put('col', np.where(check(a / (math.pi / 5) + 20, z / .95), C['cream'], C['wall'])); put('cap', C['gold']); put('ooze', mix(C['slime'], rgb('#b4f23c'), step(1.2, 2.6, z) * .5))
    g = step(.12, -.05, drip(q)) * step(1.2, .6, y); out = painted(f, p, N, c, .32, edge=.42, dirt=.72, seed=5, grain=.13); s = painted(f, p, N, np.broadcast_to(C['slime'], c.shape).copy(), .5, edge=.6, dirt=.3, seed=8); return mix(out, s, g)
if __name__ == '__main__':
    a = math.pi / 12; hi = dense('wallhi', f, (-math.sin(a) * (R + 7.4) - .1, math.cos(a) * (R - 2.9) - .1, -11.6), (math.sin(a) * (R + 7.4) + .1, R + 7.4, 28.5), float(os.environ.get('VOX', .085)), colour)
    import bmesh; b = bmesh.new(); b.from_mesh(hi.data); lim = a + .0009
    bmesh.ops.delete(b, geom=[v for v in b.verts if abs(math.atan2(v.co.x, v.co.y)) > lim or math.hypot(v.co.x, v.co.y) > R + 6.9], context='VERTS'); b.to_mesh(hi.data); b.free(); print('PROBE hi', len(hi.data.polygons), round(time.time() - T0, 1), flush=True)
    lo = lighten(hi, 'wall', 8000, 2048, .16); hi.hide_render = True; textured(lo, 'wall'); look(f'{OUT}/look_wall.jpg', (0, 4, 14), (0, 33, 9), 22, 900, 900); lo.data.materials.clear(); export([lo], f'{OUT}/wall.glb'); print('PROBE done', round(time.time() - T0, 1))
