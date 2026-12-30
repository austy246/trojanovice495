# Garáž, terén, cesty, zeleň, světlo a kamery. Běží uvnitř postav.py.
# ---------------------------------------------------------------- garáž (poloha z katastru, výšky z fotek)
GX0, GX1, GY0, GY1 = 23.40, 34.07, 6.97, 14.37
ga = Strecha(GX0, GX1, GY0, GY1, 1.05, 2.62, 3.22, 5.82, 4.95, .30, 1.25)
GZ = -.12
obr = [(GX0, GY0), (GX1, GY0), (GX1, GY1), (GX0, GY1)]
z_ = hranol('Garáž zdi', obr, GZ - 1, 3.25, None, KG)
vj = Davka('rez', None)
VJ = ((GY0 + 1.42, GY0 + 3.62), (GY0 + 3.98, GY0 + 6.18))
VJ = ((GY0 + 1.15, GY0 + 3.45), (GY0 + 3.83, GY0 + 6.13))
for y0_, y1_ in VJ:
    vj.box('černá', GX0 - 1, GX0 + 1, y0_, y1_, GZ + .001, 2.12)
okg = [((GX0 + 2.5, GY1 - .2), (GX0 + 3.6, GY1 - .2), 1), ((GX0 + 7.4, GY1 - .2), (GX0 + 8.5, GY1 - .2), 1), ((GX0 + 6.0, GY0 + .2), (GX0 + 6.9, GY0 + .2), -1), ((GX1 - .2, GY0 + 2), (GX1 - .2, GY0 + 2.8), -1), ((GX1 - .2, GY0 + 4.6), (GX1 - .2, GY0 + 5.4), -1)]
go = Davka('Garáž okna', KG)
for p, q, v in okg:
    M, w = ram(p, q); vj.box('černá', 0, w, -.6, .6, 1.15, 2.05, M=M); okno(p, q, 1.15, 2.05, venku=v, d=go)
vn = hranol('v', [(GX0 + .4, GY0 + .4), (GX1 - .4, GY0 + .4), (GX1 - .4, GY1 - .4), (GX0 + .4, GY1 - .4)], GZ, 4)
bool_op(z_, [vn] + vj.hotovo())
omitky(z_, obr)
hranol('Garáž podlaha', obr, GZ - .1, GZ + .003, 'terazzo', KG)
gpod = ga.pod()
bool_op(z_, [gpod], 'INTERSECT')
# štíty: obklad a dvě okénka na každé straně
for zn in (-1, 1):
    r = Davka('rez', None); xg = GX0 if zn < 0 else GX1
    for y in (ga.ys - .62, ga.ys + .62):
        r.box('černá', xg - .5, xg + .5, y - .27, y + .27, 3.62, 4.18)
        okno((xg, y - .27), (xg, y + .27), 3.62, 4.18, 1, venku=-zn, mriz=(2, 2), d=go)
    bool_op(ga.stit(f'Garáž štít {zn}', zn, KH, .08, 3.05), r.hotovo())
go.hotovo()
for o in ga.desky('Garáž střecha', KH):
    rub(o, 'zinek')
d = Davka('Garáž doplňky', KH)
ga.doplnky(d)
R4 = [(GX0 - 1.05, GY1 + 1.05), (GX0 - 1.05, GY0 - 1.05), (GX1 + 1.05, GY0 - 1.05), (GX1 + 1.05, GY1 + 1.05)]
for i, p in enumerate(R4):
    q = R4[(i + 1) % 4]; p3, q3 = Vector((*p, 2.74)), Vector((*q, 2.74))
    ven = (q3 - p3).normalized().cross(Vector((0, 0, 1)))
    d.tram('obklad', p3, q3, .03, .20); d.valec('okap', p3 + ven * .085 + Vector((0, 0, .06)), q3 + ven * .085 + Vector((0, 0, .06)), .065)
d.hotovo()
d = Davka('Garáž krov', KG)
for i in range(11):                              # stropnice s viditelnými zhlavími
    x = GX0 + .55 + i * .957
    d.box('trámy', x - .07, x + .07, GY0 - .55, GY1 + .55, 2.42, 2.62)
