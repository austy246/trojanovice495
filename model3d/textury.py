"""Vypočítané textury: dřevo s letokruhy a suky, látky, kůže, terazzo, trávník. Všechno je vlastní procedurální výpočet, nic staženého.

Dřevo má vlákna vždy podél osy v. Kvádrům a trámům z Davky dává UV po délce každého kusu pomocne.py, s náhodným posunem,
aby se kresba mezi kusy neopakovala.
"""
import numpy as np

r_ = np.random.default_rng(2026)
KES = {}

# materiály, u kterých se vlákna otáčejí po délce kusu
DREVA = {'trámy', 'smrk', 'smrk ležatý', 'smrk deska', 'smrk lak', 'dub', 'dub tmavý', 'třešňová dýha', 'buk mořený', 'ořech tmavý', 'světlé dřevo', 'ořech', 'ořech světlý', 'mahagon', 'třešeň', 'buk', 'wenge',
         'stupně', 'dveře dřevo', 'okna dřevo', 'terasová prkna', 'obklad', 'obklad deska', 'podbití'}


def sum2(ny, nx, fy, fx, okt, utlum=.55):
    """Bezešvý šum: fy × fx buněk na dlaždici, každá oktáva dvakrát jemnější. Výsledek se drží v keši a náhodně posouvá."""
    kl = (ny, nx, fy, fx, okt, utlum)
    if kl not in KES:
        out = np.zeros((ny, nx), np.float32); a = 1.
        for k in range(okt):
            gy, gx = min(ny, max(1, round(fy * 2 ** k))), min(nx, max(1, round(fx * 2 ** k)))
            g = r_.random((gy, gx)).astype(np.float32)
            X, Y = np.arange(nx) / nx * gx, np.arange(ny) / ny * gy
            x0, y0 = X.astype(int), Y.astype(int); tx, ty = (X - x0).astype(np.float32), (Y - y0).astype(np.float32)
            tx, ty = tx * tx * (3 - 2 * tx), (ty * ty * (3 - 2 * ty))[:, None]
            x1, y1 = (x0 + 1) % gx, (y0 + 1) % gy
            R = g[:, x0] * (1 - tx) + g[:, x1] * tx                 # nejdřív po řádcích mřížky, je to řádově rychlejší
            out += a * (R[y0] * (1 - ty) + R[y1] * ty); a *= utlum
        lo, hi = np.percentile(out[::4, ::4], (1, 99)); KES[kl] = np.clip((out - lo) / (hi - lo), 0, 1)
    return np.roll(KES[kl], (int(r_.integers(ny)), int(r_.integers(nx))), (0, 1))


def mix(a, b, t):
    t = np.clip(t, 0, 1)[..., None].astype(np.float32)
    return np.array(a, np.float32) * (1 - t) + np.array(b, np.float32) * t


