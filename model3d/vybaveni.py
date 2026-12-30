# Vybavení podle fotek. Běží uvnitř postav.py. Polohy nábytku jsou odhad.
def svetlo(jm, p, w, r=.03, barva=(1, .90, .78)):
    li = bpy.data.lights.new(jm, 'POINT'); li.energy, li.shadow_soft_size, li.color = w, r, barva
    o = bpy.data.objects.new(jm, li); o.location = p; KL.objects.link(o)


def Pg(x, y): return g((x, y))


def postel(d, x, y, w, l, smer, ram_, mat='matrace', v=.45, celo=.9):
    """Čelo postele v bodě x, y (střed), leží směrem `smer` (stupně)."""
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(smer), 4, 'Z')
    b = lambda *r: d.box(*r, M=M)
    return b, M


def polozka(kol, jm, x, y, z, smer, zaobli=.008):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(smer), 4, 'Z')
    d = Davka(jm, kol)
    return d, (lambda *r: d.box(*r, M=M)), M


def postel(kol, jm, x, y, z, smer, w, l, r, v=.42, celo=.85, noha=True):
    d, b, M = polozka(kol, jm, x, y, z, smer)
    b(r, 0, .05, -w / 2, w / 2, .1 if noha else 0, celo); b(r, l - .05, l, -w / 2, w / 2, .1 if noha else 0, v - .02)
    b(r, .05, l - .05, -w / 2, -w / 2 + .04, .15 if noha else 0, v - .06); b(r, .05, l - .05, w / 2 - .04, w / 2, .15 if noha else 0, v - .06)
    if noha:
        for xx in (.0, l - .08):
            for yy in (-w / 2, w / 2 - .08):
                b(r, xx, xx + .08, yy, yy + .08, 0, v - .1)
    b('matrace', .06, l - .06, -w / 2 + .05, w / 2 - .05, v - .16, v + .04)
    d.hotovo(.015)


def obraz_(d, mat, M, w, v):
    d.box('wenge', -w / 2 - .02, w / 2 + .02, 0, .02, -v / 2 - .02, v / 2 + .02, M=M)
    d.box(mat, -w / 2, w / 2, .02, .024, -v / 2, v / 2, M=M)


for j, c1, c2 in (('obraz 1', (.35, .30, .08), (.10, .16, .06)), ('obraz 2', (.12, .20, .30), (.35, .30, .20)), ('obraz 3', (.06, .16, .10), (.25, .20, .35))):
    s1 = sum_(512, (2, 7))[..., None]
    MAT.pop(j, None)
    material(j, drsnost=.6, tex=(np.asarray(c1)[None, None] * s1 + np.asarray(c2)[None, None] * (1 - s1), None, 0), metru=1.3)

# --- obytná hala 1.04
x0, y0 = Pg(409, 757); x1, y1 = Pg(771, 1066)
# polohy podél západní zdi jsou odečtené z fotky 11, měřené od jižního rohu
b = lambda *r: d.box(*r)
d = Davka('TV stěna', KV)
ty0, dt = y1 + .30, 4.50 / 6                      # nízká skříňka přes celou zeď, uprostřed tři otevřená pole
W = 'bílá nábytek'
b(W, x0 + .005, x0 + .45, ty0, ty0 + 6 * dt, .45, .48); b(W, x0 + .005, x0 + .45, ty0, ty0 + 6 * dt, .05, .08); b(W, x0 + .005, x0 + .02, ty0, ty0 + 6 * dt, .08, .45)
for i in range(7):
    y = ty0 + i * dt
    b(W, x0 + .005, x0 + .45, y - (.018 if i else 0), y + (.018 if i < 6 else 0), .08, .45)
for i in (0, 4, 5):
    b('bílá lesklá', x0 + .45, x0 + .466, ty0 + i * dt + .003, ty0 + (i + 1) * dt - .003, .055, .475)
for i in (1, 2, 3):
    b(W, x0 + .02, x0 + .43, ty0 + i * dt, ty0 + (i + 1) * dt, .255, .27)
b('černá', x0 + .08, x0 + .40, ty0 + 2 * dt + .12, ty0 + 2 * dt + .56, .272, .40); b('lesk černý', x0 + .08, x0 + .38, ty0 + 3 * dt + .10, ty0 + 3 * dt + .54, .272, .33)
b('černá', x0 + .03, x0 + .055, y1 + 2.33, y1 + 3.17, .80, 1.27); b('černá', x0 + .055, x0 + .085, y1 + 2.13, y1 + 3.37, .69, 1.38)   # televize na zdi
b('lesk černý', x0 + .085, x0 + .088, y1 + 2.14, y1 + 3.36, .705, 1.37)
for y in (.40, 4.50):
    b('černá', x0 + .08, x0 + .36, y1 + y, y1 + y + .24, .48, .86)
b('černá', x0 + .08, x0 + .36, y1 + 3.52, y1 + 4.02, .48, .67)
d.hotovo(.003)
d, b, M = polozka(KV, 'Regál', x0 + .88, y0 - .005, 0, 0)
for i in range(5):
    b('bílá nábytek', i * .3575, .035 + i * .3575, -.39, 0, 0, 1.47); b('bílá nábytek', 0, 1.465, -.39, 0, i * .3575, .035 + i * .3575)
d.hotovo()


def mekke(d, r):
    for o in d.hotovo(r):
        o.modifiers['Zaoblení'].segments = 5
        for p in o.data.polygons:
            p.use_smooth = True
        n = o.modifiers.new('Normály', 'WEIGHTED_NORMAL'); n.keep_sharp = False


# rohová pohovka podle fotek 9 až 11: dlouhé záda k terase, kratší křídlo podél regálu, na jihu lenoška
PE, PS, PN = 5.85, -14.09, -11.12
L_ = 'látka šedá'
d = Davka('Pohovka', KV); b = lambda *r: d.box(*r)
b(L_, PE - .24, PE, PS, PN, .13, .72); b(L_, 4.10, PE - .23, PN - .24, PN, .13, .72); b(L_, PE - 1.0, PE - .23, PS, PS + .27, .13, .72)
b(L_, PE - 1.0, PE - .2, PS + .26, PN - .2, .13, .33); b(L_, 4.10, PE - .9, PN - 1.0, PN - .2, .13, .33)
mekke(d, .03)
d = Davka('Pohovka sedáky', KV); b = lambda *r: d.box(*r)
sy = (PN - .24 - PS - .27) / 3
for i in range(3):
    b(L_, PE - 1.02, PE - .30, PS + .275 + i * sy, PS + .265 + (i + 1) * sy, .32, .48)
