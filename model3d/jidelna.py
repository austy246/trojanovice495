"""Zařízení jídelny a další věci, které ukázala až videoprohlídka (public/video/prohlidka.mp4). Spouští ho pokoje.py."""
material('třešňová dýha', drsnost=.34, tex=drevo((.36, .070, .016), (.21, .034, .008), 1., 2., suku=0, leto=6, kresba=.45), metru=(1., 2.), drsna=.3)
material('buk mořený', drsnost=.36, tex=drevo((.62, .235, .050), (.42, .135, .024), 1., 2., suku=0, leto=6, kresba=.35), metru=(1., 2.), drsna=.3)
material('ořech tmavý', drsnost=.36, tex=drevo((.075, .026, .017), (.030, .010, .008), 1., 2., suku=0, leto=8, kresba=.45), metru=(1., 2.), drsna=.3)
for j_, k_ in (('sedák okrový', (.42, .20, .035)), ('sedák vínový', (.20, .006, .020)), ('sedák olivový', (.40, .36, .055)), ('sedák lososový', (.50, .17, .095)), ('sedák bílý', (.72, .71, .68)), ('sedák černý', (.010, .011, .016)), ('kožešina', (.10, .115, .14)), ('prostírání', (.115, .105, .10))):
    material(j_, drsnost=.95, tex=tkanina(k_, n=512, nitek=90, melir=.2), metru=.4)
material('sklo dvířek', (.24, .27, .28), .16)

# --- stůl na centrální noze, prostírání
JX, JY, JL, JW = 12.92, -8.41, 2.05, .92         # uprostřed volné plochy a se zasunutými židlemi, aby se dal stůl v prohlídce obejít
d = Davka('Jídelní stůl', KV); b = lambda *r: d.box(*r, M=Matrix.Translation((JX, JY, 0)))
b('třešňová dýha', -JL / 2, -.34, -JW / 2, JW / 2, .70, .765); b('třešňová dýha', .34, JL / 2, -JW / 2, JW / 2, .70, .765); b('třešňová dýha', -.338, .338, -JW / 2 + .001, JW / 2 - .001, .702, .764)
b('třešňová dýha', -.42, -.36, -.26, .26, .03, .70); b('třešňová dýha', .36, .42, -.26, .26, .03, .70); b('nerez', -.36, .36, -.05, .05, .60, .68); b('nerez', -.62, .62, -.25, .25, 0, .028)
d.hotovo(.003)
d = Davka('Prostírání', KV)
for i in range(3):
    for zn in (-1, 1):
        d.box('prostírání', JX - .62 + i * .62 - .21, JX - .62 + i * .62 + .21, JY + zn * .30 - .14, JY + zn * .30 + .14, .766, .769)
for zn in (-1, 1):
    d.box('prostírání', JX + zn * .86 - .13, JX + zn * .86 + .13, JY - .20, JY + .20, .7695, .7725)
d.hotovo()