def drevo(svetla, tmava, sirka=1., delka=3., prkno=None, n=1024, spara=0., suku=3., leto=9., ton=.25, vlakno=.35, kresba=.6, delky=None, suk=None):
    """Řez kmenem na ploše sirka × delka m. prkno = šířka prkna, suku = suků na m², leto = počet letokruhů na vlnu kresby."""
    ny = nx = n
    N = max(1, round(sirka / prkno)) if prkno else 1
    xm, ym = np.arange(nx, dtype=np.float32) / nx * sirka, np.arange(ny, dtype=np.float32) / ny * delka
    c = np.arange(nx) / nx * N; i = c.astype(int); f = c - i
    pole = sum2(ny, nx, max(1, round(delka / 1.6)), max(2, round(sirka / .16)), 2, .35) * leto
    pole += sum2(ny, nx, max(1, round(delka / .35)), max(2, round(sirka / .05)), 2) * .9
    vl = sum2(ny, nx, max(2, round(delka * 5)), max(8, round(sirka * 260)), 3, .7)
    if N > 1:                                                       # každé prkno je z jiného místa kmene
        po = r_.integers(0, ny, N)[i]; rad = (np.arange(ny)[:, None] + po[None, :]) % ny; sl = np.arange(nx)[None, :]
        pole, vl = pole[rad, sl] + r_.random(N)[i][None, :] * 5, vl[rad, sl]
    tmsuk = np.zeros((ny, nx), np.float32)
    for _ in range(int(round(suku * sirka * delka))):
        r = r_.uniform(.005, .013) * (1.3 if r_.random() < .2 else 1); kx, ky = r_.random() * sirka, r_.random() * delka
        if N > 1:
            b = sirka / N; kx = (int(kx / b) + r_.uniform(.25, .75)) * b
        wx, wy = r * 5, r * 11
        ix = np.arange(int((kx - wx) / sirka * nx), int((kx + wx) / sirka * nx) + 1); iy = np.arange(int((ky - wy) / delka * ny), int((ky + wy) / delka * ny) + 1)
        if N > 1:
            ix = ix[(ix >= int(int(kx / b) * b / sirka * nx)) & (ix < int((int(kx / b) + 1) * b / sirka * nx))]
        dx, dy = ix / nx * sirka - kx, iy / ny * delka - ky; q = np.sqrt((dx[None, :] / r) ** 2 + (dy[:, None] / (r * 1.25)) ** 2)
        q2 = np.sqrt((dx[None, :] / r) ** 2 + (dy[:, None] / (r * 2.6)) ** 2); ok = np.ix_(iy % ny, ix % nx)
        pole[ok] += 3.2 * np.exp(-(q2 / 1.7) ** 2)
        tmsuk[ok] = np.maximum(tmsuk[ok], np.clip((1.15 - q) * 4, 0, 1) * (.75 + .25 * np.cos(q * 14)) + .35 * np.exp(-(q / 1.9) ** 2))
    t = pole % 1.; pozdni = np.clip(t, 0, 1) ** 2.2 * np.clip((1 - t) * 7, 0, 1)
    skvrny = sum2(ny, nx, max(1, round(delka * 1.2)), max(1, round(sirka * 5)), 3)
    A = mix(svetla, tmava, kresba * pozdni * 1.25 + vlakno * (vl - .35) + .30 * (skvrny - .5))
    A = A * (1 - .82 * np.clip(tmsuk, 0, 1)[..., None]) + np.array(suk if suk is not None else np.array(tmava) * .45, np.float32) * .82 * np.clip(tmsuk, 0, 1)[..., None]
    H = .72 + .10 * pozdni - .16 * vl
    if N > 1:
        tn = 1 + (r_.random(N) - .5) * 2 * ton; T = tn[i][None, :]
        d = np.minimum(f, 1 - f) * sirka / N
        if delky:                                                   # napojení na délku (parkety, spárovka)
            k = max(1, round(delka / delky)); yr = np.arange(ny)[:, None] / ny * k + r_.random(N)[i][None, :]
            T = 1 + (r_.random((k, N))[yr.astype(int) % k, i[None, :]] - .5) * 2 * ton; fy = yr % 1; e = np.minimum(fy, 1 - fy) * delka / k
            d = np.minimum(d[None, :], e)
        else:
            d = np.broadcast_to(d[None, :], (ny, nx))
        A = A * T[..., None]
        if spara:
            g = np.clip(d / spara, 0, 1); H = H * g ** .7; A = A * (.28 + .72 * np.clip(g * 1.4, 0, 1))[..., None]
    return A, H.astype(np.float32), .0035 if spara > .002 else .0014


def bunky(n, g, rozptyl=.85):
    """Voroného mozaika g × g: číslo buňky, vzdálenost ke středu a ke druhému nejbližšímu středu (v buňkách)."""
    P = r_.random((g, g, 2)) * rozptyl; X, Y = np.meshgrid(np.arange(n) / n * g, np.arange(n) / n * g); ix, iy = X.astype(int), Y.astype(int)
    F1 = np.full((n, n), 9., np.float32); F2 = F1.copy(); ID = np.zeros((n, n), int)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            cx, cy = (ix + a) % g, (iy + b) % g; p = P[cy, cx]; d = np.hypot(ix + a + p[..., 0] - X, iy + b + p[..., 1] - Y); m = d < F1
            F2 = np.where(m, F1, np.minimum(F2, d)); ID = np.where(m, cy * g + cx, ID); F1 = np.where(m, d, F1)
    return ID, F1, F2


def terazzo(barva, n=1024, dlazdic=3):
    A = np.array(barva)[None, None] * (.90 + .16 * sum2(n, n, 6, 6, 5)[..., None])
    for g, pod in ((110, .55), (210, .45)):
        ID, F1, F2 = bunky(n, g); t = r_.random(g * g)[ID]; vyb = (r_.random(g * g)[ID] < pod) & (F1 < .42)
        A = np.where(vyb[..., None], np.array(barva) * (.35 + 1.25 * t)[..., None], A)
    k = np.arange(n) / n * dlazdic % 1; e = np.minimum(k, 1 - k) * 1.2 / dlazdic * .75; d = np.minimum(e[None, :], e[:, None]); g = np.clip(d / .004, 0, 1)
    c = (np.arange(n) / n * dlazdic).astype(int); T = 1 + (r_.random((dlazdic, dlazdic))[c[:, None], c[None, :]] - .5) * .16
    return A * T[..., None] * (.45 + .55 * g)[..., None], g.astype(np.float32), .002


