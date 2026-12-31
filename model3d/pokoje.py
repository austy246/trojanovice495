# Zbylé místnosti podle fotek 7, 14 až 26 a 32. Běží uvnitř vybaveni.py; polohy nábytku jsou spočítané z rohů místností na fotkách.
def sito(jm, body, z0, z1, mat, kol, hl=.03, vlna=.085):
    """Zvlněná záclona mezi dvěma body."""
    (ax, ay), (bx_, by_) = body
    u = Vector((bx_ - ax, by_ - ay)); w_ = u.length; u.normalize(); n = max(8, int(w_ / .015))
    V = [(ax + u.x * w_ * i / n - u.y * hl * math.sin(i * w_ / n / vlna * 6.283 + .8 * math.sin(i * .11)), ay + u.y * w_ * i / n + u.x * hl * math.sin(i * w_ / n / vlna * 6.283 + .8 * math.sin(i * .11)), z) for z in (z0, z1) for i in range(n + 1)]
    o = objekt(jm, V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], mat, kol)
    for p in o.data.polygons:
        p.use_smooth = True


def regal(d, x0_, x1_, y0_, y1_, zs, police, stojna='zinek', v=None):
    """Kovový regál: čtyři úhelníkové stojny, police s ohnutým lemem."""
    x0_, x1_ = sorted((x0_, x1_)); y0_, y1_ = sorted((y0_, y1_)); v = v or zs[-1] + .05
    for x, sx in ((x0_, 1), (x1_, -1)):
        for y, sy in ((y0_, 1), (y1_, -1)):
            d.box(stojna, x, x + sx * .036, y, y + sy * .002, z0r, z0r + v); d.box(stojna, x, x + sx * .002, y, y + sy * .036, z0r, z0r + v)
    for z in zs:
        z += z0r
        d.box(police, x0_ + .004, x1_ - .004, y0_ + .004, y1_ - .004, z, z + .010)
        for e in ((x0_ + .002, x1_ - .002, y0_ + .002, y0_ + .006), (x0_ + .002, x1_ - .002, y1_ - .006, y1_ - .002), (x0_ + .002, x0_ + .006, y0_, y1_), (x1_ - .006, x1_ - .002, y0_, y1_)):
            d.box(stojna, *e, z - .035, z + .012)


def koule(d, mat, c, r, kz=1., M=None):
    ms = bmesh.new(); bmesh.ops.create_uvsphere(ms, u_segments=24, v_segments=12, radius=1); M = M or Matrix()
    d._pridej(mat, [M @ Vector((c[0] + v.co.x * r, c[1] + v.co.y * r, c[2] + v.co.z * r * kz)) for v in ms.verts], [tuple(v.index for v in f.verts) for f in ms.faces], 9999); ms.free()


def hacek(M, z=1.65, mt='nerez'):
    d.box(mt, -.02, .02, 0, .012, z - .03, z + .03, M=M); d.box(mt, -.006, .006, .012, .055, z - .02, z - .008, M=M); d.box(mt, -.02, .02, .05, .058, z - .025, z + .012, M=M)


def bod(x, y, z=SV, w=20):
    d.valec('nerez', (x, y, z - .004), (x, y, z + .001), .042, 20); d.valec('světlo', (x, y, z - .006), (x, y, z - .003), .030, 20)
    svetlo(f'Bod {x:.2f} {y:.2f}', (x, y, z - .10), w, .04)


z0r = 0
# ---------------------------------------------------------------- 1.01 zádveří a 1.02 vstupní hala
d = Davka('Vstup drobnosti', KV)
krabicka(R(5.53, -3.05, 0, -90), 1, 1.12); krabicka(R(5.53, -2.95, 0, -90), 1, .30)
d.box('bílá lesklá', 5.53, 5.60, -3.10, -3.02, 2.22, 2.36)                                  # čidlo
krabicka(R(9.62, -5.13, 0, 180), 1, 1.10, 'bílá nábytek'); krabicka(R(5.53, -5.02, 0, -90), 1, 1.12)
d.hotovo(.001)
d, b, M = polozka(KV, 'Komoda hala', 5.535, -5.56, 0, 0)                                   # líc míří na +x
b('ořech', 0, .38, -.54, .54, .92, .95); b('ořech', 0, .38, -.54, -.515, .02, .92); b('ořech', 0, .38, .515, .54, .02, .92); b('ořech', 0, .36, -.515, .515, .04, .92)
for s_ in (-1, 1):
    b('ořech', .36, .378, s_ * .003, s_ * .513, .74, .915); b('ořech', .36, .378, s_ * .003, s_ * .513, .045, .68)
b('černá', .355, .366, -.513, .513, .68, .74)
b('černá', .12, .20, -.42, -.34, .95, 1.06); d.valec('mosaz', M @ Vector((.16, -.38, 1.06)), M @ Vector((.16, -.38, 1.08)), .03, 16); koule(d, 'černá', (.2, .36, .98), .085, .8, M); b('bílá nábytek', .14, .24, -.06, .08, .95, .98)
d.hotovo(.003)
platno('moře 3', R(5.53, -5.60, 1.66, -90), .58, .41, True)
platno('moře 2', R(10.36, -5.13, 1.80, 180), .50, .66, True); platno('moře 1', R(9.66, -5.13, 1.72, 180), .36, .50, True)
d = Davka('Kryt posuvných dveří', KV)
d.box('dveře dřevo', 5.60, 7.95, -6.26, -6.13, 2.10, 2.13); d.box('dveře dřevo', 5.60, 7.95, -6.145, -6.125, 2.02, 2.28); d.box('dveře dřevo', 5.60, 7.95, -6.26, -6.125, 2.28, 2.30); d.box('dveře dřevo', 5.60, 5.62, -6.26, -6.125, 2.02, 2.30); d.box('dveře dřevo', 7.93, 7.95, -6.26, -6.125, 2.02, 2.30)
d.hotovo(.003)

# ---------------------------------------------------------------- jídelna: záclona a Poslední večeře (viditelná z galerie)
sito('Záclona jídelna', ((11.35, -9.74), (13.95, -9.74)), .30, 2.56, 'voál', KV)
platno('večeře', R(10.20, -9.87, 1.84, 0), 1.40, .72)

# ---------------------------------------------------------------- 1.06 spíž
d = Davka('Regály spíž', KV)
sx0, sx1, sy0, sy1 = 15.53, 17.86, -.52, -3.08
regal(d, sx0 + .02, sx0 + .47, sy0 - .45, sy0 - 1.34, (.10, .55, .98, 1.42, 1.86), 'smrk deska', 'nerez')
regal(d, sx0 + .02, sx0 + .47, sy0 - 1.36, sy1 + .06, (.14, .62, 1.10, 1.62, 2.16), 'smrk deska', 'nerez')
regal(d, sx0 + .50, sx0 + 1.10, sy0 - .02, sy0 - .42, (.10, .52, .93, 1.36, 1.84), 'plech tmavý', 'nerez'); regal(d, sx0 + 1.12, sx1 - .48, sy0 - .02, sy0 - .42, (.10, .52, .93, 1.27, 1.84), 'plech tmavý', 'nerez')
regal(d, sx1 - .46, sx1 - .02, sy0 - .02, sy0 - 1.20, (.10, .55, .95, 1.42, 1.86), 'plech tmavý', 'nerez'); regal(d, sx1 - .46, sx1 - .02, sy0 - 1.22, sy1 + .06, (.10, .55, .95, 1.50, 2.10), 'plech tmavý', 'nerez')
d.hotovo()
d = Davka('Potrubí spíž', KV)
d.valec('oranžová', (16.62, sy0, 2.42), (16.50, sy0 - 1.35, 2.56), .055, 20); d.valec('žlutá', (16.62, sy0, 2.42), (16.61, sy0 - .05, 2.425), .068, 20); d.valec('oranžová', (16.50, sy0 - 1.35, 2.52), (16.50, sy0 - 1.35, SV), .055, 20)
d.box('bílá nábytek', 16.12, 16.28, sy0, sy0 - .008, 2.34, 2.50); d.valec('nerez tmavá', (16.20, sy0 - .008, 2.42), (16.20, sy0 - .014, 2.42), .055, 20)
d.hotovo()

# ---------------------------------------------------------------- 1.13 technické zázemí (fotka 21)
d = Davka('Technika', KV)
tx, ty = 3.81, -.52
ax, ay = tx + .36, -2.86
d.valec('bílá lesklá', (ax, ay, .04), (ax, ay, 1.36), .325, 48); d.valec('černá', (ax, ay, 0), (ax, ay, .05), .30, 32); d.valec('černá', (ax, ay, 1.36), (ax, ay, 1.46), .335, 48); d.valec('černá', (ax, ay, 1.46), (ax, ay, 1.52), .335, 48, .27)
Mp = Matrix.Translation((ax, ay, 0)) @ Matrix.Rotation(math.radians(20), 4, 'Z')
d.box('černá', .30, .345, -.075, .075, 1.02, 1.40, M=Mp); d.valec('červená', Mp @ Vector((.345, 0, 1.10)), Mp @ Vector((.355, 0, 1.10)), .022, 16)
for i in range(3):
    d.box('bílá lesklá', .345, .347, -.05, .05, 1.24 + i * .03, 1.25 + i * .03, M=Mp)
