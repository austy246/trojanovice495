"""Auto, traktůrek, vozík a další věci v garáži (fotky 27 až 29). Spouští ho okoli.py.

Všechno je v kolekci „13 Garáž – auto a věci“, takže se to dá pro animaci jedním kliknutím skrýt.
"""
KA = kolekce('13 Garáž – auto a věci')


def plast(jm, X, rez, mat, M, hladke=True, maska=None):
    """Plášť z příčných řezů: rez(x) vrací polovinu obrysu [(y, z)] odspodu k ose, druhá půlka se zrcadlí. maska(i, j) → materiál plochy."""
    V, R = [], []
    for x in X:
        p = rez(x); r = [(y, z) for y, z in p] + [(-y, z) for y, z in reversed(p) if y > 1e-4]
        R.append(len(r)); V += [M @ Vector((x, y, z)) for y, z in r]
    n = R[0]; D = {}
    for i in range(len(X) - 1):
        for j in range(n - 1):
            D.setdefault(maska(i, j, n) if maska else mat, []).append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j))
    D.setdefault(mat, []).extend([tuple(range(n)), tuple(range((len(X) - 1) * n, len(X) * n))[::-1]])
    me = bpy.data.meshes.new(jm); F = [f for k in D for f in D[k]]; me.from_pydata([tuple(v) for v in V], [], F); me.update()
    for k in D:
        me.materials.append(MAT[k])
    me.polygons.foreach_set('material_index', [i for i, k in enumerate(D) for _ in D[k]])
    me.polygons.foreach_set('use_smooth', [hladke] * len(F))
    o = srovnej_normaly(bpy.data.objects.new(jm, me)); KA.objects.link(o); uv_metry(me); o.data.set_sharp_from_angle(angle=math.radians(35))
    return o


def kolo(d, M, x, y, r, s, zn, disk='nerez tmavá', paprsku=5):
    """Kolo s osou podél y; zn = strana, na které je vidět disk."""
    P = lambda a, q, y_: M @ Vector((x + q * math.cos(a), y_, r + q * math.sin(a)))
    n = 40; prof = ((r * .70, -s / 2), (r * .95, -s / 2), (r, -s * .36), (r, s * .36), (r * .95, s / 2), (r * .70, s / 2), (r * .66, s * .30))
    V = [P(2 * math.pi * i / n, q, y + zn * t) for i in range(n) for q, t in prof]; m = len(prof)
    d._pridej('guma', V, [(i * m + j, i * m + j + 1, (i + 1) % n * m + j + 1, (i + 1) % n * m + j) for i in range(n) for j in range(m - 1)], n * (m - 1))
    d.valec('černá', M @ Vector((x, y + zn * s * .02, r)), M @ Vector((x, y + zn * s * .10, r)), r * .68, 36)
    for i in range(paprsku):
        for o_ in (-.13, .13):
            a = 2 * math.pi * i / paprsku + .3; d.tram(disk, P(a, r * .10, y + zn * s * .40), P(a + o_, r * .69, y + zn * s * .43), r * .085, .016, nahoru=(0, 1, 0))
    d.valec(disk, M @ Vector((x, y + zn * s * .25, r)), M @ Vector((x, y + zn * s * .45, r)), r * .16, 24)


# ---------------------------------------------------------------- stříbrný liftback (délka 4,87 m), zadkem k vratům
MA = Matrix.Translation((GX0 + .72, GY0 + 2.30, GZ + .003)); it = lambda x, t: float(np.interp(x, [a for a, _ in t], [b for _, b in t]))
PAL = ((0, .74), (.05, .93), (.16, 1.02), (.40, 1.06), (.8, 1.03), (1.6, 1.0), (3.6, .985), (3.95, .96), (4.35, .885), (4.65, .80), (4.80, .69), (4.87, .52))
SIR = ((0, .70), (.06, .82), (.25, .885), (.7, .92), (1.4, .932), (3.5, .932), (4.1, .915), (4.45, .855), (4.68, .76), (4.80, .64), (4.87, .48))
SPO = ((0, .36), (.2, .25), (.7, .20), (4.2, .19), (4.7, .22), (4.87, .27)); STR = ((.38, 1.055), (.8, 1.21), (1.2, 1.335), (1.6, 1.42), (2.1, 1.468), (2.5, 1.468), (2.85, 1.425), (3.2, 1.30), (3.6, 1.12), (3.92, .965))