b(L_, 4.10, PE - 1.03, PN - 1.02, PN - .30, .32, .48)
b(L_, PE - 1.62, PE - 1.03, PS + .02, PS + .98, .13, .47)          # lenoška
b(L_, 3.58, 4.09, PN - 1.02, PN - .02, .13, .47)                   # taburet na konci křídla
mekke(d, .05)
d = Davka('Pohovka opěrky', KV)
Mo = lambda x, y, u: Matrix.Translation((x, y, .50)) @ Matrix.Rotation(math.radians(u), 4, 'Z') @ Matrix.Rotation(math.radians(-11), 4, 'Y')
for i in range(3):                                # osa -x opěrky míří ven
    d.box(L_, -.13, .13, -sy / 2 + .006, sy / 2 - .006, -.02, .52, M=Mo(PE - .27, PS + .27 + (i + .5) * sy, 180))
for i in range(2):
    d.box(L_, -.13, .13, -.355, .355, -.02, .52, M=Mo(4.47 + i * .73, PN - .27, 270))
mekke(d, .06)
d = Davka('Pohovka nohy', KV)
for x, y in ((PE - .16, PS + .06), (PE - .16, PN - .16), (PE - .16, (PS + PN) / 2), (PE - .95, PS + .06), (4.14, PN - .16), (3.64, PN - .16), (3.64, PN - .94), (PE - 1.55, PS + .08), (PE - 1.55, PS + .82), (4.14, PN - .94)):
    d.box('wenge', x, x + .10, y, y + .10, 0, .135)
d.hotovo(.004)

# obrazy: plátna vyříznutá z fotek skriptem obrazy.py
R = lambda x, y, z, u: Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(u), 4, 'Z')


def platno(soubor, M, w, v, ram_=False):
    """Lícem míří místní +y; bez rámu je to plátno napnuté na slepém rámu."""
    jm = 'plátno ' + soubor
    if jm not in MAT:
        m = material(jm, drsnost=.7)
        nt = m.node_tree
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(ZDE, 'obrazy', soubor + '.jpg')); t.image.pack(); t.extension = 'EXTEND'
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
        nt.links.new(uv.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
    d = Davka('Obraz ' + soubor, KV)
    if ram_:
        d.box('wenge', -w / 2 - .02, w / 2 + .02, .001, .02, -v / 2 - .02, v / 2 + .02, M=M)
    else:
        d.box('černá', -w / 2, w / 2, .001, .024, -v / 2, v / 2, M=M)
    d.hotovo()
    h_ = .0215 if ram_ else .0255
    o = objekt('Obraz ' + soubor, [M @ Vector(p) for p in ((w / 2, h_, -v / 2), (-w / 2, h_, -v / 2), (-w / 2, h_, v / 2), (w / 2, h_, v / 2))], [(0, 1, 2, 3)], jm, KV)
    for li, c in zip(o.data.polygons[0].loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))):
        o.data.uv_layers['UVMap'].data[li].uv = c


platno('ulice', R(x0, y1 + 1.25, 1.96, -90), 1.0, .77); platno('strom', R(x0, y1 + 4.14, 1.87, -90), .81, 1.0)
platno('les', R(x0 + 1.57, y0, 2.13, 180), .74, .56); platno('park', R(g((591, 0))[0], y1, 1.87, 0), 1.05, .77)
platno('tesař', R(5.53, -9.66, 2.81, -90), .54, .95); platno('lekníny', R(x1, -10.36, 1.70, 90), .56, .42)
platno('krb', R(9.02, ky - kd - .028, 1.905, 180), .96, .61); platno('mramor', R(9.02, ky - kd + .004, .91, 180), 1.2, .90)
hx, hy = Pg(608, 538)
for s_, x in (('moře 1', 8.2), ('moře 1', 9.6)):
    platno(s_, R(x, hy, 1.6, 0), .55, .8, True)
d = Davka('Obrazy', KV)
obraz_(d, 'obraz 3', R(9.4, g((0, 744))[1], 2.0, 0), 1.1, .95)
d.hotovo()

# --- kuchyň 1.05
kx, ky_ = Pg(1084, 368)
d = Davka('Kuchyňská linka', KV)
M0 = 'kuchyň modrá'
xd = g((1222, 0))[0]
HL = .60                                          # hloubka skříněk
Ms, ws = ram(Pg(1016, 434), Pg(1084, 368))        # šikmá stěna s vysokými skříněmi
uh = math.atan2(Ms[1][0], Ms[0][0])
tl = HL * math.tan(uh / 2)                        # čela šikmé a rovné části se potkají takhle daleko od rohu
wc = ws - tl                                      # délka čela vysokých skříní


def uchyt(x0, x1, z, M=None, y=-HL):
    d.box('nerez', x0, x1, y - .028, y - .040, z, z + .012, M=M)
    for x in (x0 + .03, x1 - .042):
        d.box('nerez', x, x + .012, y, y - .03, z, z + .012, M=M)


# vysoké skříně: otevřená police, skříň, sloupec s mikrovlnkou a troubou
a1, a2 = wc - 1.19, wc - .60
for z in (.10, .42, .77, 1.12, 1.47, 1.82, 2.18):
    d.box(M0, 0, a1, -.02, -HL, z, z + .02, M=Ms)
d.box(M0, 0, .02, 0, -HL, .10, 2.20, M=Ms); d.box(M0, .02, a1, 0, -.02, .10, 2.20, M=Ms)
d.box(M0, a1, wc, 0, -HL + .02, .10, 2.20, M=Ms)
for x0_, x1_, meze in ((a1, a2, (.10, 1.655, 2.20)), (a2, wc, (.10, .43))):
    for z0_, z1_ in zip(meze, meze[1:]):
        d.box(M0, x0_ + .002, x1_ - .002, -HL + .02, -HL, z0_ + .002, z1_ - .002, M=Ms)
