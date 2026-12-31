"""Postaví 3D model domu Trojanovice 495 a uloží trojanovice495.blend.

    blender -b --factory-startup -P model3d/postav.py

Souřadnice v metrech: počátek je vnější severozápadní roh domu na podlaze
přízemí (±0 = 548,00 m n. m.), +X míří po výkresu doprava (azimut 146°),
+Y k vstupu (azimut 56°), +Z nahoru. Co je změřené a co odhad: viz README.md.
"""
import bpy, bmesh, math, json, os, subprocess, sys
from mathutils import Vector, Matrix, noise
ZDE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ZDE)
from pomocne import *
from pomocne import _b

bpy.ops.wm.read_factory_settings(use_empty=True)
DATA = json.loads(subprocess.run(['node', '--experimental-strip-types', '--no-warnings', os.path.join(ZDE, 'data.mjs')],
                                 capture_output=True, text=True, encoding='utf8', check=True).stdout)
udelej_materialy()

# ---------------------------------------------------------------- rozměry
L, D = 18.38, 10.32                      # hlavní kvádr (kóty podkroví)
KX0, KX1, KY = 1.62, 1.62 + 7.13, -16.01  # křídlo obytné haly
PRESAH = 1.285
Z_OKAP, Z_ZLOM, Z_HREBEN = 2.825, 3.57, 7.195
Z_KRIDLO, Z_VALBA = 6.00, 6.08
SV, STROP = 2.70, 3.00
KRYTI = .22                              # latě a tašky nad krokvemi
PRIZ = (1053 / L, 590 / D)               # px/m přízemí
POD = (1180 / L, 666 / D)


def g(p):
    return ((p[0] - 291) / PRIZ[0], -(p[1] - 180) / PRIZ[1])


def a(p):
    return ((p[0] - 284) / POD[0], -(p[1] - 247) / POD[1])


def teren(x, y):
    """Terén z kót UT v řezech: -0,15 u vstupu, -0,55 na jihu, -1,00 na západě."""
    s = lambda t: (lambda c: c * c * (3 - 2 * c))(min(1, max(0, t)))
    z = -.15 - .85 * s((5 - x) / 6) * s((1 - y) / 5) * s((y + 14) / 6 + 1)
    z -= .40 * s((-y - 9) / 6) * s((14 - x) / 6) * (1 - .6 * s((5 - x) / 6))
    d = max(0, math.hypot(x - 14, y) - 40)
    return z + d * .012 * math.sin(x * .021 + 1) * math.cos(y * .017) - .010 * max(0, -y - 25)


K = {n: kolekce(n) for n in ('01 Přízemí', '02 Podkroví', '03 Krov', '04 Střecha', '05 Okna a dveře', '06 Vybavení přízemí',
                              '07 Vybavení podkroví', '08 Garáž', '09 Garáž střecha', '10 Terén a cesty', '11 Zeleň', '12 Světla a kamery')}
K1, K2, KK, KS, KO, KV, KW, KG, KH, KT, KZ, KL = K.values()


# ---------------------------------------------------------------- střecha s polovalbou
def deska(jm, body, mat, kol, t=KRYTI):
    n = len(body)
    v = [Vector(b) for b in body] + [Vector(b) + Vector((0, 0, t)) for b in body]
    f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return srovnej_normaly(objekt(jm, v, f, mat, kol))


def rub(o, mat):
    """Spodní líc střešní desky dostane materiál interiéru."""
    o.data.materials.append(MAT[mat])
    for p in o.data.polygons:
        if p.normal.z < -.3:
            p.material_index = 1


def hrebenace(d, p, q, krok=.38, m=28):
    """Oblé hřebenáče: tašky se překrývají odspodu nahoru, spodní okraj mají zesílený, konce jsou zaoblené (fotky 2, 4 a 27)."""
    p, q = (p, q) if p.z <= q.z else (q, p)
    u = (q - p).normalized(); L_ = (q - p).length; n = max(1, round(L_ / krok)); krok = L_ / n
    e1 = u.cross(Vector((0, 0, 1))).normalized(); e2 = e1.cross(u)

    def plast(prstence):
        V = [p + u * s_ + (e1 * math.cos(2 * math.pi * i / m) + e2 * math.sin(2 * math.pi * i / m)) * r_ for s_, r_ in prstence for i in range(m)]
        k = len(prstence) - 1
        d._pridej('hřebenáče', V, [(j * m + i, j * m + (i + 1) % m, j * m + m + (i + 1) % m, j * m + m + i) for j in range(k) for i in range(m)], k * m)
    for i in range(n):
        s0 = i * krok; konec = s0 + krok + (.05 if i < n - 1 else 0)
        plast([(s0 + .012, .104), (s0, .110), (s0, .126), (s0 + .008, .131), (s0 + .030, .131), (s0 + .042, .124), (konec, .112)])
    oblouk = [math.pi / 2 * i / 7 for i in range(8)]
    plast([(.02 - .10 * math.cos(w), max(.001, .124 * math.sin(w))) for w in oblouk]); plast([(L_ + .09 * math.cos(w), max(.001, .113 * math.sin(w))) for w in oblouk[::-1]])