def karoserie(x):
    w, t, b = it(x, SIR), it(x, PAL), it(x, SPO); h = t - b
    return [(0, b), (w * .82, b), (w * .945, b + .10 * h), (w * .985, b + .32 * h), (w, b + .52 * h), (w * .985, b + .70 * h), (w * .965, b + .80 * h), (w * .935, b + .93 * h), (w * .86, t - .012), (w * .60, t + .008), (0, t + .018)]


def kabina(x):
    w, t, b = it(x, SIR), it(x, STR), it(x, PAL) - .02; k = max(0, min(1, (t - b) / .45)); r = w * (.93 - .245 * k)
    return [(w * .93, b), (w * .93 - (w * .93 - r) * .45, b + (t - b) * .48), (r + .012, b + (t - b) * .90), (r - .055, t - .012 * k), (r * .5, t + .012 * k), (0, t + .018 * k)]


xk_ = sorted(set(np.linspace(.38, 3.92, 60).tolist())); sl = [1.12, 1.18, 2.10, 2.18, 3.30]


def sklo_auta(i, j, n):
    x = (xk_[i] + xk_[i + 1]) / 2; bok = j < 2 or j > n - 4
    if bok:
        return 'auto' if x < .80 or x > 3.62 else 'černá' if any(abs(x - s_) < .045 for s_ in (1.28, 2.20)) else 'sklo auta'
    if j in (2, n - 4):
        return 'auto'
    return 'sklo auta' if x < 1.45 or x > 2.95 else 'auto'


material('sklo auta', (.012, .015, .017), .03); material('auto', (.66, .665, .67), .30, .30); material('světla auta', (.42, .006, .008), .08); material('světlomety', (.55, .58, .60), .06, .3)
kar = plast('Auto karoserie', np.concatenate([np.linspace(0, .3, 12), np.linspace(.34, 4.5, 90), np.linspace(4.53, 4.87, 14)]), karoserie, 'auto', MA)
rz = Davka('rez', None)
for x in (.98, 3.82):
    for zn in (-1, 1):
        rz.valec('černá', MA @ Vector((x, zn * .66, .345)), MA @ Vector((x, zn * 1.1, .345)), .385, 48)
bool_op(kar, rz.hotovo()); kar.data.set_sharp_from_angle(angle=math.radians(35))
plast('Auto kabina', xk_, kabina, 'auto', MA, maska=sklo_auta)
d = Davka('Auto', KA)
for x in (.98, 3.82):
    for zn in (-1, 1):
        kolo(d, MA, x, zn * .80, .345, .235, zn)
b = lambda *r: d.box(*r, M=MA)
for zn in (-1, 1):
    y = lambda x, o_=0.: zn * (it(x, SIR) * .985 + o_)
    for x0_, z0_, z1_ in ((.03, .80, .97),):                                                  # zadní světla obepínají roh
        X_ = np.linspace(.0, .34, 9); V = [MA @ Vector((x - (.012 if x < .05 else 0), zn * (it(x, SIR) * 1.0 + .004), z)) for x in X_ for z in (z0_ - .02, z1_ - .06 - .25 * max(0, x - .2))]
        d._pridej('světla auta', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)])
    b('světla auta', -.012, .03, zn * .36, zn * .71, .80, .90); b('světla auta', -.010, .04, zn * .40, zn * .66, .42, .445)
    X_ = np.linspace(4.38, 4.80, 9); d._pridej('světlomety', [MA @ Vector((x, zn * (it(x, SIR) + .003), z)) for x in X_ for z in (.60, .72)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)])
    for x in (1.45, 2.42):
        b('auto', x, x + .20, y(x, .012), y(x, .036), .80, .825)                                    # kliky
    for x in (1.28, 2.20, 3.28):
        b('černá', x - .002, x + .002, y(x, .0), y(x, .0165), .36, .93)                                # spáry dveří
    b('nerez', 1.45, 3.30, y(2, .004), y(2, .020), .335, .36); d.tram('černá', MA @ Vector((.85, zn * .905, .985)), MA @ Vector((3.60, zn * .895, .985)), .02, .014)
    b('auto', 3.18, 3.36, zn * .97, zn * 1.10, .985, 1.10); b('černá', 3.22, 3.34, zn * .90, zn * .98, .985, 1.01)