d.box(M0, a2 + .002, wc - .002, -HL + .02, -HL, 1.657, 2.198, M=Ms)
uchyt(a1 + .10, a2 - .06, .92, Ms); uchyt(a1 + .10, a2 - .06, 1.70, Ms); uchyt(a2 + .10, wc - .10, .36, Ms); uchyt(a2 + .10, wc - .10, 1.70, Ms)
b0, b1 = a2 + .003, wc - .003
d.box('nerez', b0, b1, -HL + .02, -HL - .004, .435, 1.125, M=Ms); d.box('lesk černý', b0 + .01, b1 - .01, -HL, -HL - .012, .475, .955, M=Ms)
uchyt(b0 + .04, b1 - .04, .93, Ms, -HL - .012); d.box('lesk černý', b0 + .18, b1 - .18, -HL, -HL - .007, 1.06, 1.10, M=Ms)
for x in (.22, .33):
    d.valec('nerez', Ms @ Vector((b0 + x, -HL, 1.02)), Ms @ Vector((b0 + x, -HL - .03, 1.02)), .018, 16)
d.box('nerez', b0, b1, -HL + .02, -HL - .004, 1.135, 1.65, M=Ms); d.box('lesk černý', b0 + .01, b1 - .01, -HL, -HL - .012, 1.24, 1.55, M=Ms)
# klín v rohu a bočnice, o kterou se opírá pracovní deska
P_ = Ms @ Vector((wc, -HL, 0)); xl = kx + tl
kl = [(P_.x, P_.y), (xl, ky_), (kx, ky_)]
d._pridej(M0, [(x, y, z) for z in (.10, 2.20) for x, y in kl], [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)])
d.box(M0, xl, xl + .03, ky_, ky_ - HL - .02, .10, 2.22)
d.box('nerez', 0, wc, -.05, -HL + .05, 0, .10, M=Ms)
# rovná část: zásuvky, myčka, dřez; pracovní deska končí u bočnice
xl += .03; xk_ = xd - .1; dx = xk_ - xl
d.box(M0, xl, xk_, ky_, ky_ - HL + .02, .10, .87); d.box('nerez', kx + .1, xk_, ky_ - .05, ky_ - HL + .05, 0, .10)
d.box('žula', xl, xd - .08, ky_, ky_ - .63, .87, .91); d.box('bílá lesklá', xl, xk_, ky_, ky_ - .012, .91, 1.45)
c0, c1, c2 = xl + .40 * dx, xl + .70 * dx, xl + .94 * dx
celo = lambda x0, x1, z0, z1, m=M0: d.box(m, x0 + .002, x1 - .002, ky_ - HL + .02, ky_ - HL, z0 + .002, z1 - .002)
Mk = Matrix.Translation((0, ky_, 0))
for z0_, z1_ in ((.10, .40), (.40, .69), (.69, .865)):
    celo(xl, c0, z0_, z1_); uchyt(xl + .12, c0 - .12, z1_ - .06, Mk)
celo(c0, c1, .10, .72); celo(c0, c1, .72, .865, 'nerez'); d.box('lesk černý', c0 + .2, c1 - .2, ky_ - HL, ky_ - HL - .003, .77, .82)
celo(c1, c2, .10, .865); uchyt(c1 + .08, c2 - .08, .80, Mk); celo(c2, xk_, .10, .865)
xs = (c1 + c2) / 2
d.box('nerez', xs - .20, xs + .20, ky_ - .16, ky_ - .50, .905, .912); d.box('černá', xs - .18, xs + .18, ky_ - .18, ky_ - .48, .912, .9125)
d.valec('nerez', (xs + .1, ky_ - .10, .91), (xs + .1, ky_ - .10, 1.17), .014); d.valec('nerez', (xs + .1, ky_ - .10, 1.17), (xs + .02, ky_ - .30, 1.17), .012)
for f0, f1 in ((0, .4), (.4, .6), (.6, 1)):
    x0_, x1_ = xl + f0 * dx, xl + f1 * dx - .004
    d.box('bílá nábytek', x0_, x1_, ky_, ky_ - .355, 1.45, 1.84); d.box('nerez', x0_, x1_, ky_ - .355, ky_ - .372, 1.45, 1.84)
    d.box('sklo mléčné', x0_ + .025, x1_ - .025, ky_ - .37, ky_ - .375, 1.475, 1.815); d.box(M0, x0_, x1_, ky_, ky_ - .37, 1.85, 2.20)
    for z in (1.48, 1.90):
        uchyt(x0_ + .1, x1_ - .1, z, Mk, -.372)
# u východní stěny: lednice a spodní skříňky pod oknem
ex = g((1314, 0))[0]
yl, yk1 = ky_ - .30, g((0, 542))[1]               # úzká skříňka u spíže, pak lednice 90 cm, pak skříňky pod oknem
ys = yl - .88
Mv, _ = ram((ex, ky_), (ex, yk1))                 # místní x jde od spíže k terase, místnost je na straně -y
d.box(M0, .01, .29, 0, -HL + .02, .0, 1.74, M=Mv)
for z0_, z1_ in ((.08, .90), (.90, 1.74)):
    d.box(M0, .012, .288, -HL + .02, -HL, z0_ + .002, z1_ - .002, M=Mv)
uchyt(.04, .26, .84, Mv); uchyt(.04, .26, .95, Mv)
fx = .31
d.box('nerez', fx, fx + .86, -.17, -.64, .02, 1.78, M=Mv)
d.box('nerez tmavá', fx, fx + .355, -.64, -.71, .06, 1.78, M=Mv); d.box('nerez tmavá', fx + .361, fx + .86, -.64, -.71, .06, 1.78, M=Mv)
for x in (fx + .325, fx + .395):
    d.box('nerez', x - .014, x + .014, -.745, -.765, .42, 1.52, M=Mv)
    for z in (.45, 1.47):
        d.box('nerez', x - .010, x + .010, -.71, -.75, z, z + .03, M=Mv)
