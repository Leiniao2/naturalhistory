"""
Procedural Palaeothele montceauensis (Late Carboniferous, Montceau-les-Mines, France; a
mesothele spider about a centimetre long) for map colonies (Ground style).

A primitive "segmented spider" like the living Liphistius trapdoor spiders: an oval,
reddish-brown carapace with the eyes on a raised mound at the front, big forward-jutting
chelicerae, a rounded abdomen still covered by a row of hard dorsal plates (tergites) with
pale rims, spinnerets set far forward under the abdomen, and four pairs of stout, spiny,
banded legs. Built with nh_ar_fossil_spider. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/palaeothele_montceauensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PalaeotheleMontceauensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_fossil_spider as sp  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "PalaeotheleMontceauensis"
CARAPACE = (0.42, 0.20, 0.10)
GROOVE = (0.16, 0.07, 0.04)
TERGITE = (0.22, 0.13, 0.08)
RIM = (0.62, 0.46, 0.30)
SOFT = (0.50, 0.38, 0.28)
LEG = (0.50, 0.30, 0.16)
LEG_DARK = (0.20, 0.11, 0.06)
FANG = (0.08, 0.05, 0.03)

BASE = 0.09


def build():
    mb = nh.MeshBuilder()
    cr = (0.15, 0.17, 0.065)
    c = Vector((0, -0.25, BASE + cr[2]))
    top = sp.cephalothorax(mb, c, cr, CARAPACE, tubercle=0.035, grooves=GROOVE)
    sp.eyes(mb, top, 0.025, 0.008, n_pairs=4)
    sp.chelicerae(mb, c, cr, CARAPACE, FANG, style="forward", size=1.0)
    sp.palps(mb, c, cr, LEG, length=1.3, r=0.017)
    # abdomen with a row of tergites
    ac = Vector((0, 0.13, BASE + 0.075))
    sp.abdomen_segmented(mb, ac, (0.16, 0.22, 0.085), 8, TERGITE, SOFT, rim_col=RIM, under_col=TERGITE, overlap=1.05)
    # spinnerets under the middle of the abdomen, poking out behind (mesothele)
    sp.spinnerets(mb, (0, 0.20, BASE + 0.01), 2, 0.07, 0.010, SOFT, spread=0.02, droop=-0.15)
    sp.legs(mb, c, cr, BASE,
            ((-0.85, -0.36, 0.46, 0.20), (-0.35, -0.14, 0.52, 0.22),
             (0.15, 0.10, 0.50, 0.20), (0.65, 0.36, 0.46, 0.22)),
            0.022, LEG, LEG_DARK, light_frac=0.55, bands=(2, 2, 2),
            hairs=7, hair_len=0.035, hair_col=LEG_DARK, seed=3)
    return sp.finish(mb, NAME, BASE)


if __name__ == "__main__":
    sp.run(build, NAME)
