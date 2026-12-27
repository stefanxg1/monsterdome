import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand import *
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
out = os.path.dirname(os.path.abspath(__file__))
for s, n in ((1, 'R'), (-1, 'L')): arm('arm' + n, s, lambda p, n: np.ones_like(p), .085)
shade(warm='#6a4a72'); keys(); obs = [q['ob'] for q in PARTS]; print('PROBE', [len(q['q']) * 2 for q in PARTS])
bpy.ops.export_scene.gltf(filepath=out + '/hands.glb', export_format='GLB', export_yup=True, export_morph=True, export_morph_normal=True, export_vertex_color='MATERIAL', export_animations=False)
bpy.ops.wm.save_as_mainfile(filepath=out + '/hands.blend')
PARTS.clear(); [bpy.data.objects.remove(o) for o in obs]
purple = rgb('#a93bdc')
for i, (nm, key, s) in enumerate([('relaxed', None, 1), ('rude', 'rude', 1), ('grip', 'grip', 1), ('rudepalm', 'rude', 1)]): arm(nm, s, lambda p, n: np.broadcast_to(purple, p.shape).copy(), .085)
shade(); keys()
for i, q in enumerate(PARTS):
    o = q['ob']; o.location = (-1.05 + i * .7, 0, .45 if i in (0, 2) else -.45); o.rotation_euler = (0, 0 if i in (0, 2) else math.pi, math.pi if i == 3 else 0)
    if i: o.data.shape_keys.key_blocks['grip' if i == 2 else 'rude'].value = 1
stage(out + '/hands', [((0, 4.6, .3), (0, 0, 0))], [], 900)
