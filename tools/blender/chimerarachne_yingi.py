"""
Procedural Chimerarachne yingi (mid-Cretaceous Burmese amber, Myanmar, about 100 million
years ago; a uraraneid "spider with a tail", body about 2.5 mm plus a 3 mm tail) for map
colonies (Ground style).

Part spider, part something older: a small rounded carapace with a cluster of eyes and
short chelicerae, male pedipalps with swollen bulb-like tips, four pairs of hairy legs,
a segmented abdomen still covered by narrow tergite plates, true spinnerets at its rear,
and, sticking out behind, a long, jointed whip tail (flagellum) longer than the body.
Amber-brown. Built with nh_ar_fossil_spider. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/chimerarachne_yingi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ChimerarachneYingi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_fossil_spider as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "ChimerarachneYingi"
CARAPACE = (0.36, 0.22, 0.12)
GROOVE = (0.16, 0.09, 0.05)
TERGITE = (0.30, 0.18, 0.10)
SOFT = (0.52, 0.40, 0.26)
RIM = (0.66, 0.50, 0.30)
LEG = (0.56, 0.40, 0.22)
LEG_DARK = (0.28, 0.17, 0.09)
BULB = (0.20, 0.12, 0.07)
FANG = (0.08, 0.05, 0.03)

BASE = 0.08


def build():
    mb = nh.MeshBuilder()
    cr = (0.10, 0.12, 0.05)
    c = Vector((0, -0.42, BASE + cr[2]))
    top = sp.cephalothorax(mb, c, cr, CARAPACE, tubercle=0.015, grooves=GROOVE)
    sp.eyes(mb, top, 0.018, 0.006, n_pairs=4)
    sp.chelicerae(mb, c, cr, CARAPACE, FANG, style="down", size=1.1)
    sp.palps(mb, c, cr, LEG, length=1.0, bulb=0.026, bulb_col=BULB, r=0.011, lift=0.04)
    ac = Vector((0, -0.17, BASE + 0.05))
    ab = (0.125, 0.16, 0.07)
    sp.abdomen_segmented(mb, ac, ab, 7, TERGITE, SOFT, rim_col=RIM, under_col=TERGITE, overlap=1.0)
    mb.add(nh.tube([c + Vector((0, cr[1] * 0.85, 0)), ac - Vector((0, ab[1] * 0.85, 0))], [0.02, 0.02], sides=6),
           sp.glossy(CARAPACE))
    # spinnerets at the rear, under the tail's root
    sp.spinnerets(mb, ac + Vector((0, ab[1] * 0.85, -0.03)), 2, 0.055, 0.009, SOFT, spread=0.018, droop=-0.35)
    # the long whip tail, slightly raised
    sp.flagellum(mb, ac + Vector((0, ab[1] * 0.95, 0.01)), 14, 0.05, 0.016, TERGITE, RIM, rise=0.012, curl=0.0006)
    sp.legs(mb, c, cr, BASE,
            ((-0.80, -0.34, 0.46, 0.22), (-0.30, -0.12, 0.52, 0.24),
             (0.20, 0.12, 0.46, 0.21), (0.70, 0.36, 0.48, 0.24)),
            0.013, LEG, LEG_DARK, light_frac=0.5, bands=(2, 2, 2),
            hairs=6, hair_len=0.025, hair_col=LEG_DARK, seed=11)
    return sp.finish(mb, NAME, BASE)


if __name__ == "__main__":
    sp.run(build, NAME)
