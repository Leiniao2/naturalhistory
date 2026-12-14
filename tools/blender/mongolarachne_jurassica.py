"""
Procedural Mongolarachne jurassica (described as Nephila jurassica; Middle Jurassic web-spinning spider, Daohugou, China) for map
colonies: the spider itself, standing on its long legs (it used to be drawn on its web).

The largest spider known from the fossil record, with a leg span of about 15 cm: a dark
brown body with a paler mottled stripe down the abdomen, and very long dark legs banded
with tan, bearing tufts of hairs on the tibiae (thickened dark rings). Built with
nh_orbweaver.py. Faces -Y, pivot on the ground (Ground style).

Usage:
  blender --background --python tools/blender/mongolarachne_jurassica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/NephilaJurassica.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_orbweaver  # noqa: E402

TAN = (0.66, 0.50, 0.28)
DARK_BROWN = (0.16, 0.10, 0.06)

PARAMS = dict(
    abd=(0.09, 0.30, 0.08),
    ceph_col=(0.12, 0.08, 0.05),
    abd_col=DARK_BROWN, abd_dark=DARK_BROWN, abd_stripes=0.0, abd_mid=TAN, abd_tip=(0.30, 0.16, 0.08),
    leg_light=TAN, leg_dark=DARK_BROWN, leg_light_frac=0.35, tufts=True,
)

if __name__ == "__main__":
    nh_orbweaver.run(PARAMS, "NephilaJurassica")
