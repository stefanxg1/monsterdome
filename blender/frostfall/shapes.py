"""More shapes for the upgraded monsters, on top of studio.py: flat outlines, creases drawn on skin, horns, tufts of fur, hands and posed limbs."""
from studio import *
tri = lambda t: np.abs((t % 1) * 2 - 1)
def every(k, *ds):                         # inside all of them
    d = ds[0]
    for e in ds[1:]: d = si(d, e, k)
    return d
def some(k, *ds):                          # inside any of them
    d = ds[0]
    for e in ds[1:]: d = su(d, e, k)
    return d
def unit(*v): v = V(*v); return v / np.linalg.norm(v)
def normal(f, q): n = grad(f, V(*q)[None], .008)[0]; return n / np.linalg.norm(n)
def turn(p): return np.arctan2(-p[..., 0], -p[..., 1])            # the way round the monster: 0 is straight ahead
def bell(d, w): return np.exp(-(d / w) ** 2)                       # 1 where d is 0, fading out over w
def poly(u, v, pts):                       # distance to a flat outline
    P = np.array(pts, float); d = np.full(u.shape, 1e9); s = np.ones(u.shape)
    for i in range(len(P)):
        a, b = P[i], P[i - 1]; e = b - a; wu, wv = u - a[0], v - a[1]; h = np.clip((wu * e[0] + wv * e[1]) / (e @ e), 0, 1); d = np.minimum(d, (wu - e[0] * h) ** 2 + (wv - e[1] * h) ** 2)
        c1, c2, c3 = v >= a[1], v < b[1], e[0] * wv > e[1] * wu; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)
def lines(u, v, L):                        # soft ridges (+) and creases (-) drawn on a surface: (points, width, height), fading at both ends
    out = np.zeros(u.shape); q = np.stack([u, v], -1)
    for pts, w, amp in L:
        c = spline(pts, 5); n = len(c) - 1; lo, hi = c.min(0) - 3 * w, c.max(0) + 3 * w; k = ((q > lo) & (q < hi)).all(-1)
        if not k.any(): continue
        Q = q[k]; d = np.full(len(Q), 9.); t = np.zeros(len(Q))
        for i in range(n): ab = c[i + 1] - c[i]; h = np.clip(((Q - c[i]) @ ab) / (ab @ ab), 0, 1); e = ((Q - c[i] - h[:, None] * ab) ** 2).sum(-1); m = e < d; d = np.where(m, e, d); t = np.where(m, (i + h) / n, t)
        out[k] += amp * np.exp(-d / (w * w)) * np.sin(np.pi * np.clip(.06 + .88 * t, 0, 1)) ** .7
    return out
arc = lambda c, r, a, b, sq=1: [(c[0] + r * math.cos(rad(t)), c[2] + sq * r * math.sin(rad(t))) for t in np.linspace(a, b, 5)]   # part of a circle on the face, round c
class Path:                                # a curve that knows how far along it a point is, and the way round it
    def __init__(s, pts, n=14):
        s.c = spline(pts, n); s.L = np.concatenate([[0], np.cumsum(ln(np.diff(s.c, axis=0)))]); s.T = np.gradient(s.c, axis=0); s.T /= ln(s.T)[:, None]; a = np.cross(s.T[0], unit(.3, .5, .2)); A = []
        for t in s.T: a = a - t * (a @ t); a = a / np.linalg.norm(a); A.append(a)
        s.A = np.array(A); s.B = np.cross(s.T, s.A)
    def at(s, p):                          # distance to the curve, 0..1 along it, angle round it
        d = np.full(p.shape[:-1], 9.); t = np.zeros(d.shape); j = np.zeros(d.shape, int); n = len(s.c) - 1
        for i in range(n): ab = s.c[i + 1] - s.c[i]; h = np.clip(((p - s.c[i]) @ ab) / (ab @ ab), 0, 1); e = ln(p - s.c[i] - h[..., None] * ab); k = e < d; d = np.where(k, e, d); t = np.where(k, (s.L[i] + h * (s.L[i + 1] - s.L[i])) / s.L[-1], t); j = np.where(k, np.where(h > .5, i + 1, i), j)
        q = p - s.c[j]; return d, t, np.arctan2((q * s.B[j]).sum(-1), (q * s.A[j]).sum(-1))
