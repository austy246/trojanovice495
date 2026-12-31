"""Zapečené světlo pro web.py: obloha a odražené světlo, přímé slunce ne (to počítá prohlídka za běhu).

Atlas 1 = interiér domu a garáže; navíc obsahuje svítidla z modelu, místnosti bez oken by jinak byly černé, a denní složka
je v něm zesílená (oko uvnitř přivyká). Atlas 2 = venek, jen denní světlo. Texel = sRGB zakódovaná hodnota ozáření/π dělená měřítkem BILA[atlas].
Dveřní křídla se pečou zavřená v samostatném průchodu; ostatní plochy se pečou bez nich, jako by byly dveře otevřené.
Počet vzorků mění proměnná prostředí SVETLO_VZORKY. Je-li v SVETLO_KES složka, syrové složky se do ní uloží a příště načtou (jen pro ladění).
"""
import bpy, bmesh, math, os, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROZMER = 2048
SLUNCE, SILA_SLUNCE, SILA_OBLOHY = (.437, -.601, .669), 10., 1.        # směr ke slunci v osách Blenderu: azimut 200°, výška 42°
VYNECH = ('Terén', 'Silnice', 'Kopce', 'Louka', 'Plot', 'Střecha ', 'Křídlo ', 'Garáž střecha', 'Garáž doplňky', 'Satelit', 'Záclona', 'Střešní okna', 'Obraz',
          'Špalek', 'Židle', 'Barov', 'Zámková dlažba obruba', 'Chodník východ obruba', 'Hala vypínače', 'Vstup drobnosti', 'Armatury', 'Potrubí', 'Izolované', 'Hadice', 'Křeslo', 'Pohovka galerie', 'Podlahové lišty', 'Futon', 'Skládací', 'Matrace', 'Podlaha pod prahy')
KOLEKCE = ('01', '02', '03', '05', '06', '07', '08', '10')
GARAZ = (23.55, 33.92, 7.12, 14.22)                                    # vnitřek garáže: x od, do, y od, do
VZORKY_UVNITR = {'obloha': 3, 'odraz': 4, 'lampy': 6}                      # násobky vzorků: světlo uvnitř šumí víc než venku
PRUHLEDNE = ('sklo', 'voál', 'kouřové sklo')


def lin(h):
    return [((c / 255 + .055) / 1.055) ** 2.4 if c / 255 > .04045 else c / 255 / 12.92 for c in bytes.fromhex(h)]


def pruhledny(o):
    return any(m and m.name.startswith(PRUHLEDNE) for m in o.data.materials)


def realizuj(o, dg):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear(); o.data = me


def smery(n=14):
    z = 1 - (np.arange(n) + .5) / n; f = np.arange(n) * 2.39996
    return [Vector((math.sqrt(1 - a * a) * math.cos(b), math.sqrt(1 - a * a) * math.sin(b), a)) for a, b in zip(z, f)]


def rozdel(objs, blok):
    """na stěnu: 0 skrytá, 1 uvnitř, 2 venku; blok jsou zavřené dveře, okna, střechy a zdi"""
    V, F = [], []
    for o in blok:
        i = len(V); m = o.matrix_world; V += [m @ v.co for v in o.data.vertices]; F += [tuple(i + k for k in p.vertices) for p in o.data.polygons]
    T = BVHTree.FromPolygons(V, F); D = smery(); out = {}
    for o in objs:
        me = o.data; m = o.matrix_world; n3 = m.to_3x3().inverted().transposed(); me.calc_loop_triangles(); tr = {}
        for t in me.loop_triangles:
            tr.setdefault(t.polygon_index, []).append(t)
        L = np.zeros(len(me.polygons), int)
        for p in me.polygons:
            n = (n3 @ p.normal).normalized(); q = n.to_track_quat('Z', 'Y'); body = []
            for t in tr[p.index][:12]:
                a, b, c = (m @ me.vertices[i].co for i in t.vertices); body.append((a + b + c) / 3)
                if p.area > .3:
                    body += [a * u + b * v + c * w for u, v, w in ((.8, .1, .1), (.1, .8, .1), (.1, .1, .8), (.45, .45, .1), (.1, .45, .45), (.45, .1, .45))]
            videt = ven = cel = 0
            for b in body:
                h = T.ray_cast(b + n * .004, n, .03)
                if h[0]:
                    continue
                videt += 1
                for d in (D if videt <= 3 else D[:0]):
                    cel += 1; ven += T.ray_cast(b + n * .01, q @ d, 60)[0] is None
            g = body[0] + n * .05; vgar = GARAZ[0] < g.x < GARAZ[1] and GARAZ[2] < g.y < GARAZ[3] and g.z < 5.75
            L[p.index] = 0 if not videt else 1 if vgar else 2 if ven > .06 * cel else 1
        out[o.name] = L
    return out


