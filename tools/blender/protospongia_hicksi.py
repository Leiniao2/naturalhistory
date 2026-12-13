"""
Procedural Protospongia hicksi (Middle Cambrian reticulosan glass sponge; named by Hinde in 1888
from St David's, Wales, and also known from the Burgess Shale of British Columbia and the Marjum
Formation of Utah) for the map: a single thin-walled, globular-to-conical sac with a wide
osculum, its wall a fine square lattice of cross-shaped spicules.

Burgess Shale specimens are only fragments (the largest about 5 cm across) with spicules in up
to six size orders, so the whole-body shape here follows the usual reconstruction: a globular-
conical (pear-shaped) sac, widest in its upper third, narrowing to a small attachment base,
with a wide osculum. The lattice is the finest of the four Protospongia models: 14 primary
strands around, with a secondary strand between each pair (spicules of several size orders).
Pale buff silica ribs over darker tan windows. Fixed style: pivot at the base (z = 0).

Usage:
  blender --background --python tools/blender/protospongia_hicksi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProtospongiaHicksi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_protospongia as npr  # noqa: E402

SEED = 3
CELLS_AROUND = 14      # primary vertical strands (fine mesh: six spicule orders in the fossils)
# (radius, height) from the attachment base up to the rim: globular-conical sac
PROFILE = [(0.05, 0.0), (0.13, 0.08), (0.27, 0.3), (0.38, 0.58), (0.42, 0.82), (0.4, 1.02), (0.35, 1.15)]

COLORS = {
    "RIB": (0.90, 0.84, 0.68),     # pale buff silica strands
    "KNOT": (0.98, 0.95, 0.84),    # centres of the big cross-shaped spicules
    "WINDOW": (0.66, 0.56, 0.42),  # tan soft tissue between the strands
    "RIM": (0.86, 0.79, 0.62),
    "INSIDE": (0.22, 0.16, 0.11),
    "BASE": (0.50, 0.41, 0.30),
}


def build():
    return npr.build_sponge("ProtospongiaHicksi", PROFILE, CELLS_AROUND, ribs=(0.022, 0.014), rib_width=(0.12, 0.09),
                            wall=0.04, colors=COLORS, seed=SEED)


if __name__ == "__main__":
    nh.run(build, "ProtospongiaHicksi", ground=(0.45, 0.43, 0.38), views=((20, 25), (60, 55), (10, 80)))