def tufts(base, rows, down, T=.06, amp=.12, q=1.6, drop=.03, span=.2, strands=5, seed=3, wild=.3):   # layers of pointed locks with strands in them. rows: (where the tips are, how many); down: how far down the fur a point is
    rng = np.random.default_rng(seed); R = [(e, c, rng.uniform(1 - wild, 1 + wild, c), rng.uniform(.75, 1.2, c), rng.uniform(-.28, .28, c), rng.uniform(0, 1)) for e, c in rows]
    def coat(p):                           # how thick the fur is, and how deep between the strands
        s = down(p); a = np.arctan2(p[..., 0], p[..., 1]) / (2 * math.pi); H = np.zeros(p.shape[:-1]); G = np.zeros(H.shape)
        for e, c, A, B, sk, jit in R:
            t = a * c + jit; k = np.floor(t); u = 2 * (t - k) - 1; j = k.astype(int) % c; v = np.clip(u + sk[j] * (1 - u * u) * step(e - span * .4, e + amp, s), -1, 1); w = 1 - np.abs(v) ** q
            edge = e + amp * A[j] * w; r = np.clip((s - edge + span) / span, 0, 1); g = .5 - .5 * np.cos(v * math.pi * strands + 1.4 * np.sin(s * 14 + j)); o = T * B[j] * r ** 1.2 * (.45 + .55 * (1 - v * v) - .16 * g * r) * np.sqrt(np.clip(1 - np.clip((s - edge + drop) / (2 * drop), 0, 1) ** 2.4, 0, 1))
            k = o > H; G = np.where(k, np.maximum(g * .7, np.abs(v) ** 3), G); H = -su(-H, -o, .008)
        return H, G
    return (lambda p: (base(p) - coat(p)[0]) * .7), (lambda p: coat(p)[1])

def nearest(p, c, T):                      # the stretch of a curve nearest to each point: from sample j to sample k, f of the way
    q, C = p.astype(np.float32), c.astype(np.float32); j = ((C * C).sum(-1)[None] - 2 * q @ C.T).argmin(1); r = p - c[j]; k = np.clip(j + np.where((r * T[j]).sum(-1) > 0, 1, -1), 0, len(c) - 1); e = c[k] - c[j]; return j, k, np.clip((r * e).sum(-1) / np.maximum((e * e).sum(-1), 1e-12), 0, 1)
class Locks:                               # thick locks of hair grown together, with strands in them. Each: (points, the way its face looks at every point, half its width, half its depth, seed)
    def __init__(s, L, k=.012, strands=4, deep=.12, n=7, taper=.62, root=.75):
        s.k, s.m, s.deep, s.L = k, strands, deep, []
        for pts, out, w, h, seed in L:
            c = spline(pts, n); T = np.gradient(c, axis=0); T /= ln(T)[:, None]; S = np.concatenate([[0], np.cumsum(ln(np.diff(c, axis=0)))]); t = S / S[-1]
            N = spline(out, n); N = N - (N * T).sum(-1)[:, None] * T; N /= ln(N)[:, None]; f = (root + (1 - root) * step(0, .35, t)) * (1 - np.clip((t - .25) / .75, 0, 1) ** 1.5) ** taper
            s.L.append((c, T, N, np.cross(T, N), w * f + .008, h * f + .008, t, -cone(c, c[0], c[-1], 0, 0).min() + cone(c, c[0], c[-1], 0, 0).max() + max(w, h) + .01, seed))
    def at(s, p, cap=.25):                 # distance, how deep down between strands and locks, and how far across its lock a point is
        d, d1, d2 = np.full(len(p), cap), np.full(len(p), cap), np.full(len(p), cap); g, run = np.zeros(len(p)), np.zeros(len(p))
        for c, T, N, B, W, H, t, R, seed in s.L:
            i = np.where(cone(p, c[0], c[-1], R, R) < np.minimum(d + s.k, cap))[0]
            if not len(i): continue
            q = p[i]; j, k, f = nearest(q, c, T); mix = lambda A: A[j] + (A[k] - A[j]) * (f if A.ndim == 1 else f[:, None]); r = q - mix(c); w, h, u = mix(W), mix(H), mix(t); a, b, z = (r * mix(B)).sum(-1), (r * mix(N)).sum(-1), (r * mix(T)).sum(-1); o = np.minimum(w, h)
            x = np.sqrt((a / w) ** 2 + (b / h) ** 2 + (z / o) ** 2); v = np.clip(a / w, -1, 1) + .22 * np.sin(u * 5 + seed); y = .5 - .5 * np.cos(v * math.pi * s.m + seed); y = y * step(1., .75, u)
            D = x * (x - 1) / np.maximum(np.sqrt((a / w ** 2) ** 2 + (b / h ** 2) ** 2 + (z / o ** 2) ** 2), 1e-6) + s.deep * w * y * (b > -.3 * h)
            first = D < d1[i]; d2[i] = np.where(first, d1[i], np.minimum(d2[i], D)); g[i] = np.where(first, y, g[i]); run[i] = np.where(first, a + .22 * w * np.sin(u * 5 + seed), run[i]); d1[i] = np.minimum(d1[i], D); d[i] = su(d[i], D, s.k)
        return d, np.maximum(.50 * g, .80 * np.exp(-np.maximum(d2 - d1, 0) / .030)), run