X_ = np.linspace(-.56, .56, 25); G = lambda y_: 4.875 - .24 * (abs(y_) / .56) ** 2.4                                  # maska s černými žebry, znak, sklopené hrany kapoty
for y0_, y1_ in zip(X_, X_[1:]):
    d._pridej('černá', [MA @ Vector((G(y_) + .012, y_, z)) for y_ in (y0_, y1_) for z in (.44, .67)], [(0, 1, 3, 2)]); d.tram('nerez tmavá', MA @ Vector((G(y0_) + .016, y0_, .675)), MA @ Vector((G(y1_) + .016, y1_, .675)), .014, .012)
    d.tram('lesk černý', MA @ Vector((G(y0_) + .020, y0_, .45)), MA @ Vector((G(y0_) + .020, y0_, .66)), .010, .012)
d.valec('nerez', MA @ Vector((4.872, 0, .715)), MA @ Vector((4.885, 0, .720)), .042, 28)
b('bílá lesklá', -.022, -.010, -.26, .26, .56, .67); b('černá', .02, .10, -.55, .55, .28, .36); b('černá', 4.80, 4.875, -.34, .34, .36, .54)
d.hotovo(.003)

# ---------------------------------------------------------------- červený přívěsný vozík, kolečko, ohniště a tvárnice u schodů (fotka 28)
d = Davka('Vozík', KA); MV = Matrix.Translation((GX0 + 4.62, GY0 + 4.75, GZ)) @ Matrix.Rotation(math.radians(82), 4, 'Z'); b = lambda *r: d.box(*r, M=MV)
b('červená', -.75, .75, -.47, .47, .36, .375)
for e in ((-.75, .75, -.47, -.455), (-.75, .75, .455, .47), (-.75, -.735, -.47, .47), (.735, .75, -.47, .47)):
    b('červená', *e, .36, .66)
for e in ((-.77, .77, -.49, -.455), (-.77, .77, .455, .49), (-.77, -.735, -.49, .49), (.735, .77, -.49, .49)):
    b('červená', *e, .645, .665)
for zn in (-1, 1):
    kolo(d, MV, 0, zn * .56, .20, .13, zn, 'červená', 4)
d.valec('černá', MV @ Vector((0, -.5, .2)), MV @ Vector((0, .5, .2)), .016, 12); d.tram('černá', MV @ Vector((.6, 0, .32)), MV @ Vector((1.45, 0, .22)), .04, .04); b('nerez', 1.40, 1.50, -.04, .04, .20, .26)
b('černá', -.03, .03, -.40, .40, .2, .36)
d.hotovo(.003)
d = Davka('Kolečko', KA); MK = Matrix.Translation((GX0 + 3.55, GY0 + 5.95, GZ)) @ Matrix.Rotation(math.radians(200), 4, 'Z'); P = lambda *p: MK @ Vector(p)
kb = [(.45, .30, .62), (-.45, .24, .62), (-.45, -.24, .62), (.45, -.30, .62), (.24, .18, .34), (-.36, .16, .36), (-.36, -.16, .36), (.24, -.18, .34)]
d._pridej('rez kovu', [P(*p) for p in kb], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
for zn in (-1, 1):
    d.valec('černá', P(.55, zn * .07, .18), P(-.95, zn * .27, .58), .015, 12); d.valec('černá', P(-.30, zn * .2, .40), P(-.42, zn * .22, 0), .013, 10); d.valec('guma', P(-.82, zn * .255, .55), P(-.98, zn * .275, .585), .020, 14)
kolo(d, MK, .55, 0, .18, .08, 1, 'zinek', 4)
d.hotovo()
d = Davka('Ohniště na zdi', KA); yo, zo = GY0 + 5.95, GZ + 1.32                                 # plechová mísa pověšená dnem ven
n, m = 48, 9; V = [(XP - .015 - .17 * math.cos(j / m * math.pi / 2) ** .8, yo + .43 * math.sin(j / m * math.pi / 2) * math.cos(2 * math.pi * i / n), zo + .43 * math.sin(j / m * math.pi / 2) * math.sin(2 * math.pi * i / n)) for i in range(n) for j in range(m + 1)]
d._pridej('plech mísy', V, [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) % n * (m + 1) + j + 1, (i + 1) % n * (m + 1) + j) for i in range(n) for j in range(m)], n * m)
for a in (.5, 2.6, 4.7):
    d.valec('plech mísy', (XP - .13, yo + .24 * math.cos(a), zo + .24 * math.sin(a)), (XP - .24, yo + .24 * math.cos(a), zo + .24 * math.sin(a)), .035, 20)
