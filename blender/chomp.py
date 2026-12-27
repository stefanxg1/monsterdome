import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand import *
import time; t0 = time.time()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
SKIN, TOY, GLASS = ('skin', .42), ('toy', .4), ('glass', .05, 0, .55)
blue, deep, pale, orange, bone, dark, red = map(rgb, ['#3d86f0', '#1f55c4', '#d5ecff', '#ffa52e', '#fff6e2', '#4a0f35', '#ff6f8f'])
yellow, beak, white, pink, teal, sky = map(rgb, ['#ffd21f', '#ff8a1f', '#ffffff', '#ff3d8b', '#17c3b2', '#bff2ff'])
EYES = [(s * .205, .4, .36, .165) for s in (-1, 1)]
def solid(p):
    d = su(ell(p, (0, 0, -.17), (.6, .56, .5)), ell(p, (0, .02, .3), (.49, .46, .46)), .14)
    d = su(d, ell(p, (0, .32, -.0), (.56, .42, .27)), .1) # the jaw
    for s in (-1, 1): d = su(d, ball(p, (s * .205, .3, .37), .185), .07); d = ss(d, ball(p, (s * .085, .735, .135), .024), .03) # brows, nostrils
    return d
mz = lambda x: .0 + .5 * x * x
def mouth(p): return ell(np.stack([p[..., 0], p[..., 1], p[..., 2] - mz(p[..., 0])], -1), (0, .68, 0), (.42, .36, .125))
RZ, C = -.37, (0, .03)
def ringd(p, r=.17): x, y = p[..., 0], p[..., 1] - C[1]; a = np.arctan2(x, y); return a, np.sqrt((np.hypot(x, y) - .68) ** 2 + (p[..., 2] - RZ) ** 2) - r
def body(p): return ss(ss(solid(p), mouth(p), .035), ringd(p, .2)[1], .03)
def shut(p): # squeeze the mouth nearly closed; lips, teeth and tongue go together
    x = np.clip(p[:, 0], -.4, .4); z = mz(x); far = np.sqrt((p[:, 0] / .43) ** 2 + ((p[:, 2] - z) / .15) ** 2); w = (1 - step(.9, 1.75, far)) * step(.12, .42, p[:, 1]); q = p.copy(); q[:, 2] = z + (p[:, 2] - z) * (1 - .84 * w); return q
SPOTS = [(-.48, -.22, .3, .1), (.46, -.27, .2, .08), (-.36, -.44, -.02, .075), (.33, -.33, .5, .07), (-.55, .02, .08, .06), (.56, -.12, -.02, .06)]
def skin(p, n):
    c = mix(np.broadcast_to(blue, p.shape), deep, step(.25, -1.1, n[:, 1] * .8 + n[:, 2] * -.2) * .55); c = mix(c, blue * 1.25, step(.2, .8, p[:, 2]) * .35)
    belly = 1 - step(.8, 1.1, np.sqrt((p[:, 0] / .4) ** 2 + ((p[:, 2] + .42) / .36) ** 2)); c = mix(c, pale, belly * step(0, .2, p[:, 1]) * step(-.4, -.46, p[:, 2])); c = mix(c, deep * .55, 1 - step(.0, .05, ringd(p, .2)[1]))
    for (x, y, z, r) in SPOTS: c = mix(c, deep, (1 - step(r * .8, r * 1.15, ln(p - V(x, y, z)))) * .8)
    return mix(c, dark, step(.0, .03, -solid(p)) * (1 - step(.005, .03, np.abs(mouth(p)))))
build('body', body, (-.8, -.75, -.8), (.8, .9, .9), .038, skin, SKIN, shut=shut)
def teeth(p):
    d = 9
    for x in (-.31, -.19, -.064, .064, .19, .31):
        y = toward(solid, (x, .2, mz(x) + .05), (0, 1, 0))[1] - .085; top = mz(x) + .125 * math.sqrt(1 - (x / .42) ** 2) + .03; d = np.minimum(d, cone(p, (x, y, top), (x, y + .015, top - .1), .046, .016))
    for x in (-.25, -.127, .127, .25):
        y = toward(solid, (x, .2, mz(x) - .05), (0, 1, 0))[1] - .09; low = mz(x) - .125 * math.sqrt(1 - (x / .42) ** 2) - .03; d = np.minimum(d, cone(p, (x, y, low), (x, y + .012, low + .085), .04, .015))
    return d