d.box('bílá lesklá', tx + .03, tx + .55, -1.62, -2.22, .04, 1.34); d.box('nerez', tx + .55, tx + .57, -1.62, -1.76, .04, 1.34); d.box('zelená', tx + .20, tx + .32, -1.62, -1.60, 1.24, 1.30)
d.valec('červená', (tx + .26, -1.12, 1.66), (tx + .26, -1.12, 1.94), .15, 32); koule(d, 'červená', (tx + .26, -1.12, 1.94), .15, .5); koule(d, 'červená', (tx + .26, -1.12, 1.66), .15, .5); d.valec('zinek', (tx + .26, -1.12, 2.0), (tx + .26, -1.12, 2.14), .012, 10)
d.valec('bílá nábytek', (tx + .08, -.60, 0), (tx + .08, -.60, 2.7), .05, 16)
d.box('bílá nábytek', tx + .42, tx + .56, ty, ty - .01, 2.10, 2.24); d.valec('nerez tmavá', (tx + .49, ty - .01, 2.17), (tx + .49, ty - .016, 2.17), .05, 20)
d.valec('oranžová', (tx + .92, ty, 2.24), (tx + .84, ty - 1.0, 2.55), .06, 20); d.valec('oranžová', (tx + .84, ty - 1.0, 2.50), (tx + .84, ty - 1.0, SV), .06, 20)
for y0_, y1_, z0_, z1_ in ((-.72, -1.16, 1.42, 2.22), (-.66, -.98, .82, 1.22)):                 # rozvaděče u dveří
    d.box('bílá lesklá', 5.31, 5.27, y0_, y1_, z0_, z1_); d.box('kouřové sklo', 5.27, 5.265, y0_ - .06, y1_ + .06, z0_ + .08, z1_ - .08)
d.box('bílá nábytek', 5.05, 5.17, ty, ty - .07, 1.45, 1.68)
for x in (4.42, 4.68, 4.80):
    krabicka(R(x, ty, 0, 180), 1, 1.10)
d.valec('zinek', (5.12, ty - .10, 0), (5.08, ty - .03, 1.35), .012, 10)
d.hotovo(.004)
IZ = 'izolace'
tr_ = [((ax - .16, ay - .12, 1.5), (ax - .16, ay - .12, 1.72), (ax - .16, -2.2, 1.72), (ax - .16, -1.0, 1.70)),
       ((ax + .05, ay - .10, 1.5), (ax + .05, ay - .10, 1.86), (ax + .05, -2.3, 1.86), (ax + .05, -2.3, 1.62), (ax + .05, -1.3, 1.62)),
       ((tx + .05, -3.50, .02), (tx + .05, -3.50, 1.74), (tx + .10, -3.0, 1.74), (tx + .10, -1.0, 1.74)),
       ((tx + .16, -3.52, .3), (tx + .16, -3.52, 1.05), (ax - .1, -3.17, 1.05)),
       ((tx + .35, -1.95, 1.34), (tx + .35, -1.95, 1.55), (tx + .35, -1.70, 1.55), (tx + .35, -1.55, 1.45), (tx + .35, -1.55, .9))]
for i, body in enumerate(tr_):
    trubka(f'Izolované potrubí {i + 1}', [Vector(p) for p in body], .036, IZ, KV)
d = Davka('Armatury', KV)
for x, y, z in ((ax - .16, -2.6, 1.76), (ax + .05, -2.55, 1.90), (tx + .12, -2.3, 1.78)):
    d.valec('mosaz', (x, y, z - .05), (x, y, z + .06), .022, 12); d.valec('červená', (x, y, z + .06), (x, y, z + .075), .035, 14)
d.hotovo(.002)

# ---------------------------------------------------------------- vestavěné skříně podle dat
d = Davka('Vestavěné skříně', KV)
for i, s_ in enumerate(DATA['prizemi']['skrine']):
    (a0, b0), (a1, b1) = Pg(s_['x'], s_['y']), Pg(s_['x'] + s_['sirka'], s_['y'] + s_['vyska'])
    vych = i == 0
    xf = a1 if vych else a0
    d.box('bílá nábytek', a0 + (0 if vych else .04), a1 - (.04 if vych else 0), b0 - .005, b1 + .005, 0, 2.62)
    m_ = (b0 + b1) / 2; lem = 'nerez' if i == 2 else 'černá'
    # zádveří: kouřové sklo blíž vstupu a zrcadlo; šatna: vlevo dřevo, vpravo dřevo a blíž ložnici zrcadlo
    for y2, y3, mt, o_ in ((b0, m_, ('mahagon', 'mahagon', 'kouřové sklo')[i], 0), (m_, b1, ('mahagon', 'zrcadlo', 'zrcadlo')[i], .012)):
        d.box(mt, xf, xf + (-.028 + o_ if vych else .028 - o_), y2 - .02, y3 + .02, .05, 2.57)
        for y4 in (y2, y3 + .028):
            d.box(lem, xf - .006, xf + .006, y4, y4 - .028, .03, 2.60)
    d.box(lem, xf - .02, xf + .012, b0, b1, 0, .03); d.box(lem, xf - .02, xf + .012, b0, b1, 2.59, 2.63)
d.hotovo()

# ---------------------------------------------------------------- 1.10 šatna
d = Davka('Šatna drobnosti', KV)
hacek(R(1.35, -3.88, 0, 180)); hacek(R(2.72, -3.88, 0, 180)); krabicka(R(2.62, -3.88, 0, 180), 1, 1.05, 'oranžová')
d.hotovo(.001)

# ---------------------------------------------------------------- 1.09 ložnice (fotka 17)
postel(KV, 'Postel ložnice', 2.42, -9.80, 0, 90, 1.86, 2.10, 'wenge', celo=.42, v=.40)
d = Davka('Ložnice nábytek', KV)
Mk = Matrix.Translation((0, -9.76, .40)) @ Matrix.Rotation(math.radians(10), 4, 'X')
for x0_, x1_ in ((1.44, 2.41), (2.43, 3.40)):                                               # dvoudílné skloněné čelo
    d.box('wenge', x0_, x1_, -.02, .02, 0, .50, M=Mk)
for s_, xa in ((1, 3.44), (-1, 1.40)):                                                    # noční stolky se skleněnými zády
    xb = xa + s_ * .88
    d.box('wenge', xa, xb, -9.865, -9.40, .06, .11); d.box('wenge', xa, xa + s_ * .03, -9.865, -9.40, .11, .38); d.box('wenge', xb, xb - s_ * .03, -9.865, -9.44, .11, .38)
    d.box('wenge', xa, xb, -9.865, -9.40, .36, .385); d.box('krémová lesklá', xa + s_ * .035, xb - s_ * .035, -9.41, -9.395, .12, .355); d.box('nerez', (xa + xb) / 2 - .06, (xa + xb) / 2 + .06, -9.395, -9.38, .25, .262)
    d.box('sklo deska', xa + s_ * .02, xb - s_ * .02, -9.865, -9.85, .385, .86); d.box('wenge', xa, xa + s_ * .03, -9.87, -9.84, .385, .88); d.box('wenge', xb, xb - s_ * .03, -9.87, -9.84, .385, .88); d.box('wenge', xa, xb, -9.87, -9.84, .86, .88)
    d.box('wenge', xa + s_ * .14, xb - s_ * .14, -9.85, -9.62, .62, .64); d.box('wenge', xa + s_ * .14, xb - s_ * .14, -9.85, -9.62, .76, .775)
    for x in (xa + s_ * .14, xb - s_ * .155):
        d.box('wenge', x, x + s_ * .015, -9.85, -9.62, .62, .775)
d.box('wenge', .93, 1.48, -6.95, -6.50, 0, 1.15); d.box('černá', 1.203, 1.207, -6.951, -6.95, .03, 1.12)   # skříňka vedle dveří do šatny
d.hotovo(.004)
d = Davka('Ložnice drobnosti', KV)
for x in (1.62, 3.26):                                                                   # lampičky nad čelem
    d.valec('nerez', (x, -9.87, 1.02), (x + .02, -9.80, 1.48), .006, 10); koule(d, 'nerez', (x + .02, -9.80, 1.50), .035); d.valec('světlo', (x + .02, -9.80, 1.50), (x + .06, -9.74, 1.47), .018, 14, .04); svetlo(f'Lampička {x}', (x + .08, -9.68, 1.46), 9, .03)
xv, yv = .80, -9.48                                                                      # věšák v rohu u okna
d.valec('wenge', (xv, yv, .02), (xv, yv, 1.30), .022, 14); koule(d, 'wenge', (xv, yv, 1.32), .032)
for u in range(4):
    e_ = Vector((math.cos(u * 1.5708 + .4), math.sin(u * 1.5708 + .4), 0)); c_ = Vector((xv, yv, 0))
    d.tram('wenge', c_ + Vector((0, 0, .16)), c_ + e_ * .24 + Vector((0, 0, .015)), .025, .03); d.tram('wenge', c_ + Vector((0, 0, 1.12)), c_ + e_ * .19 + Vector((0, 0, 1.22)), .018, .02)
krabicka(R(4.55, -9.87, 0, 0), 1, .82); krabicka(R(3.05, -6.49, 0, 180), 1, 1.12); d.valec('bílá lesklá', (.44, -6.72, 2.3), (.46, -6.72, 2.3), .03, 16)
d.hotovo(.001)
d = Davka('Ložnice podhled', KV)                                                         # snížený strop s nepřímým světlem po obvodu
d.box('omítka podhled', .96, 4.80, -9.38, -6.98, 2.50, 2.53)
for e in ((.96, 4.80, -9.38, -9.33), (.96, 4.80, -7.03, -6.98), (.96, 1.01, -9.38, -6.98), (4.75, 4.80, -9.38, -6.98)):
    d.box('omítka podhled', *e, 2.44, 2.60)
d.box('omítka podhled', 1.4, 4.4, -9.0, -7.4, 2.53, SV)
d.hotovo(.01)
for jm, x, y, sx, sy in (('J', 2.9, -9.15, 3.6, .1), ('S', 2.9, -7.2, 3.6, .1), ('Z', 1.2, -8.2, .1, 2.2), ('V', 4.6, -8.2, .1, 2.2)):
    li = bpy.data.lights.new('Ložnice rampa ' + jm, 'AREA'); li.shape = 'RECTANGLE'; li.size, li.size_y, li.energy, li.color = sx, sy, 16, (1, .95, .88)
    o = bpy.data.objects.new('Ložnice rampa ' + jm, li); o.location = (x, y, 2.56); o.rotation_euler = (math.pi, 0, 0); KL.objects.link(o); o.visible_camera = False