d.box('nerez', fx + .03, fx + .285, -.71, -.716, .82, 1.22, M=Mv); d.box('lesk černý', fx + .045, fx + .27, -.716, -.719, 1.09, 1.20, M=Mv); d.box('černá', fx + .045, fx + .27, -.716, -.718, .84, 1.07, M=Mv)
d.box('nerez', fx + .09, fx + .22, -.716, -.735, .845, .86, M=Mv)
d.box('nerez', fx + .425, fx + .835, -.71, -.714, .80, 1.22, M=Mv); d.box('nerez tmavá', fx + .44, fx + .82, -.714, -.720, .815, 1.205, M=Mv); d.box('nerez', fx + .53, fx + .73, -.72, -.735, 1.10, 1.17, M=Mv)
cx0, cx1 = -(ys - ky_) + .01, ky_ - yk1
d.box(M0, cx0, cx1 - .02, 0, -HL + .02, .10, .87, M=Mv); d.box('žula', cx0 - .005, cx1, 0, -.63, .87, .91, M=Mv); d.box('nerez', cx0, cx1 - .04, -.05, -HL + .05, 0, .10, M=Mv)
for i in range(3):
    a0, a1_ = cx0 + i * (cx1 - .02 - cx0) / 3, cx0 + (i + 1) * (cx1 - .02 - cx0) / 3
    for z0_, z1_ in ((.10, .40), (.40, .69), (.69, .865)):
        d.box(M0, a0 + .002, a1_ - .002, -HL + .02, -HL, z0_ + .002, z1_ - .002, M=Mv); uchyt(a0 + .13, a1_ - .13, z1_ - .06, Mv)
d.box('černá', cx0 + .05, cx0 + .50, -.12, -.46, .925, 1.16, M=Mv); d.box('lesk černý', cx0 + .07, cx0 + .38, -.46, -.463, .95, 1.13, M=Mv)   # malá trouba na lince
# záclona od stropu k pracovní desce, zvlněná plachta
nz = 260; y0_, y1_ = ky_ - .62, yk1 - .12     # sever zakrývá lednice
vl_ = [(ex - .10 + .030 * math.sin(i * .62) + .012 * math.sin(i * .23 + 1), y0_ + (y1_ - y0_) * i / nz) for i in range(nz + 1)]
o = objekt('Záclona kuchyň', [(x, y, z) for z in (.93, SV - .015) for x, y in vl_], [(i, i + 1, nz + 2 + i, nz + 1 + i) for i in range(nz)], 'voál', KV)
for p in o.data.polygons:
    p.use_smooth = True
d.box('bílá nábytek', ex - .06, ex - .14, y0_, y1_, SV - .02, SV - .002)
# hodiny nade dveřmi do spíže, vypínače a zásuvky
hx_, hz = 16.73, 2.33
for mt, r, t in (('bílá lesklá', .170, .020), ('kuchyň modrá', .165, .026), ('nerez tmavá', .130, .027)):
    d.valec(mt, (hx_, ky_, hz), (hx_, ky_ - t, hz), r, 48)
Mh = Matrix.Translation((hx_, ky_ - .028, hz))
for i in range(12):
    d.box('bílá lesklá', -.004, .004, 0, -.002, .095, .120, M=Mh @ Matrix.Rotation(i * math.pi / 6, 4, 'Y'))