flat = lambda c: lambda p, n: np.broadcast_to(c, p.shape).copy()
build('teeth', teeth, (-.4, .3, -.3), (.4, .85, .3), .017, flat(bone), ('teeth', .25), shut=shut)
build('tongue', lambda p: su(ell(p, (-.055, .52, -.085), (.15, .2, .055)), ell(p, (.055, .52, -.085), (.15, .2, .055)), .03), (-.3, .2, -.2), (.3, .8, .05), .035, flat(red), ('teeth', .25), shut=shut)
def spikes(p):
    d = 9
    for deg, s in [(14, .8), (76, 1)]:
        a = math.radians(deg); u = V(0, -math.sin(a), math.cos(a)); b = toward(solid, (0, 0, .1), u); d = np.minimum(d, cone(p, b - u * .05, b + u * .15 * s + V(0, -.03, .02), .1 * s, .022))
    for s in (-1, 1): b = toward(solid, (0, 0, .2), (s * .62, -.12, .55)); d = np.minimum(d, cone(p, b - V(s * .03, 0, .03), b + V(s * .09, -.02, .13), .07, .02))
    return d
build('spikes', spikes, (-.7, -.95, -.2), (.7, .3, 1.05), .027, lambda p, n: mix(np.broadcast_to(orange, p.shape), rgb('#ffe08a'), step(0, .15, solid(p))), SKIN)
# Costume: duck ring
# plain yellow tube, with separate white bands wrapped round it so that every edge is sharp
flat = lambda c: lambda p, n: np.broadcast_to(c, p.shape).copy()
BANDS = [s * math.radians(k) for k in (48, 132) for s in (-1, 1)]
def ring(p): return np.minimum(ringd(p)[1], cone(p, (0, -.83, -.3), (0, -.98, -.13), .085, .02))
def bands(p):
    a, d = ringd(p, .192); e = 9
    for b in BANDS: e = np.minimum(e, np.abs((a - b + math.pi) % (2 * math.pi) - math.pi) * np.maximum(np.hypot(p[..., 0], p[..., 1] - C[1]), .3) - .135)
    return ss(d, -e, .05)
