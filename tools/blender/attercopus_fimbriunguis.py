"""
Procedural Attercopus fimbriunguis for the map: a uraraneid arachnid, a close relative of
true spiders, from the Middle Devonian (Givetian, about 386 million years ago) of Gilboa,
New York; a few millimetres long. Its name means "poison-head with fringed claws".

It could already make silk - its fossil cuticle shows rows of silk spigots on plates under
the abdomen - but it lacked true spinnerets, so it probably laid down sheets of silk to
line burrows or wrap eggs rather than spinning webs. Unlike spiders it kept a segmented
opisthosoma (with separate tergite plates) and a long, jointed whip-like tail
(flagellum), like that of Chimerarachne. A rounded carapace with eyes, fanged
chelicerae, pedipalps and four pairs of long legs complete it.

Built with nh_dev_arthro pieces. Colours are unknown: dark grey-brown with paler joints.

Usage:
  blender --background --python tools/blender/attercopus_fimbriunguis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Attercopus.fbx (Ground: pivot on the ground,
facing -Y).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_dev_arthro as ar  # noqa: E402
import nh_ar_fossil_spider as sp  # noqa: E402

NAME = "Attercopus"

# Colours are unknown (cuticle fragments only): a warm brown like the published restoration.
CARAPACE = (0.40, 0.24, 0.14)
GROOVE = (0.20, 0.11, 0.06)
TERGITE = (0.36, 0.21, 0.12)
SOFT = (0.58, 0.44, 0.30)
RIM = (0.70, 0.54, 0.36)
LEG = (0.50, 0.32, 0.18)
LEG_DARK = (0.30, 0.18, 0.10)
FANG = (0.08, 0.05, 0.03)
SILK = (0.80, 0.72, 0.58)

BASE = 0.10


def build():
    mb = nh.MeshBuilder()
    # prosoma: a broad, rounded carapace about 0.4 of the body length
    cr = (0.15, 0.17, 0.065)
    c = Vector((0, -0.36, BASE + cr[2]))
    top = sp.cephalothorax(mb, c, cr, CARAPACE, tubercle=0.0, grooves=GROOVE, front_narrow=0.22)
    sp.eyes(mb, top, 0.020, 0.0065, n_pairs=3)
    # chelicerae with naked fangs (fang tip with a venom-duct hole), held down and forward
    sp.chelicerae(mb, c, cr, CARAPACE, FANG, style="forward", size=0.75)
    sp.palps(mb, c, cr, LEG, length=1.15, r=0.015, lift=0.05)
    # segmented opisthosoma: an oval under ~10 tergite plates
    ac = Vector((0, 0.03, BASE + 0.07))
    ab = (0.185, 0.24, 0.085)
    sp.abdomen_segmented(mb, ac, ab, 10, TERGITE, SOFT, rim_col=RIM, under_col=SOFT, overlap=1.6)
    mb.add(nh.tube([c + Vector((0, cr[1] * 0.85, -0.01)), ac - Vector((0, ab[1] * 0.9, 0.0))], [0.035, 0.035],
                   sides=8), sp.glossy(CARAPACE))
    # silk spigots: two rows on the rear edges of two ventral plates (no spinnerets)
    for k in range(2):
        y = ac.y - 0.02 + 0.09 * k
        mb.add(nh.uv_ellipsoid((0, y, ac.z - ab[2] * 0.80), (0.075, 0.035, 0.010), 10, 4), sp.glossy(SOFT))
        for j in range(7):
            x = (j - 3) * 0.018
            p = Vector((x, y + 0.030, ac.z - ab[2] * 0.86))
            mb.add(nh.tube([p, p + Vector((0, 0.008, -0.012))], [0.004, 0.0015], sides=4), SILK)
    # flagellum: 12 short, collared articles and a long terminal one, held out behind and slightly up
    root = ac + Vector((0, ab[1] * 0.97, 0.0))
    pts = [root]
    for k in range(12):
        pts.append(pts[-1] + Vector((0, 0.042, 0.010 - 0.0009 * k)))
    pts.append(pts[-1] + Vector((0, 0.11, -0.004)))
    radii = [0.020 * (1.0 - 0.6 * k / 13) for k in range(14)]
    radii[-1] = 0.004
    ar.jointed(mb, pts, radii, sp.glossy(TERGITE), RIM, sides=6)
    # setae on the collars
    for k in range(1, 13):
        for a in (-1, 1):
            p = pts[k] + Vector((a * radii[k], 0, 0))
            mb.add(nh.tube([p, p + Vector((a * 0.018, 0.016, 0.006))], [0.0025, 0.0], sides=3), LEG_DARK)
    # four pairs of fairly stout, bristly legs (fimbriate claws)
    sp.legs(mb, c, cr, BASE,
            ((-0.80, -0.30, 0.44, 0.19), (-0.30, -0.10, 0.50, 0.21),
             (0.25, 0.10, 0.49, 0.20), (0.75, 0.34, 0.44, 0.21)),
            0.025, LEG, LEG_DARK, light_frac=0.55, bands=(2, 2, 2), knob=RIM,
            hairs=7, hair_len=0.035, hair_col=LEG_DARK, seed=7)
    return sp.finish(mb, NAME, BASE)


if __name__ == "__main__":
    sp.run(build, NAME)
