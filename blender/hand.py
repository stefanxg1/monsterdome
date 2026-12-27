"""An arm with a palm and three chubby fingers, none alike. s is the side: 1 right, -1 left. The palm faces back when the arm hangs."""
from kit import *
def unit(v): v = V(*v); return v / np.linalg.norm(v)
def digits(s): # three chubby ones, none alike: knuckle, direction, curls towards, length, radius at each end
    out = [(V(-s * .066, 0, -.40), unit((-s * .8, .06, -.72)), .088, .063, .067), (V(-s * .004, 0, -.435), unit((-s * .06, 0, -1)), .125, .061, .065), (V(s * .066, 0, -.415), unit((s * .5, 0, -.9)), .09, .055, .058)]
    return [(k, u, (lambda b: unit(b - (b @ u) * u))(V(0, -1, 0) if i else V(s * .35, -1, -.2)), L, a, b) for i, (k, u, L, a, b) in enumerate(out)]
def field(s, thick):
    D = digits(s)
    def f(p):
        d = su(cone(p, (0, 0, .02), (0, 0, -.34), thick, thick * .74), ell(p, (0, 0, -.375), (.118, .088, .1)), .06); g = None
        for k, u, _, L, a, b in D: e = cone(p, k - u * .05, k + u * L, a, b); g = e if g is None else su(g, e, .01)
        return su(d, g, .028)
    return f
def curl(p, s, turns, stretch=(1, 1, 1)):
    D = digits(s); dist = np.stack([cone(p, k, k + u * L, a, b) for k, u, _, L, a, b in D], -1); w = np.exp(-(dist - dist.min(-1, keepdims=True)) / .006); w /= w.sum(-1, keepdims=True); out = np.zeros_like(p)
    for i, (k, u, b, L, _, _) in enumerate(D):
        q = p - k; t, h = q @ u, q @ b; side = q - t[:, None] * u - h[:, None] * b; A = turns[i] or 1e-4; t = np.where(t > 0, t * stretch[i], t); m = np.clip(t, 0, L); th = A * m / L
        c = k + (L / A * np.sin(th))[:, None] * u + (L / A * (1 - np.cos(th)))[:, None] * b; du = np.cos(th)[:, None] * u + np.sin(th)[:, None] * b; db = -np.sin(th)[:, None] * u + np.cos(th)[:, None] * b
        out += w[:, i:i+1] * (c + du * (t - m)[:, None] + db * h[:, None] + side)
    return out
def arm(name, s, colour, thick=.105, group=None, paint=(), rough=.42, mat='skin'):
    build(name, field(s, thick), (-.3, -.2, -.72), (.3, .2, .2), .022, colour, (mat, rough), group or name, paint=paint,
        shut={'rude': lambda p: curl(p, s, (2.7, 0, 2.7), (.8, 1.5, .8)), 'grip': lambda p: curl(p, s, (1.3, 1.7, 1.7))}, pose=lambda p: curl(p, s, (.2, .34, .42)))