build('ring', ring, (-.95, -1.08, -.65), (.95, .95, .0), .038, flat(yellow), TOY)
build('bands', bands, (-.95, -.95, -.65), (.95, .95, .0), .026, flat(white), TOY)
build('duck', lambda p: su(cone(p, (0, .82, -.36), (0, .96, -.28), .095, .085), ell(p, (0, 1.01, -.235), (.135, .14, .125)), .03), (-.25, .65, -.55), (.25, 1.25, -.02), .026, flat(rgb('#ffdb3d')), TOY)
build('beak', lambda p: su(ell(p, (0, 1.14, -.24), (.075, .085, .022)), ell(p, (0, 1.125, -.272), (.06, .07, .02)), .012), (-.15, 1, -.35), (.15, 1.3, -.15), .017, flat(beak), TOY)
build('duckeyes', lambda p: np.minimum(ball(p, (.082, 1.075, -.19), .026), ball(p, (-.082, 1.075, -.19), .026)), (-.15, 1, -.25), (.15, 1.15, -.13), .015, flat(rgb('#23102b')), TOY)
# Costume: mask pushed up on the forehead, with strap and snorkel
MN = V(0, .5, .86) / math.hypot(.5, .86); MC = toward(solid, (0, .05, .25), MN) + MN * .035; MT = V(0, MN[2], -MN[1])
def local(p): q = p - MC; return q[..., 0], q @ MT, q @ MN
def rect(u, v, a=.265, b=.115, r=.1): x, y = np.abs(u) - a + r, np.abs(v) - b + r; return np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - r
def frame(p): u, v, w = local(p); d = rect(u, v); return np.minimum(np.hypot(d, w - .02) - .042, np.hypot(d, w + .03) - .05)
build('mask', frame, (-.45, -.1, .4), (.45, .75, 1.1), .024, flat(pink), TOY)
build('glass', lambda p: np.maximum(rect(*local(p)[:2]), np.abs(local(p)[2] - .025) - .014), (-.4, -.1, .4), (.4, .75, 1.1), .024, flat(sky), GLASS)
back = V(0, -.47, .3); along = back - MC; SN = V(0, -along[2], along[1]) / np.linalg.norm(along)
build('strap', lambda p: np.maximum(np.hypot((solid(p) - .004) / .55, (p - MC) @ SN) * .62 - .03, -rect(*local(p)[:2]) - .02), (-.75, -.75, .0), (.75, .75, 1.05), .026, flat(rgb('#6a35a0')), TOY)
SP = [(-.4, .5, .19), (-.545, .34, .2), (-.585, .15, .42), (-.575, .04, .75), (-.55, 0, 1.06)]
def snorkel(p): return np.minimum(tube(p, SP, .048), cone(p, (-.553, .005, .99), (-.549, 0, 1.08), .066, .066))
build('snorkel', snorkel, (-.75, -.15, .05), (-.25, .65, 1.25), .024, lambda p, n: mix(mix(np.broadcast_to(teal, p.shape), white, step(.0, .06, p[:, 2] - .84) * (p[:, 2] < .93)), beak, step(.93, .94, p[:, 2])), TOY)
# Moving parts, each with its own origin
def tail(p): return tube(p, [(0, 0, -.1), (0, 0, .1), (0, -.03, .32), (0, -.12, .52)], .2, .05)
build('tail1', tail, (-.35, -.4, -.4), (.35, .35, .7), .034, lambda p, n: mix(np.broadcast_to(blue, p.shape), deep, step(-.3, .9, -n[:, 1]) * .1 + step(.1, .5, p[:, 2]) * .35), SKIN, 'tail')
build('tail2', lambda p: np.minimum(cone(p, (0, .13, .13), (0, .27, .19), .08, .02), cone(p, (0, .06, .33), (0, .18, .41), .062, .018)), (-.2, -.1, 0), (.2, .4, .55), .024, flat(orange), SKIN, 'tail')
for s, nm in ((1, 'R'), (-1, 'L')):
    arm('arm' + nm, s, lambda p, n: mix(np.broadcast_to(blue, p.shape), deep, step(-.24, -.42, p[:, 2]) * .3))
    build('leg' + nm, lambda p: su(cone(p, (0, 0, .1), (0, .0, -.28), .2, .13), ell(p, (0, .06, -.35), (.15, .2, .1)), .06), (-.35, -.3, -.6), (.35, .4, .45), .032, lambda p, n: mix(np.broadcast_to(blue, p.shape), deep, step(-.1, -.4, p[:, 2]) * .3), SKIN, 'leg' + nm)
    def fin(p, s=s):
        x = p[..., 0] - s * .22 * np.maximum(p[..., 1], 0); y = p[..., 1]; w = .13 + .17 * step(.05, .6, y); u = np.stack([x, y, p[..., 2]], -1)
        plate = -su(-(-su(-(np.abs(x) - w), -(np.abs(y - .3) - .3 + .9 * x * x), .09)), -(np.abs(p[..., 2] + .425 + .014 * np.cos(x / w * 8) * step(.15, .45, y)) - .03), .03)
        cup = np.maximum(np.abs(ell(p, (0, .06, -.355), (.165, .215, .115))) - .018, p[..., 2] + .33); return su(plate * .8, cup, .03)
    build('fin' + nm, fin, (-.5, -.3, -.55), (.55, .75, -.2), .03, lambda p, n: mix(np.broadcast_to(beak, p.shape), yellow, step(.3, .62, p[:, 1]) * .8), TOY, 'leg' + nm)
print('PROBE meshed', round(time.time() - t0, 1), 's', sum(len(q['q']) for q in PARTS) * 2, 'triangles', {q['ob'].name: len(q['q']) * 2 for q in PARTS}); shade(); print('PROBE shaded', round(time.time() - t0, 1)); keys()
glass = [q['ob'] for q in PARTS if q['ob'].name == 'glass'][0]
names = [join('body', 'body'), join('tail', 'tail')] + [join(k + n, k + n) for k in ('arm', 'leg') for n in 'RL']
out = os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in names]
bpy.ops.export_scene.gltf(filepath=out + '/chomp.glb', export_format='GLB', use_selection=True, export_yup=True, export_morph=True, export_morph_normal=True, export_vertex_color='MATERIAL', export_animations=False)
print('PROBE glb', os.path.getsize(out + '/chomp.glb') // 1024, 'KB')
O = {o.name: o for o in names} # pose for the pictures
for s, n in ((1, 'R'), (-1, 'L')): O['arm' + n].location = (s * .5, .03, 0); O['arm' + n].rotation_euler = (math.radians(12), math.radians(-s * 48), 0); O['leg' + n].location = (s * .24, 0, -.54)
O['armR'].rotation_euler = (math.radians(-8), math.radians(180 + 24), 0); O['armR'].data.shape_keys.key_blocks['rude'].value = 1
O['tail'].location = (0, -.42, -.06); O['tail'].rotation_euler = (math.radians(68), 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=out + '/chomp.blend')
stage(out + '/chomp', [((2.1, 4.6, 1.3), (0, .05, 0)), ((-2.3, -4.4, 1.7), (0, 0, 0)), ((0, 5.1, .5), (0, 0, 0))], EYES)
print('PROBE done', round(time.time() - t0, 1), 's')
