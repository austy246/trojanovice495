"""blender -b model3d/trojanovice495.blend -P model3d/render.py -- [vzorky] [měřítko %] [část názvu kamery ...]"""
import bpy, math, os, sys
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
vz, pct, jen = int(arg[0]) if arg else 256, int(arg[1]) if len(arg) > 1 else 100, arg[2:]
sc = bpy.context.scene
pr = bpy.context.preferences.addons['cycles'].preferences
for typ in ('OPTIX', 'CUDA'):
    try:
        pr.compute_device_type = typ; pr.get_devices()
        if any(d.type == typ for d in pr.devices):
            for d in pr.devices:
                d.use = d.type == typ
            sc.cycles.device = 'GPU'; print('GPU přes', typ); break
    except TypeError:
        pass
sc.cycles.samples, sc.render.resolution_percentage = vz, pct
kam = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rendery'); os.makedirs(kam, exist_ok=True)
for o in sorted((o for o in bpy.data.objects if o.type == 'CAMERA'), key=lambda o: o.name):
    if jen and not any(j in o.name for j in jen):
        continue
    otevri = [k.split(':') for k in o.get('otevřít', '').split()]   # dveře, které jsou na fotce otevřené nebo za zády fotografa
    def dvere(zn):
        for k, u in otevri:
            e = bpy.data.objects['Dveře ' + k]
            if u == 'skrýt':
                for c in e.children:
                    c.hide_render = zn > 0
            else:
                e.rotation_euler.z += zn * e['otevření_znaménko'] * math.radians(float(u))
    dvere(1)
    sc.camera = o; sc.view_settings.exposure = o.get('expozice', 0)
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
    sc.render.filepath = os.path.join(kam, o.name.split(' ')[0] + ('' if o.name[0] in 'FVK' else '-z-jihu') + '.jpg')
    bpy.ops.render.render(write_still=True)
    dvere(-1)
