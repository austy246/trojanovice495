"""Změří model proti výkresu a vyveze trojanovice495.glb (dům, garáž, cesty; bez zeleně a kopců).

    blender -b model3d/trojanovice495.blend -P model3d/export.py
"""
import bpy, os, re, math
ZDE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(ZDE, '../src/data/nemovitost.ts'), encoding='utf8').read()
leg = {c: float(p) for c, p in re.findall(r"cislo: '([\d.]+)'.*?plocha: ([\d.]+), foto", src)}
print('KONTROLA místnost, model m², výkres m²')
tot = [0, 0]
for c, p in leg.items():
    o = bpy.data.objects['Podlaha ' + c]
    m = sum(f.area for f in o.data.polygons if f.normal.z > .9)
    tot[0] += m; tot[1] += p
    print(f'KONTROLA {c} {m:6.2f} {p:6.2f} {100 * (m / p - 1):+5.1f} %')
print(f'KONTROLA celkem {tot[0]:.2f} {tot[1]:.2f}')


def meze(n):
    v = [bpy.data.objects[n].matrix_world @ x.co for x in bpy.data.objects[n].data.vertices]
    return [(round(min(q[i] for q in v), 3), round(max(q[i] for q in v), 3)) for i in range(3)]


for n in ('Zdi přízemí', 'Zdi a strop podkroví', 'Garáž zdi'):
    me = bpy.data.objects[n].data
    hr = {}
    for p in me.polygons:
        for e in p.edge_keys:
            hr[e] = hr.get(e, 0) + 1
    print('KONTROLA', n, meze(n), 'otevřených hran', sum(k != 2 for k in hr.values()))
bpy.ops.object.select_all(action='DESELECT')
vynech = {'11 Zeleň', '12 Světla a kamery'}
for o in bpy.data.objects:
    if o.users_collection[0].name in vynech or o.name.startswith(('Kopce', 'Louka', 'Terén')):
        continue
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(ZDE, 'trojanovice495.glb'), use_selection=True, export_apply=True,
                          export_image_format='JPEG', export_jpeg_quality=85, export_extras=True, export_yup=True)
print('KONTROLA glb', round(os.path.getsize(os.path.join(ZDE, 'trojanovice495.glb')) / 1e6, 1), 'MB')