sito('Záclona ložnice', ((.62, -9.05), (.62, -6.95)), 1.02, 2.62, 'voál řídký', KV, .02, .07)

# ---------------------------------------------------------------- 1.07 pokoj (fotka 15)
postel(KV, 'Postel pokoj', 15.28, -2.56, 0, 180, .98, 2.05, 'třešeň', celo=.40, v=.42)
d, b, M = polozka(KV, 'Čelo postele pokoj', 15.28, -2.56, 0, 180)
for y in (-.49, .42):
    b('třešeň', -.005, .055, y, y + .07, 0, .78)
b('třešeň', .005, .04, -.42, .42, .68, .80); b('třešeň', .005, .035, -.42, .42, .56, .62); b('třešeň', .005, .035, -.42, .42, .36, .50); b('třešeň', .005, .035, -.06, .06, .5, .7)
d.hotovo(.012)
d, b, M = polozka(KV, 'Noční stolek pokoj', 15.30, -1.76, 0, 180)
b('třešeň', 0, .42, -.24, .24, .46, .49); b('třešeň', .01, .40, -.22, -.195, 0, .46); b('třešeň', .01, .40, .195, .22, 0, .46); b('třešeň', .01, .38, -.195, .195, .10, .30); b('třešeň', .38, .397, -.19, .19, .11, .29); b('nerez', .397, .412, -.05, .05, .20, .212)
d.valec('nerez', M @ Vector((.2, 0, .49)), M @ Vector((.2, 0, .50)), .06, 20); d.valec('nerez', M @ Vector((.2, 0, .50)), M @ Vector((.2, 0, .66)), .008, 10); d.valec('látka šedá tmavá', M @ Vector((.2, 0, .66)), M @ Vector((.2, 0, .84)), .105, 32)
d.hotovo(.004)
platno('strom života', R(14.55, -3.08, 1.76, 0), .70, .47)
d = Davka('Pokoj drobnosti', KV)
Md, wd = ram((12.45, -4.34), (13.70, -3.08))
Mh = Md @ Matrix.Translation((wd / 2, 0, 0))
for x, z in ((0, 1.86), (.10, 1.55), (-.10, 1.55)):
    hacek(Mh @ Matrix.Translation((x, 0, 0)), z)
krabicka(R(12.45, -4.62, 0, 90), 1, 1.12); krabicka(R(12.45, -4.62, 0, 90), 1, .30)
xl, yl = 14.05, -2.10                                                                    # látkové stínidlo
d.valec('nerez', (xl, yl, 2.40), (xl, yl, SV), .003, 6); d._pridej('stínidlo', [(xl + .235 * math.cos(u * math.pi / 24), yl + .235 * math.sin(u * math.pi / 24), z) for z in (2.08, 2.40) for u in range(48)], [(i, (i + 1) % 48, 48 + (i + 1) % 48, 48 + i) for i in range(48)])
d.valec('světlo', (xl, yl, 2.12), (xl, yl, 2.125), .20, 32); svetlo('Pokoj lampa', (xl, yl, 2.02), 45, .12); svetlo('Pokoj lampa nahoru', (xl, yl, 2.45), 14, .12)
d.hotovo(.001)

# ---------------------------------------------------------------- 1.08 pracovna (fotka 16)
d = Davka('Pracovna', KV)
W = 'wenge'; kx0, kx1, ky0, ky1 = 8.335, 8.69, -.62, -2.92
for i in range(6):
    y = ky0 + (ky1 - ky0) * i / 5
    d.box(W, kx0, kx1, y - .011, y + .011, 0, 2.36)
for z in (.05, .43, .81, 1.19, 1.57, 1.95, 2.34):
    d.box(W, kx0, kx1 - .005, ky0, ky1, z, z + .022)
d.box(W, kx0, kx0 + .006, ky0, ky1, .05, 2.34)
dx0, dx1, dy0, dy1 = 10.53, 11.20, -1.18, -2.84                                            # stůl
d.box(W, dx0, dx1, dy0, dy1, .725, .755); d.box(W, dx0 + .01, dx1, dy1, dy1 + .035, 0, .725); d.box(W, dx0 + .01, dx1, dy0, dy0 - .035, 0, .725); d.box(W, dx1 - .03, dx1 - .01, dy0, dy1, .35, .725)
d.box(W, dx0 + .06, dx1 - .05, dy0 - .05, dy0 - .47, .06, .60)
for i in range(4):
    d.box(W, dx0 + .045, dx0 + .06, dy0 - .052, dy0 - .468, .07 + i * .133, .195 + i * .133); d.box('černá', dx0 + .03, dx0 + .045, dy0 - .20, dy0 - .32, .155 + i * .133, .165 + i * .133)
sy2, sy3 = -1.32, -2.72                                                                  # police nad stolem
for z in (1.31, 1.69):
    d.box(W, 10.91, 11.21, sy2, sy3, z, z + .022)
d.box(W, 11.195, 11.21, sy2, sy3, 1.31, 1.71)
for i in range(4):
    y = sy2 + (sy3 - sy2) * i / 3; d.box(W, 10.91, 11.21, y - .011, y + .011, 1.31, 1.71)
d.hotovo(.002)


def thonet(jm, x, y, u, mat='wenge', sedak='látka šedá'):
    """Ohýbaná židle: kulatý sedák, oblouk opěradla s příčníkem."""
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(u), 4, 'Z'); v = lambda *p: M @ Vector(p)
    d = Davka(jm, KV)
    d.valec(mat, v(0, 0, .43), v(0, 0, .46), .205, 32); d.valec(sedak, v(0, 0, .46), v(0, 0, .475), .185, 32, .17)
    for sx, sy in ((1, 1), (1, -1)):
        d.valec(mat, v(sx * .14, sy * .14, .43), v(sx * .19, sy * .19, 0), .017, 12, .013)
    d.hotovo()
    for s_ in (-1, 1):
        trubka(jm + f' noha {s_}', [v(-.21, s_ * .19, 0), v(-.17, s_ * .165, .45), v(-.20, s_ * .17, .70), v(-.24, s_ * .13, .88), v(-.25, 0, .92)], .013, mat, KV)
        trubka(jm + f' kříž {s_}', [v(-.175, s_ * .155, .50), v(-.205, 0, .64), v(-.23, -s_ * .12, .80)], .009, mat, KV)
    d2 = Davka(jm + ' opěradlo', KV); d2.box(mat, -.238, -.222, -.15, .15, .78, .86, M=M); d2.hotovo(.006)


thonet('Židle pracovna', 10.38, -2.12, 10)
d = Davka('Pracovna drobnosti', KV)
xl, yl = 9.85, -2.62
d.valec('nerez', (xl, yl, 2.36), (xl, yl, SV), .004, 8); d.valec('bronz', (xl, yl, 2.28), (xl, yl, 2.33), .20, 40, .13); d.valec('bronz', (xl, yl, 2.24), (xl, yl, 2.28), .10, 32, .20); koule(d, 'světlo', (xl, yl, 2.23), .055)
svetlo('Pracovna lampa', (xl, yl, 2.12), 55, .10); svetlo('Pracovna lampa nahoru', (xl, yl, 2.42), 12, .10)
krabicka(R(8.95, -.52, 0, 180), 1, .28, 'oranžová'); krabicka(R(10.40, -.52, 0, 180), 2, .28, 'oranžová')
d.box('bílá nábytek', 8.60, 10.60, -.56, -.62, 2.60, 2.64)
d.hotovo(.001)
sito('Záclona pracovna', ((8.72, -.90), (10.45, -.90)), .82, 2.62, 'voál řídký', KV, .035, .10)
sito('Záclona pokoj', ((11.95, -.90), (14.45, -.90)), .82, 2.62, 'voál řídký', KV, .035, .10)

# --- radiátory pod okny
def radiator(d, x0_, x1_, y0_, y1_, z0_, z1_):
    """Deskové těleso s prolisy, mřížkou a termohlavicí."""
    podel_x = abs(x1_ - x0_) > abs(y1_ - y0_)
    d.box('bílá lesklá', x0_, x1_, y0_, y1_, z0_, z1_)
    d.box('bílá nábytek', x0_ + (.01 if podel_x else -.004), x1_ - (.01 if podel_x else -.004), y0_ + (.004 if podel_x else -.01), y1_ - (.004 if podel_x else -.01), z1_ - .012, z1_ + .004)
    c_ = (x1_ + .03, (y0_ + y1_) / 2, z1_ - .06) if podel_x else ((x0_ + x1_) / 2, y1_ - .03, z1_ - .06)
    d.valec('bílá lesklá', c_, (c_[0] + (.07 if podel_x else 0), c_[1] - (0 if podel_x else .07), c_[2]), .022, 16)


d = Davka('Radiátory', KV)
radiator(d, 1.80, 2.50, -.56, -.64, .24, .86)
for i, (x0_, x1_) in ((1, (9.10, 10.02)), (2, (12.4, 14.0))):
    radiator(d, x0_, x1_, -.56, -.64, .16, .74)
radiator(d, .47, .55, -7.35, -8.85, .20, .82)
d.hotovo(.008)