for i in range(8):
    y = GY0 + .3 + i * .97
    for x0_, x1_ in ((GX0 - .55, GX0 + .5), (GX1 - .5, GX1 + .55)):
        d.box('trámy', x0_, x1_, y - .07, y + .07, 2.42, 2.62)
osg = Vector((0, 0, -.08 / math.cos(math.atan(ga.sk))))
for i in range(12):
    x = GX0 + .4 + i * .897
    kr = min(x - GX0, GX1 - x); zh = min(ga.hreben, ga.valba + (kr + .3) * (ga.hreben - ga.valba) / 1.55); y0_ = (ga.hreben - zh) / ga.sk
    for zn in (-1, 1):
        d.tram('smrk', Vector((x, ga.ys + zn * y0_, zh)) + osg, Vector((x, ga.ys + zn * 3.6, ga.hreben - 3.6 * ga.sk)) + osg, .10, .16)
    d.box('smrk', x - .05, x + .05, ga.ys - 1.55, ga.ys + 1.55, 4.55, 4.70)
d.hotovo()
pd = hranol('Garáž prkenná podlaha', [(GX0 + .05, GY0 + .05), (GX1 - .05, GY0 + .05), (GX1 - .05, GY1 - .05), (GX0 + .05, GY1 - .05)], 2.62, 2.65, 'prkna hrubá', KG)
bool_op(pd, [hranol('s', [(GX0 + 5.6, GY0 + .6), (GX0 + 8.0, GY0 + .6), (GX0 + 8.0, GY0 + 1.4), (GX0 + 5.6, GY0 + 1.4)], 2, 3)])
d = Davka('Garáž vybavení', KG)
for y in (GY0 + .62, GY0 + 1.38):
    d.tram('trámy', (GX0 + 5.0, y, GZ), (GX0 + 7.9, y, 2.62), .05, .24)
for i in range(11):
    f_ = (i + .7) / 11.5; d.box('trámy', GX0 + 5.0 + 2.9 * f_ - .10, GX0 + 5.0 + 2.9 * f_ + .10, GY0 + .62, GY0 + 1.38, GZ + 2.74 * f_, GZ + 2.74 * f_ + .035)
for y0_, y1_ in VJ:                              # sekční vrata vysunutá pod strop
    d.box('bílá nábytek', GX0 + .5, GX0 + 2.7, y0_ - .05, y1_ + .05, 2.24, 2.28)
    for y in (y0_ - .08, y1_ + .05):
        d.box('zinek', GX0 + .42, GX0 + 2.9, y, y + .03, 2.18, 2.24); d.box('zinek', GX0 + .42, GX0 + .46, y, y + .03, GZ, 2.24)
d.box('smrk', GX0 + 5.0, GX0 + 7.2, GY1 - .42, GY1 - 1.05, .72, .78)
for x in (GX0 + 5.05, GX0 + 7.05):
    d.box('smrk', x, x + .08, GY1 - .45, GY1 - 1.0, GZ, .72)
for z in (.2, .7, 1.2, 1.7):
    d.box('černá', GX1 - .85, GX1 - .42, GY1 - .6, GY1 - 3.0, z, z + .03)
for y in (GY1 - .6, GY1 - 1.8, GY1 - 3.0):
    d.box('černá', GX1 - .85, GX1 - .82, y, y + .03, GZ, 1.75)
d.hotovo()


# ---------------------------------------------------------------- terén
def grid(jm, x0, x1, y0, y1, n, f, mat, kol):
    v = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n) for j in range(n + 1) for i in range(n + 1)]
    v = [(x, y, f(x, y)) for x, y in v]
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    o = objekt(jm, v, F, mat, kol)
    for p in o.data.polygons:
        p.use_smooth = True
    uv = o.data.uv_layers['UVMap'].data
    for p in o.data.polygons:
        for li in p.loop_indices:
            c = o.data.vertices[o.data.loops[li].vertex_index].co; uv[li].uv = (c.x, c.y)
    return o


ter = grid('Terén', -130, 160, -145, 145, 290, teren, 'tráva', KT)
r = hranol('r', [(x, y) for x, y in ((.3, -.3), (L - .3, -.3), (L - .3, -D + .3), (KX1 - .3, -D + .3), (KX1 - .3, KY + .3), (KX0 + .3, KY + .3), (KX0 + .3, -D + .3), (.3, -D + .3))], -5, 5)
bool_op(ter, [r, hranol('r', [(GX0 + .1, GY0 + .1), (GX1 - .1, GY0 + .1), (GX1 - .1, GY1 - .1), (GX0 + .1, GY1 - .1)], -5, 5)])