def bistro(jm, x, y, u, mat, sedak):
    """Bistro židle: prohnutá zadní nohy, široká vykrojená lišta a zkřížené opěradlo; sedí se čelem k místní +x."""
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(u), 4, 'Z'); d = Davka(jm, KV); v = lambda *p: M @ Vector(p)
    zz = np.linspace(0, .86, 14); xo = lambda z: -.20 - .055 * (z / .86) ** 2 - .075 * max(0, 1 - z / .45) ** 1.6
    for s_ in (-1, 1):
        for z0_, z1_ in zip(zz, zz[1:]):
            d.tram(mat, v(xo(z0_), s_ * .165, z0_), v(xo(z1_), s_ * .165, z1_ + .003), .034, .036)
        d.tram(mat, v(.185, s_ * .175, 0), v(.165, s_ * .165, .43), .032, .032)
        kr = [v(xo(z), s_ * (.150 - .125 * math.sin(math.pi * (z - .47) / .36)), z) for z in np.linspace(.47, .83, 11)]   # dva oblouky opěradla se uprostřed dotýkají
        trubka(jm + f' oblouk {s_}', kr, .0125, mat, KV)
        d.tram(mat, v(.17, s_ * .165, .25), v(xo(.25), s_ * .165, .25), .016, .026)
    d.tram(mat, v(.17, -.165, .22), v(.17, .165, .22), .016, .026)
    n = 14; L_ = []                                                                          # horní lišta prohnutá dozadu
    for i in range(n + 1):
        t = 2 * i / n - 1; y_ = t * .215; x_ = xo(.86) - .028 * (1 - t * t); z0_ = .815 + .030 * (1 - t * t) - .012 * abs(t) ** 4
        L_ += [v(x_ + .011, y_, z0_), v(x_ - .011, y_, z0_), v(x_ - .013, y_, .915 + .006 * t * t), v(x_ + .009, y_, .915 + .006 * t * t)]
    d._pridej(mat, L_, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n) for j in range(4)] + [(0, 3, 2, 1), (4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)])
    d.box(mat, -.205, .195, -.195, .195, .415, .450, M=M); d.hotovo(.005)
    d = Davka(jm + ' sedák', KV); d.box(sedak, -.195, .200, -.200, .200, .440, .492, M=M); mekke(d, .022)


BU, OR, MA_ = 'buk mořený', 'ořech tmavý', 'třešňová dýha'
for i, (dx, m1, s1, m2, s2) in enumerate(((-.64, OR, 'sedák okrový', OR, 'sedák olivový'), (0, BU, 'sedák vínový', BU, 'sedák lososový'), (.64, OR, 'sedák vínový', BU, 'sedák bílý'))):
    bistro(f'Židle jídelna S{i + 1}', JX + dx, JY + .46, -90 + (4, -3, 2)[i], m1, s1); bistro(f'Židle jídelna J{i + 1}', JX + dx, JY - .46, 90 + (-3, 2, -2)[i], m2, s2)
bistro('Židle jídelna Z', JX - .90, JY + .02, -4, BU, 'sedák černý'); bistro('Židle jídelna V', JX + .90, JY, 180, 'bílá nábytek', 'sedák bílý')

# --- lustr se sedmi zvonky
d = Davka('Lustr jídelna', KV); zl = 1.72
d.box('nerez', JX - .19, JX + .19, JY - .03, JY + .03, SV - .035, SV); d.box('nerez', JX - .52, JX + .52, JY - .014, JY + .014, zl, zl + .022)
for s_ in (-1, 1):
    d.valec('nerez', (JX + s_ * .12, JY, zl + .02), (JX + s_ * .12, JY, SV - .03), .003, 8)
for i in range(7):
    x = JX - .48 + i * .16
    for z0_, z1_, r0_, r1_ in ((0, .022, .016, .030), (.022, .055, .030, .043), (.055, .095, .043, .050)):
        d.valec('světlo', (x, JY, zl - z0_), (x, JY, zl - z1_), r0_, 24, r1_)
d.hotovo(); svetlo('Lustr jídelna', (JX, JY, zl - .16), 45, .25, (1, .84, .66))

# --- komoda a závěsná skříňka na zdi vedle krbu
def dvirka(x0, x1, y, z0, z1):
    d.box('sklo dvířek', x0 + .018, x1 - .018, y - .014, y, z0 + .018, z1 - .018)
    for e in ((x0, x1, z0, z0 + .02), (x0, x1, z1 - .02, z1), (x0, x0 + .02, z0, z1), (x1 - .02, x1, z0, z1)):
        d.box('nerez', e[0], e[1], y - .020, y, e[2], e[3])