def slozit(jm, dily):
    """jedna síť z (objekt, vybrané stěny) ve světových souřadnicích; vrátí objekt a pořadí rohů"""
    V, Fs, MI, N, U, SM, mats, rohy = [], [], [], [], [], [], [], []
    for o, L in dily:
        me = o.data; m = o.matrix_world; n3 = m.to_3x3().inverted().transposed(); i0 = len(V); V += [tuple(m @ v.co) for v in me.vertices]
        mp = []
        for x in me.materials:
            if x not in mats: mats.append(x)
            mp.append(mats.index(x))
        uv = me.uv_layers[0].data
        for p in me.polygons:
            if L[p.index]:
                Fs.append([i0 + k for k in p.vertices]); MI.append(mp[p.material_index]); SM.append(p.use_smooth)
                for l in p.loop_indices:
                    N.append((n3 @ me.corner_normals[l].vector).normalized()); U.append(tuple(uv[l].uv)); rohy.append((o.name, l))
    me = bpy.data.meshes.new(jm); me.from_pydata(V, [], Fs)
    for x in mats: me.materials.append(x)
    me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', SM)
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(U, 'f').ravel()); me.update(); me.normals_split_custom_set(N)
    o = bpy.data.objects.new(jm, me); bpy.context.scene.collection.objects.link(o)
    return o, rohy


def rozbal(o):
    me = o.data; l = me.uv_layers.new(name='Svetlo'); me.uv_layers.active = l
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), margin_method='FRACTION', rotate_method='AXIS_ALIGNED', island_margin=3 / ROZMER, area_weight=0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    a = np.empty(len(me.loops) * 2, 'f'); me.uv_layers['Svetlo'].data.foreach_get('uv', a)
    return a.reshape(-1, 2)


def dopln(a, m):
    """prázdné texely: nejdřív okolí ostrůvků, zbytek z hrubších úrovní"""
    a = a * m[..., None]
    for _ in range(6):
        s, w = np.zeros_like(a), np.zeros_like(m)
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            s += np.roll(a, (dx, dy), (0, 1)); w += np.roll(m, (dx, dy), (0, 1))
        n = (m == 0) & (w > 0); a[n] = s[n] / w[n][:, None]; m = np.where(n, 1, m)
    U = [(a, m)]
    while U[-1][0].shape[0] > 1:
        a_, m_ = U[-1]; h = a_.shape[0] // 2
        w = m_.reshape(h, 2, h, 2).sum((1, 3)); s = (a_ * m_[..., None]).reshape(h, 2, h, 2, 3).sum((1, 3)); U.append((s / np.maximum(w, 1e-6)[..., None], (w > 0).astype('f')))
    v = U[-1][0]
    for a_, m_ in U[-2::-1]:
        v = np.where(m_[..., None] > 0, a_, v.repeat(2, 0).repeat(2, 1))
    return v


def median(a, m):
    """medián 3×3 v rámci ostrůvku; šum po jednotlivých texelech by odšumovač nechal být jako texturu"""
    v = [a]
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        v.append(np.where(np.roll(m, (dx, dy), (0, 1))[..., None] > 0, np.roll(a, (dx, dy), (0, 1)), a))
    return np.median(np.stack(v), 0).astype('f')


def vyhlad(a, m, kol=14, s=.35):
    """uhladí slabé fleky v rámci ostrůvků, výrazné přechody a stíny nechá (váha podle rozdílu logaritmu jasu)"""
    a = a.copy()
    for i in range(kol + 4):                                             # poslední kola bez ohledu na jas: okraje stínů nemají být schodovité
        s = s if i < kol else 9.
        l = np.log(a.mean(2) + .004); g = np.zeros_like(a)
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            w = np.exp(-((np.roll(l, (dx, dy), (0, 1)) - l) / s) ** 2) * np.roll(m, (dx, dy), (0, 1)) * m; g += w[..., None] * (np.roll(a, (dx, dy), (0, 1)) - a)
        a += .22 * g
    return a


