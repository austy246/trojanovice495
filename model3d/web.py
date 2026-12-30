"""Webová verze modelu pro virtuální prohlídku: zavřené dveře s ASCII extras, kolizní sítě, terén a úsporná zeleň.

    blender -b model3d/trojanovice495.blend -P model3d/web.py [-- cesta/dum.glb]

Bez cesty zapíše public/model/dum.glb. Soubor .blend nemění. Komprese Draco, textury WebP.
"""
import bpy, bmesh, math, os, sys, unicodedata
import numpy as np
from mathutils import Matrix, Vector

ZDE = os.path.dirname(os.path.abspath(__file__))
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
CIL = os.path.abspath(arg[0]) if arg else os.path.join(ZDE, '../public/model/dum.glb')
VYREZ = (-40, 62, -50, 40)                         # okolí v metrech: x od, do, y od, do
OB = bpy.data.objects
bpy.context.view_layer.update()
kol = bpy.data.collections.new('Web'); bpy.context.scene.collection.children.link(kol)
puvodni = list(OB)


def sit(jm, verts, faces, mat=None):
    me = bpy.data.meshes.new(jm); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if mat:
        me.materials.append(mat)
    o = OB.new(jm, me); kol.objects.link(o)
    return o


def svet(o):
    return [o.matrix_world @ v.co for v in o.data.vertices]


def meze(objs):
    v = np.array([p for o in objs for p in svet(o)])
    return v.min(0), v.max(0)


# ---------------------------------------------------------------- dveře
POSUV_VNITRNI = {'g02': (.48, -.95), 'g12': (.68, .78)}   # pevné pole v m, díl šířky, o který postav.py křídlo odsouvá; g02 se otvírá proti ose X
dvere, pevne = {}, []
vynech = set()
for e in [o for o in puvodni if o.type == 'EMPTY' and o.name.startswith('Dveře')]:
    jm = e.name.split()[1]
    if 'skryté' in e:                              # křídlo na fotkách není, průchod zůstává volný
        vynech |= {e, *e.children}
        continue
    ex = {'dvere_id': jm if 'pevné' not in e.name else jm + '_pevne'}
    if 'zavřeno_rad' in e:
        e.rotation_euler.z = e['zavřeno_rad']
        ex |= {'dvere_typ': 'kridlove', 'zavreno_rad': float(e['zavřeno_rad']), 'smer': int(e['otevření_znaménko'])}
    elif 'posun_m' in e:
        ex |= {'dvere_typ': 'posuvne', 'posun_m': float(e['posun_m'])}
    elif 'ovládání' in e:
        w = max(v.co.x for c in e.children for v in c.data.vertices); pm = POSUV_VNITRNI[jm][1] * w
        e.matrix_world = e.matrix_world @ Matrix.Translation((-pm, 0, 0))
        ex |= {'dvere_typ': 'posuvne', 'posun_m': pm}
    else:
        ex |= {'dvere_typ': 'pevne'}; pevne.append(e)
    if jm == 'g03':                                # za dveřmi technického zázemí stojí kotel
        ex['max_uhel_rad'] = math.radians(70)
    if jm == 'g11':                                # naplno otevřené křídlo by narazilo do vybavení
        ex['max_uhel_rad'] = math.radians(85)
    ex['sirka_m'] = max(v.co.x for c in e.children for v in c.data.vertices)
    for k in list(e.keys()):
        del e[k]
    for k, v in ex.items():
        e[k] = v
    dvere[ex['dvere_id']] = e
bpy.context.view_layer.update()

# ---------------------------------------------------------------- terén a cesty ve výřezu
for jm in ('Terén', 'Silnice', 'Plot · obklad deska'):
    o = OB[jm]; bm = bmesh.new(); bm.from_mesh(o.data)
    for k, (lo, hi) in enumerate((VYREZ[:2], VYREZ[2:])):
        for c, zn in ((lo, -1), (hi, 1)):
            no = Vector((zn, 0, 0)) if k == 0 else Vector((0, zn, 0))
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=no * c * zn, plane_no=no, clear_outer=True)
    bm.to_mesh(o.data); bm.free()

# ---------------------------------------------------------------- úsporná zeleň: na druh jedna síť, stromy podle původních poloh a rozměrů
LIST = {'Smrk': (.035, .075, .040), 'Tuje': (.05, .11, .04), 'Jalovec': (.07, .13, .08), 'Bříza': (.13, .20, .05), 'Listnáč': (.07, .14, .035),
        'Habr': (.09, .17, .04), 'Buk': (.13, .025, .03), 'Dřišťál': (.17, .03, .035), 'Keř': (.09, .16, .05), 'Ozdobnice': (.25, .24, .09)}


def barva(jm, c):
    m = bpy.data.materials.new(jm); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .95
    return m


