"""
Procedural Ouroborus cataphractus, the armadillo girdled lizard (living, Western
Cape, South Africa) for map colonies. Built with nh_tri_tetrapod.py.

A small, squat, heavily armoured lizard rarely over 15-20 cm long, its body and
thick tail sheathed in rings of stout spiny scales (osteoderms), with a short
blunt head. Shown here in its normal basking stance; its famous defensive trick,
rolling into a ring and gripping its own tail tip in its jaws, is left to the
game's animation rather than the rest pose modelled here. Sandy tan-brown,
darker spine tips. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ouroborus_cataphractus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArmadilloLizard.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.20) / 0.80)
    return 0.04 * s * s


AXIS = [
    (-1.00, 0.034, 0.016, 0.016),
    (-0.90, 0.038, 0.038, 0.028),
    (-0.80, 0.040, 0.046, 0.030),
    (-0.68, 0.038, 0.040, 0.028),
    (-0.50, 0.040, 0.044, 0.034),
    (-0.24, 0.044, 0.062, 0.046),
    (0.02, 0.046, 0.066, 0.048),
    (0.26, 0.040, 0.050, 0.040, sway(0.26)),
    (0.52, 0.032, 0.034, 0.030, sway(0.52)),
    (0.76, 0.024, 0.024, 0.022, sway(0.76)),
    (1.00, 0.016, 0.015, 0.015, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.036, -0.42, 0.044), (0.080, -0.44, 0.030), (0.090, -0.47, 0.010), (0.090, -0.48, 0.004)],
               radii=[0.019, 0.015, 0.011, 0.008], toes=5, toe_len=0.022, toe_r=0.0055, toe_spread=80,
               toe_yaw=30, stride=8, claw_len=0.010)
HIND = tt.Limb(pts=[(0.044, 0.0, 0.046), (0.095, -0.01, 0.032), (0.108, 0.02, 0.010), (0.108, 0.01, 0.004)],
               radii=[0.021, 0.016, 0.012, 0.008], toes=5, toe_len=0.025, toe_r=0.006, toe_spread=78,
               toe_yaw=32, stride=-8, claw_len=0.011)

PLATES = [
    dict(xs=(0.0,), y0=-0.62, y1=0.98, step=0.028, size=0.013, kind="spike", height=2.2, taper=0.25,
         col=(0.34, 0.26, 0.13), keel_col=(0.52, 0.42, 0.22)),
    dict(xs=(-0.55, 0.55), y0=-0.55, y1=0.90, step=0.032, size=0.010, kind="spike", height=1.8, taper=0.3,
         col=(0.34, 0.26, 0.13), keel_col=(0.50, 0.40, 0.21)),
]

SPEC = tt.TetrapodSpec(
    name="ArmadilloLizard",
    axis=AXIS,
    limbs=[FORE, HIND],
    voxel=0.0036, max_tris=9000,
    scale_bump=0.0012, scale_freq=55.0,
    eyes=(-0.76, 0.038, 0.011, (0.30, 0.22, 0.10)),
    nostrils=(-0.96, 0.034),
    plates=PLATES,
    back=(0.58, 0.46, 0.24), flank=(0.64, 0.52, 0.30), belly=(0.80, 0.70, 0.48),
    pattern=("bands", (0.40, 0.31, 0.16), 16.0, 0.25),
)

if __name__ == "__main__":
    tt.run(SPEC, ground=(0.55, 0.44, 0.26))