def plocha(jm, body, mat, dz=.03, krok=1.0, obruba=None):
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in body])
    for k in (0, 1):
        lo, hi = min(b[k] for b in body), max(b[k] for b in body)
        c = math.ceil(lo / krok) * krok
        while c < hi:
            no = Vector((1, 0, 0)) if k == 0 else Vector((0, 1, 0))
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=no * c, plane_no=no)
            c += krok
    for v in bm.verts:
        v.co.z = teren(v.co.x, v.co.y) + dz
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(f.normal.z for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new(jm); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(jm, me); KT.objects.link(o); me.materials.append(MAT[mat])
    uv = me.uv_layers.new(name='UVMap').data
    for l in me.loops:
        c = me.vertices[l.vertex_index].co; uv[l.index].uv = (c.x, c.y)
    if obruba:
        d = Davka(jm + ' obruba', KT)
        for i, p in enumerate(body):
            q = body[(i + 1) % len(body)]; n = max(1, int(math.dist(p, q)))
            for j in range(n):
                A = [p[k] + (q[k] - p[k]) * j / n for k in (0, 1)]; B = [p[k] + (q[k] - p[k]) * (j + 1) / n for k in (0, 1)]
                d.tram(obruba, (*A, teren(*A) + .0), (*B, teren(*B) + .0), .05, .10)
        d.hotovo()
    return o


CESTA = [(75, -60), (62.6, -31.8), (47.9, -7.1), (40.5, 10.1), (32, 27), (20.8, 44.6), (8, 66), (-10, 95), (-30, 125)]


def pas(osy, s):
    l, r_ = [], []
    for i, p in enumerate(osy):
        A, B = Vector(osy[max(0, i - 1)]), Vector(osy[min(len(osy) - 1, i + 1)])
        n = (B - A).normalized().orthogonal() * s / 2
        l.append(tuple(Vector(p) + n)); r_.append(tuple(Vector(p) - n))
    return l + r_[::-1]


plocha('Silnice', pas(CESTA, 3.6), 'asfalt', .05, 2)
plocha('Zámková dlažba', [(13.2, 1.75), (24.0, 1.75), (35.5, 1.4), (42.4, .6), (39.9, 8.6), (35.8, 5.2), (23.4, 5.5), (23.4, 15.2), (15.2, 15.2), (15.2, 6.4), (13.2, 6.4)], 'zámková dlažba', .035, 1, 'zámková šedá')
plocha('Chodník u domu', [(-.8, .35), (L + 1.6, .35), (L + 1.6, 1.75), (-.8, 1.75)], 'zámková šedá', .03)
plocha('Chodník východ', [(L, .35), (L + 1.6, .35), (L + 1.6, -D - 1.7), (KX1 + .04, -D - 1.7), (KX1 + .04, -D), (L, -D)], 'zámková dlažba', .025, 1, 'zámková šedá')
plocha('Chodník jih', [(KX1 + .04, -D - .02), (14.0, -D - .02), (14.0, -D - 1.72), (KX1 + 1.4, -D - 1.72), (KX1 + 1.4, KY), (KX1 + .04, KY)], 'zámková šedá', .035)
d = Davka('Vstup', KT)
x = g((657, 0))[0]
d.box('zámková dlažba', x - 1.0, x + 1.0, .02, 1.2, -.30, -.04)
xs_ = g((0, 0))[0]
d.box('zámková šedá', KX1 + .04, KX1 + .7, g((0, 932))[1], g((0, 806))[1], -.6, -.05)
d.hotovo()

# plot u silnice, brána
d = Davka('Plot', KT)


def plot(p, q, v=1.25):
    p, q = Vector(p), Vector(q); n = int((q - p).length / .13); sm = (q - p) / n
    for i in range(n):
        c = p + sm * i; z = teren(*c); M = Matrix.Translation((c.x, c.y, z)) @ Matrix.Rotation(math.atan2(sm.y, sm.x), 4, 'Z')
        d.box('obklad', 0, .085, -.012, .012, .08, v, M=M)
        if i % 18 == 0:
            d.box('obklad', -.05, .05, .012, .11, 0, v + .05, M=M)
        if i % 6 == 0:
            for zz in (.3, v - .25):
                d.box('obklad', 0, .78, .012, .05, zz, zz + .07, M=M)


plot((38.6, 1.9), (45.3, -8.5)); plot((45.3, -8.5), (59.6, -32)); plot((36.4, 7.0), (35.9, 15.5)); plot((38.6, 1.9), (37.0, 1.5))
d.hotovo()

# hřebeny Beskyd na obzoru
def kopce(jm, r0, vys, kruh, mat):
    n, V, F = 240, [], []
    sm = lambda t: sum(math.sin(t * k + kruh * k * 1.7) / k for k in (2, 3, 5, 9, 17)) / 1.6
    for i in range(n):
        t = 2 * math.pi * i / n
        hh = vys * (.45 + .4 * max(-.8, sm(t)))
        for k, (rr, zz) in enumerate(((r0, -12), (r0 * 1.12, hh * .45), (r0 * 1.3, hh), (r0 * 1.6, -20))):
            V.append((rr * math.cos(t), rr * math.sin(t), zz))
    for i in range(n):
        j = (i + 1) % n
        for k in range(3):
            F.append((i * 4 + k, j * 4 + k, j * 4 + k + 1, i * 4 + k + 1))
    o = srovnej_normaly(objekt(jm, V, F, mat, KT))
    for p in o.data.polygons:
        p.use_smooth = True


nl = sum_(1024, (4, 10))
material('les', drsnost=1, tex=(_b((.030, .055, .022), .4 + 1.2 * nl), nl, 6), metru=260)
material('les daleko', (.075, .115, .14), 1)
MAT['tráva daleko'] = MAT['tráva']
kopce('Kopce blízké', 720, 210, 1.0, 'les'); kopce('Kopce daleké', 2600, 620, 2.3, 'les daleko')
v = [(-900, -900, -3.2), (900, -900, -3.2), (900, 900, -3.2), (-900, 900, -3.2)]
objekt('Louka', v, [(0, 1, 2, 3)], 'tráva', KT)

# ---------------------------------------------------------------- zeleň: vzory a instance
proto = kolekce('Vzory zeleně'); 


def listy(stredy, vel, svislost=.5):
    n = len(stredy)
    n1 = rng.normal(size=(n, 3)); n1[:, 2] += svislost; n1 /= np.linalg.norm(n1, axis=1)[:, None]
    u = np.cross(n1, rng.normal(size=(n, 3))); u /= np.linalg.norm(u, axis=1)[:, None]
    w = np.cross(n1, u); s = vel * rng.uniform(.6, 1.3, (n, 1))
    V = np.stack([stredy - u * s * .5, stredy - w * s * .32, stredy + u * s * .6, stredy + w * s * .32], 1).reshape(-1, 3)
    return V, [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)]