d.box('bílá lesklá', -.004, .004, -.002, -.004, -.015, .075, M=Mh @ Matrix.Rotation(math.radians(135), 4, 'Y')); d.box('bílá lesklá', -.003, .003, -.004, -.006, -.02, .105, M=Mh @ Matrix.Rotation(math.radians(125), 4, 'Y'))
for M_, n_ in ((ram((W0 := Pg(1016, 0)[0], -6.335), (W0, -6.48))[0], 2), (ram((W0, -5.14), (W0, -5.22))[0], 1), (Matrix.Translation((xl, ky_ - .36, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), 2), (Matrix.Translation((xk_ - .22, ky_ - .012, 0)), 1)):
    for i in range(n_):
        z = 1.20 if M_ is not None and n_ and abs(M_.translation.x - W0) < .01 else 1.06
        d.box('nerez', i * .072, i * .072 + .071, .0, -.008, z, z + .08, M=M_ if abs(M_.translation.x - W0) > .01 else M_ @ Matrix.Rotation(0, 4, 'Z') @ Matrix.Scale(-1, 4, (0, 1, 0)))
        d.box('bílá lesklá', i * .072 + .013, i * .072 + .058, -.008, -.012, z + .014, z + .066, M=M_ if abs(M_.translation.x - W0) > .01 else M_ @ Matrix.Scale(-1, 4, (0, 1, 0)))
# ostrůvek: poloha a rozměry dopočítané z fotek 12 a 13; na jihu volno k prosklené stěně na terasu
ix0, ix1 = 14.42, 16.07
iy1 = ky_ - .63 - .85; iy0 = iy1 - .95            # ulička 85 cm od pracovní desky linky
d.box('žula', ix0, ix1, iy0, iy1, .87, .91)
d.box(M0, ix0 + .02, ix1 - .02, iy0 + .32, iy1 - .02, 0, .87)
for x in (ix0 + .02, ix1 - .08):                  # bočnice drží přesah desky nad barovkami
    d.box(M0, x, x + .06, iy0 + .02, iy0 + .33, 0, .87)
vx, vy = ix0 + .52, (iy0 + iy1) / 2 + .10         # varná deska u západního konce, digestoř nad ní
d.box('lesk černý', vx - .39, vx + .39, vy - .25, vy + .25, .91, .916)
d.box('nerez', vx - .19, vx + .19, vy - .17, vy + .17, 1.72, SV); d.box('nerez', vx - .45, vx + .45, vy - .30, vy + .30, 1.66, 1.72); d.box('sklo', vx - .60, vx + .60, vy - .34, vy + .34, 1.725, 1.735)
d.box('buk', ix1 - .47, ix1 - .05, iy1 - .42, iy1 - .12, .91, .94)
d.hotovo(.002)
sed_, kov = Davka('Barovky', KV), Davka('Barovky kov', KV)
for i in range(3):
    x, y = ix0 + .34 + i * .485, iy0 - .10
    Mb = Matrix.Translation((x, y, 0))
    sed_.box('koženka', -.215, .215, -.19, .20, .615, .665, M=Mb)
    for j in range(3):                            # prošívaný sedák
        for k_ in range(3):
            sed_.box('koženka', -.215 + j * .1435, -.073 + j * .1435, -.17 + k_ * .1235, -.047 + k_ * .1235, .64, .705, M=Mb)
    Mz = Mb @ Matrix.Translation((0, -.20, .60)) @ Matrix.Rotation(math.radians(7), 4, 'X')
    sed_.box('koženka', -.215, .215, -.045, .03, .0, .47, M=Mz)
    kov.valec('chrom', (x, y, 0), (x, y, .012), .205, 48); kov.valec('chrom', (x, y, .012), (x, y, .060), .200, 48, .045); kov.valec('chrom', (x, y, .05), (x, y, .36), .029, 24); kov.valec('chrom', (x, y, .36), (x, y, .62), .021, 24)
    body = [(x - .028, y, .30)] + [(x - .125 * math.cos(t), y + .06 + .15 * math.sin(t), .30) for t in [math.pi * j / 14 for j in range(15)]] + [(x + .028, y, .30)]
    trubka(f'Barovka opěrka {i + 1}', body, .009, 'chrom', KV)
    kov.valec('chrom', (x + .02, y - .02, .61), (x + .15, y - .08, .55), .005, 8); kov.valec('černá', (x + .13, y - .07, .56), (x + .19, y - .10, .53), .011, 10)
mekke(sed_, .028)
for o in kov.hotovo():
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4
print('ostrůvek: k lici jižní zdi', round(iy0 - Pg(0, 576)[1], 2), 'm, za barovkami', round(iy0 - .35 - Pg(0, 576)[1], 2), 'm; délka linky', round(dx, 2))

# --- podlahové lišty v hale, jídelně a kuchyni; vynechají dveře a průchody mezi místnostmi
lis = Davka('Podlahové lišty', KV)
POLY = {m['cislo']: [Pg(*b_) for b_ in m['body']] for m in DATA['prizemi']['mistnosti']}


def uvnitr(p, body):
    r = False
    for (ax, ay), (bx_, by_) in zip(body, body[1:] + body[:1]):
        if (ay > p[1]) != (by_ > p[1]) and p[0] < (bx_ - ax) * (p[1] - ay) / (by_ - ay) + ax:
            r = not r
    return r


def v_otvoru(p):
    for a_, b_, z0_, z1_, pt, hh in otvory:
        if pt == 'g' and z0_ < .1:
            a_, u = Vector(a_[:2]), Vector(b_[:2]) - Vector(a_[:2]); t = (Vector(p) - a_).dot(u) / u.length
            if -.075 < t < u.length + .075 and (Vector(p) - a_ - u.normalized() * t).length < .40:
                return True
    return False


for c in ('1.03', '1.04', '1.05'):
    bd = POLY[c]
    for A_, B_ in zip(bd, bd[1:] + bd[:1]):
        A_, B_ = Vector(A_), Vector(B_); u = (B_ - A_).normalized(); ven_ = Vector((u.y, -u.x))
        if uvnitr((A_ + B_) / 2 + ven_ * .01, bd):
            ven_ = -ven_
        n_ = max(1, round((B_ - A_).length / .02)); beh = None
        for j in range(n_ + 1):
            p = A_ + (B_ - A_) * min(1, (j + .5) / n_)
            zed = j < n_ and not v_otvoru(p) and not any(uvnitr(p + ven_ * .05, q_) for k_, q_ in POLY.items() if k_ != c)
            if zed and beh is None:
                beh = j
            if not zed and beh is not None:
                a_, b_ = A_ + (B_ - A_) * beh / n_, A_ + (B_ - A_) * j / n_
                Ml, w_ = ram(a_, b_); zn_ = 1 if Vector((-u.y, u.x)).dot(ven_) < 0 else -1
                lis.box('stupně', 0, w_, 0, zn_ * .014, .003, .055, M=Ml); beh = None
lis.hotovo()

# --- drobnosti na stěnách haly podle fotky 8
d = Davka('Hala vypínače', KV)


def krabicka(M, n=1, z=1.16, mt='bílá lesklá', v=.08):
    """Vypínače n vedle sebe; líc zdi je v rovině y = 0 a místnost na straně +y."""
    for i in range(n):
        x = (i - n / 2) * .072
        d.box('nerez', x, x + .071, 0, .008, z - v / 2, z + v / 2, M=M); d.box(mt, x + .013, x + .058, .008, .012, z - v / 2 + .014, z + v / 2 - .014, M=M)


for y, z in ((-9.67, .93), (-9.07, 1.47), (-8.37, 2.06), (-7.79, 2.58)):   # světýlka podél schodů
    krabicka(R(5.53, y, 0, -90), 1, z, 'světlo'); svetlo(f'Schody {z}', (5.60, y, z), .5, .02)
krabicka(R(5.53, -9.98, 0, -90), 1, 1.40, 'nerez')
krabicka(R(5.27, -10.09, 0, 180), 2, 1.10); d.box('bílá nábytek', 5.31, 5.47, -10.09, -10.094, .34, .50)
krabicka(R(x1, -10.02, 0, 90), 2, 1.13); krabicka(R(x1, -10.60, 0, 90), 3, 1.17); krabicka(R(x1, -10.40, 0, 90), 2, .22)
d.box('černá', x1, x1 - .025, -10.22, -10.42, 1.17, 1.28); d.box('lesk černý', x1 - .025, x1 - .027, -10.24, -10.40, 1.185, 1.265)
d.box('černá', x1, x1 - .11, -10.10, -10.36, .80, 1.06)          # reproduktor
krabicka(R(8.13, ky, 0, 180), 1, 1.17)
d.hotovo(.001)

# --- spíž, technické zázemí
d = Davka('Regály spíž', KV)
sx0, sy0 = Pg(1181, 210); sx1, sy1 = Pg(1314, 356)
for z in (.12, .55, .98, 1.42, 1.86):
    d.box('smrk', sx0, sx0 + .45, sy0, sy1 + .75, z, z + .03); d.box('zinek', sx1 - .45, sx1, sy0, sy1 + .1, z, z + .03); d.box('zinek', sx0 + .45, sx1 - .45, sy0, sy0 - .42, z, z + .03)
for x, y in ((sx0 + .43, sy1 + .77), (sx0 + .43, sy0 - .44), (sx1 - .45, sy1 + .1), (sx1 - .45, sy0 - .44), (sx1 - .02, sy1 + .1)):
    d.box('zinek', x, x + .035, y, y + .035, 0, 1.95)
d.hotovo()
d = Davka('Technika', KV)
tx, ty = Pg(509, 210)
d.valec('bílá nábytek', (tx + .45, ty - .5, .05), (tx + .45, ty - .5, 1.55), .36, 32); d.valec('černá', (tx + .45, ty - .5, 1.55), (tx + .45, ty - .5, 1.68), .37, 32)
d.box('bílá nábytek', tx + .05, tx + .65, ty - 1.65, ty - 1.02, 0, 1.45)
d.valec('červená', (tx + .3, ty - 2.0, 1.7), (tx + .3, ty - 2.0, 2.1), .15, 20)
for k in range(3):
    d.valec('černá', (tx + .15, ty - .4 - .1 * k, 1.75 + .1 * k), (tx + .15, ty - 2.4, 1.75 + .1 * k), .035)
d.hotovo()

# --- skříně podle dat
d = Davka('Vestavěné skříně', KV)
for i, s_ in enumerate(DATA['prizemi']['skrine']):
    (a0, b0), (a1, b1) = Pg(s_['x'], s_['y']), Pg(s_['x'] + s_['sirka'], s_['y'] + s_['vyska'])
    vych = i == 0
    xf = a1 if vych else a0
    d.box('bílá nábytek', a0 + (0 if vych else .04), a1 - (.04 if vych else 0), b0 - .005, b1 + .005, 0, 2.62)
    m_ = (b0 + b1) / 2
    for y2, y3, mt in ((b0, m_, 'zrcadlo' if i else 'dveře dřevo'), (m_, b1, 'zrcadlo')):
        d.box(mt, xf, xf + (-.03 if vych else .03), y2 - .02, y3 + .02, .04, 2.58)
    for y2 in (b0, m_, b1 + .03):
        d.box('nerez', xf - .005, xf + .005, y2, y2 - .03, .0, 2.62)
d.hotovo()

# --- ložnice, pokoj, pracovna
bx, by = Pg(455, 744)
postel(KV, 'Postel ložnice', bx - .3, by + .03, 0, 90, 1.75, 2.12, 'wenge', celo=.95)
d = Davka('Noční stolky', KV)
for sx in (-1.55, .95):
    d.box('wenge', bx + sx - .05, bx + sx + .60, by, by + .42, .10, .20); d.box('látka krémová', bx + sx, bx + sx + .55, by + .02, by + .42, .20, .36); d.box('wenge', bx + sx - .05, bx + sx + .6, by, by + .03, .1, .85)

d.box('wenge', .93, 1.48, -6.95, -6.50, 0, 1.15)     # skříňka vedle dveří do šatny, fotka 17
d.hotovo(.004)
px_, py_ = Pg(945, 461)
postel(KV, 'Postel pokoj', px_ + 2.6, g((0, 356))[1] + .55, 0, 180, 1.2, 2.05, 'třešeň')
d = Davka('Pracovna', KV)
wx, wy = Pg(768, 210); wx1, _ = Pg(933, 210)
d.box('wenge', wx, wx + .35, wy - .9, wy - 3.1, 0, .06)
for i in range(6):
    d.box('wenge', wx, wx + .35, wy - .9 - i * .44, wy - .93 - i * .44, 0, 2.3)
for z in (.4, .8, 1.2, 1.6, 2.0, 2.28):
    d.box('wenge', wx, wx + .35, wy - .9, wy - 3.12, z, z + .025)
d.box('wenge', wx1 - .65, wx1, wy - .5, wy - 2.1, .72, .75); d.box('wenge', wx1 - .62, wx1, wy - .5, wy - .92, 0, .72); d.box('wenge', wx1 - .62, wx1, wy - 2.06, wy - 2.1, 0, .72)
d.box('wenge', wx1 - .28, wx1, wy - .7, wy - 1.9, 1.45, 1.47); d.box('wenge', wx1 - .28, wx1, wy - .7, wy - 1.9, 1.76, 1.78)
for i in range(4):
    d.box('wenge', wx1 - .28, wx1, wy - .7 - i * .393, wy - .72 - i * .393, 1.45, 1.78)
d.box('wenge', wx1 - 1.05, wx1 - .65, wy - 1.2, wy - 1.6, .43, .46)
for sx in (0, .37):
    for sy in (0, .37):
        d.box('wenge', wx1 - 1.05 + sx, wx1 - 1.02 + sx, wy - 1.2 - sy, wy - 1.23 - sy, 0, .43)
d.box('wenge', wx1 - 1.05, wx1 - 1.02, wy - 1.2, wy - 1.6, .46, .92)
d.hotovo()

# --- radiátory pod okny
d = Davka('Radiátory', KV)
for i in (0, 1, 2):
    o = DATA['prizemi']['okna'][i]; (p0, q0), (p1, _) = g(o['od']), g(o['do'])
    d.box('bílá lesklá', p0, p1, -.56, -.64, .18, .75)
o = DATA['prizemi']['okna'][3]; q0, q1 = g(o['od'])[1], g(o['do'])[1]
d.box('bílá lesklá', .47, .55, q0 - .4, q1 + .4, .18, .80)
d.hotovo(.01)

# --- koupelny
def wc(d, x, y, u):
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(u), 4, 'Z')
    ms = bmesh.new(); bmesh.ops.create_uvsphere(ms, u_segments=24, v_segments=12, radius=1)
    V = [M @ Vector((.27 + v.co.x * .27, v.co.y * .18, min(.42, .42 + v.co.z * .30))) for v in ms.verts]
    d._pridej('bílá lesklá', V, [tuple(v.index for v in f.verts) for f in ms.faces]); ms.free()