def prichyt(o, jmf, uv, maska, E, prah):
    """stěny užší než texel a stěny, které vyšly černé (boky obložek, hrany), převezmou světlo sousední stěny"""
    me = o.data; me.calc_loop_triangles(); tr = {}
    for t in me.loop_triangles: tr.setdefault(t.polygon_index, []).append(list(t.loops))
    uv = uv.copy(); n = len(me.polygons); J = np.where(maska > 0, E.max(2), 0); rohy, uzly, klice = {}, {}, []; otec = list(range(n))

    def koren(i):
        while otec[i] != i:
            otec[i] = otec[otec[i]]; i = otec[i]
        return i
    for p in me.polygons:                                                   # ostrůvky: stěny, které mají společný roh ve 3D i v atlasu
        kl = [(jmf[p.index], *(round(c * 500) for c in me.vertices[v].co)) for v in p.vertices]; klice.append(kl)
        for z, l in zip(kl, p.loop_indices):
            rohy.setdefault(z, []).append(p.index); otec[koren(p.index)] = koren(uzly.setdefault((z, *np.round(uv[l] * ROZMER * 4).astype(int)), p.index))
    ostr = {}
    for i in range(n): ostr.setdefault(koren(i), []).append(i)
    hot = np.ones(n, bool)
    for fs in ostr.values():                                                # rozhoduje celý ostrůvek, dlouhé trojúhelníky uvnitř zdi jsou v pořádku
        obs = 0; T = []; Q = []
        for i in fs:
            q = uv[list(me.polygons[i].loop_indices)] * ROZMER; k = len(q); Q.append(q)
            obs += abs(sum(q[j][0] * q[(j + 1) % k][1] - q[(j + 1) % k][0] * q[j][1] for j in range(k))) / 2; T += [np.random.default_rng(i).dirichlet(np.ones(3), 12) @ uv[t] * ROZMER for t in tr.get(i, [])]
        Q = np.concatenate(Q); dl = max(np.ptp(Q @ v) for v in np.array(((1, 0), (0, 1), (.7071, .7071), (.7071, -.7071)))); t = np.concatenate(T or [Q]).astype(int).clip(0, ROZMER - 1)
        if obs / max(dl, 1e-6) < 1.3 or (obs < 400 and np.percentile(J[t[:, 1], t[:, 0]], 90) < prah): hot[fs] = False
    spatne = int((~hot).sum())
    for _ in range(8):
        nove = []
        for i in np.flatnonzero(~hot):
            s = {}
            for z in klice[i]:
                for j in rohy[z]:
                    if hot[j]: s[j] = s.get(j, 0) + 1
            if not s:
                continue
            j = max(s, key=lambda j: (s[j], me.polygons[j].area)); lj = list(me.polygons[j].loop_indices); st = uv[lj].mean(0); cil = {z: uv[l] for z, l in zip(klice[j], lj)}
            for z in cil:                                                   # kousek dovnitř souseda, ať se nečte okraj ostrůvku
                d = st - cil[z]; r = np.linalg.norm(d) * ROZMER; cil[z] = cil[z] + d * min(.5, 1.2 / max(r, 1e-6))
            for z, l in zip(klice[i], me.polygons[i].loop_indices):
                uv[l] = cil[z] if z in cil else cil[min(cil, key=lambda c: sum((a - b) ** 2 for a, b in zip(c[1:], z[1:])))]
            nove.append(i)
        if not nove:
            break
        hot[nove] = True
    zb = np.flatnonzero(~hot)
    for i in zb: uv[list(me.polygons[i].loop_indices)] = 1 / ROZMER
    print('SVETLO přichyceno', spatne, 'stěn, bez souseda', len(zb)); return uv