d = Davka('Komoda jídelna', KV); kx0, kx1, kyz, kyl = 11.10, 12.62, -6.49, -6.90
d.box(MA_, kx0, kx1, kyl, kyz, .15, 1.0); d.box(MA_, kx0 - .01, kx1 + .01, kyl - .03, kyz, 1.0, 1.025)
dvirka(kx0 + .004, kx0 + .55, kyl, .155, .995); dvirka(kx1 - .55, kx1 - .004, kyl, .155, .995)
for i in range(4):
    z0_ = .155 + i * .2105; d.box(MA_, kx0 + .554, kx1 - .554, kyl - .020, kyl, z0_, z0_ + .206); d.box('buk mořený', (kx0 + kx1) / 2 - .08, (kx0 + kx1) / 2 + .08, kyl - .048, kyl - .036, z0_ + .13, z0_ + .142)
    for s_ in (-1, 1):
        d.box('buk mořený', (kx0 + kx1) / 2 + s_ * .07 - .005, (kx0 + kx1) / 2 + s_ * .07 + .005, kyl - .04, kyl - .02, z0_ + .13, z0_ + .142)
for x in (kx0 + .28, kx1 - .28):
    d.box('buk mořený', x - .08, x + .08, kyl - .048, kyl - .036, .90, .912)
for x in (kx0 + .05, kx1 - .09):
    for y in (kyl + .02, kyz - .06):
        d.box('nerez', x, x + .04, y, y + .04, 0, .15)
d.box(MA_, kx0, kx1 + .02, -6.82, kyz, 1.60, 2.02); dvirka(kx0 + .004, kx1 + .016, -6.82, 1.605, 2.015); d.box('buk mořený', 11.78, 11.98, -6.868, -6.856, 1.67, 1.682)
d.hotovo(.002)
d = Davka('Taška u krbu', KV); d.box('kůra', kx0 - .28, kx0 - .06, -6.86, -6.62, 0, .34); d.hotovo(.02)

# --- východní zeď: Kavárna v noci, vypínače, záclona; jižní zeď: Poslední večeře, nástěnné světlo
platno('kavárna', R(14.80, -7.02, 1.56, 90), .42, .58)
sito('Záclona jídelna východ', ((14.68, -7.45), (14.68, -9.05)), .72, 2.60, 'voál řídký', KV)
d = Davka('Jídelna drobnosti', KV)
krabicka(R(14.80, -6.72, 0, 90), 2, 1.10, 'nerez'); krabicka(R(9.12, -9.87, 0, 0), 2, 1.12, 'nerez')
d.box('černá', 9.18, 9.24, -9.87, -9.80, 2.02, 2.12); d.valec('nerez', (9.21, -9.79, 2.10), (9.21, -9.75, 1.98), .032, 20); d.valec('světlo', (9.21, -9.75, 1.98), (9.21, -9.749, 1.977), .028, 20)
d.hotovo(.002); svetlo('Nástěnné jídelna', (9.21, -9.70, 1.92), 16, .04, (1, .9, .78))