d = Davka('Koupelna 1.11', KV)
cx, cy = Pg(316, 210); cx1, cy1 = Pg(497, 392)
d.box('obklad šedý', cx, cx + .012, cy - .02, cy1 + .02, 0, 1.55); d.box('obklad šedý', cx1 - .012, cx1, cy - 1.75, cy1 + .02, 0, 1.55)
d.box('obklad šedý', cx, cx + 1.0, cy, cy - .012, 0, 2.2)
d.box('bílá lesklá', cx + .02, cx + .55, cy - 1.25, cy1 + .15, .28, .84); d.box('žula', cx + .012, cx + .57, cy - 1.22, cy1 + .13, .84, .87)
d.box('zrcadlo', cx + .012, cx + .025, cy - 1.3, cy1 + .2, 1.2, 2.05); d.box('bílá lesklá', cx + .12, cx + .48, cy - 1.8, cy - 2.4, .87, .92)
d.box('bílá lesklá', cx + .01, cx + .95, cy - .02, cy - 1.0, .0, .10); d.box('sklo', cx + .95, cx + .96, cy - .02, cy - 1.0, .1, 2.0); d.box('sklo', cx + .02, cx + .95, cy - 1.0, cy - 1.01, .1, 2.0)
d.box('dlažba tmavá', cx1 - .80, cx1 - .01, cy - .02, cy - .10, 0, .58); d.box('dlažba tmavá', cx1 - .80, cx1 - .01, cy - 1.72, cy - 1.80, 0, .58); d.box('dlažba tmavá', cx1 - .82, cx1 - .74, cy - .02, cy - 1.80, 0, .58)
d.box('bílá lesklá', cx1 - .74, cx1 - .02, cy - .10, cy - 1.72, .18, .24)
for e in ((cx1 - .82, cx1 - .72, cy - .02, cy - 1.8), (cx1 - .1, cx1 - .01, cy - .02, cy - 1.8), (cx1 - .8, cx1, cy - .02, cy - .12), (cx1 - .8, cx1, cy - 1.7, cy - 1.8)):
    d.box('bílá lesklá', *e, .56, .60)
