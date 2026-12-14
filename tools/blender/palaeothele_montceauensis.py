"""
Procedural Palaeothele montceauensis (Late Carboniferous, Montceau-les-Mines, France; a
mesothele spider about a centimetre long) for map colonies (Ground style).

A primitive "segmented spider" like the living Liphistius trapdoor spiders: an oval,
reddish-brown carapace with the eyes on a raised mound at the front, big forward-jutting
chelicerae, a soft, egg-shaped abdomen whose back still carries a row of ten thin, hard plates
(tergites) with pale rims (local abdomen_liphistiid()), spinnerets set far forward under the abdomen, and four pairs of stout, fairly short,
spiny, banded legs, body carried low. Built with nh_ar_fossil_spider. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/palaeothele_montceauensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PalaeotheleMontceauensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_fossil_spider as sp  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

NAME = "PalaeotheleMontceauensis"
CARAPACE = (0.42, 0.20, 0.10)
GROOVE = (0.16, 0.07, 0.04)
TERGITE = (0.18, 0.10, 0.06)
RIM = (0.62, 0.46, 0.30)
SOFT = (0.50, 0.38, 0.28)
LEG = (0.50, 0.30, 0.16)
LEG_DARK = (0.20, 0.11, 0.06)
FANG = (0.08, 0.05, 0.03)

BASE = 0.09


def abdomen_liphistiid(mb, c, radii, n):
    """Soft, egg-shaped opisthosoma with a row of n thin dorsal tergite plates moulded onto its
    back (each rising slightly to its rear edge, pale-rimmed), soft membrane at the sides - the
    Liphistius look (local; nh_ar_fossil_spider.abdomen_segmented stacks separate discs)."""
    ax, ay, az = radii
    bm = nh.uv_ellipsoid((0, 0, 0), (ax, az, ay), 28, 40)
    nh.transform(bm, Matrix.Translation(c) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    y0, y1 = c.y - ay * 0.86, c.y + ay * 0.80
    seg = (y1 - y0) / n
    for v in bm.verts:
        u = (v.co.y - c.y) / ay
        v.co.x *= 1.0 + 0.10 * u - 0.05 * u * u            # widest behind the middle
        if v.co.z < c.z:
            v.co.z = c.z + (v.co.z - c.z) * 0.8
        else:
            ph = (v.co.y - y0) / seg
            if 0.0 < ph < n:
                v.co.z += az * 0.07 * (ph - math.floor(ph)) * min(1.0, (v.co.z - c.z) / (az * 0.3))
    soft_g, terg_g = sp.glossy(SOFT), sp.glossy(TERGITE)

    def col(co, nn):
        ph = (co.y - y0) / seg
        u = (co.y - c.y) / ay
        hw = ax * math.sqrt(max(0.02, 1.0 - u * u))
        plate_w = hw * (0.55 + 0.25 * math.sqrt(max(0.0, 1.0 - u * u)))
        if 0.0 < ph < n and nn.z > 0.25 and abs(co.x) < plate_w:
            k = terg_g(co, nn)
            f = ph - math.floor(ph)
            if f > 0.80 or abs(co.x) > plate_w * 0.88:
                k = nh.lerp(k, RIM, 0.65)                  # pale plate rims
            return k
        return soft_g(co, nn)
    mb.add(bm, col)


def build():
    mb = nh.MeshBuilder()
    cr = (0.15, 0.17, 0.065)
    c = Vector((0, -0.25, BASE + cr[2]))
    top = sp.cephalothorax(mb, c, cr, CARAPACE, tubercle=0.035, grooves=GROOVE)
    sp.eyes(mb, top, 0.025, 0.008, n_pairs=4)
    sp.chelicerae(mb, c, cr, CARAPACE, FANG, style="forward", size=1.0)
    sp.palps(mb, c, cr, LEG, length=1.3, r=0.017)
    # abdomen with a row of tergites
    ac = Vector((0, 0.12, BASE + 0.07))
    abdomen_liphistiid(mb, ac, (0.17, 0.22, 0.085), 10)
    # pedicel
    mb.add(nh.tube([c + Vector((0, cr[1] * 0.8, -0.01)), ac - Vector((0, 0.19, 0.0))], [0.05, 0.06], sides=10),
           sp.glossy(SOFT))
    # spinnerets set far forward under the middle of the abdomen (mesothele), poking back
    sp.spinnerets(mb, (0, 0.14, BASE + 0.0), 2, 0.07, 0.011, SOFT, spread=0.02, droop=-0.15)
    sp.legs(mb, c, cr, BASE,
            ((-0.85, -0.30, 0.40, 0.13), (-0.35, -0.11, 0.45, 0.14),
             (0.15, 0.09, 0.44, 0.13), (0.65, 0.30, 0.40, 0.14)),
            0.032, LEG, LEG_DARK, light_frac=0.55, bands=(2, 2, 2),
            hairs=7, hair_len=0.035, hair_col=LEG_DARK, seed=3)
    return sp.finish(mb, NAME, BASE)


if __name__ == "__main__":
    sp.run(build, NAME)