def kuze(barva, n=1024):
    ID, F1, F2 = bunky(n, 90); H = np.clip((F2 - F1) * 2.2, 0, 1) ** .6; vr = 1 - np.abs(sum2(n, n, 3, 3, 4) - .5) * 9; vr = np.clip(vr, 0, 1)
    H = H * (1 - .55 * vr); s = sum2(n, n, 4, 4, 5)
    return np.array(barva)[None, None] * ((.72 + .5 * s) * (.75 + .3 * H))[..., None], H.astype(np.float32), .0022


def tkanina(barva, n=1024, nitek=150, hrub=.0018, melir=.35):
    y, x = np.mgrid[0:n, 0:n] / n * nitek; a, b = np.abs(np.sin(np.pi * x)), np.abs(np.sin(np.pi * y)); sh = (np.floor(x) + np.floor(y)) % 2
    H = np.where(sh > 0, a * (.55 + .45 * b), b * (.55 + .45 * a)); nx_, ny_ = r_.random(nitek)[x.astype(int)], r_.random(nitek)[y.astype(int)]
    s = sum2(n, n, 40, 40, 4); t = 1 + melir * (np.where(sh > 0, nx_, ny_) - .5) + melir * (s - .5)
    return np.array(barva)[None, None] * (t * (.62 + .45 * H))[..., None], H.astype(np.float32), hrub


def travnik(n=2048):
    """Pokosená louka 5 × 5 m: krátká stébla. Zelená a proschlá místa nese barva vrcholů terénu (okoli.py), v textuře by se opakovala."""
    A = np.zeros((n, n), np.float32); velke = sum2(n, n, 2, 2, 5); st = sum2(n, n, 260, 260, 3, .8); st2 = sum2(n, n, 90, 420, 2, .8); st3 = sum2(n, n, 420, 90, 2, .8)
    H = np.maximum(st2, st3) * .6 + st * .4; such = np.clip((velke - .50) * .5 + (st - .5) * .8 + .5, 0, 1)
    A = mix((.25, .235, .080), (.33, .250, .105), such); A = A * (.35 + 1.05 * H)[..., None]
    zl = sum2(n, n, 24, 24, 4); A = A * (.78 + .44 * zl)[..., None]
    return A, H.astype(np.float32), .035


def ryhovani(strana=1.2, n=2048):
    """Hladká dlaždice s vodorovnými proužky nestejné šířky, matné a lesklé se střídají, bez reliéfu (fotka 20)."""
    s = r_.uniform(.0055, .0125, 2 * round(strana / .018)); s = np.cumsum(s) / s.sum() * n
    j = np.searchsorted(s, np.arange(n), side='right') % len(s); hrb = (j % 2).astype(np.float32); ton = r_.uniform(.88, 1.12, len(s))[j]
    h = sum(np.roll(hrb, k) for k in (-1, 0, 1)) / 3; skv = sum2(n, n, 5, 5, 4)
    A = np.array((.040, .046, .056), np.float32) * ((.72 + .50 * h) * ton)[:, None, None] * (.82 + .36 * skv)[..., None]
    return A.astype(np.float32), np.repeat(h[:, None], n, 1).astype(np.float32)