def strom(jm, h_, r, mat, n=15000, kmen='kůra', od=.22, vel=.15, protahni=1.0, chomace=26):
    d = Davka(jm, proto)
    d.valec(kmen, (0, 0, -.4), (.05, 0, h_ * .55), h_ * .011 + .03, 10, h_ * .006); d.valec(kmen, (.05, 0, h_ * .55), (0, .05, h_ * .93), h_ * .006, 8, .01)
    st = []
    for i in range(chomace):
        z = od + (1 - od) * (i + .5) / chomace; f_ = math.sin(math.pi * min(1, (z - od) / (1 - od) * .86 + .12)) ** .75
        u = i * 2.4 + rng.random(); rr = r * f_ * rng.uniform(.35, .8)
        c = np.array([rr * math.cos(u), rr * math.sin(u), z * h_ * .97]); st.append((c, r * (.30 + .28 * f_)))
        d.valec(kmen, (0, 0, max(.6, c[2] - rr * .8)), c, .045, 6, .012)
    V = []
    for c, q in st:
        k = n // chomace; p = rng.normal(size=(k, 3)); p /= np.linalg.norm(p, axis=1)[:, None]
        V.append(c + p * q * rng.uniform(.45, 1.05, (k, 1)) * np.array([1, 1, .75 * protahni]))
    lv, lf = listy(np.concatenate(V), vel); d._pridej(mat, lv.tolist(), lf)
    return spoj(d.hotovo(), jm)