for zn in (-1, 1):
    for y0_, z0_, y1_, z1_ in ((-.08, .42, -.08, .48), (-.08, .48, .08, .48), (.08, .48, .08, .42)):
        d.valec('černá', (XP - .03, yo + y0_, zo + zn * z0_), (XP - .03, yo + y1_, zo + zn * z1_), .008, 10)
d.hotovo()
d = Davka('Tvárnice', KA)
for x, y, z, u in ((SX0 + .28, SY0 + .62, 0, 8), (SX0 + .60, SY0 + .70, 0, -4), (SX0 + .42, SY0 + 1.05, 0, 3), (SX0 + .45, SY0 + 1.05, .195, -9)):
    M = Matrix.Translation((x, y, GZ + z)) @ Matrix.Rotation(math.radians(u), 4, 'Z')
    for e in ((-.15, .15, -.20, -.165), (-.15, .15, .165, .20), (-.15, .15, -.018, .018), (-.15, -.115, -.165, .165), (.115, .15, -.165, .165)):
        d.box('beton', *e, 0, .19, M=M)
d.hotovo(.004)

# ---------------------------------------------------------------- zahradní traktůrek v dílně (fotka 29), čumákem k jihu
MT = Matrix.Translation((XP + 1.35, GY0 + 4.35, GZ)) @ Matrix.Rotation(math.radians(-93), 4, 'Z')
HX = ((-.05, .80), (.10, .86), (.35, .85), (.60, .80), (.78, .70), (.86, .56)); HW = ((-.05, .27), (.3, .27), (.65, .25), (.82, .20), (.86, .14))
plast('Traktůrek kapota', np.linspace(-.05, .86, 24), lambda x: [(0, .36), (it(x, HW), .36), (it(x, HW) * 1.02, .52), (it(x, HW) * .97, it(x, HX) - .10), (it(x, HW) * .72, it(x, HX) - .02), (0, it(x, HX))], 'červená', MT)
d = Davka('Traktůrek', KA); b = lambda *r: d.box(*r, M=MT)
b('antracit', .60, .93, -.25, .25, .26, .42); b('antracit', .80, .885, -.17, .17, .42, .50); b('světlomety', .835, .872, .10, .19, .54, .62); b('světlomety', .835, .872, -.19, -.10, .54, .62)
for i in range(4):
    b('černá', .845, .892, -.14, .14, .44 + i * .018, .448 + i * .018)
b('antracit', -.75, .62, -.20, .20, .24, .34); b('červená', -.95, -.32, -.36, .36, .46, .60); b('antracit', -.34, .02, -.38, .38, .25, .29); b('antracit', -.28, .42, -.50, .50, .10, .22)
for zn in (-1, 1):
    b('červená', -.90, -.36, zn * .24, zn * .47, .56, .62); kolo(d, MT, .58, zn * .37, .185, .15, zn, 'bílá nábytek', 4)
    kolo(d, MT, -.62, zn * .37, .25, .22, zn, 'bílá nábytek', 4)
d.valec('černá', MT @ Vector((-.02, 0, .80)), MT @ Vector((-.16, 0, 1.00)), .022, 14)
c_, ax = MT @ Vector((-.16, 0, 1.0)), (MT.to_3x3() @ Vector((-.57, 0, .82))).normalized(); a1 = ax.orthogonal().normalized(); a2 = ax.cross(a1)
for i in range(28):
    t, t2 = 2 * math.pi * i / 28, 2 * math.pi * (i + 1) / 28; d.valec('černá', c_ + (a1 * math.cos(t) + a2 * math.sin(t)) * .17, c_ + (a1 * math.cos(t2) + a2 * math.sin(t2)) * .17, .013, 10)
for t in (.5, 2.6, 4.7):
    d.valec('černá', c_, c_ + (a1 * math.cos(t) + a2 * math.sin(t)) * .17, .010, 8)