# ---------------------------------------------------------------- koupelny
def misa(d, x, y, u, z=0, prkenko=True):
    """Závěsné WC nebo bidet, počátek u zdi, líc míří na místní +x."""
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(u), 4, 'Z'); V, F = [], []
    ob = lambda k, zz, pos: [(pos + k * (.27 * (math.cos(t) + .12 * math.cos(2 * t))), k * .18 * math.sin(t), zz) for t in (6.2832 * i / 32 for i in range(32))]
    rezy = [ob(.45, .10, .20), ob(.78, .20, .23), ob(.95, .32, .26), ob(1, .39, .27), ob(1, .41, .27)]
    if not prkenko:
        rezy += [ob(.82, .41, .27), ob(.70, .33, .27), ob(.30, .28, .27)]
    for r_ in rezy:
        V += r_
    for j in range(len(rezy) - 1):
        F += [(j * 32 + i, j * 32 + (i + 1) % 32, j * 32 + 32 + (i + 1) % 32, j * 32 + 32 + i) for i in range(32)]
    F += [tuple(range(32))[::-1], tuple(range(len(V) - 32, len(V)))]
    d._pridej('keramika', [M @ Vector(v) for v in V], F, len(F) - 2); d.box('keramika', 0, .12, -.17, .17, .12, .40, M=M)
    if prkenko:
        for z0_, z1_, k in ((.412, .428, 1.02), (.430, .452, 1.0)):
            a_, b_ = ob(k, z0_, .27), ob(k * .985, z1_, .27); d._pridej('bílá lesklá', [M @ Vector(v) for v in a_ + b_], [(i, (i + 1) % 32, 32 + (i + 1) % 32, 32 + i) for i in range(32)] + [tuple(range(32))[::-1], tuple(range(32, 64))])
    else:
        d.box('nerez tmavá', .07, .11, -.02, .02, .41, .52, M=M); d.box('nerez tmavá', .10, .20, -.02, .02, .50, .52, M=M)


def baterie(d, M, mt='nerez tmavá'):
    """Hranatá stojánková baterie, výtok míří na místní +x."""
    d.box(mt, -.022, .022, -.022, .022, 0, .13, M=M); d.box(mt, 0, .13, -.018, .018, .10, .125, M=M); d.box(mt, -.03, .03, -.02, .02, .14, .152, M=M)


def umyvadlo(d, M, w, h, z, mat='keramika'):
    """Keramické nábytkové umyvadlo s vypouklou přední hranou; osa x od zdi."""
    n = 24; pr = lambda k, zz, odsk: [(odsk + (h + .10 * math.cos(math.pi * (i / n - .5)) - odsk) * k if 0 < i < n else odsk, (-w / 2 + w * i / n) * (k if 0 < i < n else 1), zz) for i in range(n + 1)]
    A_, B_ = pr(1, z, 0), pr(1, z + .035, 0); C_ = [(p[0] * .7, p[1] * .7, z - .11) for p in A_]
    V = [M @ Vector(p) for p in C_ + A_ + B_]; m_ = n + 1
    F = [(j * m_ + i, j * m_ + (i + 1) % m_, (j + 1) * m_ + (i + 1) % m_, (j + 1) * m_ + i) for j in range(2) for i in range(m_)] + [tuple(range(m_))[::-1]]
    # mísa: elipsa zahloubená do desky
    el = [(h * .55 + h * .36 * math.cos(t), w * .32 * math.sin(t)) for t in (6.2832 * i / m_ - math.pi for i in range(m_))]
    k0 = len(V); V += [M @ Vector((x, y, z + .035)) for x, y in el] + [M @ Vector((h * .55 + (x - h * .55) * .6, y * .6, z - .07)) for x, y in el]
    F += [(k0 + i, k0 + (i + 1) % m_, k0 + m_ + (i + 1) % m_, k0 + m_ + i) for i in range(m_)] + [tuple(range(k0 + m_, k0 + 2 * m_))]
    d._pridej(mat, V, F, 2 * m_)
    # horní plocha: mezikruží, vnitřní i vnější bod leží vždy na stejném paprsku ze středu mísy
    ob_, vn, ven_ = [(p[0], p[1]) for p in B_], [], []
    for i in range(48):
        u = 6.2832 * i / 48; ux, uy = math.cos(u), math.sin(u); s_ = 1 / math.hypot(ux / (h * .36), uy / (w * .32)); vn.append((h * .55 + ux * s_, uy * s_)); t_ = 9
        for (ax_, ay_), (bx_, by_) in zip(ob_, ob_[1:] + ob_[:1]):
            ex_, ey_ = bx_ - ax_, by_ - ay_; de = ux * ey_ - uy * ex_
            if abs(de) > 1e-9:
                q_, r_ = ((ax_ - h * .55) * ey_ - ay_ * ex_) / de, ((ax_ - h * .55) * uy - ay_ * ux) / de
                if q_ > 0 and -1e-6 <= r_ <= 1 + 1e-6:
                    t_ = min(t_, q_)
        ven_.append((h * .55 + ux * t_, uy * t_))
    d._pridej(mat, [M @ Vector((x, y, z + .035)) for x, y in vn + ven_], [(i, 48 + i, 48 + (i + 1) % 48, (i + 1) % 48) for i in range(48)])


d = Davka('Koupelna 1.11', KV)                                                           # fotka 19
cx, cy, cx1, cy1 = .44, -.52, 3.60, -3.71
OS, OP, OB = 'obklad šedý', 'obklad proužky', 'obklad bílý'
d.box(OP, cx, cx + .012, cy, -1.80, 0, 2.40); d.box(OP, cx, 1.62, cy, cy - .012, 0, 2.40)
d.box(OS, cx, cx + .012, -1.80, cy1, 0, 1.55); d.box(OB, 2.72, cx1, cy, cy - .012, 0, 1.55); d.box(OB, 1.62, 2.72, cy, cy - .012, 0, .98)
# pásek nad obkladem na fotce 19 je podle majitele jen papírová páska, do modelu nepatří
d.box(OB, cx1 - .012, cx1, cy, -2.18, .40, 1.55); d.box(OS, cx1 - .014, cx1, -2.18, cy1, 0, 1.538)
d.box('nerez', cx1 - .018, cx1, -2.17, -2.185, .60, 1.55); d.box('nerez', cx1 - .018, cx1, -2.18, cy1, 1.538, 1.55)
# sprchový kout
d.box('keramika', cx + .012, 1.42, cy - .012, -1.46, 0, .055)
for e in ((cx + .02, 1.40, -1.44, -1.448), (1.392, 1.40, cy - .02, -1.44)):
    d.box('sklo čiré', *e, .07, 2.02)
for e in ((1.385, 1.41, -1.43, -1.455), (1.385, 1.41, cy - .013, cy - .035), (cx + .013, cx + .035, -1.435, -1.455)):
    d.box('bílá lesklá', *e, .055, 2.03)
d.valec('chrom', (cx + .05, -.95, .95), (cx + .05, -.95, 2.05), .010, 12); d.valec('chrom', (cx + .05, -.95, 2.05), (cx + .40, -.95, 2.08), .010, 12); d.valec('chrom', (cx + .40, -.95, 2.05), (cx + .40, -.95, 2.075), .09, 28); d.box('nerez', cx + .012, cx + .07, -.85, -1.06, 1.02, 1.08)
d.box('nerez', cx + .012, cx + .13, cy - .012, cy - .13, 1.50, 1.508); d.box('nerez', cx + .012, cx + .13, cy - .012, cy - .13, 1.22, 1.228)
# umyvadlová skříňka se skleněnou deskou, dole průhledové pole
vx, va, vb = cx + .55, -2.18, cy1 + .005
d.box('bílá lesklá', cx + .012, vx - .018, va, vb, .28, .90); d.box('sklo zelené', cx + .012, vx + .02, va + .02, vb, .905, .922)
for y0_, y1_, pole in ((va, -2.46, ((.28, .74), (.745, .90))), (-2.46, -3.26, ((.28, .46), (.745, .90))), (-3.26, vb, ((.28, .90),))):
    for z0_, z1_ in pole:
        d.box('bílá lesklá', vx - .016, vx, y0_ - .003, y1_ + .003, z0_, z1_); d.box('nerez', vx + .018, vx + .028, y0_ - .06, y1_ + .06, z1_ - .06, z1_ - .05)
        for y in (y0_ - .08, y1_ + .08):
            d.box('nerez', vx, vx + .02, y - .004, y + .004, z1_ - .06, z1_ - .05)
d.box('nerez', vx - .016, vx, -2.463, -3.257, .465, .74); d.box('sklo modré', vx - .001, vx + .002, -2.50, -3.22, .50, .705)
Mb = Matrix.Translation((cx + .14, -3.0, .922)); baterie(d, Mb); d.box('keramika', cx + .20, cx + .50, -2.72, -3.28, .915, .925); d.box('obklad šedý', cx + .22, cx + .48, -2.74, -3.26, .9245, .926)
d.valec('krémová lesklá', (cx + .10, -2.66, .98), (cx + .10, -2.66, 1.10), .032, 20); d.valec('chrom', (cx + .10, -2.66, 1.10), (cx + .10, -2.66, 1.15), .008, 10); d.box('chrom', cx + .012, cx + .10, -2.65, -2.67, 1.05, 1.06)
for i in range(3):
    hacek(R(cx + .012, -1.92 - i * .06, 0, -90), 1.30)
d.box('zrcadlo', cx + .012, cx + .022, -2.24, cy1 + .01, 1.40, 2.20); d.box('světlo', cx + .022, cx + .026, -2.62, -3.55, 1.98, 2.06)
# vana s dlážděnými boky a obezděnou římsou
bx0, bya, byb = 2.62, cy - .012, -2.27
d.box(OB, bx0, bx0 + .012, bya, byb, 0, .50); d.box(OS, bx0, cx1 - .014, byb, byb + .012, 0, .50); d.box(OS, 3.42, cx1, bya, -2.18, .50, .72); d.box('keramika', 3.41, cx1, bya, -2.18, .72, .735)
hranol_v = [(bx0 + .012, .055), (3.42, .055)]
for e in ((bx0, bx0 + .07, bya, byb), (3.36, 3.42, bya, byb), (bx0, 3.42, bya, bya - .08), (bx0, 3.42, byb + .08, byb)):
    d.box('keramika', *e, .50, .53)