KMEN = barva('Kmen', (.10, .07, .045)); KMENB = barva('Kmen brizy', (.55, .54, .50))
rng = np.random.default_rng(495)


def kuzel(V, F, c, r, z0, z1, n=7, r2=0.):
    i0 = len(V); f0 = rng.random() * 6
    for z, q in ((z0, r), (z1, max(r2, .01))):
        V += [(c[0] + q * math.cos(f0 + 2 * math.pi * k / n), c[1] + q * math.sin(f0 + 2 * math.pi * k / n), z) for k in range(n)]
    F += [(i0 + k, i0 + (k + 1) % n, i0 + n + (k + 1) % n, i0 + n + k) for k in range(n)] + [tuple(range(i0, i0 + n))[::-1]]


bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
KV_, KF_ = np.array([v.co for v in bm.verts]), [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()


def koule(V, F, c, r):
    i0 = len(V); w = rng.normal(size=(6, 3)) * 3.2; f = rng.random(6) * 6.28                 # oblé boule listí místo náhodných špiček
    q = KV_ * (1 + .055 * np.sin(KV_ @ w.T + f).sum(1, keepdims=True)) * np.array(r) + np.array(c)
    V += [tuple(v) for v in q]; F += [tuple(i0 + k for k in f) for f in KF_]


zelen, kmeny, stromy = {}, {'Kmen': ([], []), 'Kmen brizy': ([], [])}, []
for o in [o for o in puvodni if o.type == 'MESH' and o.users_collection and o.users_collection[0].name == '11 Zeleň']:
    b = np.array([o.matrix_world @ Vector(q) for q in o.bound_box]); lo, hi = b.min(0), b.max(0)
    x, y, z = o.matrix_world.translation; druh = o.name.split('.')[0].split()[0]
    if not (VYREZ[0] < x < VYREZ[1] and VYREZ[2] < y < VYREZ[3]) or druh not in LIST:
        continue
    V, F = zelen.setdefault(druh, ([], [])); h, r = hi[2] - z, (hi[0] - lo[0] + hi[1] - lo[1]) / 4
    if druh in ('Smrk', 'Tuje'):
        n = 4 if druh == 'Smrk' else 2
        for k in range(n):
            t = k / n; kuzel(V, F, (x, y), r * .85 * (1 - t * .8), z + h * (.10 + .86 * t * .92), z + h * min(1, .10 + .86 * (t + 1.6 / n)), 9)
    elif druh in ('Jalovec', 'Keř', 'Dřišťál', 'Ozdobnice'):
        koule(V, F, (x, y, z + h * .45), (r * .85, r * .85, h * .6))
    else:
        for k in range(5):
            f_ = 2 * math.pi * k / 4; q = r * .42 if k < 4 else 0
            koule(V, F, (x + q * math.cos(f_), y + q * math.sin(f_), z + h * (.58 if k < 4 else .76)), (r * .55, r * .55, h * .24))
    if druh in ('Smrk', 'Bříza', 'Listnáč', 'Habr', 'Buk'):
        rk = max(.06, h * .013); kuzel(*kmeny['Kmen brizy' if druh == 'Bříza' else 'Kmen'], (x, y), rk, z - .2, z + h * .6, 6, rk * .6); stromy.append((x, y, z, max(rk, .12)))
for druh, (V, F) in zelen.items():
    o = sit('Zelen ' + druh, V, F, barva('Zelen ' + druh, LIST[druh]))
    if druh not in ('Smrk', 'Tuje'):
        o.data.shade_smooth()
for jm, (V, F) in kmeny.items():
    if V:
        sit(jm, V, F, KMEN if jm == 'Kmen' else KMENB)

# ---------------------------------------------------------------- kolize
kolize = []


def K(o, druh):
    o['kolize'] = True; o['kolize_druh'] = druh; kolize.append(o); return o


def kvadry(jm, B, druh):
    V, F = [], []
    for x0, x1, y0, y1, z0, z1 in B:
        i = len(V); V += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        F += [(i, i + 3, i + 2, i + 1), (i + 4, i + 5, i + 6, i + 7)] + [(i + k, i + (k + 1) % 4, i + 4 + (k + 1) % 4, i + 4 + k) for k in range(4)]
    return K(sit(jm, V, F), druh)


def kopie(jm, zdroje, druh, stropy=()):
    """stropy: ze střešních desek se bere jen spodní líc"""
    V, F = [], []
    for n in zdroje:
        i = len(V); V += svet(OB[n]); F += [tuple(i + v for v in p.vertices) for p in OB[n].data.polygons]
    for n in stropy:
        i = len(V); V += svet(OB[n]); F += [tuple(i + v for v in p.vertices) for p in OB[n].data.polygons if p.normal.z < -.3]
    return K(sit(jm, V, F), druh)


def desky_strech(*zac):
    return [o.name for o in puvodni if o.type == 'MESH' and o.name.startswith(zac) and any(k in o.name for k in (' plocha', ' okap ', ' valba', ' polovalba'))]


kopie('Kolize zdi prizemi', ['Zdi přízemí'], 'zdi'); kopie('Kolize zdi podkrovi', ['Zdi a strop podkroví'], 'zdi', desky_strech('Střecha ', 'Křídlo ')); kopie('Kolize zdi garaz', ['Garáž zdi'], 'zdi', desky_strech('Garáž střecha '))
kopie('Kolize podlahy', ['Podlaha pod prahy', 'Krytá terasa · terasová prkna', 'Garáž podlaha', 'Garáž prkenná podlaha'], 'podlaha')
kopie('Kolize teren', ['Terén'] + [o.name for o in puvodni if o.name.startswith(('Chodník', 'Vstup', 'Zámková dlažba')) and 'obruba' not in o.name], 'teren')
P = []
for e in pevne:
    lo, hi = meze(e.children); P.append((lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
kvadry('Kolize pevna pole', P, 'pevne')

# rampa místo schodů: řezy vedou předními hranami stupňů, výška přesně 0,2 m na stupeň
REZY = [((6.80, -10.45), (6.84, -9.52), 0)] + [(a_, b_, .2 * i) for i, (a_, b_) in enumerate((
    ((6.53, -10.42), (6.59, -9.50)), ((6.20, -10.42), (6.59, -9.50)), ((5.74, -10.30), (6.59, -9.42)), ((5.53, -9.78), (6.59, -9.31)), ((5.53, -9.42), (6.59, -9.09))), 1)]
REZY += [((5.53, y_), (6.59, y_), z_) for y_, z_ in ((-8.86, 1.2), (-6.75, 3.0))]
V = [(*p, z) for a_, b_, z in REZY for p in (a_, b_)]
K(sit('Kolize rampa schody', V, [(2 * i + 1, 2 * i, 2 * i + 2, 2 * i + 3) for i in range(len(REZY) - 1)]), 'rampa')
xa, xb, ya, yb = 29.23, 29.97, 8.82, 12.22       # schody podél příčky, okoli.py SX a SY
K(sit('Kolize rampa garaz', [(xa, ya, -.12), (xb, ya, -.12), (xb, yb, 2.65), (xa, yb, 2.65), (xb, yb + .2, 2.65), (xa, yb + .2, 2.65)], [(0, 1, 2, 3), (3, 2, 4, 5)]), 'rampa')

# zábradlí jako svislé desky
xz, yz, xk = 6.595, -6.335, 10.14
V, F = [], []
for p, q, zp, zq in (((xz, -9.45), (xz, -6.72), .55, 3.0), ((xz, -6.72), (xz, yz), 3.0, 3.0), ((xz, yz), (xk, yz), 3.0, 3.0)):
    p, q = Vector(p), Vector(q); n = (q - p).normalized().orthogonal() * .025; i = len(V)
    V += [(*(c + s * n), z + dz) for dz in (-.1, 1.0) for c, z, s in ((p, zp, 1), (q, zq, 1), (q, zq, -1), (p, zp, -1))]
    F += [(i, i + 1, i + 2, i + 3), (i + 7, i + 6, i + 5, i + 4)] + [(i + k, i + 4 + k, i + 4 + (k + 1) % 4, i + (k + 1) % 4) for k in range(4)]
K(sit('Kolize zabradli', V, F), 'zabradli')

# nábytek: půdorys do sítě po 5 cm, buňky slité do kvádrů
BUNKA = .05
VYNECH = ('Obraz', 'Svítidla', 'Podlahové lišty', 'Hala vypínače', 'Záclona', 'Garáž vybavení · trámy', 'Garáž vybavení · zinek')


def nabytek(objs, zem):
    bun = {}
    for o in objs:
        m = o.matrix_world; o.data.calc_loop_triangles(); v = [np.array(m @ q.co) for q in o.data.vertices]
        for t in o.data.loop_triangles:
            a_, b_, c_ = (v[i] for i in t.vertices)
            n = max(1, int(max(np.linalg.norm(b_ - a_), np.linalg.norm(c_ - a_), np.linalg.norm(c_ - b_)) / (BUNKA * .6)) + 1)
            u, w = np.meshgrid(np.arange(n + 1) / n, np.arange(n + 1) / n); s = u + w <= 1.0001; u, w = u[s][:, None], w[s][:, None]
            q = a_ + u * (b_ - a_) + w * (c_ - a_); q = q[(q[:, 2] > zem + .12) & (q[:, 2] < zem + 1.4)]
            for x, y, z in zip(np.floor(q[:, 0] / BUNKA).astype(int), np.floor(q[:, 1] / BUNKA).astype(int), q[:, 2]):
                bun[x, y] = max(bun.get((x, y), 0), z)
    out, zb = [], dict(bun)
    while zb:
        x, y = min(zb); x1 = x
        while (x1 + 1, y) in zb: x1 += 1
        y1 = y
        while all((k, y1 + 1) in zb for k in range(x, x1 + 1)): y1 += 1
        h = max(zb.pop((k, l)) for k in range(x, x1 + 1) for l in range(y, y1 + 1))
        out.append((x * BUNKA, (x1 + 1) * BUNKA, y * BUNKA, (y1 + 1) * BUNKA, zem, h + .02))
    return out


B = []
for c, zem in (('06 Vybavení přízemí', 0), ('07 Vybavení podkroví', 3.0), ('08 Garáž', -.12)):
    sk = {}
    for o in bpy.data.collections[c].objects:
        if o.type == 'MESH' and not o.name.startswith(VYNECH) and (c[:2] != '08' or o.name.startswith('Garáž vybavení')):
            sk.setdefault(o.name.split(' · ')[0], []).append(o)
    for g in sk.values():
        B += nabytek(g, zem)
B += nabytek([o for o in puvodni if o.name.startswith('Krb')], 0) + nabytek([OB['Krytá terasa · obklad deska'], OB['Krytá terasa · stupně']], -.05)
kvadry('Kolize nabytek', B, 'nabytek')
kvadry('Kolize kmeny', [(x - r, x + r, y - r, y + r, z - .2, z + 2.5) for x, y, z, r in stromy], 'kmen')

# ---------------------------------------------------------------- zapečené světlo: svetlo-1.webp a svetlo-2.webp vedle GLB, druhé UV a extras svetlo
if not os.environ.get('WEB_BEZ_SVETLA'):
    sys.path.insert(0, ZDE); import svetlo
    zaloha = {m: m.copy() for m in list(bpy.data.materials)}      # pečení mění uzly materiálů, vývoz potřebuje původní
    svetlo.zapec(puvodni, vynech, dvere, os.path.dirname(CIL), list(zaloha))
    for m, z in zaloha.items():
        jm = m.name; m.name = jm + ' peceni'; m.user_remap(z); z.name = jm

# ---------------------------------------------------------------- názvy, místnosti, výběr a vývoz
for o in puvodni:
    if o.name.startswith('Podlaha ') and o.name[8:9].isdigit():
        o['mistnost'] = o.name[8:12]


def ascii_(s):
    return unicodedata.normalize('NFKD', s.replace(' · ', '__')).encode('ascii', 'ignore').decode().replace(' ', '_')


bpy.ops.object.select_all(action='DESELECT')
vyvoz = []
for o in list(OB):
    if o in vynech or o.type not in ('MESH', 'EMPTY') or o.users_collection[0].name in ('11 Zeleň', '12 Světla a kamery') or o.name.startswith(('Kopce', 'Louka')):
        continue
    vyvoz.append(o); o.select_set(True)
for o in vyvoz:
    o.name = ascii_(o.name)
    if o.type == 'MESH':
        o.data.name = o.name
        for m in o.data.materials:
            if m:
                m.name = ascii_(m.name)
# úspora: hustě dělené hřebenáče a kožešiny se zjednoduší, normály a drsnosti mají 512 px, zblízka viditelné plochy 1024 px
for o in vyvoz:
    if o.type == 'MESH' and any(k in o.name for k in ('hrebenace', 'kozesina')):
        m = o.modifiers.new('Web', 'DECIMATE'); m.ratio = .3
ZBLIZKA = ('parkety', 'tramy', 'palubky', 'stupne', 'obklad_n', 'obklad_d', 'dvere_drevo', 'zamkova_dlazba', 'prkna_hruba', 'terazzo_n', 'tasky', 'trava')
for i in bpy.data.images:
    i.name = ascii_(i.name)
    if i.name.endswith(('normala', 'drsnost')) and i.size[0]:
        mx = 1024 if i.name.startswith(ZBLIZKA) and i.name.endswith('normala') else 512; q = mx / max(i.size)
        if q < 1:
            i.scale(round(i.size[0] * q), round(i.size[1] * q))
if not os.environ.get('WEB_BEZ_VYVOZU'):
    os.makedirs(os.path.dirname(CIL), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=CIL, use_selection=True, export_apply=True, export_extras=True, export_yup=True, export_cameras=False, export_lights=False,
                              export_image_format='WEBP', export_image_quality=82, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
                              export_draco_position_quantization=16, export_draco_normal_quantization=10, export_draco_texcoord_quantization=14)
    print('WEB', CIL, round(os.path.getsize(CIL) / 1e6, 2), 'MB; dveří', len(dvere), 'kvádrů nábytku', len(B), 'stromů', len(stromy))