wc(d, cx1 - .02, cy - 2.18, 180); wc(d, cx1 - .02, cy - 2.80, 180)
d.hotovo(.006)
d = Davka('Koupelna 1.12', KV)
cx, cy = Pg(509, 402); cx1, cy1 = Pg(595, 538)
d.box('obklad šedý', cx, cx + .012, cy, cy1, 0, 1.6); d.box('obklad šedý', cx, cx1, cy1, cy1 + .012, 0, 2.3)
d.box('bílá lesklá', cx, cx + .4, cy - .95, cy - 1.5, .1, .84); d.box('bílá lesklá', cx, cx + .46, cy - .92, cy - 1.53, .80, .88); d.box('zrcadlo', cx + .012, cx + .02, cy - .95, cy - 1.5, 1.1, 1.9)
d.box('sklo', cx, cx1, cy1 + .85, cy1 + .86, .05, 2.0); wc(d, cx + .02, cy - .45, 0)
d.hotovo(.006)
d = Davka('Koupelna 2.05', KW)
(cx, cy), (cx1, cy1) = a((478, 275)), a((625, 494))
T = Matrix.Translation((0, 0, STROP))
d.box('obklad limetka', cx, cx + .012, YS, cy1, 0, 1.2, M=T); d.box('obklad limetka', cx, cx1, cy1, cy1 + .012, 0, 1.2, M=T); d.box('obklad vínový', cx, cx + .95, cy1 + .012, cy1 + .02, 0, 2.0, M=T)
d.box('bílá lesklá', cx + .02, cx + .9, cy1 + .02, cy1 + .9, 0, .14, M=T); d.box('sklo', cx + .9, cx + .91, cy1 + .02, cy1 + .9, .14, 1.95, M=T); d.box('sklo', cx + .02, cx + .9, cy1 + .9, cy1 + .91, .14, 1.95, M=T)
d.box('bílá lesklá', cx + .01, cx + .42, cy1 + 1.05, cy1 + 1.75, .08, .82, M=T); d.box('bílá lesklá', cx + .01, cx + .48, cy1 + 1.02, cy1 + 1.78, .82, .88, M=T); d.box('zrcadlo', cx + .012, cx + .02, cy1 + 1.1, cy1 + 1.7, 1.1, 1.75, M=T)
d.hotovo(.006)

# --- podkroví
Z2 = STROP
postel(KW, 'Postel 2.02', 5.25, -7.2, Z2, 180, 1.8, 2.05, 'smrk', celo=.42, noha=False)
postel(KW, 'Postel 2.03', L - .5, -3.0, Z2, 180, 1.6, 2.05, 'buk', celo=.75)
postel(KW, 'Postel 2.04', L - .5, -8.0, Z2, 180, .95, 2.05, 'buk', celo=.75)


def kreslo(jm, x, y, u, w, mat, drevo=None, v=.85):
    d, b, M = polozka(KW, jm, x, y, Z2, u)
    b(mat, 0, .85, -w / 2, w / 2, .12, .42); b(mat, -.12, .16, -w / 2, w / 2, .15, v)
    for s_ in (-1, 1):
        b(mat, 0, .82, s_ * w / 2, s_ * (w / 2 + .16), .1, .60)
        if drevo:
            b(drevo, .74, .84, s_ * w / 2, s_ * (w / 2 + .17), 0, .56)
    n_ = max(1, round(w / .62))
    for i in range(n_):
        b(mat, .12, .84, -w / 2 + i * w / n_ + .01, -w / 2 + (i + 1) * w / n_ - .01, .42, .52)
    d.hotovo(.05)


kreslo('Pohovka galerie', 7.3, -1.25, -90, 1.7, 'kůže tmavá', 'stupně'); kreslo('Křeslo galerie', 10.45, -2.3, 180, .62, 'kůže tmavá', 'stupně')
kreslo('Pohovka 2.04', 13.6, -5.12, -90, 1.4, 'látka krémová'); kreslo('Křeslo 2.03', 12.3, -1.9, -45, .6, 'látka tmavá')
d, b, M = polozka(KW, 'Stolek galerie', 7.5, -2.95, Z2, 0)
b('stupně', -.75, .75, -.35, .35, .56, .60)
for sx in (-.68, .62):
    for sy in (-.3, .24):
        b('stupně', sx, sx + .06, sy, sy + .06, 0, .56)