# ---- arms and legs. They are built hanging straight down with +y ahead, the way the game wants them. s = 1 is the monster's own right, which is the left as you look at it
def limb(name, at, out, fwd, parent): o = joint(name, parent=parent); o.matrix_local = Matrix.Translation(at) @ Matrix.Rotation(math.pi, 4, 'Z') @ Euler((rad(fwd), rad(out), 0)).to_matrix().to_4x4(); return o
def spring(name, at, way, parent):         # a part that swings by itself in the game (a wing, a tail): z runs along the way it points
    d = Vector((-way[0], -way[1], way[2])).normalized(); o = joint(name, parent=parent); o.matrix_local = Matrix.Translation(at) @ Matrix.Rotation(math.pi, 4, 'Z') @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4(); return o
def plate(p, q, along, up, w, l, h): side = np.cross(along, up); d = p - q; return ell(np.stack([d @ side, d @ along, d @ up], -1), (0, 0, 0), (w, l, h))   # a nail
def digits(s):                             # three chubby fingers, none alike. Each: a point so far along it, direction, the way it curls, length, thickness at both ends, how far it is bent
    out = []
    for i, (k, d, L, a, b, A) in enumerate([(V(-s * .0943, 0, -.571), unit(-s * .8, .06, -.72), .1257, .090, .0957, .2), (V(-s * .0057, 0, -.621), unit(-s * .06, 0, -1), .1786, .087, .093, .34), (V(s * .0943, 0, -.593), unit(s * .5, 0, -.9), .1286, .0786, .083, .42)]):
        c = V(0, -1, 0) if i else V(s * .35, -1, -.2); c = c - (c @ d) * d; c /= np.linalg.norm(c); at = lambda m, k=k, d=d, c=c, L=L, A=A: k + (d * m if m < 0 else L / A * math.sin(A * m / L) * d + L / A * (1 - math.cos(A * m / L)) * c); out.append((at, d, c, L, a, b, A))
    return out

# ---- what moves in the game, as places for the points to go
def closing(x0, y0, w, h, mid):            # the mouth shuts, and everything in it goes along: its middle, half its width and height, and its middle line
    def f(p):
        x = np.clip(p[:, 0], x0 - w * 1.05, x0 + w * 1.05); z = mid(x); far = np.sqrt(((p[:, 0] - x0) / (w * 1.03)) ** 2 + ((p[:, 2] - z) / (h * 1.2)) ** 2)
        k = (1 - step(.95, 1.8, far)) * step(y0 + .60, y0 + .286, p[:, 1]); q = p.copy(); q[:, 2] = z + (p[:, 2] - z) * (1 - .86 * k); return q
    return f
def curl(D, turns, stretch=(1, 1, 1)):     # bends the fingers of digits() further: straight first, then round again
    D = [(at(0), d, c, L, A, b) for at, d, c, L, a, b, A in D]
    def f(p):
        dist = np.stack([tube(p, [k + (L / A) * (math.sin(A * t) * d + (1 - math.cos(A * t)) * c) for t in np.linspace(0, 1, 4)], b, 3) for k, d, c, L, A, b in D], -1); w = np.exp(-(dist - dist.min(-1, keepdims=True)) / .0086); w /= w.sum(-1, keepdims=True); out = np.zeros_like(p)
        for i, (k, d, c, L, A, b) in enumerate(D):
            q = p - k; t, h = q @ d, q @ c; side = q - t[:, None] * d - h[:, None] * c; R = L / A; th = np.arctan2(t, R - h); tx, hx = t - R * math.sin(A), h - R * (1 - math.cos(A)); past = th > A
            m = np.where(past, L + tx * math.cos(A) + hx * math.sin(A), th * R); u = np.where(past, hx * math.cos(A) - tx * math.sin(A), R - np.hypot(t, R - h)); m, u = np.where(t > 0, m, t), np.where(t > 0, u, h)
            B = turns[i] or 1e-4; m = np.where(m > 0, m * stretch[i], m); n = np.clip(m, 0, L); a = B * n / L; out += w[:, i:i + 1] * (k + (L / B * np.sin(a) + (m - n) * np.cos(a) - u * np.sin(a))[:, None] * d + (L / B * (1 - np.cos(a)) + (m - n) * np.sin(a) + u * np.cos(a))[:, None] * c + side)
        return out
    return f