b('koberec béžový', -1.05, 1.05, -.62, .62, .004, .010)
d.hotovo(.008)
d = Davka('Traktůrek sedadlo', KA)
d.box('guma', -.82, -.40, -.22, .22, .62, .72, M=MT); d.box('guma', -.05, .05, -.21, .21, 0, .34, M=MT @ Matrix.Translation((-.82, 0, .70)) @ Matrix.Rotation(math.radians(-14), 4, 'Y'))
mekke(d, .04)

# ---------------------------------------------------------------- severní zeď a jihozápadní kout podle videa 0:38
d = Davka('Garáž severní zeď', KA); ysz = GY1 - .39
d.box('smrk ležatý', GX0 + 2.62, GX0 + 4.12, ysz - .02, ysz, 1.28, 1.33); d.box('smrk ležatý', GX0 + 2.62, GX0 + 4.12, ysz - .02, ysz, 2.05, 2.10); d.box('smrk ležatý', GX0 + 2.62, GX0 + 2.67, ysz - .02, ysz, 1.33, 2.05); d.box('smrk ležatý', GX0 + 4.07, GX0 + 4.12, ysz - .02, ysz, 1.33, 2.05); d.box('krémová lesklá', GX0 + 2.67, GX0 + 4.07, ysz - .008, ysz, 1.33, 2.05)
for x in (GX0 + 3.0, GX0 + 3.55):
    for a, c in (((x, ysz - .03, 1.98), (x, ysz - .03, 1.86)), ((x, ysz - .03, 1.86), (x - .02, ysz - .16, 1.82)), ((x - .02, ysz - .16, 1.82), (x - .02, ysz - .19, 1.90))):
        d.valec('červená', a, c, .013, 12)
for s_ in (-1, 1):                                                                          # štafle opřené o zeď
    d.tram('nerez', (GX0 + 4.72 + s_ * .24, ysz - .42, GZ), (GX0 + 4.72 + s_ * .17, ysz - .05, GZ + 1.75), .028, .06)
for i in range(6):
    t = (i + .8) / 6.4; d.box('nerez', GX0 + 4.72 - .24 + .07 * t, GX0 + 4.72 + .24 - .07 * t, ysz - .42 + .37 * t - .045, ysz - .42 + .37 * t + .045, GZ + 1.75 * t, GZ + 1.75 * t + .02)
for i in range(3):                                                                          # skládací kozy
    x = GX0 + 2.75 + i * .42; d.valec('zinek', (x - .05, ysz - .28, GZ), (x + .02, ysz - .04, GZ + 1.0), .013, 10); d.valec('zinek', (x + .07, ysz - .28, GZ), (x - .02, ysz - .04, GZ + 1.0), .013, 10)
for i, (mt, x) in enumerate((('smrk ležatý', .62), ('buk', .74), ('smrk ležatý', .88), ('antracit', 1.0), ('oranžová', 1.12))):   # násady nářadí
    d.valec(mt, (GX0 + x, ysz - .30, GZ), (GX0 + x + .10, ysz - .03, GZ + 1.35 + .08 * (i % 3)), .014, 12)
d.box('antracit', GX0 + .98, GX0 + 1.30, ysz - .40, ysz - .28, GZ, GZ + .05)
d.valec('černá', (GX0 + 5.35, ysz - .5, 2.42), (GX0 + 5.35, ysz - .5, 1.35), .004, 8); d.box('černá', GX0 + 5.31, GX0 + 5.39, ysz - .54, ysz - .46, 1.27, 1.37)   # kladkostroj
xz = GX0 + .39
for i, (mt, z0_, z1_) in enumerate((('oranžová', .62, .90), ('zelená', .34, .62), ('žlutá', .06, .34))):
    d.box(mt, xz, xz + .015, GY0 + .42, GY0 + 1.08, GZ + z0_ + .3, GZ + z1_ + .3); d.box(('žlutá', 'oranžová', 'zelená')[i], GX0 + .42, GX0 + 1.10, GY0 + .39, GY0 + .405, GZ + z0_ + .3, GZ + z1_ + .3)
for z in (1.50, 1.82):
    d.box('smrk ležatý', xz, xz + .22, GY0 + .42, GY0 + 1.08, z, z + .022)