def nehoblovana(sirka=1.4, delka=3.828, prkno=.20, n=2048):
    """Nehoblovaná podlahová prkna podle fotky 30: ostré hrany, úzká spára, stopy pily napříč, hřebíky nad trámy po 0,957 m."""
    A, H, _ = drevo((.56, .435, .335), (.35, .245, .175), sirka, delka, prkno=prkno, n=n, suku=7, ton=.09, kresba=.42, vlakno=.5, suk=(.17, .11, .08))
    N = round(sirka / prkno); X = np.arange(n) / n * sirka; Y = np.arange(n)[:, None] / n * delka; i = (X / prkno).astype(int) % N
    po = r_.integers(0, n, N)[i]; rad = (np.arange(n)[:, None] + po[None, :]) % n; sl = np.arange(n)[None, :]
    pila = sum2(n, n, 620, 9, 2, .6)[rad, sl]; chlup = sum2(n, n, 90, 700, 2, .7)[rad, sl]; spina = sum2(n, n, 7, 6, 5)[rad, sl]
    r = (pila - .5) * .9 + (chlup - .5) * .8; A = A * (1 + .20 * r)[..., None]
    A = mix(A, np.array((.40, .375, .345)), np.clip((spina - .52) * 2.2, 0, .55))
    H = .70 + .22 * r + .04 * (H - .7)
    for y in [.045, delka - .045] + [.512 + .957 * k for k in range(4)]:                        # dva hřebíky na prkno a trám
        for k in range(N):
            for f in (.22, .78):
                q = np.hypot(X[None, :] - (k + f + r_.uniform(-.04, .04)) * prkno, Y - y - r_.uniform(-.012, .012)); w = np.clip((.0042 - q) / .001, 0, 1)
                A = A * (1 - .75 * w)[..., None]; H = H - .25 * w
    fx = X % prkno; mez = r_.uniform(.0009, .0019, N)[i]                                         # ostrá spára, žádné sražení
    g = np.minimum(np.minimum(fx, prkno - fx)[None, :] >= mez[None, :], np.minimum(Y, delka - Y) >= .0016)
    return (A * np.where(g, 1, .16)[..., None]).astype(np.float32), np.where(g, H, 0).astype(np.float32), .0022


def dlazdice(barva, sirka, sx, sy, n=1024, spara=.005, spary=(.4, .36, .3), vazba=0., ton=.10, zily=.35, zrno=.15, rel=.003, tmava=None):
    """Dlaždice nebo dlažební kostky; každý kus má jiný výřez kresby."""
    X, Y = np.meshgrid(np.arange(n) / n * sirka, np.arange(n) / n * sirka); my, mx = round(sirka / sy), round(sirka / sx)
    r = np.floor(Y / sirka * my).astype(int) % my; xs = X / sirka * mx + (r % 2) * vazba; c = np.floor(xs).astype(int) % mx
    fx, fy = (xs % 1) * sirka / mx, (Y / sirka * my % 1) * sirka / my; hr = sum2(n, n, 30, 30, 3); d = np.minimum(np.minimum(fx, sirka / mx - fx), np.minimum(fy, sirka / my - fy)) - .0012 * hr
    pos = r_.integers(0, n, (my, mx, 2)); v = sum2(n, n, 4, 5, 6, .6); yy, xx = np.mgrid[0:n, 0:n]; p = pos[r, c]; v = v[(yy + p[..., 0]) % n, (xx + p[..., 1]) % n]
    z = sum2(n, n, 170, 170, 3, .8); T = 1 + (r_.random((my, mx))[r, c] - .5) * 2 * ton
    A = mix(barva, tmava if tmava is not None else np.array(barva) * .62, zily * 1.6 * (v - .25)) * (T * (1 - zrno / 2 + zrno * z))[..., None]
    g = np.clip(d / spara, 0, 1); A = np.where((d > spara * .45)[..., None], A, np.array(spary) * (.8 + .4 * z)[..., None])
    return A, (g * .9 + .1 * z).astype(np.float32), rel


def koberec(barva, n=1024):
    ID, F1, F2 = bunky(n, 170); t = r_.random(170 * 170)[ID]; H = np.clip(1 - F1 * 1.3, 0, 1); s = sum2(n, n, 5, 5, 4)
    return np.array(barva)[None, None] * ((.60 + .42 * H) * (.82 + .34 * t) * (.92 + .16 * s))[..., None], H.astype(np.float32), .004


def omitka(barva, n=1024, hrub=.002, zrno=130):
    a, b = sum2(n, n, zrno, zrno, 3, .7), sum2(n, n, 5, 5, 4)
    return np.array(barva)[None, None] * (.93 + .07 * a + .05 * (b - .5))[..., None], a.astype(np.float32), hrub


