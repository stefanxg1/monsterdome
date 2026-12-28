"""Five placeholder monsters for the Frostfall battle pass, until the real ones are here. FROST=1..5 -> models/pass/N.glb, its spec, and images/pass/N.webp"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monster import *
import bmesh
N = int(os.environ['FROST']); PX = int(os.environ.get('PX', 512)); GAME = os.path.join(HERE, '..'); [os.makedirs(os.path.join(GAME, d), exist_ok=True) for d in ('models/pass', 'images/pass')]
SNOW = ('felt', .7); solid = lambda p: su(ell(p, (0, 0, -.16), (.59, .54, .49)), ell(p, (0, 0, .24), (.52, .48, .45)), .2)
L = {1: dict(c='#57c8f5', d='#2a86d8', b='#e6f9ff', lid='#35a5e2', idle='flex', fur=True, eyes=[(-.2, .25, .165, .9), (.2, .25, .165, .9)], m=(-.03, .2, .1, .9), ups=[(-.1, .075, .034), (.1, .075, .034)]),
     2: dict(c='#ff8a3d', d='#e0521f', b='#ffe3b0', lid='#ea6a26', idle='hop', eyes=[(0, .27, .235, .95)], m=(-.1, .17, .075, 1.2), ups=[(-.05, .06, .036), (.05, .06, .036)]),
     3: dict(c='#ff6fb8', d='#d63c93', b='#ffe0ef', lid='#e84f9f', idle='dance', eyes=[(-.2, .23, .165, .45), (.2, .23, .165, .45)], m=(-.05, .13, .06, 1.6), ups=[]),
     4: dict(c='#25c2a5', d='#128476', b='#d9ffd0', lid='#1aa189', idle='cackle', eyes=[(-.3, .2, .125, .9), (0, .32, .15, .9), (.3, .2, .125, .9)], m=(-.05, .22, .095, .8), ups=[(-.14, .06, .03), (0, .06, .03), (.14, .06, .03)]),
     5: dict(c='#8f5cf0', d='#5b2fb8', b='#e5d4ff', lid='#7340d6', idle='roar', fur=True, eyes=[(-.2, .25, .165, .75), (.2, .25, .165, .75)], m=(-.05, .24, .11, .7), ups=[(-.15, .1, .042), (.15, .1, .042)])}[N]
mz, mw, mh, mc = L['m']; m = Mouth(solid, mz, mw, mh, mc)
belly = lambda p: np.maximum((np.sqrt((p[..., 0] / .33) ** 2 + ((p[..., 2] + .42) / .21) ** 2) - 1) * .2, .08 - p[..., 1])
face = lambda p: np.sqrt((p[..., 0] / .42) ** 2 + ((p[..., 2] - .12) / .34) ** 2); off = lambda p: (1 - step(1.3, .95, face(p)) * step(0, .2, p[..., 1])) * (1 - step(.06, -.02, belly(p)))
rows = [(.2, 5), (.56, 7), (.92, 9), (1.28, 10), (1.62, 11), (1.96, 10), (2.3, 9), (2.6, 7)]; coat = shag(lambda p: solid(p) - .02 * off(p), rows, polar(.05), T=.075, amp=.2, span=.6, drop=.07, q=2.1, wild=.3, amount=off, seed=20 + N) if L.get('fur') else solid
col = lambda p, n: mix(flat(L['c'])(p, n), rgb(L['d']), step(.1, -.7, p[:, 2]) * .65)
ck = [on(solid, s * .37, .06) for s in (-1, 1)]
build('body', lambda p: m.carve(coat(p), p), (-.9, -.85, -.95), (.9, .9, .95), .028, col, SKIN, shut=m.shut, paint=[(belly, L['b']), (lambda p: np.min([ln((p - q) * V(1, .6, 1.35)) - .06 for q in ck], 0), '#ff8fb0'), m.paint()])
m.fit(ups=L['ups'], tongue=True)
# a cap of snow with an edge that runs down in drops
a_ = lambda p: np.arctan2(p[..., 0], p[..., 1]); edge = lambda p: .5 + .05 * np.sin(5 * a_(p) + N) + .03 * np.sin(8 * a_(p) + 2 * N)
build('cap', lambda p: -su(-(solid(p) - (.14 if L.get('fur') else .085)), -(edge(p) - p[..., 2]), .07), (-.85, -.85, .25), (.85, .85, 1.0), .026, flat('#f4f9ff'), SNOW)
tops = []
if N in (1, 5): # curled horns, striped like a candy cane or made of ice
    A, B = ('#fff4ee', '#ff3f5e') if N == 1 else ('#c9f4ff', '#6fd0ff')
    for s in (-1, 1):
        H = Horn([(s * .33, 0, .5), (s * .58, 0, .62), (s * .7, 0, .84), (s * .56, .03, 1.08)], .17, (), tip=.03); build('horn', H, (-1, -.25, .28), (1, .3, 1.25), .026, flat(A), ('toy', .25), paint=[(lambda p: (.25 - np.abs(((p[..., 2] + .55 * np.abs(p[..., 0])) * 4.2) % 1 - .5)) * .2, B)])
if N == 2:
    for i, s in enumerate((-1, 1)): build('stalk', lambda p: tube(p, [(0, 0, -.1), (0, 0, .12), (0, 0, .3)], .04), (-.1, -.1, -.2), (.1, .1, .4), .018, flat(L['c']), SKIN, top(i)); build('knob', lambda p: ball(p, (0, 0, .38), .115), (-.15, -.15, .2), (.15, .15, .52), .018, flat('#ffd23f'), ('toy', .25), top(i)); tops.append(tops_at((s * .2, 0, .66), (s * .45, 0, 1), .4, 70))
if N == 3:
    for i, s in enumerate((-1, 1)): e = lambda p: ss(ell(p, (0, 0, .2), (.17, .1, .34)), ell(p, (0, .1, .22), (.1, .07, .24)), .02); build('ear', e, (-.25, -.2, -.2), (.25, .2, .6), .022, flat(L['c']), SKIN, top(i), paint=[(lambda p: ell(p, (0, .1, .22), (.115, .09, .255)), '#ffd0e6')]); tops.append(tops_at((s * .28, 0, .56), (s * .4, 0, 1), .45, 60))
if N == 4:
    for x, h in ((-.33, 1.0), (0, 1.18), (.33, 1.0)): build('spike', lambda p: cone(p, (x, 0, .55), (x * 1.5, -.02, h), .13, .035), (-.8, -.3, .3), (.8, .3, 1.35), .022, lambda p, n: mix(flat('#ffb52e')(p, n), rgb('#fff3c4'), step(.75, 1.08, p[:, 2])), SKIN)
arms(L['c'], L['d'], thick=.115, sleeve=L['c'] if L.get('fur') else None)
def leg(s, g):
    toes = lambda p, k=1: np.min([ell(p, (x, .27 - abs(x) * .35, -.385), (.045 * k, .05 * k, .04 * k)) for x in (-.115, 0, .115)], 0)
    build(g, lambda p: flatfoot(smin([cone(p, (0, 0, .12), (0, 0, -.28), .185, .175), ell(p, (0, .05, -.36), (.19, .23, .12))] + [ball(p, (x, .22 - abs(x) * .35, -.385), .078) for x in (-.115, 0, .115)], .03), p), *LB, .026, flat(L['c']), SKIN, g, paint=[(toes, L['b'])])
legs(leg)
# ── into the game: the same parts and names as the other monsters
eyes = [eye(solid, x, z, r, open=o, out=.55) for x, z, r, o in L['eyes']]; shade(warm=L['d'], eyes=eyes); keys(); groups = list(dict.fromkeys(q['group'] for q in PARTS)); tris = sum(len(q['q']) for q in PARTS); O = {g: join(g, g) for g in groups}
armat, legat = (.52, 0), (.25, -.54); gl = lambda v: [round(float(v[0]), 3), round(float(v[2]), 3), round(-float(v[1]), 3)]
json.dump(dict(eyes=[dict(at=gl(e['p']), r=e['r'], open=e['open'], tilt=0, dot=False) for e in eyes], lid=L['lid'], arm=list(armat), leg=list(legat), calm=False, wide=.6, hover=0, idle=L['idle'], tops=[dict(at=gl(t['at']), dir=gl(t['dir']), len=t['len'], k=t['k']) for t in tops]), open(f'{GAME}/models/pass/{N}.json', 'w'))
bpy.ops.export_scene.gltf(filepath=f'{GAME}/models/pass/{N}.glb', export_format='GLB', export_yup=True, export_morph=True, export_morph_normal=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_texcoords=False, export_animations=False, export_cameras=False, export_lights=False)
# ── its picture
for s, n in ((1, 'R'), (-1, 'L')): O['arm' + n].location = (s * armat[0], .02, armat[1]); O['arm' + n].rotation_euler = (math.radians(10), math.radians(-s * 40), 0); O['leg' + n].location = (s * legat[0], 0, legat[1])
for i, t in enumerate(tops): o = O[f'top{i}']; o.location = t['at']; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(t['dir']).normalized())
for e in eyes:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1.07 * e['r']); o = bpy.context.object; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z < -1e-4], context='VERTS'); b.to_mesh(o.data); b.free(); bpy.ops.object.shade_smooth(); o.location = e['p']; o.rotation_euler = (e['open'], 0, 0); k = bpy.data.materials.new('lid'); k.use_nodes = True; k.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*rgb(L['lid']), 1); o.data.materials.append(k)
sc = bpy.context.scene; sc.render.film_transparent = True; stage('', [], [(*e['p'], e['r']) for e in eyes], PX); sc.eevee.taa_render_samples = 64; c = sc.camera; c.data.lens = 85; look = Vector((0, 0, .06)); c.location = (.75, 5.75, .75); c.rotation_euler = (look - c.location).to_track_quat('-Z', 'Y').to_euler()
f = sc.render.image_settings; f.file_format = 'WEBP'; f.color_mode = 'RGBA'; f.quality = 88; sc.render.filepath = f'{GAME}/images/pass/{N}.webp'; bpy.ops.render.render(write_still=True); print('PROBE', N, tris, 'triangles')