na_x = GX0 + 1.35; d.box('zinek', na_x, na_x + .95, GY0 + .42, GY0 + .84, GZ + .80, GZ + .83); d.box('zinek', na_x, na_x + .95, GY0 + .42, GY0 + .84, GZ + .28, GZ + .30)
for x in (na_x, na_x + .92):
    for y in (GY0 + .42, GY0 + .81):
        d.box('zinek', x, x + .03, y, y + .03, GZ, GZ + .80)
d.valec('kuchyň modrá', (GX0 + .72, GY0 + .55, GZ + .26), (GX0 + .72, GY0 + .75, GZ + .26), .20, 32); d.valec('zelená', (GX0 + .72, GY0 + .58, GZ + .26), (GX0 + .72, GY0 + .72, GZ + .26), .215, 32); d.valec('zelená', (na_x + .3, GY0 + .62, GZ + .30), (na_x + .3, GY0 + .62, GZ + .52), .15, 28)
d.box('mahagon', GX0 + 2.65, GX0 + 3.85, GY0 + .42, GY0 + .76, GZ + .38, GZ + .45); d.box('mahagon', GX0 + 2.72, GX0 + 2.84, GY0 + .45, GY0 + .73, GZ, GZ + .38); d.box('mahagon', GX0 + 3.66, GX0 + 3.78, GY0 + .45, GY0 + .73, GZ, GZ + .38)
d.hotovo(.003)

# ---------------------------------------------------------------- hrablo na sníh, poličky u okna, krabice na regálech
d = Davka('Garáž drobnosti', KA); xh_ = XP + .16; yh_ = GY0 + 2.95
d.valec('černá', (xh_, yh_, .95), (xh_, yh_, 1.95), .015, 14); d.valec('černá', (xh_, yh_ - .07, 1.97), (xh_, yh_ + .07, 1.97), .013, 12)
for i in range(6):
    a, a2 = i * .22, (i + 1) * .22; d.tram('černá', (xh_ + .20 * math.sin(a), yh_ - .27, .70 + .24 * math.cos(a)), (xh_ + .20 * math.sin(a2), yh_ - .27, .70 + .24 * math.cos(a2)), .008, .008); d._pridej('černá', [(xh_ + .20 * math.sin(t), yh_ + s_, .70 + .24 * math.cos(t)) for t in (a, a2) for s_ in (-.27, .27)], [(0, 1, 3, 2)])
for z in (1.02, 1.30, 1.58, 1.86):                                                          # smrkové poličky mezi zídkou a oknem
    d.box('smrk ležatý', XP + .22, XP + .78, GY0 + .41, GY0 + .60, z, z + .022); d.box('černá', XP + .30, XP + .32, GY0 + .41, GY0 + .57, z - .10, z); d.box('černá', XP + .68, XP + .70, GY0 + .41, GY0 + .57, z - .10, z)
krab = np.random.default_rng(29); BAR = ('bílá nábytek', 'antracit', 'červená', 'smrk ležatý', 'kuchyň modrá', 'oranžová', 'krémová lesklá', 'zinek')
def na_polici(x0, x1, y0, y1, zs, vmax=.30):
    podel = 0 if x1 - x0 > y1 - y0 else 1
    for z in zs:
        t, k = (x0, x1) if podel == 0 else (y0, y1); t += .05
        while t < k - .15:
            w_, h_, q = krab.uniform(.09, .26), krab.uniform(.07, vmax), krab.uniform(.6, .9); w_ = min(w_, k - .05 - t)
            if krab.random() < .78:
                lo, hi = (y0, y1) if podel == 0 else (x0, x1); m_, p_ = (lo + hi) / 2, (hi - lo) * q / 2; mt = BAR[int(krab.integers(len(BAR)))]
                d.box(mt, *((t, t + w_, m_ - p_, m_ + p_) if podel == 0 else (m_ - p_, m_ + p_, t, t + w_)), z + .012, z + h_)
            t += w_ + krab.uniform(.02, .12)
zs_ = [z + GZ for z in (.10, .55, 1.0, 1.45)]
na_polici(GX1 - 1.38, GX1 - .48, GY1 - .84, GY1 - .44, zs_); na_polici(GX1 - 2.34, GX1 - 1.44, GY1 - .84, GY1 - .44, zs_); na_polici(GX0 + 1.47, GX0 + 2.33, GY1 - .83, GY1 - .44, zs_); na_polici(XP + .16, XP + .54, GY1 - 1.33, GY1 - .44, zs_)
d.hotovo(.004)