def lepsi(m):
    """Založí materiály s novými texturami; m je pomocne.material."""
    D = lambda jm, dr, s, t, sirka, delka, **k: m(jm, drsnost=dr, tex=drevo(s, t, sirka, delka, **k), metru=(sirka, delka), drsna=.5)
    # venkovní modřínové až smrkové dřevo pod červenohnědou lazurou (fotka 3)
    D('obklad', .55, (.285, .046, .024), (.085, .013, .010), 1.2, 3.6, prkno=.12, n=2048, spara=.007, suku=3.4, ton=.24, kresba=.62, suk=(.030, .008, .007))
    D('obklad deska', .55, (.265, .043, .023), (.085, .013, .010), 1., 3.6, suku=2.5, kresba=.6, suk=(.030, .008, .007))
    D('podbití', .5, (.20, .050, .026), (.075, .018, .012), 1.2, 3.6, prkno=.10, spara=.005, suku=2.5, ton=.16, suk=(.03, .010, .008))
    # trámy: tmavě hnědá lazura s výraznými lety a suky (fotky 22 a 24)
    D('trámy', .42, (.200, .041, .015), (.052, .010, .0055), 1., 4., n=2048, suku=2.6, leto=11, kresba=.75, vlakno=.4, suk=(.014, .005, .004))
    D('palubky', .4, (.68, .335, .115), (.43, .155, .040), 1.2, 3.6, prkno=.10, n=2048, spara=.006, suku=5, ton=.12, kresba=.5, vlakno=.25, suk=(.17, .050, .016))
    m('prkna hrubá', drsnost=.95, tex=nehoblovana(), metru=(1.4, 3.828), drsna=.2)
    D('smrk', .6, (.60, .345, .135), (.36, .165, .050), 1., 4., n=2048, suku=3, kresba=.6, suk=(.14, .055, .02))
    D('smrk ležatý', .6, (.64, .41, .19), (.42, .215, .075), 1., 3., suku=9, kresba=.6, suk=(.15, .06, .025))
    D('smrk lak', .35, (.52, .185, .035), (.29, .075, .013), 1., 3., suku=3.5, suk=(.10, .025, .01))
    D('smrk deska', .6, (.52, .27, .085), (.36, .15, .04), 1., 3., suku=0, leto=5, kresba=.3)
    # nábytek a podlahy
    D('stupně', .32, (.42, .185, .065), (.24, .085, .026), 1., 2., prkno=.045, suku=0, leto=6, ton=.13, kresba=.4, delky=.5)
    D('dveře dřevo', .33, (.150, .033, .017), (.070, .0135, .0085), 1., 3., suku=0, leto=7, kresba=.45, vlakno=.5)
    D('okna dřevo', .33, (.17, .036, .019), (.080, .015, .009), 1., 3., suku=.5, leto=7, kresba=.45, vlakno=.4)
    D('parkety', .24, (.260, .062, .020), (.100, .022, .010), 1.2, 2.4, prkno=.024, n=2048, spara=.0007, suku=0, leto=3, ton=.42, kresba=.35, vlakno=.45, delky=.4)
    D('terasová prkna', .65, (.30, .095, .058), (.13, .040, .027), 1.4, 2.8, prkno=.14, spara=.008, suku=3, ton=.15)
    D('dub', .5, (.52, .335, .175), (.34, .195, .085), 1., 2., prkno=.25, suku=.6, leto=8, ton=.06, kresba=.5)
    D('dub tmavý', .38, (.27, .135, .050), (.125, .052, .018), 1., 2., suku=0, leto=11, kresba=.6)
    D('světlé dřevo', .5, (.65, .50, .33), (.47, .325, .19), 1., 2., suku=0, leto=7, kresba=.4)
    D('ořech', .42, (.175, .085, .040), (.055, .025, .014), 1., 2., prkno=.25, suku=1, leto=12, ton=.14, kresba=.65)
    D('ořech světlý', .35, (.29, .145, .055), (.13, .055, .020), 1., 2., suku=0, leto=9, kresba=.6)
    D('mahagon', .36, (.165, .040, .024), (.055, .012, .010), 1., 3., prkno=.09, suku=0, leto=5, ton=.28, kresba=.4, vlakno=.6)
    D('třešeň', .33, (.215, .052, .019), (.095, .020, .009), 1., 2., suku=1.2, leto=8, kresba=.55)
    D('buk', .42, (.54, .325, .165), (.38, .20, .09), 1., 2., suku=0, leto=6, kresba=.35)
    D('wenge', .38, (.034, .021, .017), (.009, .006, .0055), 1., 2., suku=0, leto=14, kresba=.55, vlakno=.6)
    # látky, kůže, koberce
    m('látka šedá', drsnost=.95, tex=tkanina((.47, .47, .465)), metru=.45)
    m('látka krémová', drsnost=.9, tex=tkanina((.76, .70, .58), melir=.15), metru=.4)
    m('látka tmavá', drsnost=.95, tex=tkanina((.026, .031, .062)), metru=.4)
    m('vínová látka', drsnost=.9, tex=tkanina((.16, .022, .044)), metru=.4)
    m('kůže tmavá', drsnost=.34, tex=kuze((.009, .034, .037)), metru=.35)
    m('koženka', drsnost=.42, tex=kuze((.78, .72, .60)), metru=.35)
    for j, c in (('koberec šedý', (.25, .25, .255)), ('koberec béžový', (.62, .55, .46)), ('koberec pískový', (.57, .41, .255)), ('koberec modrý', (.030, .15, .37)), ('koberec růžový', (.43, .19, .165))):
        m(j, drsnost=1, tex=koberec(c), metru=.8)
    # kámen, omítky, dlažby, venek
    m('omítka vnější', drsnost=.92, tex=omitka((.80, .77, .68), hrub=.004, zrno=150), metru=.8)
    m('omítka vnitřní', drsnost=.88, tex=omitka((.86, .86, .85), hrub=.0006, zrno=110), metru=1)
    m('terazzo', drsnost=.45, tex=terazzo((.47, .455, .43)), metru=.9)
    m('terazzo růžové', drsnost=.45, tex=terazzo((.50, .30, .27)), metru=.9)
    m('dlažba béžová', drsnost=.36, tex=dlazdice((.60, .50, .385), 1.32, .33, .33, spary=(.40, .35, .29), tmava=(.45, .345, .235)), metru=1.32)
    m('dlažba tmavá', drsnost=.28, tex=dlazdice((.040, .029, .027), 1.2, .6, .3, spara=.004, spary=(.10, .10, .10), ton=.14), metru=1.2)
    m('obklad antracit', drsnost=.38, tex=dlazdice((.056, .062, .075), 1.2, .6, .3, spara=.002, spary=(.035, .036, .04), zily=.6), metru=1.2)   # WC v koupelně 1.12, fotka 20
    al, vy = ryhovani()
    m('obklad rýhovaný', drsnost=.34, tex=(al, vy, 0), metru=1.2, drsna=.12)
    m('obklad rýhovaný svisle', drsnost=.34, tex=(al.transpose(1, 0, 2).copy(), vy.T.copy(), 0), metru=1.2, drsna=.12)
    m('obklad šedý', drsnost=.36, tex=dlazdice((.085, .090, .101), 1.2, .6, .3, spara=.004, spary=(.2, .2, .2), zily=.5), metru=1.2)
    m('zámková dlažba', drsnost=.85, tex=dlazdice((.44, .135, .098), 1.6, .2, .1, n=2048, spara=.007, spary=(.16, .085, .065), vazba=.5, ton=.17, zrno=.5, rel=.005), metru=1.6)
    m('zámková šedá', drsnost=.9, tex=dlazdice((.30, .29, .28), 1.6, .2, .1, spara=.007, spary=(.12, .12, .11), vazba=.5, ton=.14, zrno=.5, rel=.005), metru=1.6)
    m('linoleum', drsnost=.42, tex=(mix((.30, .265, .225), (.165, .14, .118), sum2(1024, 1024, 8, 5, 6, .75)), None, 0), metru=1.6)
    m('tráva', drsnost=1, tex=travnik(), metru=5)
    s = sum2(1024, 1024, 6, 6, 6, .7)
    m('fólie', drsnost=.5, tex=(np.array((.50, .52, .55))[None, None] * (.82 + .30 * s)[..., None], s, .02), metru=1.5)


if __name__ == '__main__':                                          # náhled bez Blenderu: python textury.py složka
    import sys, os
    from PIL import Image
    def m(jm, drsnost=0, tex=None, metru=1):
        if '--vse' in sys.argv or jm in ('obklad', 'trámy', 'palubky', 'smrk', 'parkety', 'dveře dřevo', 'stupně', 'ořech', 'terazzo', 'kůže tmavá', 'látka šedá', 'tráva', 'dlažba béžová', 'zámková dlažba', 'prkna hrubá', 'podbití'):
            a = np.clip(tex[0], 0, 1); a = np.where(a < .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055); mx, my = metru if isinstance(metru, tuple) else (metru, metru)
            Image.fromarray((a * 255).astype(np.uint8)).resize((500, round(500 * my / mx))).save(os.path.join(sys.argv[1], 'tx ' + jm + '.png'))
    lepsi(m)
