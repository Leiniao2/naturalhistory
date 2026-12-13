"""
Procedural Coelophysis bauri (Late Triassic coelophysoid theropod, ~3 m) for map colonies.

A slender, lightly built early theropod from the Ghost Ranch quarry of New Mexico, caught
mid-stride: a long, low, narrow skull with a kink-free tapering snout and many small
recurved teeth, a long S-curved neck, a short slim trunk, a very long thin tail held out
behind, short grasping arms and long, bird-like hind legs with three main toes. Built
with the shared Triassic tetrapod recipe (nh_tri_tetrapod.py). Painted grey-tan with dark
bands across the back and tail and a pale belly (speculative).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/coelophysis_bauri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Coelophysis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, y / 1.0)
    return 0.10 * s * s


# Proportions from the Jeff Martz and Tamura restorations, the Ghost Ranch mounts and
# Colbert 1989: skull ~0.10 L, long S-curved neck ~0.14 L, short trunk ~0.16 L, very long
# thin tail ~0.60 L; hip joint ~0.19 L above ground, back top ~0.21 L, head a little above
# the back.
AXIS = [
    (-1.00, 0.462, 0.004, 0.005),
    (-0.97, 0.468, 0.010, 0.012),
    (-0.92, 0.476, 0.014, 0.018),
    (-0.86, 0.485, 0.018, 0.024),
    (-0.815, 0.490, 0.022, 0.028),
    (-0.785, 0.482, 0.016, 0.020),
    (-0.75, 0.466, 0.015, 0.019),
    (-0.70, 0.448, 0.017, 0.021),
    (-0.645, 0.425, 0.022, 0.027),
    (-0.59, 0.400, 0.032, 0.040),
    (-0.53, 0.382, 0.044, 0.058),
    (-0.45, 0.376, 0.054, 0.074),
    (-0.36, 0.378, 0.056, 0.078),
    (-0.28, 0.380, 0.050, 0.062),
    (-0.18, 0.392, 0.036, 0.040),
    (0.00, 0.398, 0.024, 0.026, sway(0.00)),
    (0.20, 0.404, 0.017, 0.018, sway(0.20)),
    (0.42, 0.414, 0.012, 0.012, sway(0.42)),
    (0.64, 0.428, 0.008, 0.008, sway(0.64)),
    (0.85, 0.440, 0.0045, 0.0045, sway(0.85)),
    (1.00, 0.446, 0.002, 0.002, sway(1.00)),
]

LEGS = tt.Limb(pts=[(0.05, -0.19, 0.37), (0.068, -0.275, 0.24), (0.066, -0.165, 0.11), (0.066, -0.215, 0.015)],
               radii=[0.040, 0.025, 0.016, 0.012], toes=3, toe_len=0.056, toe_r=0.0095, toe_spread=44,
               stride=13, claw_len=0.018)
ARMS = tt.Limb(pts=[(0.040, -0.49, 0.345), (0.054, -0.46, 0.292), (0.049, -0.52, 0.268), (0.045, -0.545, 0.257)],
               radii=[0.016, 0.012, 0.009, 0.008], toes=3, toe_len=0.026, toe_r=0.0045, toe_spread=30,
               toe_drop=0.015, claw_len=0.010, stride=-6)

SPEC = tt.TetrapodSpec(
    name="Coelophysis",
    axis=AXIS,
    blobs=[((0.048, -0.20, 0.33), (0.038, 0.085, 0.068), 25),
           ((0.0, -0.87, 0.492), (0.012, 0.05, 0.012))],
    limbs=[LEGS, ARMS],
    voxel=0.0075, max_tris=11000,
    mouth=(-1.0, -0.835, 0.461, 0.471, 0.0035),
    teeth=(13, 0.011, 0.003, -0.985, -0.845),
    eyes=(-0.828, 0.498, 0.0095, (0.85, 0.62, 0.15)),
    back=(0.30, 0.27, 0.22), flank=(0.58, 0.52, 0.42), belly=(0.86, 0.82, 0.72),
    pattern=("bands", (0.16, 0.13, 0.10), 26.0, 0.75, -0.55, 1.1),
    head=((0.62, 0.30, 0.18), -0.79, 0.35),
)

if __name__ == "__main__":
    tt.run(SPEC)
