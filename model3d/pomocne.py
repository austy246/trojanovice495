"""Geometrické pomůcky a materiály pro postav.py (Blender 4.5)."""
import tempfile
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix
from textury import DREVA, lepsi, drevo, tkanina

TEX = {}
MAT = {}
rng = np.random.default_rng(495)
rng_uv = np.random.default_rng(7)


# ---------------------------------------------------------------- kolekce, mesh
def kolekce(jmeno, rodic=None):
    c = bpy.data.collections.get(jmeno)
    if not c:
        c = bpy.data.collections.new(jmeno)
        (rodic or bpy.context.scene.collection).children.link(c)
    return c


def uv_metry(me):
    """UV v metrech podle normály: svislé a šikmé plochy mají v po spádu."""
    uv = (me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')).data
    for p in me.polygons:
        n = p.normal
        if abs(n.z) > 0.985:
            u, v = Vector((1, 0, 0)), Vector((0, 1, 0))
        else:
            u = Vector((0, 0, 1)).cross(n).normalized()
            v = n.cross(u)
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv[li].uv = (co.dot(u), co.dot(v))


def uv_podel(me, kusy):
    """Dřevo: v běží po délce kusu, každý kus má náhodný výřez kresby. kusy = [(první plocha, počet, osa, posun)]."""
    uv = (me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')).data
    for f0, n, osa, posun in kusy:
        for p in me.polygons[f0:f0 + n]:
            w, nn = osa, p.normal
            if abs(nn.dot(w)) > .9:               # čelo kusu
                w = Vector((0, 0, 1)) if abs(nn.z) < .7 else Vector((1, 0, 0))
            u = w.cross(nn).normalized(); v = nn.cross(u)
            if v.dot(w) < 0:
                u, v = -u, -v
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                uv[li].uv = (co.dot(u) + posun[0], co.dot(v) + posun[1])


def objekt(jmeno, verts, faces, mat, kol, uv=True):
    me = bpy.data.meshes.new(jmeno)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    me.update()
    o = bpy.data.objects.new(jmeno, me)
    (kol or bpy.context.scene.collection).objects.link(o)
    if mat:
        me.materials.append(MAT[mat] if isinstance(mat, str) else mat)
    if uv:
        uv_metry(me)
    return o


def srovnej_normaly(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    return o


def hranol(jmeno, body, z0, z1, mat=None, kol=None):
    """Svislý hranol nad půdorysným polygonem."""
    n = len(body)
    v = [(x, y, z0) for x, y in body] + [(x, y, z1) for x, y in body]
    f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = srovnej_normaly(objekt(jmeno, v, f, mat, kol, uv=False))
    uv_metry(o.data)
    return o


def profil(jmeno, rez, osa, a, b, mat=None, kol=None):
    """Vytažení řezu (t, z) podél osy: osa 'x' → t je y, osa 'y' → t je x."""
    n = len(rez)
    P = (lambda t, z, s: (s, t, z)) if osa == 'x' else (lambda t, z, s: (t, s, z))
    v = [P(t, z, a) for t, z in rez] + [P(t, z, b) for t, z in rez]
    f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = srovnej_normaly(objekt(jmeno, v, f, mat, kol, uv=False))
    uv_metry(o.data)
    return o


def rez_rovinou(o, bod, normala):
    """Odřízne vše na straně normály a řez zavře."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                               plane_co=bod, plane_no=normala, clear_outer=True)
    hr = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    if hr:
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def bool_op(o, nastroje, op='DIFFERENCE', smaz=True):
    for t in nastroje:
        m = o.modifiers.new('b', 'BOOLEAN')
        m.operation, m.solver, m.object = op, 'EXACT', t
        m.use_self = False
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        o.modifiers.clear()
        stary, o.data = o.data, me
        bpy.data.meshes.remove(stary)
    if smaz:
        for t in nastroje:
            zrus(t)
    if not o.get('podél'):                    # dřevu zůstane kresba podél kusu
        uv_metry(o.data)
    return o


def zrus(o):
    me = o.data
    bpy.data.objects.remove(o)
    if me and me.users == 0:
        bpy.data.meshes.remove(me)


def trubka(jmeno, body, r, mat, kol, n=10, zavrena=False):
    """Hladká trubka kolem lomené čáry."""
    cu = bpy.data.curves.new(jmeno, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = n // 4 + 1; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(body) - 1); sp.use_cyclic_u = zavrena; sp.use_smooth = True
    for p, b in zip(sp.points, body):
        p.co = (*b, 1)
    tmp = bpy.data.objects.new(jmeno + ' tmp', cu); bpy.context.scene.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp); bpy.data.curves.remove(cu)
    me.name = jmeno; me.materials.clear(); me.materials.append(MAT[mat])
    o = bpy.data.objects.new(jmeno, me); kol.objects.link(o); uv_metry(me)
    return o


class Davka:
    """Sbírá kvádry a trámy do jednoho objektu na materiál."""

    def __init__(self, jmeno, kol):
        self.j, self.k, self.d, self.hl, self.ks = jmeno, kol, {}, {}, {}

    def _pridej(self, mat, vs, fs, hladke=0, osa=None):
        """hladke: kolik prvních ploch se má stínovat hladce (pláště válců a oblých tvarů)"""
        if mat in DREVA:
            vs = [Vector(v) for v in vs]
            if osa is None:                       # bez zadání nejdelší hrana kusu
                osa = max((vs[f[i]] - vs[f[i - 1]] for f in fs for i in range(len(f))), key=lambda e: e.length)
            if mat == 'obklad' and not (abs(osa.z) < 1e-3 and max(v.z for v in vs) - min(v.z for v in vs) > 1):
                mat = 'obklad deska'              # lišty a sloupky jsou z jednoho kusu, prkna má jen plocha stěny
            elif mat == 'obklad':
                osa = Vector((0, 0, 1))
        V, F = self.d.setdefault(mat, ([], []))
        if mat in DREVA:
            self.ks.setdefault(mat, []).append((len(F), len(fs), osa.normalized(), (0, 0) if mat == 'obklad' else tuple(rng_uv.random(2) * 7)))
        self.hl.setdefault(mat, []).extend(range(len(F), len(F) + min(hladke, len(fs))))
        n = len(V)
        V += [Vector(v) for v in vs]
        F += [tuple(n + i for i in f) for f in fs]

    Q = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]

    def box(self, mat, x0, x1, y0, y1, z0, z1, M=None):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        v = [Vector(p) for p in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                                 (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
        if M:
            v = [M @ p for p in v]
        self._pridej(mat, v, self.Q)

    def tram(self, mat, p, q, s, h, nahoru=(0, 0, 1)):
        """Trám p→q, šířka s, výška h; osa vede středem."""
        p, q = Vector(p), Vector(q)
        d = (q - p).normalized()
        bok = d.cross(Vector(nahoru))
        if bok.length < 1e-4:
            bok = d.cross(Vector((1, 0, 0)))
        bok.normalize()
        up = bok.cross(d)
        v = []
        for c in (p, q):
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                v.append(c + bok * a * s / 2 + up * b * h / 2)
        self._pridej(mat, v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], osa=d)

    def valec(self, mat, p, q, r, n=12, r2=None):
        p, q = Vector(p), Vector(q)
        r2 = r if r2 is None else r2
        d = (q - p).normalized()
        a = d.orthogonal().normalized()
        b = d.cross(a)
        v = [c + (a * math.cos(2 * math.pi * i / n) + b * math.sin(2 * math.pi * i / n)) * R
             for c, R in ((p, r), (q, r2)) for i in range(n)]
        f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        self._pridej(mat, v, f + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], n if n >= 10 else 0, osa=d)

    def hotovo(self, zaobli=0.0):
        out = []
        for mat, (V, F) in self.d.items():
            o = objekt(f'{self.j} · {mat}', V, F, mat, self.k)
            if mat in self.ks and len(o.data.polygons) == len(F):
                uv_podel(o.data, self.ks[mat]); o['podél'] = 1
            if self.hl.get(mat) and len(o.data.polygons) == len(F):
                for i in self.hl[mat]:
                    o.data.polygons[i].use_smooth = True
                o.data.set_sharp_from_angle(angle=math.radians(38))
            if zaobli:
                m = o.modifiers.new('Zaoblení', 'BEVEL')
                m.width, m.segments, m.limit_method = zaobli, 2, 'ANGLE'
            out.append(o)
        self.d, self.hl, self.ks = {}, {}, {}
        return out


# ---------------------------------------------------------------- textury
def sum_(n, okt, sx=1, sy=1):
    """Bezešvý šum 0..1 z náhodných mřížek."""
    out = np.zeros((n, n))
    for k in range(okt[0], okt[1]):
        gx, gy = max(1, int(2 ** k * sx)), max(1, int(2 ** k * sy))
        g = rng.random((gy, gx))
        X = np.arange(n) / n * gx
        Y = np.arange(n) / n * gy
        x0, y0 = X.astype(int), Y.astype(int)
        fx, fy = X - x0, Y - y0
        fx, fy = fx * fx * (3 - 2 * fx), (fy * fy * (3 - 2 * fy))[:, None]
        x1, y1 = (x0 + 1) % gx, (y0 + 1) % gy
        a = g[np.ix_(y0, x0)] * (1 - fx) + g[np.ix_(y0, x1)] * fx
        b = g[np.ix_(y1, x0)] * (1 - fx) + g[np.ix_(y1, x1)] * fx
        out += (a * (1 - fy) + b * fy) / 2 ** (k - okt[0])
    out -= out.min()
    return out / out.max()


def obraz(jmeno, arr, data=False):
    n = arr.shape[0]
    im = bpy.data.images.new(jmeno, arr.shape[1], n, alpha=False)
    if data:
        im.colorspace_settings.name = 'Non-Color'
    px = np.ones((n, arr.shape[1], 4), np.float32)
    px[..., :3] = np.clip(arr, 0, 1)
    im.pixels.foreach_set(px.ravel())
    # JPEG místo PNG: normálové mapy by jinak dělaly přes polovinu velikosti .blend
    cesta = os.path.join(tempfile.gettempdir(), f'trojanovice495-{os.getpid()}.jpg')
    im.filepath_raw = cesta; im.file_format = 'JPEG'; im.save(quality=87); bpy.data.images.remove(im)
    im = bpy.data.images.load(cesta); im.name = jmeno; im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    im.pack(); im.filepath_raw = '//' + jmeno + '.jpg'; os.remove(cesta)
    return im


def srgb(c):
    c = np.clip(np.asarray(c, float), 0, 1)
    return np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def normala(h, metru, hloubka):
    """Normálová mapa z výšky h (0..1) na čtverci o straně `metru`."""
    n = h.shape[0]
    kx, ky = (hloubka * n / m / 2 for m in (metru if isinstance(metru, tuple) else (metru, metru)))
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * kx
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * ky
    v = np.stack([-dx, -dy, np.ones_like(h)], -1)
    return v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5


def material(jmeno, barva=(.8, .8, .8), drsnost=.6, kov=0., tex=None, metru=1., sklo=False, pruhled=0., emise=0., drsna=0.):
    """tex = (albedo lineárně, výška, hloubka reliéfu v m)"""
    if jmeno in MAT:                              # novější definice nahrazuje starší i s obrázky
        for nd in MAT[jmeno].node_tree.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image:
                bpy.data.images.remove(nd.image)
        bpy.data.materials.remove(MAT.pop(jmeno))
    m = bpy.data.materials.new(jmeno)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*barva, 1)
    b.inputs['Roughness'].default_value = drsnost
    b.inputs['Metallic'].default_value = kov
    m.diffuse_color = (*barva, 1)
    if emise:
        b.inputs['Emission Color'].default_value = (*barva, 1)
        b.inputs['Emission Strength'].default_value = emise
    if sklo:
        b.inputs['Alpha'].default_value = pruhled
        m.surface_render_method = 'BLENDED'
    if tex:
        alb, h, hl = tex; mx, my = metru if isinstance(metru, tuple) else (metru, metru)
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1 / mx, 1 / my, 1)
        nt.links.new(uv.outputs[0], mp.inputs[0])
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = obraz(jmeno + ' barva', srgb(alb))
        nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color'])
        if h is not None:
            t2 = nt.nodes.new('ShaderNodeTexImage')
            t2.image = obraz(jmeno + ' normála', normala(h, metru, hl), True)
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'
            nt.links.new(mp.outputs[0], t2.inputs[0]); nt.links.new(t2.outputs[0], nm.inputs['Color'])
            nt.links.new(nm.outputs[0], b.inputs['Normal'])
            if drsna:                             # drsnost: hřbety jsou uhlazenější než póry a spáry
                rr = np.clip(drsnost + drsna * (np.median(h) - h[::2, ::2]), .05, 1)
                t3 = nt.nodes.new('ShaderNodeTexImage'); t3.image = obraz(jmeno + ' drsnost', np.repeat(rr[..., None], 3, 2), True)
                sp = nt.nodes.new('ShaderNodeSeparateColor')
                nt.links.new(mp.outputs[0], t3.inputs[0]); nt.links.new(t3.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs['Green'], b.inputs['Roughness'])
    MAT[jmeno] = m
    return m


def _b(c, s):
    return np.asarray(c)[None, None, :] * s[..., None]


def prkna(barva, metru, sirka, n=1024, spara=.006, svisle=True, delka=None, kontrast=.35):
    """Prkna; svisle = podél osy v."""
    poc = max(1, round(metru / sirka))
    c = np.arange(n) / n * poc
    i = c.astype(int)
    f = c - i
    ton = 1 + (rng.random(poc)[i] - .5) * kontrast
    A = np.repeat(ton[None, :], n, 0)
    sp = np.minimum(f, 1 - f) * metru / poc
    H = np.repeat(np.clip(sp / spara, 0, 1)[None, :], n, 0)
    if delka:
        k = max(1, round(metru / delka))
        r = (np.arange(n)[:, None] / n * k + rng.random(poc)[i][None, :]) % k
        T = 1 + (rng.random((k, poc))[r.astype(int), i[None, :]] - .5) * kontrast * 1.6
        A = A * T
    let = sum_(n, (3, 8), 8, .25)
    A = A * (.78 + .44 * let) * (.35 + .65 * H)
    if not svisle:
        A, H = A.T, H.T
    return _b(barva, A), H, .004


def dlazba(barva, metru, sx, sy, n=1024, spara=.006, barva_spary=(.35, .33, .3), vazba=0., kontrast=.12, rel=.003, sumy=.2):
    X, Y = np.meshgrid(np.arange(n) / n * metru, np.arange(n) / n * metru)
    ny = round(metru / sy); nx = round(metru / sx)
    r = np.floor(Y / metru * ny).astype(int) % ny
    xs = X / metru * nx + (r % 2) * vazba
    c = np.floor(xs).astype(int) % nx
    fx = (xs % 1) * metru / nx; fy = (Y / metru * ny % 1) * metru / ny
    d = np.minimum(np.minimum(fx, metru / nx - fx), np.minimum(fy, metru / ny - fy))
    H = np.clip(d / spara, 0, 1)
    A = (1 + (rng.random((ny, nx))[r, c] - .5) * kontrast * 2) * (1 - sumy / 2 + sumy * sum_(n, (3, 8)))
    M = (d > spara * .5)[..., None]
    return np.where(M, _b(barva, A), _b(barva_spary, .8 + .4 * sum_(n, (4, 8)))), H, rel


def tasky(n=1024):
    """Betonová taška: 0,3 × 0,34 m, dvě vlny; čtverec 1,2 × 1,36 se natáhne na 1,2 m."""
    X, Y = np.meshgrid(np.arange(n) / n, np.arange(n) / n)
    vl = .5 + .5 * np.cos(X * 8 * 2 * np.pi)
    vl = vl ** .7
    r = Y * 4 % 1
    H = vl * .55 + (1 - r) * .45
    ton = 1 + (rng.random((4, 4))[(Y * 4).astype(int), (X * 4).astype(int)] - .5) * .25
    A = ton * (.55 + .5 * vl) * (.8 + .4 * sum_(n, (3, 8))) * np.where(r > .94, .35, 1)
    return _b((.050, .047, .048), A), H, .055


def zula(n=1024):
    """Šedobéžová žula z kuchyně: hnědé žíly v jednom směru a tmavá zrna."""
    def r(a):
        lo, hi = np.percentile(a, (2, 98)); return np.clip((a - lo) / (hi - lo), 0, 1)
    pole = r(sum_(n, (2, 7), 1, 2)); zila = 1 - np.clip(np.abs(r(sum_(n, (1, 7), 1, 3)) - .5) * 7, 0, 1)
    A = np.array((.47, .42, .34)) * (1 - pole[..., None]) + np.array((.27, .23, .19)) * pole[..., None]
    A = A * (1 - .62 * zila[..., None]) + np.array((.20, .115, .060)) * .62 * zila[..., None]
    zrno = np.clip((r(sum_(n, (7, 9))) - .66) * 6, 0, 1) * (.35 + .65 * r(sum_(n, (3, 6))))
    svetle = np.clip((r(sum_(n, (7, 9))) - .74) * 6, 0, 1)
    A = A * (1 - .85 * zrno[..., None]) + np.array((.035, .030, .028)) * .85 * zrno[..., None]
    return A * (1 - .45 * svetle[..., None]) + np.array((.62, .59, .52)) * .45 * svetle[..., None]


def udelej_materialy():
    m = material
    n = 1024
    s = sum_(n, (5, 9))
    m('omítka vnější', (.80, .77, .68), .9, tex=(_b((.80, .77, .68), .95 + .08 * s), s, .003), metru=1)
    m('omítka vnitřní', (.86, .86, .85), .85)
    m('omítka podhled', (.88, .88, .87), .9)
    m('sokl', (.33, .32, .31), .95, tex=(_b((.33, .32, .31), .8 + .4 * s), s, .006), metru=1)
    m('tašky', drsnost=.82, tex=tasky(), metru=1.2)
    m('hřebenáče', (.045, .042, .043), .6)
    m('obklad', drsnost=.6, tex=prkna((.17, .030, .017), 1.2, .12), metru=1.2)
    m('podbití', drsnost=.5, tex=prkna((.17, .042, .021), 1.2, .1, svisle=False), metru=1.2)
    m('trámy', drsnost=.45, tex=prkna((.105, .027, .015), 2, 2, spara=.0001, svisle=True), metru=2)
    m('palubky', drsnost=.45, tex=prkna((.62, .29, .09), 1.2, .1), metru=1.2)
    m('okna dřevo', (.15, .032, .018), .35)
    m('dveře dřevo', (.115, .024, .014), .35)
    m('stupně', drsnost=.35, tex=prkna((.36, .165, .07), 1, .5, spara=.0005, svisle=False), metru=1)
    m('parkety', drsnost=.28, tex=prkna((.15, .045, .018), 1.2, .03, spara=.0008, delka=.4, kontrast=.7), metru=1.2)
    m('terasová prkna', drsnost=.6, tex=prkna((.27, .085, .05), 1.4, .14, spara=.008, svisle=False), metru=1.4)
    m('prkna hrubá', drsnost=.75, tex=prkna((.55, .42, .29), 1.4, .14, spara=.004), metru=1.4)
    m('smrk', drsnost=.6, tex=prkna((.54, .31, .12), 2, 2, spara=.0001, svisle=True, kontrast=.18), metru=2)
    m('smrk ležatý', drsnost=.6, tex=prkna((.58, .37, .17), 1, .2, spara=.002, svisle=False, kontrast=.25), metru=1)
    m('smrk deska', drsnost=.6, tex=prkna((.50, .25, .07), 1, 1, spara=.0001, svisle=False), metru=1)
    m('dub', drsnost=.5, tex=prkna((.46, .29, .15), 1, 1, spara=.0001), metru=1)
    m('světlé dřevo', drsnost=.5, tex=prkna((.60, .45, .29), 1, 1, spara=.0001), metru=1)
    m('ořech', drsnost=.45, tex=prkna((.115, .056, .028), 1, .5, spara=.0001, svisle=False), metru=1)
    m('ořech světlý', drsnost=.4, tex=prkna((.23, .115, .045), 1, 1, spara=.0001), metru=1)
    m('mahagon', drsnost=.4, tex=prkna((.13, .032, .022), 1, .09, spara=.0001, kontrast=.7), metru=1)
    # dlaždice koupelen: svislé proužky (listela), vodorovné rýhování, reliéfní bílá a oranžová
    yy, xx = np.mgrid[0:n, 0:n] / n
    pr = np.clip(np.cos(xx * 2 * np.pi * 40) * 6 - 4.2, 0, 1) * (np.sin(np.floor(xx * 40) * 2.4) > -.2)
    m('obklad proužky', drsnost=.35, tex=(np.array((.050, .044, .040)) * (1 - pr[..., None]) + np.array((.42, .36, .28)) * pr[..., None], None, 0), metru=1.2)
    ry = np.abs(np.sin(yy * np.pi * 60 + .6 * np.sin(xx * 6.283 * 2)))
    m('proužek béžový', (.42, .36, .28), .4); m('dlaždice proužků', (.048, .052, .060), .36); m('spára tmavá', (.03, .03, .033), .8); m('vlnovka hladká', (.066, .069, .077), .30)
    m('obklad rýhovaný', drsnost=.35, tex=(_b((.060, .062, .068), .65 + .5 * ry), ry, .002), metru=1.2)
    rl = .5 + .5 * np.sin(yy * 6.283 * 24 + 2.2 * np.sin(xx * 6.283 * 3) + np.sin(xx * 6.283 * 7))
    m('obklad reliéf', drsnost=.4, tex=(_b((.76, .75, .72), .82 + .18 * rl), rl, .006), metru=1.2)
    m('obklad bílý', drsnost=.3, tex=dlazba((.72, .71, .68), 1.2, .4, .2, spara=.003, barva_spary=(.5, .5, .48)), metru=1.2)
    m('obklad oranžový', (.72, .26, .03), .3)
    # koberec galerie má hrubou mřížkovou vazbu (fotka 22), matrace prošívané vlnky (fotka 25)
    kg = (.5 + .5 * np.cos(xx * 6.283 * 32)) * (.5 + .5 * np.cos(yy * 6.283 * 32)); kz = sum_(n, (6, 10))
    m('koberec galerie', drsnost=1, tex=(_b((.42, .385, .37), .62 + .40 * kg ** .6 + .22 * (kz - .5)), kg, .006), metru=1)
    vl = np.abs(np.sin(np.pi * (yy * 14 + .16 * np.sin(xx * 6.283 * 10))))
    m('matrace vlnky', drsnost=.95, tex=(_b((.80, .78, .73), .80 + .20 * vl ** .5), vl ** .5, .012), metru=1)
    m('matrace tmavá', (.055, .032, .030), .9)
    m('lišta šedá', (.30, .29, .28), .7)
    m('kouřové sklo', (.085, .10, .105), .04, .6)
    m('sklo zelené', (.02, .13, .10), .05)
    m('sklo modré', (.30, .47, .58), .25)
    m('sklo mléčné tmavé', (.42, .44, .42), .3)
    m('krémová lesklá', (.72, .65, .53), .22)
    m('keramika', (.88, .88, .87), .08)
    m('plech tmavý', (.20, .205, .21), .4, .6)
    m('sklo čiré', (.45, .56, .54), .02, sklo=True, pruhled=.06)
    m('fólie', (.50, .52, .55), .55)
    m('izolace', (.045, .047, .052), .9)
    m('mosaz', (.55, .33, .10), .3, 1)
    m('bronz', (.33, .24, .16), .35, .8)
    m('zelená', (.10, .42, .10), .5)
    m('žlutá', (.75, .55, .03), .5)
    m('šedomodrá', (.17, .20, .25), .5)
    m('vínová látka', (.14, .018, .040), .85)
    m('látka šedá tmavá', (.085, .085, .09), .9)
    m('stínidlo', (.52, .40, .30), .9, emise=.35)
    m('voál řídký', (.95, .95, .95), .9, sklo=True, pruhled=.32)
    m('dlažba béžová', drsnost=.4, tex=dlazba((.58, .48, .36), 1.32, .33, .33, barva_spary=(.38, .33, .27)), metru=1.32)
    m('dlažba bílá', drsnost=.3, tex=dlazba((.75, .75, .74), 1.2, .3, .3, barva_spary=(.5, .5, .5)), metru=1.2)
    m('dlažba tmavá', drsnost=.3, tex=dlazba((.036, .026, .024), 1.2, .6, .3, spara=.004, barva_spary=(.10, .10, .10), kontrast=.2), metru=1.2)
    m('obklad šedý', drsnost=.4, tex=dlazba((.075, .08, .09), 1.2, .6, .3, spara=.004, barva_spary=(.2, .2, .2)), metru=1.2)
    m('obklad limetka', drsnost=.3, tex=dlazba((.42, .46, .06), 1.2, .4, .2, spara=.005, barva_spary=(.55, .55, .4)), metru=1.2)
    m('obklad vínový', (.17, .012, .025), .3)
    m('dlažba žlutá', drsnost=.35, tex=dlazba((.72, .60, .14), 1.2, .3, .3, barva_spary=(.6, .55, .3)), metru=1.2)
    m('terazzo', drsnost=.5, tex=dlazba((.42, .40, .37), 1.2, .3, .3, barva_spary=(.25, .24, .22), sumy=.5), metru=1.2)
    m('linoleum', drsnost=.45, tex=(_b((.23, .20, .17), .70 + .6 * sum_(n, (2, 8))), None, 0), metru=2)
    for j, c in (('koberec šedý', (.23, .23, .235)), ('koberec béžový', (.57, .51, .43)), 
                 ('koberec pískový', (.52, .38, .24)), ('koberec modrý', (.025, .13, .33)), ('koberec růžový', (.38, .17, .15))):
        t = sum_(n, (7, 10))
        m(j, c, 1, tex=(_b(c, .84 + .32 * t), t, .008), metru=1)
    m('zámková dlažba', drsnost=.85, tex=dlazba((.40, .105, .075), 1.2, .2, .1, spara=.006, barva_spary=(.17, .08, .06), vazba=.5, kontrast=.3, rel=.004, sumy=.4), metru=1.2)
    m('zámková šedá', drsnost=.9, tex=dlazba((.27, .26, .25), 1.2, .2, .1, spara=.006, barva_spary=(.12, .12, .11), vazba=.5, kontrast=.3, rel=.004, sumy=.4), metru=1.2)
    a = sum_(n, (6, 10))
    m('asfalt', drsnost=.95, tex=(_b((.13, .13, .135), .7 + .6 * a), a, .006), metru=2)
    g, g2 = sum_(n, (2, 7)), sum_(n, (6, 10))
    tr = _b((.13, .19, .035), .6 + .8 * g2) * (1 - g[..., None] ** 2 * .7) + _b((.29, .23, .09), .6 + .8 * g2) * (g[..., None] ** 2 * .7)
    m('tráva', drsnost=1, tex=(tr, g2, .04), metru=6)
    m('sklo', (.75, .83, .83), .02, sklo=True, pruhled=.13)
    m('sklo mléčné', (.80, .88, .86), .5, sklo=True, pruhled=.75)
    m('nerez', (.55, .55, .55), .28, 1)
    m('zinek', (.36, .37, .38), .45, 1)
    m('okap', (.012, .012, .014), .35, .2)
    m('černá', (.012, .012, .013), .35)
    m('lesk černý', (.006, .006, .007), .05)
    m('bílá lesklá', (.85, .85, .85), .2)
    m('bílá nábytek', (.80, .80, .78), .4)
    m('antracit', (.030, .032, .036), .45, .4)
    m('mramor', (.62, .53, .42), .25)
    m('sklo deska', (.20, .27, .22), .06)
    m('kuchyň modrá', (.017, .023, .056), .32)
    m('chrom', (.78, .78, .78), .07, 1)
    m('nerez tmavá', (.33, .305, .275), .32, 1)
    m('voál', (.93, .93, .92), .9, sklo=True, pruhled=.55)
    m('koženka', (.74, .68, .56), .42)
    m('žula', drsnost=.12, tex=(zula(n), None, 0), metru=1)
    m('kámen krb', drsnost=.3, tex=(_b((.58, .44, .33), .6 + .6 * sum_(n, (2, 7), 1, 3)), None, 0), metru=1)
    m('látka šedá', (.30, .30, .30), .95)
    m('látka krémová', (.72, .66, .54), .8)
    m('látka tmavá', (.018, .022, .045), .9)
    m('kůže tmavá', (.010, .025, .030), .35)
    m('matrace', (.80, .79, .75), .95)
    m('wenge', (.022, .014, .012), .4)
    m('buk', (.50, .30, .15), .45)
    m('třešeň', drsnost=.35, tex=prkna((.17, .040, .016), 1, 1, spara=.0001, svisle=False), metru=1)
    m('záclona', (.92, .92, .92), .9, sklo=True, pruhled=.35)
    m('světlo', (1, .86, .66), emise=12)
    m('zrcadlo', (.85, .87, .87), .02, 1)
    m('auto', (.55, .56, .57), .25, .7)
    m('guma', (.015, .015, .015), .8)
    m('červená', (.42, .012, .010), .4)
    m('oranžová', (.65, .17, .03), .4)
    m('polena', (.42, .26, .13), .9)
    m('kámen', (.22, .22, .20), .95)
    m('kůra', (.10, .075, .05), 1)
    m('kůra břízy', (.55, .53, .49), .9)
    for j, c in ((j, tuple(min(.8, 1.55 * q) for q in c)) for j, c in (('list zelený', (.055, .125, .018)), ('list světlý', (.13, .20, .03)), ('list břízy', (.15, .19, .05)),
                 ('list buku', (.075, .018, .018)), ('jehličí', (.020, .060, .018)), ('jehličí stříbrné', (.085, .145, .105)),
                 ('tráva vysoká', (.30, .40, .08)), ('list zlatý', (.36, .36, .06)), ('smuteční', (.17, .16, .045)), ('jalovec', (.055, .13, .035)), ('dřišťál', (.13, .022, .025)))):
        m(j, c, .7)
    lepsi(material)