def zapec(puvodni, vynech, dvere, cil, materialy):
    t0 = time.time(); sc = bpy.context.scene; OB = bpy.data.objects; dg = bpy.context.evaluated_depsgraph_get()
    vz = int(os.environ.get('SVETLO_VZORKY', 400)); listy = {c: i for i, e in dvere.items() for c in e.children}
    sit = [o for o in puvodni if o.type == 'MESH' and o not in vynech and not o.name.startswith(('Kopce', 'Louka'))]
    vnitrni = {o for o, i in listy.items() if i not in ('g01', 'g01_pevne', 'g13', 'g14', 'g15', 'g16', 'g17')}
    kol = lambda o: o.users_collection[0].name[:2]
    vyb = [o for o in sit if (kol(o) in KOLEKCE or o in listy) and not o.name.startswith(VYNECH) and not pruhledny(o)]
    for o in [o for o in sit if o.name.startswith(('Střecha ', 'Křídlo ', 'Garáž střecha')) and [m.name for m in o.data.materials if m].count('tašky')]:
        # šikmé stropy a podhledy: spodní líc střešní desky jako vlastní síť, tašky zůstávají bez zapečeného světla
        c = OB.new(o.name + ' spodek', o.data.copy()); c.matrix_world = o.matrix_world.copy(); o.users_collection[0].objects.link(c); tas = o.data.materials.find('tašky')
        o.data = o.data.copy()
        for ob, vrch in ((o, True), (c, False)):
            bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index == tas) != vrch], context='FACES'); bm.to_mesh(ob.data); bm.free()
        if len(c.data.polygons): vyb.append(c); sit.append(c)
        else: OB.remove(c)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for o in vyb: realizuj(o, dg)
    vyb = [o for o in vyb if len(o.data.polygons) < 1700 and sum(p.area for p in o.data.polygons) > (.4 if o in listy else 1.5) and 'drobnosti' not in o.name]
    for o in vyb:
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
        while len(o.data.uv_layers) > 1: o.data.uv_layers.remove(o.data.uv_layers[-1])
    # ostění vchodu je jedna plocha zvenku až dovnitř: rozdělit v rovině křídla, aby každá půlka patřila do svého atlasu
    b = [o.matrix_world @ Vector(c) for o, i in listy.items() if i == 'g01' for c in o.bound_box]; lo, hi = (Vector([f(q[i] for q in b) for i in range(3)]) for f in (min, max)); osa = 0 if hi.x - lo.x < hi.y - lo.y else 1
    lo2, hi2 = lo - Vector((.15, .15, .15)), hi + Vector((.15, .15, .15)); deli = 0
    for o in vyb:
        if o in listy:
            continue
        mi = o.matrix_world.inverted(); n = Vector((0, 0, 0)); n[osa] = 1; bm = bmesh.new(); bm.from_mesh(o.data); fs = []
        for f in bm.faces:
            v = [o.matrix_world @ q.co for q in f.verts]
            if all(min(q[i] for q in v) < hi2[i] and max(q[i] for q in v) > lo2[i] for i in range(3)) and max(q[2] for q in v) - min(q[2] for q in v) < 3 and min(q[osa] for q in v) < (lo[osa] + hi[osa]) / 2 - .01 and max(q[osa] for q in v) > (lo[osa] + hi[osa]) / 2 + .01: fs.append(f)
        if fs and len(fs) < 60:
            deli += len(fs); g = list({x for f in fs for x in (*f.verts, *f.edges)}) + fs
            bmesh.ops.bisect_plane(bm, geom=g, plane_co=mi @ ((lo + hi) / 2), plane_no=(mi.to_3x3() @ n).normalized(), dist=1e-5); bm.to_mesh(o.data)
        bm.free()
    print('SVETLO ostění rozděleno', deli)
    L = rozdel(vyb, [o for o in sit if kol(o) not in ('10', '11', '12', '13')]); print('SVETLO rozdělení', len(vyb), round(time.time() - t0), 's')
    dily = {1: [], 2: []}
    for o in vyb:
        l = L[o.name]; P = np.array([p.area for p in o.data.polygons]); u, v = P[l == 1].sum(), P[l == 2].sum()
        if u + v == 0:
            continue
        if u > .3 and v > .3 and kol(o) != '10':                          # líc a rub v jedné síti patří do různých atlasů
            c = OB.new(o.name + ' venek', o.data.copy()); c.parent = o.parent; c.matrix_parent_inverse = o.matrix_parent_inverse.copy(); c.matrix_basis = o.matrix_basis.copy(); o.users_collection[0].objects.link(c)
            for ob, zn in ((o, l != 2), (c, l == 2)):
                bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if not zn[f.index]], context='FACES'); bm.to_mesh(ob.data); bm.free()
            if o in vnitrni: vnitrni.add(c)
            dily[1].append((o, l[l != 2])); dily[2].append((c, l[l == 2])); continue
        dily[2 if v > u or kol(o) == '10' else 1].append((o, l))
    # scéna pro pečení
    lampy = [o for o in OB if o.type == 'LIGHT' and not o.hide_render]
    for o in OB:
        o.hide_render = o.type == 'LIGHT' or (o.type == 'MESH' and (o not in sit or pruhledny(o)))
    for o, i in listy.items():
        if o in vnitrni: o.hide_render = True
    for m in materialy:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    for k, h in (('Metallic', 0), ('Emission Strength', 0), ('Normal', None)):
                        for q in list(n.inputs[k].links): m.node_tree.links.remove(q)
                        if h is not None: n.inputs[k].default_value = h
    zal = sc.world; w = bpy.data.worlds.new('Obloha'); w.use_nodes = True; sc.world = w; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*lin('cfe1ef'), 1)
    s = bpy.data.lights.new('Slunce peceni', 'SUN'); s.color = lin('fff1dc'); s.angle = .01; so = OB.new('Slunce peceni', s); sc.collection.objects.link(so)
    so.rotation_euler = Vector(SLUNCE).to_track_quat('Z', 'Y').to_euler()
    sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences
    for typ in ('OPTIX', 'CUDA'):
        try:
            pr.compute_device_type = typ; pr.get_devices()
        except TypeError:
            continue
        if any(d.type == typ for d in pr.devices):
            for d in pr.devices: d.use = d.type == typ
            sc.cycles.device = 'GPU'; break
    sc.cycles.samples = vz; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 10; sc.cycles.diffuse_bounces = 8; sc.cycles.sample_clamp_indirect = 8
    sc.render.bake.margin = 0; sc.render.bake.use_clear = True; bila = {}
    pec, clony = {}, []
    for k in (1, 2):
        for o, _ in dily[k]: o.hide_render = True
        pec[k] = slozit(f'Peceni {k}', dily[k])
    SLOZKY = {'obloha': (0, 1, 0, {'DIRECT', 'INDIRECT'}), 'odraz': (1, 0, 0, {'INDIRECT'}), 'lampy': (0, 0, 1, {'DIRECT', 'INDIRECT'}), 'zkouška': (0, 1, 1, {'DIRECT', 'INDIRECT'})}

    def odsum(E, maska):
        """OpenImageDenoise přes kompozitor, na atlasu s doplněnými okraji"""
        c = bpy.data.scenes.new('Odsum'); c.render.resolution_x = c.render.resolution_y = ROZMER; c.render.resolution_percentage = 100; c.use_nodes = True; nt = c.node_tree; nt.nodes.clear()
        im = bpy.data.images.new('vstup', ROZMER, ROZMER, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
        im.pixels.foreach_set(np.dstack((dopln(E, maska), np.ones(maska.shape))).astype('f').ravel()); im.update()
        a, b, v = nt.nodes.new('CompositorNodeImage'), nt.nodes.new('CompositorNodeDenoise'), nt.nodes.new('CompositorNodeComposite'); a.image = im; b.use_hdr = True
        nt.links.new(a.outputs[0], b.inputs[0]); nt.links.new(b.outputs[0], v.inputs[0]); c.camera = OB.new('k', bpy.data.cameras.new('k')); c.collection.objects.link(c.camera)
        c.render.image_settings.file_format = 'OPEN_EXR'; c.render.image_settings.color_depth = '32'; f = os.path.join(bpy.app.tempdir, 'odsum.exr'); c.render.filepath = f
        bpy.ops.render.render(write_still=True, scene=c.name); r = bpy.data.images.load(f); r.colorspace_settings.name = 'Non-Color'
        q = np.empty(ROZMER * ROZMER * 4, 'f'); r.pixels.foreach_get(q); bpy.data.images.remove(r); bpy.data.images.remove(im); OB.remove(c.camera); bpy.data.scenes.remove(c)
        return np.maximum(q.reshape(ROZMER, ROZMER, 4)[..., :3], 0)

    def napec(o, vz, jm):
        sc.cycles.samples = vz; E = np.zeros((ROZMER, ROZMER, 3), 'f')
        for slunce, nebe, lamp, filtr in (SLOZKY[jm],):
            for q in lampy: q.hide_render = not lamp
            s.energy = SILA_SLUNCE * slunce; so.hide_render = not slunce; bg.inputs[1].default_value = SILA_OBLOHY * nebe
            im = bpy.data.images.new(jm, ROZMER, ROZMER, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.generated_color = (0, 0, 0, 0)
            for m in o.data.materials:
                m.use_nodes = True; nt = m.node_tree; n = nt.nodes.get('Peceni') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'Peceni'; n.image = im; nt.nodes.active = n
                for q in nt.nodes: q.select = q == n
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
            bpy.ops.object.bake(type='DIFFUSE', pass_filter=filtr, uv_layer='Svetlo', margin=0)
            a = np.empty(ROZMER * ROZMER * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(ROZMER, ROZMER, 4); E += np.nan_to_num(a[..., :3]); bpy.data.images.remove(im)
        return E, (a[..., 3] > .5).astype('f')

    def tma(o, E, maska, pct):
        """stěny, na které ve zkušebním kole nedopadlo nic: vnitřky dutin a zakryté plochy"""
        me = o.data; me.calc_loop_triangles(); uv = me.uv_layers['Svetlo'].data; J = np.where(maska > 0, E.max(2), 0); sv = np.zeros(len(me.polygons)); zn = np.zeros(len(me.polygons), bool)
        for t in me.loop_triangles:
            a, b, c = (np.array(uv[i].uv) for i in t.loops); r = max(1, min(24, int(max(np.ptp([a[0], b[0], c[0]]), np.ptp([a[1], b[1], c[1]])) * ROZMER / 3)))
            u, v = np.meshgrid((np.arange(r) + .33) / r, (np.arange(r) + .33) / r); w = u + v < 1; q = ((a + u[w][:, None] * (b - a) + v[w][:, None] * (c - a)) * ROZMER).astype(int).clip(0, ROZMER - 1)
            zn[t.polygon_index] |= bool(maska[q[:, 1], q[:, 0]].any()); sv[t.polygon_index] = max(sv[t.polygon_index], np.percentile(J[q[:, 1], q[:, 0]], pct))
        return zn & (sv < 1e-3)

    for k in (1, 2):
        o, rohy = pec[k]; rozbal(o); E, maska = napec(o, 48, 'zkouška'); t = tma(o, E, maska, 90 if k == 1 else 60); i = 0; P = np.array([p.area for p in o.data.polygons])
        print('SVETLO zkouška', k, 'tma', int(t.sum()), 'stěn', round(P[t].sum()), 'z', round(P.sum()), 'm2', round(time.time() - t0), 's')
        for ob, l in dily[k]:
            for f in range(len(l)):
                if l[f]:
                    l[f] = 0 if t[i] else l[f]; i += 1
        pec[k] = slozit(f'Peceni svetle {k}', dily[k])        # neosvětlené stěny zůstávají jako clona, atlas nezabírají
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not t[f.index]], context='FACES'); bm.to_mesh(o.data); bm.free(); clony.append(o)
    for k in (1, 2):
        o, rohy = pec[k]; uv = rozbal(o)
        plocha = sum(p.area for p in o.data.polygons)
        x, y = uv[:, 0], uv[:, 1]; st = np.fromiter((p.loop_start for p in o.data.polygons), int); po = np.fromiter((p.loop_total for p in o.data.polygons), int)
        obs = sum(abs(sum(x[a + i] * y[a + (i + 1) % n] - x[a + (i + 1) % n] * y[a + i] for i in range(n))) / 2 for a, n in zip(st, po))
        print('SVETLO atlas', k, len(dily[k]), 'objektů', len(st), 'stěn', round(plocha), 'm2, zaplnění', round(obs, 2), 'px/m', round(math.sqrt(obs / plocha) * ROZMER, 1), round(time.time() - t0), 's')
        C = {}; jmf = [ob.name for ob, l in dily[k] for f in l if f]; vn = {q.name for q in vnitrni}; kridla = np.array([j in vn for j in jmf]); casti = []
        for zn in (~kridla, kridla):                                      # nejdřív všechno bez křídel, potom samotná zavřená křídla
            if zn.any():
                c = OB.new('Cast', o.data.copy()); sc.collection.objects.link(c); bm = bmesh.new(); bm.from_mesh(c.data); bm.faces.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if not zn[f.index]], context='FACES'); bm.to_mesh(c.data); bm.free(); c.hide_render = True; casti.append(c)
        o.hide_render = True; print('SVETLO křídla', k, len({j for j in jmf if j in vn}), 'objektů')
        for jm in ('obloha', 'odraz') + (('lampy',) if k == 1 else ()):
            kes = os.environ.get('SVETLO_KES') and os.path.join(os.environ['SVETLO_KES'], f'{k}-{jm}.npz')
            if kes and os.path.exists(kes):
                z = np.load(kes); C[jm], maska = z['E'], z['m']
            else:
                C[jm], maska = np.zeros((ROZMER, ROZMER, 3), 'f'), np.zeros((ROZMER, ROZMER), 'f')
                for c in casti:
                    c.hide_render = False; E, m = napec(c, vz * (VZORKY_UVNITR[jm] if k == 1 else 1), jm); C[jm][m > 0] = E[m > 0]; maska = np.maximum(maska, m)
                for c in casti: c.hide_render = True
                if kes: np.savez(kes, E=C[jm], m=maska)
            C[jm] = vyhlad(odsum(median(C[jm], maska), maska), maska); print('SVETLO', k, jm, 'medián', round(float(np.median(C[jm][maska > 0])), 4), round(time.time() - t0), 's')
        o.hide_render = False
        for c in casti: OB.remove(c)
        me = o.data; me.calc_loop_triangles()

        def podlahy(E):
            PR = {}
            for t in me.loop_triangles:
                n = jmf[t.polygon_index]
                if n.startswith(('Podlaha', 'Garáž podlaha', 'Garáž prk')) and t.normal.z > .9:
                    for w in ((.33, .33, .34), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)):
                        c = (sum(g * uv[i] for g, i in zip(w, t.loops)) * ROZMER).astype(int); PR.setdefault(n, []).append(float(E[c[1], c[0]].mean()))
            return {n: round(float(np.median(x)), 4) for n, x in sorted(PR.items())}
        E = C['obloha'] + C['odraz']
        if k == 1:
            d, l = podlahy(E), podlahy(C['lampy']); hala = next(n for n in d if '1.04' in n); G = .8 * l[hala] / d[hala]; E = E * G + C['lampy']
            print('SVETLO denní', d); print('SVETLO lampy', l); print('SVETLO zesílení denní složky uvnitř', round(G, 2))
        print('SVETLO podlahy', podlahy(E))
        J = E[maska > 0].max(1); uv = prichyt(o, jmf, uv, maska, E, .04 * float(np.median(J))); W = float(np.percentile(J, 97 if k == 1 else 99.5)); bila[k] = round(W, 4); print('SVETLO hodnoty', k, 'medián', round(float(np.median(J)), 3), 'bílá', bila[k], 'max', round(float(J.max()), 2), 'pokrytí', round(float(maska.mean()), 2))
        E = np.clip(dopln(E, maska) / bila[k], 0, 1); E[:3, :3] = float(np.median(J)) / bila[k]; E = np.where(E <= .0031308, E * 12.92, 1.055 * E ** (1 / 2.4) - .055)
        im = bpy.data.images.new(f'svetlo {k}', ROZMER, ROZMER, alpha=False); im.pixels.foreach_set(np.dstack((E, np.ones(E.shape[:2]))).astype('f').ravel())
        im.filepath_raw = os.path.join(cil, f'svetlo-{k}.webp'); im.file_format = 'WEBP'; im.save(quality=92); bpy.data.images.remove(im)
        # druhé UV zpět do objektů; skryté stěny ukazují do rohu atlasu
        for ob, _ in dily[k]:
            ob['svetlo'] = k; ob.data.uv_layers.new(name='Svetlo')
        P = {ob.name: np.full((len(ob.data.loops), 2), 1 / ROZMER, 'f') for ob, _ in dily[k]}
        for (n, l), u in zip(rohy, uv): P[n][l] = u
        for ob, _ in dily[k]: ob.data.uv_layers['Svetlo'].data.foreach_set('uv', P[ob.name].ravel()); ob.data.uv_layers.active_index = 0
    for o in [pec[1][0], pec[2][0]] + clony: OB.remove(o)
    OB.remove(so); sc.world = zal
    print('SVETLO bílá', bila, 'hotovo', round(time.time() - t0), 's')