class Strecha:
    """Sedlová střecha s polovalbami a stříškou pod štítem. Lom u okapu má jen severovýchodní plocha (+Y), jihozápadní je jedna rovina (fotka 5)."""

    def __init__(s, x0, x1, y0, y1, pr, okap, zlom, hreben, valba, pstit=.31, bvalby=1.67):
        s.__dict__.update(locals())
        s.ys = (y0 + y1) / 2
        s.sk = (hreben - zlom) / ((y1 - y0) / 2)
        s.skz = {1: s.sk, -1: (hreben - okap) / ((y1 - y0) / 2 + pr)}      # sklon hlavní plochy na každé straně
        s.yv = {zn: (hreben - valba) / s.skz[zn] for zn in (1, -1)}
        s.sks = (zlom - okap) / pr                                         # stříška pod štítem a okap za lomem
        s.zzed = {1: zlom, -1: okap + pr * s.skz[-1]}                      # výška plochy nad lícem zdi

    def naroz(s, zn, d):
        """y nároží stříšky ve vzdálenosti d od jejího okapu"""
        return (s.y1 if zn > 0 else s.y0) + zn * (s.pr - d * (1 if zn > 0 else s.sks / s.skz[-1]))

    def pod(s, jm='pod'):
        o = profil(jm, [(s.y1 + s.pr, s.okap), (s.y1, s.zlom), (s.ys, s.hreben), (s.y0 - s.pr, s.okap),
                        (s.y0 - s.pr, -3), (s.y1 + s.pr, -3)], 'x', s.x0 - s.pstit, s.x1 + s.pstit)
        for zn, x in ((-1, s.x0), (1, s.x1)):
            rez_rovinou(o, (x + zn * s.pstit, 0, s.valba), Vector((zn * (s.hreben - s.valba), 0, s.pstit + s.bvalby)).normalized())
        return o

    def desky(s, jm, kol):
        P, q, out = s.pr, s.pstit, []
        zq = s.zlom - (s.zlom - s.okap) * q / P
        y, ye, yq, yv = s.y1, s.y1 + P, s.y1 + q, s.ys + s.yv[1]
        hr_ = [(s.x1 - s.bvalby, s.ys, s.hreben), (s.x0 + s.bvalby, s.ys, s.hreben)]
        out.append(deska(f'{jm} okap 1', [(s.x0 - P, ye, s.okap), (s.x1 + P, ye, s.okap), (s.x1 + q, yq, zq), (s.x1 + q, y, s.zlom), (s.x0 - q, y, s.zlom), (s.x0 - q, yq, zq)], 'tašky', kol))
        out.append(deska(f'{jm} plocha 1', [(s.x0 - q, y, s.zlom), (s.x1 + q, y, s.zlom), (s.x1 + q, yv, s.valba)] + hr_ + [(s.x0 - q, yv, s.valba)], 'tašky', kol))
        ye, yq, yv = s.y0 - P, s.naroz(-1, P - q), s.ys - s.yv[-1]
        out.append(deska(f'{jm} plocha -1', [(s.x0 - P, ye, s.okap), (s.x1 + P, ye, s.okap), (s.x1 + q, yq, zq), (s.x1 + q, yv, s.valba)] + hr_ + [(s.x0 - q, yv, s.valba), (s.x0 - q, yq, zq)], 'tašky', kol))
        for zn, x, xh in ((-1, s.x0, s.x0 + s.bvalby), (1, s.x1, s.x1 - s.bvalby)):
            out.append(deska(f'{jm} polovalba {zn}', [(x + zn * q, s.ys - s.yv[-1], s.valba), (x + zn * q, s.ys + s.yv[1], s.valba), (xh, s.ys, s.hreben)], 'tašky', kol))
            out.append(deska(f'{jm} stříška štítu {zn}', [(x + zn * P, s.y0 - P, s.okap), (x + zn * P, s.y1 + P, s.okap), (x, s.y1, s.zlom), (x, s.naroz(-1, P), s.zlom)], 'tašky', kol))
        return out

    def doplnky(s, d):
        t = Vector((0, 0, KRYTI + .02))
        q, zq = s.pstit, s.zlom - (s.zlom - s.okap) * s.pstit / s.pr
        c = lambda p, r: hrebenace(d, Vector(p) + t, Vector(r) + t)
        h0, h1 = (s.x0 + s.bvalby, s.ys, s.hreben), (s.x1 - s.bvalby, s.ys, s.hreben)
        c(h0, h1)
        for zn, x, h in ((-1, s.x0, h0), (1, s.x1, h1)):
            for zy, y in ((1, s.y1), (-1, s.y0)):
                c(h, (x + zn * q, s.ys + zy * s.yv[zy], s.valba))
                c((x + zn * q, s.naroz(zy, s.pr - q), zq), (x + zn * s.pr, y + zy * s.pr, s.okap))
                # větrová prkna štítu
                d.tram('obklad', (x + zn * (q + .015), y, s.zzed[zy] + .06), (x + zn * (q + .015), s.ys + zy * s.yv[zy], s.valba + .06), .03, .30)
                # dřevěné podbití přesahu u štítu
                yz = ((y, s.zzed[zy]), (s.ys + zy * s.yv[zy], s.valba))
                d._pridej('obklad', [(xx, yy, zz - dz) for dz in (.028, .004) for xx, (yy, zz) in ((x, yz[0]), (x + zn * q, yz[0]), (x + zn * q, yz[1]), (x, yz[1]))],
                          [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
            d.box('obklad', x + zn * q, x + zn * (q + .03), s.ys - s.yv[-1], s.ys + s.yv[1], s.valba - .08, s.valba + .20)
            d.valec('okap', (x + zn * (q + .10), s.ys - s.yv[-1], s.valba + .14), (x + zn * (q + .10), s.ys + s.yv[1], s.valba + .14), .055)

    def stit(s, jm, zn, kol, sila=.04, z=None):
        x = s.x0 if zn < 0 else s.x1
        z = s.zlom - .25 if z is None else z
        o = profil(jm, [(s.y1, z), (s.y1, s.zlom), (s.ys, s.hreben), (s.y0, s.zzed[-1]), (s.y0, z)], 'x', x, x + zn * sila, 'obklad', kol)
        rez_rovinou(o, (x + zn * s.pstit, 0, s.valba), Vector((zn * (s.hreben - s.valba), 0, s.pstit + s.bvalby)).normalized())
        uv_metry(o.data)
        return o


hl = Strecha(0, L, -D, 0, PRESAH, Z_OKAP, Z_ZLOM, Z_HREBEN, Z_VALBA)
XS = (KX0 + KX1) / 2
SK = (Z_KRIDLO - Z_OKAP) / ((KX1 - KX0) / 2 + PRESAH)   # křídlo lom nemá
Z_KZ = Z_OKAP + PRESAH * SK                # výška střechy křídla nad lícem zdi
YH = KY + (KX1 - KX0) / 2                # konec hřebene křídla (valba)


def kridlo_pod():
    o = profil('kpod', [(KX0 - PRESAH, Z_OKAP), (KX0, Z_KZ), (XS, Z_KRIDLO), (KX1, Z_KZ), (KX1 + PRESAH, Z_OKAP), (KX1 + PRESAH, -3), (KX0 - PRESAH, -3)],
               'y', hl.ys, KY - PRESAH)
    b = profil('kp2', [(hl.ys + .5, 6.5), (KY + (6.5 - Z_KZ) / SK, 6.5), (KY, Z_KZ), (KY - PRESAH, Z_OKAP), (KY - PRESAH, -4), (hl.ys + .5, -4)],
               'x', KX0 - 3, KX1 + 3)
    return bool_op(o, [b], 'INTERSECT')


mpod, kpod = hl.pod(), kridlo_pod()
desky_hl = hl.desky('Střecha', KS)
for o in desky_hl:
    if ' -1' in o.name and ('okap' in o.name or 'plocha' in o.name):
        bool_op(o, [kpod], smaz=False)
P = PRESAH
yN = hl.ys
desky_kr = [
    deska('Křídlo plocha Z', [(KX0 - P, KY - P, Z_OKAP), (XS, YH, Z_KRIDLO), (XS, yN, Z_KRIDLO), (KX0 - P, yN, Z_OKAP)], 'tašky', KS),
    deska('Křídlo plocha V', [(KX1 + P, KY - P, Z_OKAP), (XS, YH, Z_KRIDLO), (XS, yN, Z_KRIDLO), (KX1 + P, yN, Z_OKAP)], 'tašky', KS),
    deska('Křídlo valba', [(KX0 - P, KY - P, Z_OKAP), (KX1 + P, KY - P, Z_OKAP), (XS, YH, Z_KRIDLO)], 'tašky', KS)]
for o in desky_kr:
    bool_op(o, [mpod], smaz=False)

# střešní okna 800 × 1400 nad galerií
# krokve nad galerií odečtené z fotky IMG_9366: šest krokví, okna uprostřed druhého a čtvrtého pole.
# pudorys.ts drží polohu z výkresu, kde jsou okna hned vedle sebe a krokve by je křížily.
KROKVE_GAL = [5.95 + i * .93 for i in range(6)]
stresni = [(KROKVE_GAL[i] + KROKVE_GAL[i + 1]) / 2 for i in (1, 3)]
ys0, ys1 = -.90, -.90 - 1.4 * math.cos(math.atan(hl.sk))
zsk = lambda y: Z_HREBEN - hl.sk * abs(y - hl.ys)
bz = Davka('rez', None)
for xs in stresni:
    bz.box('černá', xs - .39, xs + .39, ys1, ys0, 3.2, 6.5)
plocha_s = next(o for o in desky_hl if o.name == 'Střecha plocha 1')
bool_op(plocha_s, bz.hotovo())
d = Davka('Střešní okna', KS)
for xs in stresni:
    A, B = Vector((xs, ys0, zsk(ys0) + .24)), Vector((xs, ys1, zsk(ys1) + .24))
    sm = (B - A).normalized()
    nn = Vector((1, 0, 0)).cross(sm); nn = nn if nn.z > 0 else -nn
    for sx in (-.37, .37):
        d.tram('zinek', A + Vector((sx, 0, 0)), B + Vector((sx, 0, 0)), .08, .13)
    for q in (A, B):
        d.tram('zinek', q - Vector((.4, 0, 0)), q + Vector((.4, 0, 0)), .08, .13)
    d.tram('sklo', A, B, .70, .012, nn)
d.hotovo()
for o in desky_hl + desky_kr:
    rub(o, 'omítka podhled')
for p in plocha_s.data.polygons:                 # špalety střešních oken
    c = p.center
    if p.normal.z < .3 and any(abs(c.x - xs) < .41 for xs in stresni) and ys1 - .05 < c.y < ys0 + .05:
        p.material_index = 1

# hřebenáče, podbití, okapové desky, žlaby a svody
d = Davka('Střecha doplňky', KS)
hl.doplnky(d)
t = Vector((0, 0, KRYTI + .02))
h = Vector((XS, YH, Z_KRIDLO))
hrebenace(d, h + t, Vector((XS, hl.ys - (Z_HREBEN - Z_KRIDLO) / hl.skz[-1], Z_KRIDLO)) + t)
for zn, x in ((-1, KX0), (1, KX1)):
    hrebenace(d, h + t, Vector((x + zn * P, KY - P, Z_OKAP)) + t)
OKAP = [(-P, P), (-P, -D - P), (KX0 - P, -D - P), (KX0 - P, KY - P), (KX1 + P, KY - P), (KX1 + P, -D - P), (L + P, -D - P), (L + P, P)]
for i, p in enumerate(OKAP):
    q = OKAP[(i + 1) % len(OKAP)]
    p3, q3 = Vector((*p, 0)), Vector((*q, 0))
    ven = (q3 - p3).normalized().cross(Vector((0, 0, 1)))
    d.tram('obklad', p3 + Vector((0, 0, 2.86)), q3 + Vector((0, 0, 2.86)), .03, .24)
    d.valec('okap', p3 + ven * .085 + Vector((0, 0, 3.0)), q3 + ven * .085 + Vector((0, 0, 3.0)), .07)
for (x, y), (cx, cy) in (((L + .06, .05), (L + P, P)), ((-.06, .05), (-P, P)), ((KX1 + .09, KY + .5), (KX1 + P, KY + .5))):
    d.valec('okap', (cx, cy, 2.95), (cx, cy, 2.75), .045)
    d.valec('okap', (cx, cy, 2.75), (x, y, 2.25), .045)
    d.valec('okap', (x, y, 2.27), (x, y, teren(x, y)), .045)
d.hotovo()
OBRYS = [a(p) for p in DATA['podkrovi']['obrys']]
OBRYS = [(0, 0), (L, 0), (L, -D), (KX1, -D), (KX1, KY), (KX0, KY), (KX0, -D), (0, -D)]
podb = hranol('Podbití', OKAP, 2.745, 2.775, 'podbití', KS)
bool_op(podb, [hranol('x', [(x, y) for x, y in OBRYS], 2.5, 2.9)])
VNITRNI = [(p[0] + (P if p[0] in (-P, KX0 - P) else -P), p[1] + (-P if p[1] in (P, KY - P) and p[1] != KY - P else P)) for p in OKAP]
d = Davka('Podbití prkna', KS)                     # prkna běží podél okapů a v nárožích se potkávají na pokos (fotka 3)
for i, p in enumerate(OKAP):
    j = (i + 1) % len(OKAP); q = OKAP[j]
    d._pridej('podbití', [(*p, 2.744), (*q, 2.744), (*VNITRNI[j], 2.744), (*VNITRNI[i], 2.744)], [(0, 1, 2, 3)], osa=Vector((q[0] - p[0], q[1] - p[1], 0)))
d.hotovo()

# ---------------------------------------------------------------- otvory
otvory = []       # (střed, směr, délka, z0, z1, patro)


def otvor(p, q, z0, z1, patro, hl_=.9):
    otvory.append((Vector((*p, 0)), Vector((*q, 0)), z0, z1, patro, hl_))


def ram(p, q):
    """Matice: x od p k q, y vlevo, z nahoru."""
    p, q = Vector((*p, 0)), Vector((*q, 0))
    d_ = (q - p)
    return Matrix.Translation(p) @ Matrix.Rotation(math.atan2(d_.y, d_.x), 4, 'Z'), d_.length


okna = Davka('Okna', KO)


def okno(p, q, z0, z1, kridla=None, venku=1, mriz=(2, 3), zaclona=False, d=okna):
    """venku: +1 když je exteriér vlevo od směru p→q."""
    M, w = ram(p, q)
    M = M @ Matrix.Translation((0, venku * .09, 0))   # rám sedí blíž vnějšímu líci
    b = lambda *r: d.box(*r, M=M)
    k = kridla or (2 if w > 1.05 else 1)
    s = .07
    b('okna dřevo', 0, w, -.04, .04, z0, z0 + s); b('okna dřevo', 0, w, -.04, .04, z1 - s, z1)
    for i in range(k + 1):
        x = i * (w - s) / k
        b('okna dřevo', x, x + s, -.04, .04, z0, z1)
    for i in range(k):
        x0, x1 = i * (w - s) / k + s, (i + 1) * (w - s) / k
        for e in ((x0, x0 + .05, z0 + s, z1 - s), (x1 - .05, x1, z0 + s, z1 - s), (x0, x1, z0 + s, z0 + s + .05), (x0, x1, z1 - s - .05, z1 - s)):
            b('okna dřevo', e[0], e[1], -.05, .05, e[2], e[3])
        nx = max(1, mriz[0] // (k if w < 1.3 else 1))
        for j in range(1, nx):
            x = x0 + (x1 - x0) * j / nx
            b('okna dřevo', x - .011, x + .011, -.012, .012, z0 + s, z1 - s)
        for j in range(1, mriz[1]):
            z = z0 + (z1 - z0) * j / mriz[1]
            b('okna dřevo', x0, x1, -.012, .012, z - .011, z + .011)
    b('sklo', s, w - s, -.004, .004, z0 + s, z1 - s)
    if z0 > .3:
        b('okna dřevo', -.03, w + .03, venku * .05, venku * .24, z0 - .035, z0)
        b('bílá nábytek', -.02, w + .02, -venku * .05, -venku * .36, z0 - .03, z0)
    if zaclona:
        n_ = int((w + .3) / .015)                 # zvlněná plachta
        V = [M @ Vector((-.15 + i * .015, -venku * (.33 + .025 * math.sin(i * 1.05 + .8 * math.sin(i * .11))), z)) for z in (z0 - .22, z1 + .15) for i in range(n_ + 1)]
        d._pridej('voál', V, [(i, i + 1, n_ + 2 + i, n_ + 1 + i) for i in range(n_)])


C_W = {('g', 0): 1}
for i, o in enumerate(DATA['prizemi']['okna']):
    p, q = g(o['od']), g(o['do'])
    if i == 7:                                # okno jídelny na krytou terasu je jednokřídlé, video 0:20 a fotka 3
        p, q = (p[0], -7.72), (q[0], -8.72)
    # ložnice má podle fotky vyšší parapet, okno na krytou terasu je níž a úzké
    z0, z1 = (1.0, 2.4) if i in (0, 3) else (.9, 2.4)
    otvor(p, q, z0, z1, 'g')
    horiz = abs(p[1] - q[1]) < .01
    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    if horiz:
        venku = 1 if m[1] > -5 else -1
    else:
        venku = 1 if (m[0] > 8) == (q[1] < p[1]) else -1
    okno(p, q, z0, z1, venku=venku, mriz=(2, 3) if i not in (3, 7) else (2, 4), kridla=1 if i in (4, 5, 7) else None, zaclona=False)
for o in DATA['podkrovi']['okna']:
    p, q = a(o['od']), a(o['do'])
    otvor(p, q, STROP + .78, STROP + 2.03, 'a')
    okno(p, q, STROP + .78, STROP + 2.03, venku=1 if p[0] > 8 else -1, mriz=(2, 3), zaclona=True)


# ---------------------------------------------------------------- dveře
def kliku(d, x, z=1.05):
    for s in (-1, 1):
        d.valec('nerez', (x, s * .02, z), (x, s * .07, z), .011)
        d.box('nerez', x - .12, x + .012, s * .06, s * .078, z - .01, z + .01)


def kridlo_dveri(jm, w, v, typ, bok=.12):
    """Křídlo s počátkem v závěsu; vrací prázdný objekt, kterým se dveře otvírají."""
    d = Davka(jm, KO)
    if typ == 'plné':
        d.box('dveře dřevo', 0, w, -.02, .02, .005, v)
    elif typ == 'vstupní':                        # prosklený pruh u závěsů, kazeta u kliky (fotky IMG_9396 a 20260502_144746)
        s1, s2, k0, k1 = .19, .51, .57, w - .16; zd, zh = .19, v - .22
        for x0, x1, z0, z1 in ((0, s1, .005, v), (s2, k0, .005, v), (k1, w, .005, v), (s1, s2, .005, zd), (s1, s2, zh, v), (k0, k1, .005, zd), (k0, k1, zh, v)):
            d.box('dveře dřevo', x0, x1, -.034, .034, z0, z1)
        d.box('sklo', s1, s2, -.006, .006, zd, zh); d.box('dveře dřevo', k0, k1, -.014, .014, zd, zh); d.box('dveře dřevo', k0 + .045, k1 - .045, -.026, .026, zd + .045, zh - .045)
        for zs in (-1, 1):                          # štít s klikou uvnitř a s koulí venku
            d.box('mosaz', w - .10, w - .055, zs * .034, zs * .042, .90, 1.16); d.valec('mosaz', (w - .078, zs * .04, 1.07), (w - .078, zs * .09, 1.07), .010, 12)
        d.box('mosaz', w - .20, w - .068, .080, .096, 1.06, 1.08); d.valec('mosaz', (w - .078, -.085, 1.07), (w - .078, -.115, 1.07), .030, 20)
    elif typ == 'plech':                          # vedlejší dveře garáže: světlý plech s vodorovnými drážkami (20260502_145201)
        h_ = (v - .005) / 8                       # lamely a drážky vedle sebe, bez zakryté desky: ta by se do světla pro web zapekla černě
        for i in range(8):
            z0 = .005 + i * h_; d.box('bílá lesklá', 0, w, -.022, .022, z0 + (.010 if i else 0), z0 + h_)
            if i:
                d.box('krémová lesklá', 0, w, -.017, .017, z0, z0 + .010)
    elif typ == 'celosklo':
        d.box('sklo', .004, w - .004, -.005, .005, .008, v - .004)
        for z in (.25, v - .28):
            d.box('nerez', 0, .06, -.012, .012, z, z + .09)
    elif typ == 'sklo celé':                      # dveře šatny: sklo od podlahy ke stropu křídla mezi dvěma širokými bočnicemi
        r = .165
        for x0, x1 in ((0, r), (w - r, w)):
            d.box('dveře dřevo', x0, x1, -.02, .02, .005, v)
        d.box('dveře dřevo', r, w - r, -.02, .02, v - .06, v); d.box('sklo mléčné', r, w - r, -.006, .006, .008, v - .06)
    else:
        r = bok
        d.box('dveře dřevo', 0, r, -.02, .02, .005, v); d.box('dveře dřevo', w - r, w, -.02, .02, .005, v)
        d.box('dveře dřevo', r, w - r, -.02, .02, .005, .2); d.box('dveře dřevo', r, w - r, -.02, .02, v - r, v)
        d.box('sklo mléčné', r, w - r, -.005, .005, .2, v - r)
        if typ == 'mřížka':
            for j in range(1, 5):
                z = .2 + (v - r - .2) * j / 5
                d.box('dveře dřevo', r, w - r, -.015, .015, z - .015, z + .015)
    if typ == 'mřížka':
        for x in (.06, w - .06):
            d.box('nerez', x - .018, x + .018, -.023, .023, .95, 1.10)
    elif typ != 'vstupní':
        kliku(d, w - .06)
    e = bpy.data.objects.new(jm, None)
    e.empty_display_size = .15
    KO.objects.link(e)
    for o in d.hotovo():
        o.parent = e
    return e


def zarubne(d, p, q, v, sila, z=0):
    M, w = ram(p, q)
    s = sila / 2 + .012
    for x0, x1 in ((-.07, .012), (w - .012, w + .07)):
        d.box('dveře dřevo', x0, x1, -s, s, z, z + v, M=M)
    d.box('dveře dřevo', -.07, w + .07, -s, s, z + v, z + v + .07, M=M)


zar = Davka('Zárubně', KO)
SKLENENE = {(382, 397), (382, 545)}
for patro, f, zz in (('g', g, 0), ('a', a, STROP)):
    for i, dv in enumerate(DATA['prizemi' if patro == 'g' else 'podkrovi']['dvere']):
        p, q = f(dv['od']), f(dv['do'])
        if tuple(dv['od']) == (612, 381):         # fotka 7: průchod ze zádveří je širší a část vyplňuje pevné prosklené pole
            dv = {**dv, 'doZdi': True, 'pole': .48}; p, q = (7.22, p[1]), (5.74, p[1])
        elif dv.get('doZdi'):                       # podle fotky 8 je sestava o prosklené pole širší než v pudorys.ts
            p = (5.70, p[1])
        if tuple(dv['od']) == (1010, 489) and patro == 'g':   # celoskleněné křídlo z haly do kuchyně, závěsy na jihu (video 0:22 a 0:24)
            dv = {**dv, 'strana': 'vlevo'}; p, q = max(p, q, key=lambda t: -t[1]), min(p, q, key=lambda t: -t[1])
        if patro == 'a' and tuple(dv['od']) == (632, 458):    # horní koupelna: závěsy jsou na severu, křídlo se otvírá k topnému žebříku (IMG_9342, 0:57 a 1:12)
            dv = {**dv, 'strana': 'vpravo'}; p, q = q, p
        typ, zn = dv.get('typ', 'kridlove'), 1 if dv.get('strana') == 'vlevo' else -1
        M, w = ram(p, q)
        vnejsi = dv.get('sila', 12) >= 28
        jm = f"Dveře {patro}{i + 1:02d}"
        if vnejsi and typ in ('posuvne', 'pevne'):
            otvor(p, q, 0, 2.4, patro)
            d = Davka(jm, KO)
            s, r = .09, 0
            for x0, x1, z0, z1 in ((0, s, 0, 2.4), (w - s, w, 0, 2.4), (0, w, 0, s), (0, w, 2.4 - s, 2.4)):
                d.box('okna dřevo', x0, x1, -.035, .035, z0, z1)
            for j in range(1, 4):
                d.box('okna dřevo', s, w - s, -.01, .01, 2.4 * j / 4 - .01, 2.4 * j / 4 + .01)
            d.box('sklo', s, w - s, -.004, .004, s, 2.4 - s)
            e = bpy.data.objects.new(jm, None); KO.objects.link(e)
            for o in d.hotovo():
                o.parent = e
            e.matrix_world = M @ Matrix.Translation((0, zn * .08 if typ == 'posuvne' else 0, 0))
            if typ == 'posuvne':
                e['posun_m'] = w; e['ovládání'] = 'posun po místní ose X o posun_m'
            continue
        if vnejsi:                                # vstup: křídlo, vedle kliky pevné prosklené pole a přes celou šířku nadsvětlík
            v, vc, wk = 2.0, 2.30, w - .455
            otvor(p, q, 0, vc, patro)
            zar.box('dlažba béžová', 0, w, -.2, .2, .001, .0045, M=M)
            for x0, x1, z0, z1 in ((0, w, vc - .06, vc), (0, w, v, v + .06), (0, .05, v + .06, vc - .06), (w - .05, w, v + .06, vc - .06)):
                okna.box('dveře dřevo', x0, x1, -.04, .04, z0, z1, M=M)
            okna.box('sklo', .05, w - .05, -.005, .005, v + .06, vc - .06, M=M)
            e = kridlo_dveri(jm, wk, v, 'vstupní'); e.matrix_world = M
            e['otevření_znaménko'] = zn; e['ovládání'] = 'rotace kolem Z, 0 až 90° krát otevření_znaménko, od výchozí hodnoty zavřeno_rad'; e['zavřeno_rad'] = e.rotation_euler.z
            d = Davka(jm + ' pevné pole', KO); sp = w - wk
            for x0, x1, z0, z1 in ((.004, .07, .005, v), (sp - .05, sp, .005, v), (.07, sp - .05, .005, .19), (.07, sp - .05, v - .22, v)):
                d.box('dveře dřevo', x0, x1, -.04, .04, z0, z1)
            d.box('sklo', .07, sp - .05, -.006, .006, .19, v - .22)
            e = bpy.data.objects.new(jm + ' pevné pole', None); KO.objects.link(e)
            for o in d.hotovo():
                o.parent = e
            e.matrix_world = M @ Matrix.Translation((wk, 0, 0))
            continue
        v = 2.02
        otvor(p, q, zz, zz + v, patro, .5 if not vnejsi else .9)
        zarubne(zar, p, q, v, .22 if not vnejsi else .40, zz)
        if patro == 'g':                          # podlaha v otvoru, jinak je vidět spodek zdi
            zar.box('dlažba béžová', 0, w, -.12 if not vnejsi else -.2, .12 if not vnejsi else .2, .001, .0045, M=M)
        if typ == 'posuvne':
            pole = dv.get('pole', .68) if dv.get('doZdi') else 0
            e = kridlo_dveri(jm, w - pole, v, 'mřížka')
            if pole:
                kridlo_dveri(jm + ' pevné pole', pole, v, 'mřížka', .135 if pole < .6 else .12).matrix_world = M @ Matrix.Translation((0, -.03 if pole < .6 else .03, zz))
                posun = (pole + (w - pole) * .78, -.02, zz) if pole > .65 else (-.47, .025, zz)   # v zádveří zajíždí zčásti do zdi, fotka 7
            else:
                posun = (w * .95, zn * .16, zz)
            e.matrix_world = M @ Matrix.Translation(posun)
            e['ovládání'] = 'posun po místní ose X'
        else:
            e = kridlo_dveri(jm, w, v, 'celosklo' if patro == 'g' and tuple(dv['od']) == (1010, 489) else 'plné' if (vnejsi or tuple(dv['od']) not in SKLENENE and patro == 'g') else 'sklo celé' if patro == 'g' else 'sklo')
            e.matrix_world = M @ Matrix.Translation((0, 0, zz))
            e['otevření_znaménko'] = zn
            e['ovládání'] = 'rotace kolem Z, 0 až 90° krát otevření_znaménko, od výchozí hodnoty zavřeno_rad'
            e['zavřeno_rad'] = e.rotation_euler.z
            if patro == 'g' and tuple(dv['od']) == (1229, 362):   # spíž je na fotkách otevřená
                e.rotation_euler.z += zn * math.radians(92)
            if patro == 'g' and tuple(dv['od']) == (1010, 489):   # ve videu je křídlo otevřené do haly
                e.rotation_euler.z += zn * math.radians(88)
zar.hotovo(); okna.hotovo()


def rezaky(patro, jen=None):
    # každý otvor je samostatný objekt: sousední otvory se dotýkají a dohromady by rozbily boolean
    out = []
    for p, q, z0, z1, pt, hh in otvory:
        if pt == patro:
            d = Davka('rez', None)
            M, w = ram(p.xy, q.xy)
            d.box('černá', -.004, w + .004, -hh / 2, hh / 2, z0 if z0 else .001, z1, M=M)
            out += d.hotovo()
    return out


# ---------------------------------------------------------------- zdi
def na_obrysu(p, obrys, tol=.02):
    for i, A in enumerate(obrys):
        B = obrys[(i + 1) % len(obrys)]
        ab = Vector(B) - Vector(A)
        t_ = max(0, min(1, (Vector(p) - Vector(A)).dot(ab) / ab.length_squared))
        if (Vector(p) - (Vector(A) + ab * t_)).length < tol:
            return True
    return False


def omitky(o, obrys):
    o.data.materials.clear()
    o.data.materials.append(MAT['omítka vnitřní']); o.data.materials.append(MAT['omítka vnější'])
    for p in o.data.polygons:
        p.material_index = 1 if abs(p.normal.z) < .5 and na_obrysu(p.center.xy, obrys) else 0


def obdelnik(p0, p1, f):
    (x0, y0), (x1, y1) = f(p0), f(p1)
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


XT, YT = g((1164, 600))
OBR_G = [(0, 0), (L, 0), (L, YT), (XT, YT), (XT, -D), (KX1, -D), (KX1, KY), (KX0, KY), (KX0, -D), (0, -D)]
zdi1 = hranol('Zdi přízemí', OBR_G, 0, SV, None, K1)
nast = [hranol('m', [g(b) for b in m['body']], -.5, 3.5) for m in DATA['prizemi']['mistnosti']]
nast += [hranol('m', obdelnik((612, 750), (768, 765), g), -.5, 3.5), hranol('m', obdelnik((1020, 545), (1136, 556), g), -.5, 3.5)]
bool_op(zdi1, nast + rezaky('g'))
omitky(zdi1, OBR_G)

zdi2 = hranol('Zdi a strop podkroví', OBRYS, SV, 7.6, None, K2)
YJ, YS, YG = -8.91, -1.41, -.81          # půdní nadezdívky podle řezů B-B, C-C a A-A
nast = []
MIST2 = {}
for m in DATA['podkrovi']['mistnosti']:
    b = [a(p) for p in m['body']]
    s_ = YG if m['cislo'] == '2.01' else YS
    b = [(x, max(min(y, s_), YJ) if m['cislo'] != '2.01' else min(y, s_)) for x, y in b]
    MIST2[m['cislo']] = b
    nast.append(hranol('m', b, STROP, 9))
# otvor nad jídelnou z výkresu podkroví, obytná hala přesně nad stěnami přízemí
nast.append(hranol('m', [(x, max(y, g((0, 744))[1])) for x, y in (a(p) for p in DATA['podkrovi']['otvory'][0]['body'])], 2, 9))
nast.append(hranol('m', obdelnik((409, 757), (771, 1066), g), 2, 9))
nast.append(hranol('m', [(5.53, -9.80), (g((771, 0))[0], -9.80), (g((771, 0))[0], -10.2), (5.53, -10.2)], 2, 9))
for r in (((706, 640), (930, 662)), ((690, 660), (712, 880))):
    nast.append(hranol('m', obdelnik(*r, a), STROP if r[0][1] == 640 else 2, 9))
nast.append(hranol('m', [(6.25, -6.0), (6.75, -6.0), (6.75, -6.95), (6.25, -6.95)], STROP, 9))   # bez zbytku zdi u konce schodů
nast.append(hranol('schody', [(5.53, -6.75), (6.60, -6.75), (6.60, -10.2), (5.53, -10.2)], 2, 9))
bool_op(zdi2, nast + rezaky('a'))
unie = hl.pod('u'); bool_op(unie, [kridlo_pod()], 'UNION')
bool_op(zdi2, [unie], 'INTERSECT')
omitky(zdi2, OBRYS)

# obklady: štíty hlavní střechy a celé křídlo obytné haly
for zn in (-1, 1):
    bool_op(hl.stit(f'Obklad štítu {zn}', zn, K2), rezaky('a'))
for i, e in enumerate(((KX0 - .04, KX0 - .002, KY - .04, -D), (KX1 + .002, KX1 + .04, KY - .04, -D), (KX0, KX1, KY - .04, KY - .002))):
    ob = Davka(f'Obklad křídla {i + 1}', K1)
    ob.box('obklad', *e, -.12, 2.72)
    for o in ob.hotovo():
        bool_op(o, rezaky('g'))

# podlahy a deska
d = Davka('Základ', K1)
sokl = hranol('Sokl', [(x + (.03 if x < 9 else -.03) * 1, y) for x, y in OBR_G], -1.6, -.012, 'sokl', K1)
POVRCH = {'1.01': 'dlažba béžová', '1.02': 'dlažba béžová', '1.03': 'parkety', '1.04': 'parkety', '1.05': 'linoleum', '1.06': 'dlažba bílá',
          '1.07': 'koberec šedý', '1.08': 'parkety', '1.09': 'koberec béžový', '1.10': 'koberec béžový', '1.11': 'dlažba tmavá', '1.12': 'dlažba tmavá',
          '1.13': 'terazzo', '2.01': 'koberec galerie', '2.02': 'koberec pískový', '2.03': 'koberec modrý', '2.04': 'koberec růžový', '2.05': 'dlažba žlutá'}
hranol('Podlaha pod prahy', OBR_G, -.012, -.002, 'dlažba béžová', K1)
for m in DATA['prizemi']['mistnosti']:
    o = hranol(f"Podlaha {m['cislo']}", [g(b) for b in m['body']], -.01, .004, POVRCH[m['cislo']], K1)
    if m['cislo'] in ('1.03', '1.04'):             # lamely vedou podél domu (fotky 8, 10 a 11)
        for l in o.data.uv_layers['UVMap'].data:
            l.uv = (l.uv[1], l.uv[0])
for c, b in MIST2.items():
    o = hranol(f'Podlaha {c}', b, STROP - .01, STROP + .008, POVRCH[c], K2)
    if c == '2.01':
        bool_op(o, [hranol('s', [(5.4, -6.75), (6.62, -6.75), (6.62, -11), (5.4, -11)], 2, 4), hranol('s', [(6.5, -6.35), (12, -6.35), (12, -6.2), (6.5, -6.2)][::1], 9, 10)])

# ---------------------------------------------------------------- krov
def klestina(d, mat, x, st, z0, z1, svorniky=()):
    """Dvojice trámů svírá krokev po celé výšce a končí šikmým řezem až u stropu; svorník má podložku (fotky 22 až 25 a 30)."""
    y_ = lambda z, zn: (st.hreben - z) / st.skz[zn] - .003
    pr = [(st.ys - y_(z0, -1), z0), (st.ys + y_(z0, 1), z0), (st.ys + y_(z1, 1), z1), (st.ys - y_(z1, -1), z1)]
    for s_ in (-.081, .081):
        d._pridej(mat, [(x + s_ + e_, y, z) for e_ in (-.03, .03) for y, z in pr], [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], osa=Vector((0, 1, 0)))
    zs = (z0 + z1) / 2
    for zn in svorniky:
        ysv = st.ys + zn * (st.hreben - zs - .08 / math.cos(math.atan(st.skz[zn]))) / st.skz[zn]
        for s_ in (-1, 1):
            d.valec('bronz', (x + s_ * .110, ysv, zs), (x + s_ * .115, ysv, zs), .024, 24); d.valec('bronz', (x + s_ * .115, ysv, zs), (x + s_ * .127, ysv, zs), .011, 6)


d = Davka('Krov', KK)
hr, sr = .16, .10
osa = Vector((0, 0, -hr / 2 / math.cos(math.atan(hl.sk))))
for x in [.62 + i * .952 for i in range(6)] + KROKVE_GAL + [.62 + i * .952 for i in range(11, 19)]:
    kraj = min(x, L - x)
    zh = min(Z_HREBEN, Z_VALBA + (kraj + .31) * (Z_HREBEN - Z_VALBA) / 1.98)
    konce = {}
    for zn in (1, -1):
        sk_ = hl.skz[zn]; y0 = (Z_HREBEN - zh) / sk_
        yk = D / 2 - .30
        if zn < 0 and KX0 < x < KX1:
            yk = min(yk, (Z_HREBEN - (Z_KRIDLO - SK * abs(x - XS))) / hl.skz[-1])
        p, q = Vector((x, hl.ys + zn * y0, Z_HREBEN - y0 * sk_)), Vector((x, hl.ys + zn * yk, Z_HREBEN - yk * sk_))
        d.tram('trámy', p + osa, q + osa, sr, hr); konce[zn] = yk
    if .9 < kraj:
        klestina(d, 'trámy', x, hl, 5.30, 5.46, [zn for zn in (-1, 1) if konce[zn] > (Z_HREBEN - 5.30) / hl.skz[zn]])   # nad úžlabím křídla krokev tak daleko nesahá
for zn in (-1, 1):                               # vaznice a sloupky v pokojích
    yv = hl.ys + zn * 1.86
    d.box('trámy', .30, 5.45, yv - .07, yv + .07, 5.49, 5.62); d.box('trámy', 11.15, L - .30, yv - .07, yv + .07, 5.49, 5.62)   # vaznice je schovaná mezi kleštinami, fotky 23 až 25
    d.box('trámy', 5.35, 11.25, yv - .07, yv + .07, 5.47, 5.66)   # nad halou leží až pod krokvemi, viz fotky 8 a 22
    d.box('trámy', 14.55, 14.69, yv - .07, yv + .07, STROP, 5.458)
    for s_ in (-1, 1):
        d.tram('trámy', (14.62, yv, 4.80), (14.62 + s_ * .64, yv, 5.45), .1, .1)
# křídlo: krokve, nárožní a námětkové krokve, úžlabní trámy
osk = Vector((0, 0, -hr / 2 / math.cos(math.atan(SK))))
# rozteč podle fotky 11: od rohu 1,18 rozteče, dál rovnoměrně, poslední krokev těsně u zdi ložnice
Y_ROH, Y_LOZ = g((0, 1066))[1], g((0, 757))[1]
ROZT = (Y_LOZ - Y_ROH) / 5.36
yy = Y_ROH + 1.18 * ROZT
while yy < hl.ys - (Z_HREBEN - Z_KRIDLO) / hl.skz[-1]:
    for zn in (-1, 1):
        r = 0
        q = Vector((XS + zn * (KX1 - KX0 - .6) / 2, yy, 0)); 
        # za úžlabím končí krokev na hlavní střeše
        if yy > -D:
            zu = Z_HREBEN - hl.skz[-1] * (hl.ys - yy)
            q.x = XS + zn * min(3.265, max(0, (Z_KRIDLO - zu) / SK)) if zu > Z_KZ else q.x
        q.z = Z_KRIDLO - SK * abs(q.x - XS)
        xh = XS + zn * max(0, YH - yy)            # před vrcholem valby začíná krokev až na nárožní
        d.tram('trámy', Vector((xh, yy, Z_KRIDLO - SK * abs(xh - XS))) + osk, q + osk, sr, hr)
    yy += ROZT
for zn, x in ((-1, KX0), (1, KX1)):
    d.tram('trámy', h + osk * 1.2, Vector((x - zn * .25, KY + .25, Z_KZ + .25 * SK)) + osk * 1.2, .12, .18)
    zu = Z_KZ + .2
    yu, xu = hl.ys - (Z_HREBEN - zu) / hl.skz[-1], XS + zn * (Z_KRIDLO - zu) / SK
    d.tram('trámy', Vector((XS, hl.ys - (Z_HREBEN - Z_KRIDLO) / hl.skz[-1], Z_KRIDLO)) + osa * 1.3, Vector((xu, yu, zu)) + osa * 1.3, .12, .18)
for k in range(-2, 3):                           # krokve valby, od rohů stejně daleko jako na bocích
    x = XS + k * ((g((771, 0))[0] - g((409, 0))[0]) / 2 - 1.18 * ROZT) / 2
    z = Z_KRIDLO - SK * abs(x - XS)
    d.tram('trámy', Vector((x, KY + (z - Z_KZ) / SK, z)) + osk, Vector((x, KY + .3, Z_KZ + .3 * SK)) + osk, sr, hr)
d.box('trámy', XS - .06, XS + .06, YH, hl.ys - 1.7, Z_KRIDLO - .26, Z_KRIDLO - .10)
d.hotovo()
# palubkové stropy pokojů nad kleštinami
d = Davka('Palubkový strop', KK)
for x0, x1 in ((.44, 5.28), (11.2, L - .44)):
    d.box('palubky', x0, x1, hl.ys - (Z_HREBEN - 5.487) / hl.skz[-1], hl.ys + (Z_HREBEN - 5.487) / hl.sk, 5.46, 5.485)
d.hotovo()

# ---------------------------------------------------------------- komín, krb
d = Davka('Komín', KS)
d.box('omítka vnější', 10.35, 10.80, -7.03, -6.58, 4.4, 8.20)
d.box('zinek', 10.31, 10.84, -7.07, -6.54, 8.20, 8.25)
d.valec('nerez', (10.575, -6.8, 8.25), (10.575, -6.8, 8.75), .11, 20)
d.hotovo()
d = Davka('Krb', K1)
ky = g((0, 551))[1]
kx0, kx1, kd = 8.27, 10.80, .66
W = 'omítka vnitřní'
d.box(W, kx0, 9.72, ky, ky - kd, 0, 2.62); d.box(W, 10.32, kx1, ky, ky - kd, 0, 2.62)
d.box(W, 9.72, 10.32, ky, ky - kd, 2.10, 2.62); d.box(W, 9.72, 10.32, ky, ky - kd, 0, .02); d.box(W, 9.72, 10.32, ky, ky - .1, 0, 2.2)
kf = ky - kd                                       # líc krbu
d.box('mramor', kx0 + .05, kx1, kf + .01, kf - .16, .42, .46)
d.box('mramor', 8.42, 9.62, kf, kf - .018, .46, 1.36); d.box('mramor', 8.54, 9.50, kf, kf - .028, 1.60, 2.21)
K_ = 'antracit'
d.box(K_, 8.60, 9.44, kf, kf - .035, .465, 1.19)
for e in ((8.60, 8.645, .465, 1.19), (9.395, 9.44, .465, 1.19), (8.60, 9.44, 1.145, 1.19), (8.60, 9.44, .465, .53)):
    d.box(K_, e[0], e[1], kf - .03, kf - .062, e[2], e[3])
for e in ((8.66, 8.71, .56, 1.13), (9.33, 9.38, .56, 1.13), (8.66, 9.38, 1.08, 1.13), (8.66, 9.38, .56, .60)):
    d.box(K_, e[0], e[1], kf - .03, kf - .052, e[2], e[3])
d.box('lesk černý', 8.70, 9.34, kf - .034, kf - .040, .59, 1.09); d.box('nerez', 9.348, 9.362, kf - .052, kf - .075, .74, .88)
d.box('dveře dřevo', 9.74, 10.30, ky - .2, kf + .03, .03, .21); d.box('dveře dřevo', 9.74, 10.30, ky - .2, kf + .03, .215, .40)
d.box('sklo deska', kx0 + .06, 9.76, kf - .005, kf - .42, .004, .014)
# polena: náhodně naskládaná kolečka, bez překryvu
nah = np.random.default_rng(8); kola = []
for r_ in [.072] * 14 + [.056] * 40 + [.042] * 120 + [.030] * 300:
    for _ in range(60):
        x, z = nah.uniform(9.725 + r_, 10.315 - r_), nah.uniform(.462 + r_, 1.26 - r_)
        if all((x - a_) ** 2 + (z - b_) ** 2 > (r_ + c_ + .002) ** 2 for a_, b_, c_ in kola):
            kola.append((x, z, r_)); break
for x, z, r_ in kola:
    t = nah.uniform(.0, .03)
    d.valec('kůra', (x, ky - .12, z), (x, kf + .045 + t, z), r_, 18); d.valec('polena', (x, ky - .13, z), (x, kf + .040 + t, z), r_ * .90, 18)
d.valec('kůra', (9.74, kf + .16, 1.30), (10.29, kf + .16, 1.30), .055, 14)
d.box('černá', 9.725, 10.315, ky - .10, ky - .115, .46, 1.24)
# krbové nářadí
nx, ny_ = 8.06, ky - .30
for x in (nx - .10, nx + .10):
    d.box('nerez', x - .012, x + .012, ny_ - .012, ny_ + .012, .0, .74); d.box('nerez', x - .015, x + .015, ny_ - .09, ny_ + .09, 0, .012)
d.box('nerez', nx - .10, nx + .10, ny_ - .010, ny_ + .010, .70, .72); d.box('nerez', nx - .10, nx + .10, ny_ - .010, ny_ + .010, .10, .115)
for i in range(4):
    x = nx - .066 + i * .044
    d.valec('nerez', (x, ny_ - .03, .16), (x, ny_ - .03, .70), .005, 8); d.valec('nerez', (x, ny_ - .03, .70), (x, ny_ - .03, .84), .010, 10)
d.box('černá', nx - .02, nx + .09, ny_ - .05, ny_ - .035, .08, .22)
d.hotovo()

# ---------------------------------------------------------------- schodiště a zábradlí
d = Davka('Schodiště', K1)
X0, X1 = 5.56, 6.58
stred = {}
for i in range(6, 15):
    y = -6.75 - (15 - i) * .23 + .115 - .0
    d.box('stupně', X0, X1, y - .16, y + .16, .2 * i - .06, .2 * i)
    stred[i] = (X1 - .05, y)
    for x in (X0 + .12, X1 - .10):                # každá noha stojí na stupni pod sebou
        d.valec('nerez', (x, y - .1, .2 * i - .20), (x, y - .1, .2 * i - .06), .013, 14); d.valec('nerez', (x, y - .1, .2 * i - .20), (x, y - .1, .2 * i - .192), .026, 16)
# zatočené stupně: přední hrany odečtené z fotky 8, dozadu sahají pod další stupeň, aby na nich stály jeho nohy (videa IMG_9345 a IMG_9349)
xz = X1 + .015
TOC = {1: [(6.10, -10.42), (6.53, -10.40), (6.57, -9.50), (6.46, -9.50), (6.12, -10.18)],
       2: [(5.66, -10.36), (6.20, -10.38), (6.57, -9.54), (6.57, -9.34), (6.45, -9.34), (5.62, -10.00)],
       3: [(5.60, -10.20), (5.74, -10.22), (6.57, -9.44), (6.57, -9.17), (5.56, -9.64)],
       4: [(5.56, -9.78), (6.57, -9.31), (6.57, -8.96), (5.56, -9.28)],
       5: [(5.56, -9.42), (6.57, -9.09), (6.57, -8.73), (5.56, -8.76)]}
PODPERY = {1: [(6.20, -10.32), (6.48, -9.62), (6.46, -10.34)], 2: [(6.17, -10.30), (6.47, -9.62)], 3: [(5.70, -10.12), (6.49, -9.45)], 4: [(5.68, -9.654), (6.48, -9.28)], 5: [(5.68, -9.31), (6.48, -9.055)]}
for i, bd in TOC.items():
    n_ = len(bd); z0_, z1_ = .2 * i - .06, .2 * i
    d._pridej('stupně', [(x, y, z) for z in (z0_, z1_) for x, y in bd], [tuple(range(n_))[::-1], tuple(range(n_, 2 * n_))] + [(j, (j + 1) % n_, n_ + (j + 1) % n_, n_ + j) for j in range(n_)])
    for x, y in PODPERY[i]:
        d.valec('nerez', (x, y, z0_ - .14), (x, y, z0_), .013, 14); d.valec('nerez', (x, y, z0_ - .14), (x, y, z0_ - .132), .026, 16)
SKL = (3.0 - .66) / (9.45 - 6.72)                  # sklon zábradlí
A, B = Vector((xz, -9.45, .66)), Vector((xz, -6.72, 3.0))
d.valec('nerez', (xz, -9.45, 0), (xz, -9.45, 1.60), .024, 20); d.valec('nerez', (xz, -9.45, 0), (xz, -9.45, .010), .045, 24)   # sloupek stojí na podlaze (IMG_9349, 1:41)
for i in (6, 9, 12):
    y = stred[i][1]
    d.valec('nerez', (xz, y, .2 * i - .1), (xz, y, .66 + (y + 9.45) * SKL + .94), .021, 18)
PRUTY = (.20, .42, .64, .84)
for z in PRUTY:
    dz = Vector((0, 0, z)); d.valec('nerez', A + dz, B + dz, .007, 8)
d.valec('stupně', A + Vector((0, 0, .98)), B + Vector((0, 0, .98)), .024, 18)
yz, xk = a((0, 656))[1], a((935, 0))[0]
for k in range(4):
    x = xz + .06 + (xk - .10 - xz) * k / 3
    d.valec('nerez', (x, yz, STROP - .13), (x, yz, STROP + .93), .023, 20); d.valec('nerez', (x, yz, STROP + .93), (x, yz, STROP + .98), .008, 8)
for z in PRUTY:
    d.valec('nerez', (xz, yz, STROP + z), (xk, yz, STROP + z), .007, 8); d.valec('nerez', (xz, -6.72, STROP + z), (xz, yz, STROP + z), .007, 8)
d.valec('stupně', (xz, yz, STROP + .98), (xk, yz, STROP + .98), .024, 18)
d.valec('stupně', (xz, -6.72, STROP + .98), (xz, yz, STROP + .98), .024, 18)
d.box('trámy', X1, xk, yz - .03, yz - .10, 2.85, STROP - .012); d.box('trámy', X1, xk, yz - .165, yz - .18, STROP - .05, STROP + .010); d.box('koberec galerie', X1, xk, yz + .10, yz - .165, STROP - .012, STROP + .009)
d.box('trámy', X0, X1, -6.75, -6.80, 2.74, STROP + .008)
d.hotovo()

d = Davka('Satelit', K2)                          # parabola na východním štítu, video 0:33
ys_, zs_ = hl.ys + .12, 5.12; no = Vector((.90, -.36, .25)).normalized(); a1 = no.orthogonal().normalized(); a2 = no.cross(a1); c_ = Vector((L + .32, ys_, zs_))
V = [c_ + (a1 * math.cos(2 * math.pi * i / 40) + a2 * math.sin(2 * math.pi * i / 40)) * .43 * r + no * .09 * r * r for r in (.001, .35, .7, 1) for i in range(40)]
d._pridej('bílá nábytek', V, [(j * 40 + i, j * 40 + (i + 1) % 40, j * 40 + 40 + (i + 1) % 40, j * 40 + 40 + i) for j in range(3) for i in range(40)], 120)
d.valec('zinek', (L + .03, ys_, zs_ - .10), (L + .30, ys_, zs_ - .10), .022, 14); d.valec('zinek', c_ - a2 * .0 + Vector((0, 0, -.40)) + no * .09, c_ + no * .48 + Vector((0, 0, -.16)), .010, 10); d.valec('zinek', c_ + no * .46 + Vector((0, 0, -.16)), c_ + no * .56 + Vector((0, 0, -.15)), .032, 16)
d.hotovo()

# ---------------------------------------------------------------- krytá terasa
d = Davka('Krytá terasa', K1)
d.box('obklad', L - .36, L - .12, -D + .12, -D + .36, -.10, 2.70)
d.box('terasová prkna', XT + .01, L + .35, -D - .35, YT - .0, -.13, -.05)
d._pridej('podbití', [(XT, -D + .02, 2.665), (L - .02, -D + .02, 2.665), (L - .02, YT, 2.665), (XT, YT, 2.665), (XT, -D + .02, 2.70), (L - .02, -D + .02, 2.70), (L - .02, YT, 2.70), (XT, YT, 2.70)], d.Q, osa=Vector((1, 0, 0)))
xt, yt = XT + 1.45, YT - 1.45
d.box('stupně', xt - .85, xt + .85, yt - .42, yt + .42, .66, .70)
for sx in (-.78, .78):
    for sy in (-.35, .35):
        d.box('stupně', xt + sx - .035, xt + sx + .035, yt + sy - .035, yt + sy + .035, -.05, .66)
for y in (yt - .85, yt + .85):
    d.box('terasová prkna', xt - .85, xt + .85, y - .17, y + .17, .34, .40)
    for sx in (-.6, .6):
        d.box('obklad', xt + sx - .07, xt + sx + .07, y - .16, y + .16, -.05, .34)
d.hotovo(.006)

exec(open(os.path.join(ZDE, 'vybaveni.py'), encoding='utf8').read())
exec(open(os.path.join(ZDE, 'okoli.py'), encoding='utf8').read())

for o in (mpod, kpod):
    zrus(o)
for m in list(bpy.data.meshes):
    if m.users == 0:
        bpy.data.meshes.remove(m)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ZDE, 'trojanovice495.blend'), compress=True)
print('HOTOVO', len(bpy.data.objects), 'objektů', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), 'ploch')
