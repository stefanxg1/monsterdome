"""The great crown that hangs over The Last Drop, about 10 wide"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carve import *
clean(); PINK, GOLD, BLUE = map(rgb, ('#ff5fbd', '#ffbe1c', '#35b4ff'))
# The great crown
def cr(p):
    r = np.hypot(p[..., 0], p[..., 1]); z = p[..., 2]; a = np.arctan2(p[..., 1], p[..., 0]); w = math.pi / 4; s = (a + w / 2) % w - w / 2; u, v = r * np.sin(s), r * np.cos(s); lean = v - 4.1 - z * .16
    band = np.hypot(np.maximum(np.abs(lean) - .22, 0), np.maximum(np.abs(z) - .75, 0)) - .16; spike = np.maximum(np.abs(u) * .9 + (z - 3.6) * .42, np.abs(lean) - .22) ; spike = np.maximum(smax(spike, -z, .1), z - 3.7) - .14; gold = su(band, spike, .25)
    gold = np.minimum(gold, np.hypot(v - 4.05 + .12, z + .9) - .3); gold = np.minimum(gold, np.hypot(v - 4.35, z - .95) - .2); q = np.stack([u, v, z], -1); knob = ln(q - V(0, 4.72, 3.85)) - .52
    b = (a % w) - w / 2; g1 = ell(np.stack([r * np.sin(s), r * np.cos(s), z], -1), (0, 4.45, .05), (.5, .3, .55)); g2 = ell(np.stack([r * np.sin(b), r * np.cos(b), z], -1), (0, 4.45, .05), (.36, .28, .36)); return gold, knob, g1, g2
crf = lambda p: np.min(np.stack(cr(p)), 0)
def crc(p, N): i = np.argmin(np.stack(cr(p), -1), -1); c = np.stack([mix(GOLD, rgb('#ff8f1f'), step(1.2, -1.2, p[:, 2]) * .55), np.broadcast_to(PINK, p.shape), np.broadcast_to(PINK, p.shape), np.broadcast_to(BLUE, p.shape)], 1)[np.arange(len(p)), i]; return painted(crf, p, N, c, .3, edge=.7, dirt=.6, seed=2, grain=.05)
hi = dense('crownhi', crf, (-5.6, -5.6, -1.5), (5.6, 5.6, 4.7), .05, crc); lo = lighten(hi, 'crown', 6000, 1024, .1); hi.hide_render = True; textured(lo, 'crown'); look(f'{OUT}/look_crown.jpg', (3, 24, 9), (0, 0, 1.2), 60, 800, 700); lo.data.materials.clear(); export([lo], f'{OUT}/crown.glb')
