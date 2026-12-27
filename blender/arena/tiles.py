"""The tiles of The Last Drop: one plain shape with soft edges, the six pieces it breaks into, and the cracks. The game gives each floor its colour"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carve import *
import bmesh
clean(); A = 1.04 # middle to flat side
def ring(inset, z, n=3): # rounded corners, n points each
    a = A - inset; r = .16 - inset * .4; c = (a - r) / math.cos(math.pi / 6); out = []
    for i in range(6):
        t = math.pi / 6 + i * math.pi / 3
        for s in np.linspace(-1, 1, n): u = t + s * math.pi / 6; out.append((math.cos(t) * c + math.cos(u) * r, math.sin(t) * c + math.sin(u) * r, z, u))
    return out
# from the top round the edge, down the side and round to the bottom: inset, height, how much it faces up
E = .11; prof = [(E * (1 - math.sin(a)), -E * (1 - math.cos(a)), math.cos(a)) for a in np.linspace(0, math.pi / 2, 3)] + [(0, -.38, 0)] + [(.12 * (1 - math.cos(a)), -.38 - .2 * math.sin(a), -math.sin(a)) for a in np.linspace(0, math.pi / 2, 2)[1:]]
P, N, F = [], [], []; M = 18
for inset, z, up in prof:
    for x, y, h, u in ring(inset, z): k = math.sqrt(1 - up * up); P.append((x, y, h)); N.append((math.cos(u) * k, math.sin(u) * k, up))
F.append(list(range(M)))
for r in range(len(prof) - 1): F += [[r * M + i, (r + 1) * M + i, (r + 1) * M + (i + 1) % M, r * M + (i + 1) % M] for i in range(M)]
F.append([(len(prof) - 1) * M + i for i in reversed(range(M))]); low = light_mesh('tile', P, F, [[(0, 0)] * len(f) for f in F], N)
# Pieces: the tile cut along the lines between six points; the fresh faces (u = 1) are slime. The crack picture follows the same lines
SEEDS = np.array([(.05, .1), (.62, .38), (-.02, .8), (-.66, .32), (-.42, -.55), (.42, -.62)])
def shard(i):
    b = bmesh.new(); b.from_mesh(low.data); uv = b.loops.layers.uv.active
    for j in range(len(SEEDS)):
        if j == i: continue
        a, c = SEEDS[i], SEEDS[j]; m, d = (a + c) / 2, (c - a); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(*m, 0), plane_no=(*d, 0), clear_outer=True); e = [x for x in b.edges if x.is_boundary]
        if e:
            for face in bmesh.ops.holes_fill(b, edges=e)['faces']:
                face.smooth = False
                for l in face.loops: l[uv].uv = (1, 0)
    for e in b.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < .7
    c = SEEDS[i]; me = bpy.data.meshes.new(f'shard{i}'); b.normal_update(); b.to_mesh(me); b.free(); me.transform(__import__('mathutils').Matrix.Translation((-c[0], -c[1], .3))); o = bpy.data.objects.new(f'shard{i}', me); bpy.context.collection.objects.link(o); return o
shards = [shard(i) for i in range(len(SEEDS))]
def cracks():
    n = 512; yy, xx = np.mgrid[0:n, 0:n]; p = np.stack([(xx + .5) / n * 2.5 - 1.25, 1.25 - (yy + .5) / n * 2.5, xx * 0], -1).reshape(-1, 3); wob = np.stack([noise(p, .3, 1) - .5, noise(p, .3, 9) - .5], -1) * .16; q = p[:, :2] + wob
    d = np.stack([ln(q - s) for s in SEEDS], -1); o = np.argsort(d, -1)[:, :2]; a, b = SEEDS[o[:, 0]], SEEDS[o[:, 1]]; big = np.abs(((q - (a + b) / 2) * (b - a)).sum(-1)) / np.maximum(ln(b - a), 1e-6)
    thick = .026 + .03 * noise(p, .2, 4); line = step(thick, thick * .55, big); glow = np.exp(-big / .07); im = canvas('crack', n, n, False); a = np.ones((n, n, 4), np.float32); a[..., 0] = line.reshape(n, n)[::-1]; a[..., 1] = glow.reshape(n, n)[::-1]; a[..., 2] = 0; im.pixels.foreach_set(a.ravel()); save(im, f'{OUT}/crack.webp', 85)
cracks(); export([low] + shards, f'{OUT}/tiles.glb'); print('PROBE tris', triangles(low), [triangles(s) for s in shards])
