"""
Procedural Effigia okeeffeae (Late Triassic shuvosaurid pseudosuchian, ~2.5 m) for map
colonies.

A crocodile-line archosaur from the Ghost Ranch quarry of New Mexico that looked
astonishingly like a later ostrich dinosaur: a small, toothless head with a horny beak
and big eyes on a long neck, a short deep body, tiny arms, long hind legs walking on
two legs and a very long tail. Built with the shared Triassic tetrapod recipe
(nh_tri_tetrapod.py). Painted rusty ochre with a darker back, faint stripes and a pale
belly, the beak horn-coloured (speculative). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/effigia_okeeffeae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Effigia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402

BEAK = (0.30, 0.26, 0.20)


def sway(y):
    s = max(0.0, (y - 0.15) / 0.85)
    return 0.09 * s * s


# Axis after Nesbitt 2007 / the Wikipedia skeletal (AMNH FR 30587): skull 0.07 L, neck 0.13 L,
# trunk 0.21 L, tail 0.59 L; hip joint 0.21 L above ground, back top 0.23 L, deep narrow trunk,
# neck in a low S with the head a little above the back.
AXIS = [
    (-1.00, 0.497, 0.003, 0.003),
    (-0.975, 0.503, 0.010, 0.011),
    (-0.94, 0.511, 0.018, 0.020),
    (-0.90, 0.518, 0.027, 0.032),
    (-0.865, 0.523, 0.033, 0.037),
    (-0.835, 0.512, 0.022, 0.026),
    (-0.78, 0.488, 0.022, 0.027),
    (-0.70, 0.455, 0.028, 0.033),
    (-0.62, 0.415, 0.042, 0.052),
    (-0.53, 0.355, 0.066, 0.092),
    (-0.41, 0.330, 0.080, 0.122),
    (-0.29, 0.342, 0.080, 0.112),
    (-0.18, 0.385, 0.066, 0.076),
    (-0.06, 0.400, 0.050, 0.056),
    (0.10, 0.392, 0.037, 0.041, sway(0.10)),
    (0.30, 0.372, 0.025, 0.027, sway(0.30)),
    (0.50, 0.348, 0.016, 0.017, sway(0.50)),
    (0.70, 0.324, 0.009, 0.009, sway(0.70)),
    (0.88, 0.304, 0.004, 0.004, sway(0.88)),
    (0.98, 0.294, 0.002, 0.002, sway(0.98)),
]

LEGS = tt.Limb(pts=[(0.068, -0.18, 0.40), (0.084, -0.265, 0.215), (0.080, -0.135, 0.068), (0.078, -0.165, 0.016)],
               radii=[0.056, 0.032, 0.019, 0.014], toes=3, toe_len=0.075, toe_r=0.012, toe_spread=40,
               stride=10, claw_len=0.018)
ARMS = tt.Limb(pts=[(0.058, -0.525, 0.275), (0.070, -0.50, 0.195), (0.066, -0.535, 0.135), (0.060, -0.55, 0.118)],
               radii=[0.018, 0.013, 0.010, 0.008], toes=3, toe_len=0.02, toe_r=0.005, toe_spread=25,
               toe_drop=0.012, claw_len=0.011)


def beak(co, n, c, spec):
    c = nh.lerp(c, BEAK, nh.smoothstep(-0.93, -0.96, co.y))
    return c


SPEC = tt.TetrapodSpec(
    name="Effigia",
    axis=AXIS,
    blobs=[((0.060, -0.17, 0.345), (0.054, 0.115, 0.095), 25), ((0.0, -0.06, 0.39), (0.05, 0.08, 0.06), 0)],
    limbs=[LEGS, ARMS],
    voxel=0.0085, max_tris=11000,
    mouth=(-0.995, -0.905, 0.494, 0.512, 0.003),
    eyes=(-0.882, 0.532, 0.0145, (0.75, 0.45, 0.10)),
    back=(0.42, 0.22, 0.10), flank=(0.74, 0.50, 0.26), belly=(0.92, 0.84, 0.66),
    pattern=("stripe", (0.30, 0.15, 0.08), 0.35, 0.18, 0.55, -0.6, 0.5),
    paint_extra=beak,
)

if __name__ == "__main__":
    tt.run(SPEC)