d.hotovo(.005)
d = Davka('Skříňky podkroví', KW)
d.box('buk', 5.25, 4.75, -4.95, -5.95, Z2, Z2 + 1.9); d.box('buk', 5.27, 4.82, -8.4, -8.85, Z2, Z2 + .9)
d.box('buk', 14.75, 15.55, -4.90, -5.30, Z2, Z2 + .7); d.box('wenge', 14.78, 15.14, -5.30, -5.305, Z2 + .05, Z2 + .65)
d.box('bílá nábytek', .46, 1.0, -4.0, -5.6, Z2, Z2 + .72)
d.box('buk', 16.4, 17.3, -5.75, -6.15, Z2, Z2 + 1.1)
d.hotovo(.004)

# --- bodová světla na lankách
d = Davka('Svítidla', KV)


def bodovky(p, q, n, z, dolu=.0, w=18):
    p, q = Vector((*p, z)), Vector((*q, z))
    for s_ in (-.04, .04):
        d.valec('nerez', p + Vector((0, 0, s_)), q + Vector((0, 0, s_)), .002, 4)
    for i in range(n):
        c = p.lerp(q, (i + .5) / n)
        if dolu:
            d.valec('nerez', c, c - Vector((0, 0, dolu)), .002, 4)
        c = c - Vector((0, 0, dolu))
        d.valec('nerez', c, c - Vector((0, 0, .05)), .012, 10); d.valec('světlo', c - Vector((0, 0, .05)), c - Vector((0, 0, .10)), .018, 10, .026)
        svetlo(f'Bodovka {len(KL.objects)}', c - Vector((0, 0, .14)), w)


def lanko(p, q, zavesna, nahoru, z=3.50, dolu=.80):
    """Dvě napnutá lanka se závěsnými světly a s bodovkami svítícími na strop; polohy v metrech od bodu p."""
    p, q = Vector((*p, z)), Vector((*q, z)); e = (q - p).normalized()
    for s_ in (0, .08):
        d.valec('nerez', p + Vector((0, 0, s_)), q + Vector((0, 0, s_)), .002, 4)
    for t in zavesna:
        c = p + e * t; k = c - Vector((0, 0, dolu))
        for s_ in (0, .08):
            d.valec('nerez', c + Vector((0, 0, s_)), k, .0015, 4)
        d.valec('nerez', k, k - Vector((0, 0, .04)), .011, 12); d.valec('světlo', k - Vector((0, 0, .04)), k - Vector((0, 0, .13)), .016, 20, .038)
        svetlo(f'Závěs {len(KL.objects)}', k - Vector((0, 0, .17)), 12, .035)
    for t in nahoru:
        c = p + e * t
        d.valec('nerez', c - Vector((0, 0, .06)), c + Vector((0, 0, .01)), .010, 12); d.valec('světlo', c + Vector((0, 0, .01)), c + Vector((0, 0, .05)), .012, 12, .024)
        svetlo(f'Bodovka {len(KL.objects)}', c + Vector((0, 0, .09)), 9)


lanko((x0 + .30, y1 + .02), (x0 + .30, y0 - .02), (.66, 2.74, 4.79), (1.70, 3.76))
lanko((x0 + .02, y1 + .30), (x1 - .02, y1 + .30), (2.50, 3.75, 5.00), (1.50, 4.40))
bodovky((5.6, -7.2), (10.0, -7.2), 4, 4.9); bodovky((5.6, -3.6), (10.7, -3.6), 4, 5.2)
for c, w in (('1.01', 40), ('1.02', 60), ('1.07', 50), ('1.08', 50), ('1.09', 60), ('1.10', 40), ('1.11', 60), ('1.12', 35), ('1.13', 35), ('1.06', 35)):
    m = next(m for m in DATA['prizemi']['mistnosti'] if m['cislo'] == c)
    p = Pg(*m['popisek'])
    d.valec('světlo', (*p, 2.60), (*p, 2.67), .06, 20); d.valec('nerez', (*p, 2.66), (*p, 2.70), .07, 20)
    svetlo(f'Strop {c}', (*p, 2.45), w, .08)
# zapuštěné čtvercové bodovky; v kuchyni polohy dopočítané z fotky 12
for x, y in ((14.7, -3.95), (15.8, -3.95), (16.9, -3.95), (13.4, -5.1), (13.05, -6.1), (14.15, -6.1), (15.25, -6.1), (16.4, -6.1), Pg(1100, 640), Pg(1000, 640)):
    d.box('nerez', x - .048, x + .048, y - .048, y + .048, SV - .005, SV + .001); d.box('světlo', x - .032, x + .032, y - .032, y + .032, SV - .007, SV - .004)
    svetlo(f'Podhled {x:.1f} {y:.1f}', (x, y, SV - .02), 34)
    li = bpy.data.objects[f'Podhled {x:.1f} {y:.1f}'].data; li.type = 'SPOT'; li = bpy.data.objects[f'Podhled {x:.1f} {y:.1f}'].data
    li.spot_size, li.spot_blend = math.radians(150), .9
# měkké doplňkové světlo kuchyně míří na strop; pro kameru je neviditelné
li = bpy.data.lights.new('Kuchyň odraz od stropu', 'AREA'); li.shape = 'RECTANGLE'; li.size, li.size_y, li.energy, li.color = 3.6, 2.4, 34, (1, .95, .88)
o = bpy.data.objects.new('Kuchyň odraz od stropu', li); o.location = (15.2, -4.9, 2.25); o.rotation_euler = (math.pi, 0, 0); KL.objects.link(o)
o.visible_camera = o.visible_glossy = False
for x, y in ((2.8, -5.2), (14.6, -3.0), (14.6, -7.3), (4.2, -2.6)):
    d.valec('světlo', (x, y, 5.44), (x, y, 5.455), .04, 16); svetlo(f'Podkroví {x}{y}', (x, y, 5.2), 60, .06)
d.hotovo()