def jehlican(jm, h_, r, mat, pater=26, od=.04):
    d = Davka(jm, proto); d.valec('kůra', (0, 0, -.4), (0, 0, h_), h_ * .014 + .02, 8, .01)
    S = []
    for i in range(pater):
        f_ = i / pater; z = h_ * (od + (1 - od) * f_); rr = r * (1 - f_) ** .85 + .08; m_ = int(9 + 9 * (1 - f_))
        for k in range(m_):
            u = 2 * math.pi * (k + rng.random() * .6) / m_ + i; t_ = np.linspace(.12, 1, max(3, int(rr * 9)))
            c = np.stack([rr * t_ * math.cos(u), rr * t_ * math.sin(u), z - rr * .30 * t_ ** 1.4 + .10 * rr * t_ ** 3], 1)
            for bok in (-1, 0, 1):
                S.append(c + np.array([-math.sin(u), math.cos(u), -.1 * abs(bok)]) * bok * (rr * .16 * (1.1 - t_))[:, None])
    lv, lf = listy(np.repeat(np.concatenate(S), 3, 0) + rng.normal(size=(3 * sum(map(len, S)), 3)) * .07, .15, 1.4); d._pridej(mat, lv.tolist(), lf)
    return spoj(d.hotovo(), jm)


def ker(jm, r, v, mat, n=5000, trs=False):
    d = Davka(jm, proto)
    if trs:
        F, V = [], []
        for i in range(520):
            u, k = rng.random() * 6.283, rng.random() ** .5; b0 = np.array([math.cos(u), math.sin(u), 0]) * k * r * .35; o_ = np.array([math.cos(u), math.sin(u), 0]) * k * r
            t0 = np.array([-math.sin(u), math.cos(u), 0]) * .012; vv = v * rng.uniform(.7, 1.05)
            m = b0 + o_ * .35 + [0, 0, vv * .7]; e = b0 + o_ * 1.05 + [0, 0, vv * (1 - .35 * k)]; q = len(V)
            V += [b0 - t0, b0 + t0, m + t0, m - t0, e]; F += [(q, q + 1, q + 2, q + 3), (q + 3, q + 2, q + 4)]
        d._pridej(mat, V, F)
    else:
        p = rng.normal(size=(n, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; p[:, 2] = np.abs(p[:, 2])
        lv, lf = listy(p * rng.uniform(.55, 1.05, (n, 1)) * [r, r, v], .07); d._pridej(mat, lv.tolist(), lf)
    return spoj(d.hotovo(), jm)


def spoj(obs, jm):
    """Jeden mesh s více materiály, ať jdou instance sdílet."""
    V, F, MI, mats = [], [], [], []
    for i, o in enumerate(obs):
        q = len(V); V += [v.co.copy() for v in o.data.vertices]; F += [tuple(q + k for k in p.vertices) for p in o.data.polygons]; MI += [i] * len(o.data.polygons); mats.append(o.data.materials[0])
        zrus(o)
    me = bpy.data.meshes.new(jm); me.from_pydata(V, [], F); me.update()
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', MI)
    return me


VZ = {'list': [strom('Listnáč A', 14, 4.2, 'list zelený'), strom('Listnáč B', 12, 3.6, 'list světlý'), strom('Listnáč C', 16, 4.6, 'list zelený', 18000)],
      'bříza': [strom('Bříza', 13, 2.5, 'list břízy', 26000, 'kůra břízy', .18, .11, 1.8)], 'buk': [strom('Buk červenolistý', 7, 3.0, 'list buku', 15000, od=.1, vel=.11)],
      'habr': [strom('Habr', 6.5, 2.8, 'list zelený', 15000, od=.2, vel=.10)],
      'smrk': [jehlican('Smrk', 13, 2.6, 'jehličí'), jehlican('Smrk menší', 9, 2.1, 'jehličí')], 'stříbrný': [jehlican('Smrk stříbrný', 9, 2.1, 'jehličí stříbrné')], 'tuje': [jehlican('Tuje', 4.5, .8, 'jehličí', 30, .01)],
      'keř': [ker('Keř', 1, .9, 'list zelený'), ker('Keř světlý', 1, 1, 'list světlý'), ker('Jalovec', 1.3, .55, 'jehličí')], 'dřišťál': [ker('Dřišťál', 1, 1.1, 'dřišťál')], 'tráva': [ker('Ozdobnice', 1, 1.9, 'tráva vysoká', trs=True)]}
bpy.data.collections.remove(proto)


def zasad(druh, x, y, m=1., v=None):
    me = VZ[druh][int(rng.integers(len(VZ[druh]))) if v is None else v]
    o = bpy.data.objects.new(me.name, me); KZ.objects.link(o)
    o.location = (x, y, teren(x, y) - .05); s_ = m * rng.uniform(.88, 1.12); o.scale = (s_, s_, s_ * rng.uniform(.93, 1.08)); o.rotation_euler.z = rng.random() * 6.283


# háječek západně od domu a stromořadí kolem louky podle ortofota
nn_ = 0
while nn_ < 105:
    x, y = rng.uniform(-56, -6), rng.uniform(-46, 16)
    if ((x + 31) / 26) ** 2 + ((y + 16) / 31) ** 2 < 1:
        zasad(('list', 'list', 'list', 'bříza', 'smrk')[int(rng.integers(5))], x, y, rng.uniform(.8, 1.15)); nn_ += 1
for i in range(46):
    x = -8 + i * 1.55; zasad(('list', 'list', 'bříza')[int(rng.integers(3))], x, -44 - 4 * math.sin(i * .5) + rng.uniform(-2, 2), rng.uniform(.6, .9))
for x, y in ((60, -30), (56, -27), (52, -22), (54, -31), (49, -17), (58, -36)):
    zasad('list', x, y, .6)
for dr, x, y, m in (('buk', 23.6, -4.6, 1.0), ('buk', 25.0, -9.0, .95), ('buk', 27, -2.6, .55), ('habr', 14.8, -17.6, .85), ('bříza', 38.0, -4.5, .8), ('habr', 42.5, -4.5, .75), ('smrk', 45, -12, .6), ('list', 43.5, -13.5, .5),
                    ('smrk', 12.0, 14.5, .75), ('stříbrný', 6.0, 13.5, 1.0), ('smrk', 13.8, 17.5, .8), ('bříza', 8, 20, .75), ('list', 16, 21, .55), ('list', 11, 23, .6), ('tuje', 13.0, 4.0, 1.1), ('tuje', 36.8, 17.2, 1.5),
                    ('bříza', -10, 3.0, .85), ('list', 1, 19, .7), ('list', -5, 17, .8), ('stříbrný', 10.5, 10.5, .55), ('list', 22, 20, .45), ('smrk', 27.5, -12, .4)):
    zasad(dr, x, y, m)
for x, y, dr, m in ((21.8, 16.6, 'dřišťál', 1.3), (18.0, 16.6, 'dřišťál', 1.2), (15.5, 16.8, 'tráva', 1), (13.8, 9, 'keř', 1.2), (13.6, 12, 'dřišťál', 1.1), (24.5, .4, 'tráva', 1.1), (27, .3, 'keř', 1),
                    (29.4, .2, 'keř', .9), (31.8, 0, 'tráva', 1), (34, -.4, 'keř', 1.1), (22, .0, 'dřišťál', .9), (21, -1.6, 'keř', .8), (3.2, 2.7, 'dřišťál', .8), (5.5, 2.8, 'keř', .8), (1, 2.8, 'keř', 1), (8.8, 3.2, 'dřišťál', 1), (11, 3.1, 'keř', .9),
                    (-2.5, -2, 'keř', .9), (-2.8, -5, 'keř', 1.1), (-2.4, -8.5, 'keř', .9), (24.5, 4.0 + 2.2, 'keř', .6), (27.5, 6.1, 'keř', .6), (31, 6.1, 'keř', .6), (36.3, 12, 'keř', 1.0)):
    zasad(dr, x, y, m)
# vzdálené lesíky a remízky, ať okolí není prázdná louka
nn_ = 0
while nn_ < 900:
    u, k = rng.random() * 6.283, 105 + 560 * rng.random() ** 1.3
    x, y = 14 + k * math.cos(u), k * math.sin(u)
    if math.sin(x * .017 + 1.3) + math.sin(y * .021 + .4) + .5 * math.sin((x + y) * .043) > .75:
        zasad(('list', 'list', 'smrk', 'bříza')[int(rng.integers(4))], x, y, rng.uniform(.8, 1.3))
        bpy.context.scene.collection.children['11 Zeleň'].objects[-1].location.z = max(-3.4, teren(x, y) if k < 130 else -3.3); nn_ += 1
d = Davka('Špalek a květináč', KT)
xs_, ys_ = L + .1, -D - 2.6
d.valec('kůra', (xs_, ys_, teren(xs_, ys_) - .1), (xs_, ys_, teren(xs_, ys_) + .45), .24, 20)
d.valec('oranžová', (KX1 + .75, -D - .45, -.3), (KX1 + .75, -D - .45, .12), .16, 20, .22)
d.hotovo()

# ---------------------------------------------------------------- slunce, obloha, kamery
sc = bpy.context.scene
w = bpy.data.worlds.new('Obloha'); sc.world = w; w.use_nodes = True
nt = w.node_tree; sk = nt.nodes.new('ShaderNodeTexSky'); sk.sky_type = 'NISHITA'
VYS, AZ = math.radians(42), 205                   # odpolední slunce od jihu až jihozápadu
az_mist = math.radians(AZ - 56)                   # úhel po směru hodin od +Y
smer = Vector((math.sin(az_mist) * math.cos(VYS), math.cos(az_mist) * math.cos(VYS), math.sin(VYS)))
sk.sun_disc = False; sk.sun_elevation = VYS; sk.sun_rotation = az_mist; sk.altitude = 550; sk.air_density = 1.1; sk.dust_density = .6
nt.links.new(sk.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .36
li = bpy.data.lights.new('Slunce', 'SUN'); li.energy = 5; li.angle = math.radians(.6); li.color = (1, .95, .87)
o = bpy.data.objects.new('Slunce', li); o.rotation_euler = smer.to_track_quat('Z', 'Y').to_euler(); KL.objects.link(o)


def kamera(jm, p, na, mm, expo=0.):
    c = bpy.data.cameras.new(jm); c.lens = mm; c.clip_end = 9000; c.clip_start = .05
    o = bpy.data.objects.new(jm, c); o.location = p; o.rotation_euler = (Vector(na) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o['expozice'] = expo; KL.objects.link(o)


kamera('F01 letecký', (58, 33, 32), (10, -6, 0), 25)
kamera('F03 terasa', (22.3, -17.2, 1.35), (14.2, -8.6, 1.45), 22)
kamera('F05 shora', (12, -2, 95), (12, -1.99, 0), 40)
kamera('F27 garáž', (4.5, 8.3, 7.4), (24, 9.2, 2.8), 25)
kamera('F02 severozápad', (-9, 13, 1.7), (5, -1, 3.2), 26)
kamera('F08 hala ke krbu', (7.03, -11.84, 1.0), (7.03, -5, 1.0), 14.8, 1.6)
kamera('F10 hala se schody', (7.9, -15.2, 1.45), (4.9, -9.6, 1.75), 17, 1.1)
kamera('F11 televize', (8.03, -12.76, 1.47), (2.2, -12.76, 1.47), 16.2, 1.1)
kamera('F09 obytná hala', (8.9, -8.2, 1.45), (4.6, -13.2, 1.62), 24, 1.1)
kamera('F12 kuchyň', (17.15, -6.25, 1.33), (14.9, -4.02, 1.33), 13.5, 1.1)
kamera('F13 kuchyň od jídelny', (12.95, -6.88, 1.50), (15.35, -4.55, 1.40), 23, 1.25)
kamera('F22 galerie', (5.75, -5.2, 3.95), (12, -5.2, 3.95), 17, 1.5)
kamera('F24 pokoj 2.04', (11.9, -7.4, 4.45), (17.5, -7.0, 4.0), 17, 1.4)
kamera('Dům z jihu', (27, -28, 6), (9, -8, 2.2), 32)
sc.camera = bpy.data.objects['F01 letecký']
sc.render.engine = 'CYCLES'; sc.cycles.samples = 256; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 10; sc.cycles.transparent_max_bounces = 16
sc.render.resolution_x, sc.render.resolution_y = 1920, 1280
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.unit_settings.system = 'METRIC'; sc.render.fps = 25