# --- dvě houpací křesla z ohýbaného dřeva a stolek pod obrazem
def poang(jm, x, y, u):
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(u), 4, 'Z'); d = Davka(jm, KV)
    boc = [(-.36, .02), (.30, .02), (.37, .035), (.40, .08), (.395, .20), (.375, .46), (.36, .515), (.31, .54), (.0, .515), (-.30, .47)]
    for s_ in (-1, 1):
        for a, c in zip(boc, boc[1:]):
            q = (Vector((c[0] - a[0], 0, c[1] - a[1]))).normalized() * .006; d.tram('buk', M @ (Vector((a[0], s_ * .30, a[1])) - q), M @ (Vector((c[0], s_ * .30, c[1])) + q), .058, .024)
    d.box('buk', .33, .355, -.28, .28, .29, .35, M=M); d.box('buk', -.24, -.215, -.28, .28, .30, .36, M=M); d.box('buk', -.36, -.33, -.28, .28, .008, .032, M=M)
    pr = [(.38, .385), (.20, .375), (.0, .335), (-.15, .325), (-.22, .37), (-.27, .50), (-.36, .74), (-.43, .93), (-.45, .98)]; n = 36
    t = np.linspace(0, len(pr) - 1, n); X_, Z_ = np.interp(t, range(len(pr)), [p[0] for p in pr]), np.interp(t, range(len(pr)), [p[1] for p in pr])
    for _ in range(3):
        X_[1:-1] = (X_[:-2] + 2 * X_[1:-1] + X_[2:]) / 4; Z_[1:-1] = (Z_[:-2] + 2 * Z_[1:-1] + Z_[2:]) / 4
    V, k = [], 10
    for i in range(n):
        a, c = max(0, i - 1), min(n - 1, i + 1); tg = Vector((X_[c] - X_[a], 0, Z_[c] - Z_[a])).normalized(); no = Vector((-tg.z, 0, tg.x)); no = no if no.z > 0 or no.x > 0 else -no
        tl = .030 + (.030 if i > n * .80 else 0) * math.sin(math.pi * min(1, max(0, (i / n - .80) / .2)))
        for j in range(k + 1):
            y_ = (2 * j / k - 1); V.append(M @ (Vector((X_[i], y_ * .265, Z_[i])) + no * tl * (1 - abs(y_) ** 5) ** .5))
        for j in range(k, -1, -1):
            V.append(M @ (Vector((X_[i], (2 * j / k - 1) * .265, Z_[i])) - no * .008))
    m = 2 * (k + 1); d._pridej('látka krémová', V, [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)] + [tuple(range(m)), tuple(range((n - 1) * m, n * m))[::-1]], (n - 1) * m)
    for o in d.hotovo(.004):
        srovnej_normaly(o)


poang('Křeslo pod obrazem 1', 9.50, -9.28, 84); poang('Křeslo pod obrazem 2', 10.80, -9.33, 90)
d = Davka('Stolek pod obrazem', KV); b = lambda *r: d.box('světlé dřevo', *r, M=Matrix.Translation((10.16, -9.14, 0)))
b(-.275, .275, -.45, .45, .40, .45); b(-.25, .25, -.42, .42, .17, .19)
for sx in (-1, 1):
    for sy in (-1, 1):
        b(sx * .275, sx * .225, sy * .45, sy * .40, 0, .40)
d.hotovo(.002)

# --- galerie: druhé křeslo, obývák: čtyři chlupaté polštáře na kratším křídle pohovky
kozene('Křeslo galerie 2', 6.28, -2.95, 12, 1)
sr = np.random.default_rng(17)
for i in range(4):
    c = Vector((4.02 + i * .37, -11.60 - .02 * (i % 2), .66)); Mp = Matrix.Translation(c) @ Matrix.Rotation(math.radians(sr.uniform(-9, 9)), 4, 'Z') @ Matrix.Rotation(math.radians(20), 4, 'X')
    n = 7000; p = sr.normal(size=(n, 3)); p /= np.linalg.norm(p, axis=1)[:, None]; e_ = np.sign(p) * np.abs(p) ** .55 * [.19, .075, .19]; tu = p * .5 + sr.normal(size=(n, 3)) * .55; tu /= np.linalg.norm(tu, axis=1)[:, None]
    bo = np.cross(tu, p); bo /= np.linalg.norm(bo, axis=1)[:, None] + 1e-6; V = np.stack([e_ - bo * .0016, e_ + bo * .0016, e_ + tu * .034 + p * .006], 1).reshape(-1, 3)
    d = Davka(f'Polštář chlupatý {i + 1}', KV); d._pridej('kožešina', [Mp @ Vector(q) for q in V], [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(n)]); koule(d, 'kožešina', (0, 0, 0), .001); d.hotovo()
    d = Davka(f'Polštář jádro {i + 1}', KV); d.box('kožešina', -.17, .17, -.07, .07, -.17, .17, M=Mp); mekke(d, .06)
