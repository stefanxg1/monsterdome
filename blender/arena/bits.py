"""Smaller pieces of The Last Drop, coloured by vertex: the dome's ribs, its ring, four sorts of fans and the falling slime"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carve import *
import time, bmesh
clean(); T0 = time.time(); done = []; PARTS_ = []
def thin(o, name, tris):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tris / triangles(o); bpy.ops.object.modifier_apply(modifier='d'); o.name = name; o.data.name = name; o.data.materials.clear(); done.append(o); print('PROBE', name, triangles(o), round(time.time() - T0, 1), flush=True); return o
def coloured(name, P, F, Cf, uv=None): # Cf: a colour for every point
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in P], [], F); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(F)); at = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[np.array(Cf), np.ones(len(P))].astype(np.float32).ravel()); me.color_attributes.active_color = at
    if uv is not None: l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.array([uv[v] for f in F for v in f], np.float32).ravel())
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); done.append(o); return o
PINK, GOLD, VIO, BLUE, ORANGE, CREAM = map(rgb, ('#ff5fbd', '#ffbe1c', '#8a55f5', '#35b4ff', '#ff9a2a', '#fff3df'))
# A rib of the dome: puffy rings of colour from the wall up to the ring
def rib():
    P, C, F = [], [], []; n, S = 24, 12; at = lambda t: V(0, 5.2 + 27.3 * math.cos(t * math.pi / 2) ** .92, 27.4 + 23 * math.sin(t * math.pi / 2)); cols = [VIO, PINK, ORANGE, GOLD, PINK]
    for k in range(n):
        for j, (h, pr, sh) in enumerate(((.0, .8, .55), (.18, .97, .92), (.5, 1.03, 1.0), (.82, .97, .92), (1., .8, .55))):
            t = (k + h) / n * .985; c = at(t); d = at(min(t + .004, .99)) - at(max(t - .004, 0)); d /= np.linalg.norm(d); u = V(1, 0, 0); v = np.cross(d, u); R = (1.02 - .3 * t) * pr
            for s in range(S): a = s / S * 2 * math.pi; P.append(c + (u * math.cos(a) + v * math.sin(a)) * R); C.append(np.clip(cols[k % 5] * sh, 0, 1))
            if j: b = len(P) - 2 * S; F += [(b + s, b + (s + 1) % S, b + S + (s + 1) % S, b + S + s) for s in range(S)]
    return coloured('rib', P, F, C)
rib()
def lathe(name, prof, col, n=72):
    P, C, F = [], [], []; m = len(prof)
    for i in range(n):
        a = i / n * 2 * math.pi
        for j, (r, z) in enumerate(prof): P.append((math.sin(a) * r, math.cos(a) * r, z)); C.append(col(i, j))
    for i in range(n):
        for j in range(m): F.append((i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j))
    return coloured(name, P, F, C)
lathe('ring', [(5.2 + 1.1 * math.cos(a), 50.2 + .9 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], lambda i, j: GOLD if i // 3 % 2 else VIO)
# Fans: small, simple, always cheering
def fan(k):
    skin = [PINK, GOLD, BLUE, ORANGE][k]; top = [GOLD, VIO, PINK, CREAM][k]; one = k == 1
    def parts(p):
        q = sx(p); wide = [.5, .46, .54, .44][k]; tall = [.55, .62, .5, .68][k]; body = ell(q, (0, 0, tall), (wide, wide * .85, tall)); body = su(body, cone(q, (wide * .8, 0, tall), (wide * 1.35, .1, tall * 1.75), .12, .13), .08)
        if k == 0: hat = cone(q, (.22, 0, tall * 1.75), (.42, 0, tall * 2.3), .12, .03)
        elif k == 1: hat = tube(q, [(.2, 0, tall * 1.8), (.45, 0, tall * 1.95), (.42, 0, tall * 2.3)], .1, .03)
        elif k == 2: hat = np.minimum(cone(q, (.16, 0, tall * 1.7), (.26, 0, tall * 2.5), .035, .03), ln(q - V(.26, 0, tall * 2.6)) - .11)
        else: hat = np.maximum(ell(p, (0, 0, tall * 1.72), (.42, .4, .34)), tall * 1.7 - p[..., 2])
        ez = tall * 1.25; ey = wide * .74; eye = ln(p - V(0, ey, ez)) - .21 if one else ln(q - V(.19, ey, ez)) - .145; return body, hat, eye, (ey, ez)
    f = lambda p: np.min(np.stack(parts(p)[:3]), 0)
    def col(p, N):
        a, b, e, (ey, ez) = parts(p); i = np.argmin(np.stack([a, b, e], -1), -1); c = np.stack([skin, top, V(1, 1, 1)])[i]; q = sx(p); x = np.abs(p[:, 0]) if one else np.abs(q[:, 0] - .17); pup = np.hypot(x, p[:, 2] - ez) - (.1 if one else .07); c = np.where(((i == 2) & (pup < 0) & (p[:, 1] > 0))[:, None], rgb('#1c0b3a'), c)
        m = np.hypot(p[:, 0], (p[:, 2] - ez + .3) * 1.1) - .14; c = np.where(((i == 0) & (m < 0) & (p[:, 1] > 0) & (p[:, 2] < ez - .27))[:, None], rgb('#7a0f3c'), c); return painted(f, p, N, c, .1, edge=.3, dirt=.5, seed=k, grain=.05)
    o = thin(dense(f'f{k}', f, (-.95, -.6, -.05), (.95, .75, 1.75), .022, col), f'fan{k}', 520)
sx = lambda p: np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)
for k in range(4): fan(k)
# Slime falling from a mouth: over the lip, then straight down
def fall():
    P, C, F, U = [], [], [], []; m, n = 17, 30; path = spline([(0, 1.6, -2.45), (0, 3.4, -2.42), (0, 4.75, -2.75), (0, 5.35, -4.2), (0, 5.55, -7), (0, 5.65, -11), (0, 5.7, -21)], 6); L = 0
    for i, c in enumerate(path):
        if i: L += np.linalg.norm(c - path[i - 1])
        w = 2.25 - .55 * step(-3, -9, c[2]) + .25 * step(-15, -21, c[2])
        for j in range(m): u = j / (m - 1) * 2 - 1; ang = u * 1.45; P.append(c + V(math.sin(ang) * w, math.cos(ang) * .75 - .75 if c[2] < -2.6 else 0, (math.cos(ang) - 1) * .5 if c[2] >= -2.6 else 0)); C.append((1, 1, 1)); U.append((u * w, L))
        if i: b = (i - 1) * m; F += [(b + j, b + m + j, b + m + j + 1, b + j + 1) for j in range(m - 1)]
    return coloured('fall', P, F, C, U)
fall()
for i, o in enumerate(done): o.location.x = 0
export(done, f'{OUT}/bits.glb', True)
for o in done: o.data.materials.clear(); m = material('vc', .5); o.data.materials.append(m)
x = 0
for o in done: o.location = {'rib': (12, -20, -26), 'ring': (0, 30, -40), 'fall': (9, 0, 6)}.get(o.name, (-7 + int(o.name[-1]) * 2.4 if o.name[:3] == 'fan' else 0, 7, 0)); 
look(f'{OUT}/look_bits.jpg', (0, 26, 9), (0, 0, 2), 34, 1000, 700); print('PROBE done', round(time.time() - T0, 1))
