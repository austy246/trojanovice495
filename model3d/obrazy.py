"""Vyřízne obrazy na stěnách z fotek a srovná jejich perspektivu do obrazy/*.jpg (potřebuje Pillow a numpy).

    python model3d/obrazy.py
"""
import os
import numpy as np
from PIL import Image
ZDE = os.path.dirname(os.path.abspath(__file__))
# název: fotka, rohy ve fotce široké 1920 px (vlevo nahoře, vpravo nahoře, vpravo dole, vlevo dole), poměr šířka/výška
OBRAZY = {
    'ulice': ('11-obytna-hala-3', ((688, 516), (831, 515), (831, 625), (688, 625)), 1.30),
    'strom': ('11-obytna-hala-3', ((1120, 513), (1236, 513), (1236, 656), (1120, 656)), .81),
    'les': ('11-obytna-hala-3', ((1459, 477), (1546, 449), (1547, 550), (1460, 565)), 1.32),
    'park': ('09-obytna-hala', ((260, 480), (473, 489), (473, 640), (260, 640)), 1.36),
    'tesař': ('10-obytna-hala-galerie', ((1150, 207), (1186, 234), (1182, 444), (1147, 428)), .56),
    'lekníny': ('08-jidelni-hala', ((1580, 238), (1798, 106), (1799, 354), (1581, 418)), 1.33),
    'krb': ('08-jidelni-hala', ((1188, 492), (1337, 492), (1337, 587), (1188, 587)), 1.57),
    'mramor': ('08-jidelni-hala', ((1172, 625), (1356, 625), (1356, 764), (1173, 764)), 1.33),
    'moře 2': ('32-vstupni-hala-v2', ((1459, 222), (1717, 44), (1689, 596), (1448, 602)), .78),
    'moře 3': ('32-vstupni-hala-v2', ((762, 521), (899, 521), (899, 618), (762, 618)), 1.41),
    'strom života': ('15-pokoj', ((671, 402), (832, 374), (835, 520), (671, 540)), 1.49),
    # celé jsou jen ve videoprohlídce; snímky z ní (0:10 a 0:20) leží vedle vyříznutých obrazů
    'večeře': ('zdroj video 0-10', ((34.5, 268), (382, 269.3), (387.5, 448.3), (45.8, 446.5)), 1.94),
    'kavárna': ('zdroj video 0-20', ((1232.4, 387), (1310.8, 387.6), (1306, 496.3), (1228.9, 493.4)), .72),
    'moře 1': ('32-vstupni-hala-v2', ((2, 262), (126, 311), (151, 622), (2, 622)), .70),
}


def srovnej(im, rohy, w, h):
    """Homografie z cílového obdélníku do čtyřúhelníku ve fotce."""
    k = im.width / 1920
    A, b = [], []
    for (x, y), (u, v) in zip(((0, 0), (w, 0), (w, h), (0, h)), rohy):
        u, v = u * k, v * k
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    return im.transform((w, h), Image.PERSPECTIVE, np.linalg.solve(np.array(A, float), np.array(b, float)), Image.BICUBIC)


if __name__ == '__main__':
    os.makedirs(os.path.join(ZDE, 'obrazy'), exist_ok=True)
    for jm, (fotka, rohy, pomer) in OBRAZY.items():
        im = Image.open(os.path.join(ZDE, 'obrazy', fotka + '.jpg') if fotka.startswith('zdroj') else os.path.join(ZDE, '..', 'public', 'fotky', fotka + '-plna.jpg')).convert('RGB')
        h = 512
        v = srovnej(im, rohy, round(h * pomer), h)
        if fotka.startswith('zdroj'):                   # video je tmavší a modřejší než fotky
            a = np.asarray(v, float) / 255; a = np.clip(a * [1.32, 1.24, 1.08], 0, 1) ** .92; v = Image.fromarray((a * 255).astype('uint8'))
        v.save(os.path.join(ZDE, 'obrazy', jm + '.jpg'), quality=92)