d.box('keramika', bx0 + .10, 3.33, bya - .14, byb + .16, .12, .14)
for a_, b_ in (((bx0 + .07, bya - .08, bx0 + .10, bya - .14), 0),):
    p_ = [(bx0 + .07, bya - .08), (3.36, bya - .08), (3.36, byb + .08), (bx0 + .07, byb + .08)]; q_ = [(bx0 + .12, bya - .20), (3.31, bya - .20), (3.31, byb + .14), (bx0 + .12, byb + .14)]
    d._pridej('keramika', [(x, y, .51) for x, y in p_] + [(x, y, .13) for x, y in q_], [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
for i in range(3):
    d.box('nerez tmavá', 3.39, 3.42, -.90 - i * .09, -.94 - i * .09, .60, .64)
misa(d, cx1 - .014, -2.72, 180, prkenko=False); misa(d, cx1 - .014, -3.28, 180)
for y in (-2.42, -3.02):
    hacek(R(cx1 - .014, y, 0, 90), 1.24, 'nerez tmavá')
d.box('bílá lesklá', cx1 - .016, cx1 - .026, -3.16, -3.40, .98, 1.13)
for x in (1.35, 2.85):
    for y in (-1.25, -2.75):
        bod(x, y, w=22)
d.hotovo(.004)

d = Davka('Koupelna 1.12', KV)                                                           # fotka 20
cx, cy, cx1, cy1 = 3.81, -3.88, 5.31, -6.26
OR = 'obklad rýhovaný'; yp, ys_ = -4.72, -5.38                                              # předstěna WC, začátek sprchy
OT = 'obklad antracit'                                                                    # nad WC je úzký pás s rýhami svisle
d.box(OT, cx, cx + .13, cy, yp, 0, 1.19); d.box('nerez', cx, cx + .134, cy, yp, 1.19, 1.21); d.box('obklad rýhovaný svisle', cx, cx + .13, cy, yp, 1.21, 1.29); d.box('omítka vnitřní', cx, cx + .125, cy, yp, 1.29, SV); d.box('nerez', cx + .122, cx + .134, yp, yp - .004, 0, 1.21)
d.box(OR, cx, cx + .012, yp, cy1, 0, 2.35); d.box(OR, cx, cx1, cy1, cy1 + .012, 0, 2.35); d.box(OR, cx1 - .012, cx1, cy1, ys_, 0, 2.35)
dp = Davka('Koupelna 1.12 proužky', KV)                                                  # rýhované pole ze tří dlaždic lemují proužky, u pole husté a dál řidší


def prouzky(stena, od, smer, delka=.30):
    """stena 'j' = jižní (souřadnice x), 'z' = západní (souřadnice y); od = hrana pole, smer = kam proužky řídnou"""
    def pas(mat, a, b, v0, v1):
        a, b = od + smer * a, od + smer * b
        dp.box(mat, a, b, cy1 + v0, cy1 + v1, 0, 2.35) if stena == 'j' else dp.box(mat, cx + v0, cx + v1, a, b, 0, 2.35)
    pas('dlaždice proužků', 0, delka, .010, .0145); pas('nerez', -.010, 0, .010, .018)
    a, krok_ = .006, .009
    while a < delka - .004:
        pas('proužek béžový', a, a + .003, .014, .0150); a += krok_; krok_ *= 1.09


prouzky('j', 4.72, 1); prouzky('j', 4.28, -1); prouzky('z', -6.045, -1, .20); prouzky('z', -5.633, 1, .235)
for x in (4.427, 4.573):
    dp.box('spára tmavá', x - .0008, x + .0008, cy1 + .011, cy1 + .0130, 0, 2.35)
for y in (-5.77, -5.908):
    dp.box('spára tmavá', cx + .011, cx + .0130, y - .0008, y + .0008, 0, 2.35)
n_ = 240; zz = [2.35 * i / n_ for i in range(n_ + 1)]; T_ = 2 * math.pi / .505               # hladká svislá vlnovka v prostřední dlaždici
stred = [4.497 - .035 * math.cos(T_ * (z - 1.46)) for z in zz]; pul = [(.016 + .010 * math.cos(T_ * (z - 1.334))) / 2 for z in zz]
dp._pridej('vlnovka hladká', [(c_ + s_ * w_, cy1 + .0132, z) for c_, w_, z in zip(stred, pul, zz) for s_ in (1, -1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n_)])
dp.hotovo()
misa(d, cx + .13, -4.28, 0); d.box('bílá lesklá', cx + .13, cx + .142, -4.16, -4.40, .96, 1.14); d.box('bílá nábytek', cx + .142, cx + .147, -4.21, -4.35, .985, 1.115)
d.box('dlažba tmavá', cx, cx1, ys_, ys_ - .07, 0, .07); d.box('dlažba tmavá', cx, cx1, ys_ - .07, cy1, 0, .02)
# jedno pevné sklo se sloupkem, vstup vlevo je otevřený; sloupek drží tyč do zadní stěny (fotka 20)
d.box('sklo čiré', cx + .02, 4.62, ys_ - .03, ys_ - .036, .09, 1.85); d.box('nerez', cx + .012, cx + .037, ys_ - .018, ys_ - .05, .07, 1.86); d.box('nerez', 4.615, 4.665, ys_ - .015, ys_ - .053, .07, 1.88)
d.box('nerez', cx + .012, cx1 - .012, ys_ - .020, ys_ - .048, .07, .078)
d.valec('chrom', (4.64, ys_ - .034, 1.85), (4.53, cy1 + .012, 1.85), .010, 16); d.valec('chrom', (4.53, cy1 + .012, 1.85), (4.53, cy1 + .024, 1.85), .024, 20)
d.valec('chrom', (cx + .06, -5.85, .95), (cx + .06, -5.85, 1.85), .009, 12); d.valec('chrom', (cx + .06, -5.85, 1.80), (cx + .16, -5.85, 1.84), .012, 12, .035); d.valec('chrom', (cx + .05, -5.75, 1.05), (cx + .05, -5.95, 1.05), .02, 14); d.box('nerez', cx + .012, cx + .12, -5.55, -5.72, 1.30, 1.308)
trubka('Hadice sprcha 1.12', [Vector((cx + .06, -5.85, 1.02)), Vector((cx + .16, -5.83, .62)), Vector((cx + .15, -5.80, 1.0)), Vector((cx + .13, -5.85, 1.78))], .006, 'chrom', KV)
KR = 'krémová lesklá'
d.box(KR, cx + .012, cx + .36, -4.76, -5.34, .06, .74)
for y0_, y1_ in ((-4.765, -5.047), (-5.053, -5.335)):
    d.box(KR, cx + .36, cx + .375, y0_, y1_, .08, .56); d.box(KR, cx + .36, cx + .375, y0_, y1_, .568, .665)
    for y, z in (((y0_ + y1_) / 2, .617), ((-5.05 + (.05 if y0_ > -5 else -.05)), .50)):
        d.valec('chrom', (cx + .375, y, z), (cx + .392, y, z), .010, 14)
umyvadlo(d, Matrix.Translation((cx + .012, -5.05, 0)), .62, .38, .78); baterie(d, Matrix.Translation((cx + .07, -5.05, .815)), 'chrom')
d.box('zrcadlo', cx + .012, cx + .020, -4.96, -5.34, 1.0, 1.92); d.box(KR, cx + .012, cx + .16, -4.76, -4.95, 1.28, 1.92); d.box(KR, cx + .012, cx + .12, -4.76, -4.95, 1.10, 1.115); d.box(KR, cx + .012, cx + .20, -4.76, -5.34, 1.93, 1.96)
for i in range(3):
    d.valec('světlo', (cx + .14, -4.90 - i * .16, 1.922), (cx + .14, -4.90 - i * .16, 1.93), .024, 16); svetlo(f'Zrcadlo 1.12 {i}', (cx + .15, -4.90 - i * .16, 1.86), 6, .02)
hacek(R(cx + .13, -4.62, 0, -90), 1.08); bod(4.6, -4.6, w=30); bod(4.6, -5.8, w=22)
d.hotovo(.003)

d = Davka('Koupelna 2.05', KW)                                                           # fotka 26
T = Matrix.Translation((0, 0, STROP)); cx, cy, cx1, cy1 = 3.02, -1.41, 5.31, -3.83
OL = 'obklad limetka'
# severní a východní stěna podle videa IMG_9342 (0:57 až 1:16): dvě bílé skříňky, záchod na oranžovém poli, topný žebřík
material('obklad oranžový dlaždice', drsnost=.3, tex=dlazba((.72, .30, .03), 1.2, .6, .2, spara=.004, barva_spary=(.62, .56, .45)), metru=1.2)
wx = 4.50; pasy = (wx - .56, wx + .42)
d.box(OL, cx, pasy[0], cy - .012, cy, 0, 1.28, M=T); d.box(OL, pasy[1] + .10, cx1, cy - .012, cy, 0, 1.28, M=T); d.box('obklad oranžový dlaždice', pasy[0] + .10, pasy[1], cy - .013, cy, 0, 1.28, M=T)
for x in pasy:
    d.box('obklad reliéf', x, x + .10, cy - .016, cy, 0, 1.28, M=T)
d.box('obklad reliéf', cx, cx1, cy - .016, cy, 1.28, 1.40, M=T)
d.box(OL, cx1 - .012, cx1, cy, -2.44, 0, 1.12, M=T); d.box('obklad reliéf', cx1 - .016, cx1, cy, -2.44, 1.12, 1.24, M=T)
misa(d, wx, cy - .15, -90, STROP); d.box('keramika', wx - .11, wx + .11, cy - .50, cy - .16, 0, .30, M=T)                    # kombi záchod stojí na podlaze
d.box('keramika', wx - .19, wx + .19, cy - .19, cy - .015, .38, .76, M=T); d.box('keramika', wx - .20, wx + .20, cy - .20, cy - .014, .76, .79, M=T); d.valec('chrom', (wx, cy - .105, STROP + .79), (wx, cy - .105, STROP + .797), .025, 20)
d.valec('chrom', (wx - .30, cy - .012, STROP + .22), (wx - .30, cy - .05, STROP + .22), .014, 12)
trubka('Hadička záchod 2.05', [Vector((wx - .30, cy - .05, STROP + .22)), Vector((wx - .25, cy - .08, STROP + .26)), Vector((wx - .27, cy - .08, STROP + .50)), Vector((wx - .19, cy - .09, STROP + .62))], .007, 'nerez tmavá', KW)
for x0_, x1_, zas in ((cx + .03, cx + .40, 0), (cx + .41, cx + .86, 1)):
    hs = 'bílá nábytek'; d.box(hs, x0_, x1_, cy - .34, cy - .015, .02, .84, M=T); d.box(hs, x0_ - .008, x1_ + .008, cy - .37, cy - .013, .84, .862, M=T)
    for z0_, z1_ in (((.04, .64), (.665, .82)) if zas else ((.04, .82),)):
        d.box(hs, x0_ + .004, x1_ - .004, cy - .356, cy - .34, z0_, z1_, M=T)
    xk_ = (x0_ + x1_) / 2; d.valec('chrom', T @ Vector((xk_, cy - .356, .745)), T @ Vector((xk_, cy - .375, .745)), .010, 14)
for x in (cx + .70, cx + .78):
    d.valec('bílá lesklá', (x, cy - .20, STROP + .862), (x, cy - .20, STROP + .96), .05, 24)                                  # role papíru
zy0, zy1 = cy - .88, cy - .36                                                                                                 # topný žebřík u dveří
for y in (zy0, zy1):
    d.box('bílá lesklá', cx1 - .075, cx1 - .045, y - .015, y + .015, .34, 1.30, M=T)
for k in range(18):
    if k not in (4, 11):
        z = .38 + k * .052; d.valec('bílá lesklá', (cx1 - .06, zy0, STROP + z), (cx1 - .06, zy1, STROP + z), .011, 10)
for y in (zy0, zy1):
    for z in (.45, 1.2):
        d.valec('bílá lesklá', (cx1 - .06, y, STROP + z), (cx1, y, STROP + z), .009, 8)
krabicka(T @ R(5.297, cy - .20, 0, 90), 1, .36, 'červená')
for y in (-1.72, -1.98, -2.24):
    hacek(T @ R(cx + .013, y, 0, -90), 1.03)
d.box(OL, 4.98, cx1, cy1, cy1 + .012, 0, 1.12, M=T); d.box(OL, 4.02, 4.98, cy1, cy1 + .012, 0, .92, M=T); d.box(OL, cx, cx + .012, cy, -2.72, 0, 1.12, M=T); d.box(OL, cx1 - .012, cx1, -3.36, cy1, 0, 1.12, M=T)
d.box('obklad reliéf', 4.98, cx1, cy1, cy1 + .016, 1.12, 1.24, M=T); d.box('obklad reliéf', cx, cx + .016, cy, -2.72, 1.12, 1.24, M=T); d.box('obklad reliéf', cx1 - .016, cx1, -3.36, cy1, 1.12, 1.24, M=T)
d.box('obklad oranžový', 5.04, 5.15, cy1, cy1 + .013, 1.0, 1.95, M=T); d.box('obklad oranžový', 4.30, 4.62, cy1, cy1 + .014, .90, .97, M=T)
d.box('obklad vínový', 3.02, 4.04, cy1, cy1 + .014, 0, 2.0, M=T); d.box('obklad vínový', cx, cx + .014, -2.72, cy1, 0, 2.0, M=T)
for z in (.4, .8, 1.2, 1.6):
    d.box('bílá nábytek', cx, cx + .0145, -2.72, cy1, z, z + .004, M=T); d.box('bílá nábytek', 3.9, 4.04, cy1, cy1 + .0145, z, z + .004, M=T)
BL = 'bílá lesklá'
d.box(BL, 4.06, 5.06, cy1 + .012, cy1 + .36, .05, .74, M=T)
for x0_, x1_, meze in ((4.065, 4.39, ((.07, .56), (.568, .70))), (4.395, 4.725, ((.07, .70),)), (4.73, 5.055, ((.07, .56), (.568, .70)))):
    for z0_, z1_ in meze:
        d.box(BL, x0_, x1_, cy1 + .36, cy1 + .376, z0_, z1_, M=T); d.valec('chrom', T @ Vector(((x0_ + x1_) / 2, cy1 + .376, z1_ - .06)), T @ Vector(((x0_ + x1_) / 2, cy1 + .394, z1_ - .06)), .010, 14)
umyvadlo(d, T @ Matrix.Translation((4.56, cy1 + .012, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 1.05, .38, .78); baterie(d, T @ Matrix.Translation((4.56, cy1 + .07, .815)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 'chrom')
d.box('zrcadlo', 4.26, 5.04, cy1 + .014, cy1 + .022, .98, 1.88, M=T); d.box(BL, 4.08, 4.26, cy1 + .014, cy1 + .17, 1.28, 1.88, M=T); d.box(BL, 4.08, 4.26, cy1 + .014, cy1 + .13, 1.10, 1.115, M=T); d.box(BL, 4.08, 5.04, cy1 + .014, cy1 + .20, 1.89, 1.92, M=T)
for x in (4.38, 4.72):
    d.valec('světlo', (x, cy1 + .14, STROP + 1.885), (x, cy1 + .14, STROP + 1.89), .025, 16); svetlo(f'Zrcadlo 2.05 {x}', (x, cy1 + .16, STROP + 1.82), 8, .02)
hacek(T @ R(5.297, -3.62, 0, 90), 1.02); krabicka(T @ R(5.297, -3.44, 0, 90), 1, 1.05, 'červená')
# čtvrtkruhová sprchová kabina
r_ = .90; kr = lambda k, z: [(cx + .015 + k * math.cos(t), cy1 + .015 + k * math.sin(t), STROP + z) for t in (math.pi / 2 * i / 24 for i in range(25))]
def stena(mat, k, z0_, z1_, i0=0, i1=24):
    A_, B_ = kr(k, z0_)[i0:i1 + 1], kr(k, z1_)[i0:i1 + 1]; m_ = len(A_); d._pridej(mat, A_ + B_, [(i, i + 1, m_ + i + 1, m_ + i) for i in range(m_ - 1)], 99)
def deska_(mat, k, z):
    d._pridej(mat, [(cx + .015, cy1 + .015, STROP + z)] + kr(k, z), [tuple(range(26))])
stena(BL, r_, 0, .16); deska_(BL, r_, .16); stena(BL, r_ + .01, .15, .18); stena(BL, r_ - .02, 2.0, 2.12); deska_(BL, r_ - .02, 2.0); deska_(BL, r_ - .02, 2.12)
stena('sklo čiré', r_ - .015, .18, 2.0, 0, 11); stena('sklo čiré', r_ - .035, .18, 2.0, 10, 24)
for i in (0, 11, 12, 24):
    p = kr(r_ - .02, .18)[i]; d.valec('chrom', p, (p[0], p[1], STROP + 2.0), .012, 12)
d.box(BL, cx + .014, cx + .03, cy1 + .014, cy1 + r_, .16, 2.05, M=T); d.box(BL, cx + .014, cx + r_, cy1 + .014, cy1 + .03, .16, 2.05, M=T)
Mr = T @ Matrix.Translation((cx + .03, cy1 + .03, 0)) @ Matrix.Rotation(math.pi / 4, 4, 'Z')                          # rohový panel s tryskami a sedátkem
d.box(BL, .12, .16, -.17, .17, .16, 2.0, M=Mr); d.box(BL, .16, .30, -.15, .15, .50, .55, M=Mr)
for y in (-.13, .13):
    d.box('ořech', .16, .172, y - .025, y + .025, .80, 1.35, M=Mr)
    for i in range(3):
        d.valec('chrom', Mr @ Vector((.172, y, .88 + i * .19)), Mr @ Vector((.19, y, .88 + i * .19)), .018, 16)
d.valec('chrom', Mr @ Vector((.18, -.22, 1.0)), Mr @ Vector((.18, -.22, 1.75)), .009, 12); d.valec('chrom', Mr @ Vector((.19, -.22, 1.72)), Mr @ Vector((.27, -.20, 1.70)), .014, 14, .045); d.valec('chrom', Mr @ Vector((.45, 0, 1.985)), Mr @ Vector((.45, 0, 2.0)), .08, 28)
trubka('Hadice sprcha 2.05', [Mr @ Vector(p) for p in ((.18, -.22, 1.02), (.27, -.24, .70), (.25, -.24, 1.1), (.21, -.22, 1.68))], .007, 'chrom', KW)
d.hotovo(.002)
svetlo('Koupelna 2.05', (4.1, -2.5, STROP + 1.95), 15, .10)

# ---------------------------------------------------------------- podkroví
Z2 = STROP


def kozene(jm, x, y, u, mist):
    """Kožená sedačka: opěradlo jako jeden oblý val, který přechází do područek, dřevěný sokl a vyřezávaná čela (fotka 22)."""
    w = mist * .60; d, b, M = polozka(KW, jm, x, y, Z2, u); K_ = 'kůže tmavá'; Y = w / 2 + .10
    # osa valu v půdorysu: pravá područka → záda → levá područka, zaoblené rohy
    rr = .30; osa = [(.80, -Y), (.10 + rr, -Y)] + [(.10 + rr - rr * math.sin(t), -Y + rr - rr * math.cos(t)) for t in np.linspace(.15, 1.5708, 9)]
    osa = [Vector(p) for p in osa]; osa += [Vector((p.x, -p.y)) for p in reversed(osa)]
    dl = [0]
    for p, q in zip(osa, osa[1:]):
        dl.append(dl[-1] + (q - p).length)
    N = 60 + 40 * mist; S_ = np.linspace(0, dl[-1], N); X_, Y_ = np.interp(S_, dl, [p.x for p in osa]), np.interp(S_, dl, [p.y for p in osa])
    for _ in range(4):
        X_[1:-1] = (X_[:-2] + 2 * X_[1:-1] + X_[2:]) / 4; Y_[1:-1] = (Y_[:-2] + 2 * Y_[1:-1] + Y_[2:]) / 4
    svy = [-w / 2 + (i + .5 + o_) * w / mist for i in range(mist) for o_ in (-.17, .17)]; V, F, n = [], [], 28
    for k in range(N):
        x_, y_ = float(X_[k]), float(Y_[k]); a, b_ = max(0, k - 1), min(N - 1, k + 1); tg = Vector((X_[b_] - X_[a], Y_[b_] - Y_[a])).normalized(); ven = Vector((tg.y, -tg.x))   # ven z sedačky
        s_ = 1 - min(1, max(0, (x_ - .10) / .62)); s_ = s_ * s_ * (3 - 2 * s_); H = .60 + .37 * s_ ** 1.15; th = .125 + .015 * s_
        zad = 1. if x_ < .2 else 0.; sev = min([abs(y_ - q) for q in svy]) if zad else 1; dr = .020 * math.exp(-(sev / .010) ** 2) * zad
        vr = .007 * math.sin(k * 1.9) * math.sin(k * .73 + 2)                                                       # drobné zvlnění kůže
        for i in range(n):
            t = 2 * math.pi * i / n; cz, cy = math.sin(t), math.cos(t); h2 = (H - .22) / 2; z = .22 + h2 + h2 * (abs(cz) ** .62) * (1 if cz > 0 else -1); f_ = min(1, max(0, (z - .22) / (H - .22)))
            tl = th * (.78 + .42 * math.sin(min(1, f_) * 2.9) ** 2 + .10 * f_) - dr + vr * f_; o_ = tl * (abs(cy) ** .8) * (1 if cy > 0 else -1) + (.10 * s_ + .035) * f_ ** 1.5   # nahoře se val odklání ven
            V.append(M @ Vector((x_ + ven.x * o_, y_ + ven.y * o_, z)))
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(N - 1) for i in range(n)]
    d._pridej(K_, V, F + [tuple(range(n))[::-1], tuple(range((N - 1) * n, N * n))], len(F))
    for o in d.hotovo():
        srovnej_normaly(o)
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.set_sharp_from_angle(angle=math.radians(75))
    d = Davka(jm + ' sedák', KW); b = lambda *r: d.box(*r, M=M)
    b(K_, .06, .74, -w / 2 - .02, w / 2 + .02, .17, .33)
    for i in range(mist):                                                                       # vypouklé sedáky a bederní polštáře
        y0_, y1_ = -w / 2 + i * w / mist + .003, -w / 2 + (i + 1) * w / mist - .003; m = 14; G = []
        for a in range(m + 1):
            for c in range(m + 1):
                p, q = 2 * a / m - 1, 2 * c / m - 1; v_ = (1 - abs(p) ** 5) ** .5 * (1 - abs(q) ** 6) ** .5
                G.append(M @ Vector((.46 + .37 * p * (1 - .04 * abs(q) ** 4), (y0_ + y1_) / 2 + (y1_ - y0_) / 2 * q, .33 + .145 * v_ + .006 * math.sin(p * 9 + i) * math.sin(q * 7))))
        d._pridej(K_, G, [(a * (m + 1) + c, a * (m + 1) + c + 1, (a + 1) * (m + 1) + c + 1, (a + 1) * (m + 1) + c) for a in range(m) for c in range(m)], m * m)
        G = []
        for a in range(m + 1):
            for c in range(m + 1):
                p, q = 2 * a / m - 1, 2 * c / m - 1; v_ = (1 - abs(p) ** 4) ** .5 * (1 - abs(q) ** 6) ** .5; z = .60 + .16 * p
                G.append(M @ Vector((.15 - .10 * (z - .44) + .15 * v_, (y0_ + y1_) / 2 + (y1_ - y0_) / 2 * q, z)))
        d._pridej(K_, G, [(a * (m + 1) + c, a * (m + 1) + c + 1, (a + 1) * (m + 1) + c + 1, (a + 1) * (m + 1) + c) for a in range(m) for c in range(m)], m * m)
    mekke(d, .03)
    d, b, M = polozka(KW, jm + ' dřevo', x, y, Z2, u); D_ = 'dub tmavý'
    b(D_, .70, .765, -w / 2 - .06, w / 2 + .06, .075, .19); b(D_, .765, .775, -w / 2 + .05, w / 2 - .05, .10, .165); b(D_, -.04, .02, -w / 2 - .06, w / 2 + .06, .075, .19)
    for s_ in (-1, 1):
        ys_ = s_ * Y; b(D_, .0, .76, ys_ - .02, ys_ + .02, .075, .20)
        pr = [(-.062, .07), (.062, .07), (.070, .20), (.050, .34), (.062, .46), (.085, .55), (.070, .62), (0, .645), (-.070, .62), (-.085, .55), (-.062, .46), (-.050, .34), (-.070, .20)]   # vyřezávané čelo
        q = len(pr); d._pridej(D_, [M @ Vector((x_, ys_ + a, c)) for x_ in (.79, .855) for a, c in pr], [tuple(range(q))[::-1], tuple(range(q, 2 * q))] + [(i, (i + 1) % q, q + (i + 1) % q, q + i) for i in range(q)])
        for z_, r_ in ((.555, .052), (.40, .030), (.27, .036)):
            d.valec(D_, M @ Vector((.853, ys_, z_)), M @ Vector((.872, ys_, z_)), r_, 28, r_ * .7)
        for x_ in (.80, .03):                                                                    # soustružené nohy
            for z0_, z1_, r0_, r1_ in ((0, .022, .040, .052), (.022, .05, .052, .052), (.05, .062, .036, .036), (.062, .085, .050, .044)):
                d.valec(D_, M @ Vector((x_, ys_, z0_)), M @ Vector((x_, ys_, z1_)), r0_, 24, r1_)
    d.hotovo(.006)


kozene('Pohovka galerie', 8.10, -1.62, -90, 3); kozene('Křeslo galerie', 10.62, -2.55, 205, 1)
d, b, M = polozka(KW, 'Stolek galerie', 8.45, -3.05, Z2, 0)
b('ořech světlý', -.80, .80, -.36, .36, .51, .54); b('ořech světlý', -.74, .74, -.31, .31, .44, .51)
for sx in (-1, 1):
    for sy in (-1, 1):
        d.valec('ořech světlý', M @ Vector((sx * .72, sy * .29, .50)), M @ Vector((sx * .75, sy * .32, 0)), .032, 16, .014)
d.hotovo(.004)
d = Davka('Galerie drobnosti', KW)
T = Matrix.Translation((0, 0, STROP))
krabicka(T @ R(12.37, -4.35, 0, 90), 1, 1.12); krabicka(T @ R(12.37, -5.92, 0, 90), 1, 1.12)
d.hotovo(.001)

# 2.02 (fotka 23)
d, b, M = polozka(KW, 'Postel 2.02', 5.12, -7.32, Z2, 180)
b('smrk ležatý', 0, 2.10, -.88, -.855, 0, .36); b('smrk ležatý', 0, 2.10, .855, .88, 0, .36); b('smrk ležatý', 0, .025, -.855, .855, 0, .36); b('smrk ležatý', 2.075, 2.10, -.855, .855, 0, .36)
d.hotovo(.003)
d, b, M = polozka(KW, 'Matrace 2.02', 5.12, -7.32, Z2, 180)
b('matrace', .03, 2.07, -.85, -.003, .26, .43); b('matrace', .03, 2.07, .003, .85, .26, .43)
mekke(d, .035)
d = Davka('Nábytek 2.02', KW)
T = Matrix.Translation((0, 0, STROP)); D_ = 'dub'


def skrin_dub(x, y, w, h, v, u, kridel=2, sklo=True):
    M = T @ R(x, y, 0, u); b = lambda *r: d.box(*r, M=M)                                      # zády ke zdi, líc míří na +y
    b(D_, -w / 2, w / 2, 0, h - .02, 0, .05); b(D_, -w / 2, -w / 2 + .018, 0, h - .02, 0, v); b(D_, w / 2 - .018, w / 2, 0, h - .02, 0, v); b(D_, -w / 2, w / 2, 0, h - .02, v - .02, v); b(D_, -w / 2, w / 2, 0, .01, 0, v); b(D_, -w / 2, w / 2, h - .035, h - .03, .05, v - .02)
    for i in range(kridel):
        a_, c_ = -w / 2 + i * w / kridel + .002, -w / 2 + (i + 1) * w / kridel - .002; r_ = .055; zs = .05 if not sklo else v * .52
        for e in ((a_, a_ + r_, .05, v), (c_ - r_, c_, .05, v), (a_, c_, .05, .05 + r_), (a_, c_, v - r_, v), (a_, c_, v * .48, v * .48 + r_)):
            b(D_, e[0], e[1], h - .02, h, e[2], e[3])
        b('sklo mléčné tmavé' if sklo else D_, a_ + r_, c_ - r_, h - .014, h - .008, v * .5, v - r_); b(D_, a_ + r_, c_ - r_, h - .014, h - .008, .1, v * .5)
        d.valec('nerez', M @ Vector((c_ - .03 if i == 0 else a_ + .03, h, v * .5)), M @ Vector((c_ - .03 if i == 0 else a_ + .03, h + .02, v * .5)), .010, 12)


skrin_dub(5.305, -5.72, .82, .50, 1.86, 90); skrin_dub(2.98, -4.012, .40, .34, 1.80, 180, 1)
M = T @ R(5.305, -8.56, 0, 90)                                                            # komoda se šuplíky u hlavy postele
d.box(D_, -.30, .30, 0, .40, 0, .92, M=M)
for i in range(4):
    d.box(D_, -.29, .29, .40, .415, .05 + i * .215, .255 + i * .215, M=M); d.box('sklo mléčné tmavé', -.24, .24, .4155, .417, .085 + i * .215, .22 + i * .215, M=M)
for i in range(5):                                                                       # věšáky na zdi koupelny
    d.box(D_, 4.05 + i * .13, 4.10 + i * .13, -4.01, -4.028, 1.62, 1.78, M=T); d.box('nerez', 4.065 + i * .13, 4.085 + i * .13, -4.028, -4.08, 1.63, 1.645, M=T)
n = 40; V = []                                                                          # vlnité zrcadlo
for i in range(n + 1):
    z = .42 + 1.32 * i / n; o_ = .035 * math.sin(i / n * 6.2832 * 2.5)
    V += [(3.42 + o_, -4.024, STROP + z), (3.78 + o_, -4.024, STROP + z)]
d._pridej('zrcadlo', V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)])
W = 'bílá nábytek'                                                                       # psací stůl s nástavcem u okna
d.box(W, .47, 1.05, -4.55, -5.80, .70, .73, M=T); d.box(W, .47, 1.03, -4.55, -4.58, 0, .70, M=T); d.box(W, .47, 1.03, -5.77, -5.80, 0, .70, M=T); d.box(W, .47, .50, -4.55, -5.80, .25, .70, M=T); d.box(W, .47, 1.0, -5.36, -5.38, .10, .70, M=T); d.box(W, .98, 1.0, -5.38, -5.77, .10, .69, M=T)
for y in (-4.56, -5.78):
    d._pridej(W, [(x, y + s_, STROP + z) for s_ in (0, -.02) for x, z in ((.47, .73), (.95, .73), (.84, .80), (.76, .92), (.72, 1.10), (.71, 1.24), (.47, 1.24))], [tuple(range(7)), tuple(range(13, 6, -1))] + [(i, 7 + i, 7 + (i + 1) % 7, (i + 1) % 7) for i in range(7)])
d.box(W, .47, .71, -4.56, -5.79, 1.22, 1.24, M=T); d.box(W, .47, .72, -4.56, -5.79, .98, .995, M=T); d.box(W, .47, .48, -4.56, -5.79, .73, 1.24, M=T)
d.hotovo(.002)
d = Davka('Skládací lůžko 2.02', KW)
d.box('vínová látka', .80, 2.55, -2.10, -2.85, .30, .40, M=T)
mekke(d, .03)
d = Davka('Skládací lůžko 2.02 rám', KW)
for x in (.95, 2.40):
    for y in (-2.15, -2.80):
        d.valec('černá', (x, y, Z2), (x, y, Z2 + .30), .012, 10)
    d.valec('černá', (x, -2.15, Z2 + .05), (x, -2.80, Z2 + .05), .010, 10)
d.valec('černá', (.85, -2.14, Z2 + .29), (2.5, -2.14, Z2 + .29), .012, 10); d.valec('černá', (.85, -2.81, Z2 + .29), (2.5, -2.81, Z2 + .29), .012, 10)
d.hotovo()

# 2.03 (fotka 25)
d = Davka('Nábytek 2.03', KW)
for x0_ in (15.72, 16.42):                                                                  # retro skříňky se šedými trojúhelníky
    d.box('buk', x0_, x0_ + .68, -5.465, -5.09, .04, .56, M=T); d.box('ořech', x0_ + .02, x0_ + .66, -5.09, -5.08, .06, .54, M=T)
    d._pridej('šedomodrá', [(x0_ + p, -5.078, STROP + z) for p, z in ((.66, .06), (.22, .06), (.66, .40))], [(0, 1, 2)]); d.box('černá', x0_ + .50, x0_ + .56, -5.08, -5.072, .47, .485, M=T)
    for x in (x0_ + .04, x0_ + .60):
        d.box('černá', x, x + .04, -5.44, -5.12, 0, .04, M=T)
d.box('buk', 14.0, 14.62, -4.695, -4.32, .04, .58, M=T); d.box('ořech', 14.02, 14.60, -4.32, -4.31, .06, .56, M=T); d._pridej('šedomodrá', [(x, -4.308, STROP + z) for x, z in ((14.60, .06), (14.20, .06), (14.60, .40))], [(0, 1, 2)])
d.box('buk', 13.30, 13.92, -4.695, -4.32, .04, 1.02, M=T); d.box('ořech', 13.32, 13.90, -4.32, -4.31, .06, 1.0, M=T)
for i in range(4):
    d.box('ořech', 11.15, 11.165, -2.0 - i * .22, -2.05 - i * .22, 1.40 - .0 * i, 1.55, M=T); d.box('nerez', 11.165, 11.21, -2.015 - i * .22, -2.035 - i * .22, 1.41, 1.425, M=T)
krabicka(T @ R(17.4, -5.47, 0, 0), 1, .30, 'šedomodrá'); krabicka(T @ R(15.15, -4.70, 0, 0), 1, .28, 'šedomodrá')
d.hotovo(.003)
postel(KW, 'Postel 2.03', 16.15, -1.50, Z2, -90, 1.66, 2.06, 'světlé dřevo', celo=.72, v=.34)
d, b, M = polozka(KW, 'Matrace 2.03', 16.15, -1.50, Z2, -90)
b('matrace vlnky', .06, 2.05, -.80, .80, .28, .50)
mekke(d, .03)


def ucko(jm, x, y, u, w, mat, v=.95):
    """Měkké čalouněné křeslo se zaoblenými područkami."""
    d, b, M = polozka(KW, jm, x, y, Z2, u)
    b(mat, .02, .82, -w / 2, w / 2, .06, .30); b(mat, .12, .88, -w / 2 + .005, w / 2 - .005, .28, .45)
    d.box(mat, -.13, .13, -w / 2 - .08, w / 2 + .08, .05, v - .10, M=M @ Matrix.Translation((.04, 0, .10)) @ Matrix.Rotation(math.radians(-13), 4, 'Y'))
    d.box(mat, .10, .26, -w / 2 + .06, w / 2 - .06, .36, .72, M=M @ Matrix.Rotation(math.radians(-13), 4, 'Y'))
    for s_ in (-1, 1):
        b(mat, .02, .86, s_ * w / 2, s_ * (w / 2 + .18), .06, .56)
    mekke(d, .07)


ucko('Křeslo 2.03', 13.95, -1.75, -80, .58, 'látka tmavá')

# 2.04 (fotka 24)
d, b, M = polozka(KW, 'Futon 2.04', 13.62, -4.98, Z2, -90)
KK_ = 'látka krémová'
for i in range(9):                                                                       # prošívání po celé délce
    y_ = -.90 + i * .20; b(KK_, .14, .82, y_ + .003, y_ + .197, .30, .44)
    d.box(KK_, -.07, .07, y_ + .003, y_ + .197, 0, .56, M=M @ Matrix.Translation((.10, 0, .40)) @ Matrix.Rotation(math.radians(-16), 4, 'Y'))
for s_ in (-1, 1):
    b(KK_, .06, .80, s_ * .90, s_ * 1.05, .28, .58)
    d.box(KK_, -.07, .07, -.18, .18, 0, .34, M=M @ Matrix.Translation((.30, s_ * .62, .45)) @ Matrix.Rotation(math.radians(-24), 4, 'Y'))
mekke(d, .022)
d, b, M = polozka(KW, 'Futon 2.04 rám', 13.62, -4.98, Z2, -90)
for s_ in (-.86, .86):
    for x_ in (.12, .74):
        d.valec('nerez', M @ Vector((x_, s_, 0)), M @ Vector((x_, s_, .30)), .018, 12)
    d.valec('nerez', M @ Vector((.12, s_, .24)), M @ Vector((.74, s_, .24)), .014, 12)
d.hotovo()
d = Davka('Nábytek 2.04', KW)
for x0_, x1_, v_ in ((15.18, 15.86, 1.05), (15.90, 16.32, .86)):
    d.box(D_, x0_, x1_, -5.665, -6.04, 0, v_, M=T)
    for i in range(2):
        z0_, z1_ = (.05, v_ - .24) if i == 0 else (v_ - .235, v_ - .025); d.box(D_, x0_ + .012, x1_ - .012, -6.04, -6.055, z0_, z1_, M=T); d.box('nerez', (x0_ + x1_) / 2 - .05, (x0_ + x1_) / 2 + .05, -6.055, -6.07, z1_ - .07, z1_ - .06, M=T)
krabicka(T @ R(12.44, -6.40, 0, 180), 1, 1.12, 'červená')
d.hotovo(.003)
postel(KW, 'Postel 2.04', 16.35, -8.72, Z2, 90, .96, 2.04, 'světlé dřevo', celo=.80, v=.36)
d, b, M = polozka(KW, 'Matrace 2.04', 16.35, -8.72, Z2, 90)
b('matrace tmavá', .06, 2.0, -.43, .43, .30, .46)
mekke(d, .03)
d = Davka('Radiátory podkroví', KW)
for o_ in DATA['podkrovi']['okna']:
    p, q = a(o_['od']), a(o_['do']); ya, yb = max(p[1], q[1]) + .15, min(p[1], q[1]) - .15
    if p[0] < 8:
        radiator(d, .47, .55, ya, yb, STROP + .12, STROP + .66)
    else:
        radiator(d, L - .55, L - .47, ya, yb, STROP + .12, STROP + .66)
d.hotovo(.008)

# ---------------------------------------------------------------- podlahové lišty mimo halu a jídelnu
for c, mt in (('1.01', 'dlažba béžová'), ('1.02', 'dlažba béžová'), ('1.07', 'lišta šedá'), ('1.08', 'stupně'), ('1.09', 'lišta šedá'), ('1.10', 'lišta šedá')):
    lista(c, mt)
lis.hotovo()

# --- světla
d = Davka('Svítidla', KV)

exec(open(os.path.join(ZDE, 'jidelna.py'), encoding='utf8').read())
