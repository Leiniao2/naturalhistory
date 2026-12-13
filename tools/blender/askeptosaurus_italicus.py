"""
Procedural Askeptosaurus italicus (Middle Triassic thalattosaur, ~2 m) for map colonies.

A long, eel-like marine reptile from Monte San Giorgio on the Swiss-Italian border: a long,
narrow, pointed snout full of small teeth, large eyes, a slender body, short limbs with
webbed, paddle-like feet and a very long, deep, flattened tail that drove it through the
water. Built with nh_tri_tetrapod; painted brown-grey with dark bands. Faces -Y, pivot at
the body centre (swimmer).

Output: Assets/Resources/Models/Species/Askeptosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402


def sway(y):
    s = max(0.0, (y + 0.1) / 1.1)
    return 0.12 * s * s


# After MSNM V456 / PIMUZ T 4846 (dorsal slabs) and the Tamura restoration: skull ~0.11 L,
# narrow snout widening to a broad back of the skull, slim neck, a wider and deeper trunk,
# tail ~0.55 L and laterally deep; short limbs ending in broad webbed hands and feet.
AXIS = [
    (-1.00, 0.000, 0.004, 0.004),
    (-0.96, 0.000, 0.009, 0.008),
    (-0.90, 0.001, 0.014, 0.012),
    (-0.84, 0.004, 0.024, 0.020),
    (-0.79, 0.006, 0.034, 0.028),
    (-0.75, 0.004, 0.024, 0.024),
    (-0.64, 0.002, 0.028, 0.030),
    (-0.52, -0.002, 0.050, 0.056),
    (-0.38, -0.004, 0.070, 0.074),
    (-0.22, -0.004, 0.068, 0.070),
    (-0.08, 0.000, 0.040, 0.046, sway(-0.08)),
    (0.08, 0.000, 0.026, 0.042, sway(0.08)),
    (0.30, 0.000, 0.018, 0.038, sway(0.30)),
    (0.55, 0.000, 0.012, 0.030, sway(0.55)),
    (0.78, 0.000, 0.007, 0.018, sway(0.78)),
    (1.00, 0.000, 0.002, 0.004, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.05, -0.48, -0.02), (0.08, -0.465, -0.032), (0.10, -0.445, -0.04)],
               radii=[0.020, 0.016, 0.012], paddle=(0.065, 0.040, 125, -5))
HIND = tt.Limb(pts=[(0.045, -0.12, -0.02), (0.08, -0.10, -0.032), (0.10, -0.075, -0.04)],
               radii=[0.022, 0.017, 0.013], paddle=(0.075, 0.045, 145, -5))

SPEC = tt.TetrapodSpec(
    name="Askeptosaurus",
    axis=AXIS, power=2.3,
    limbs=[FORE, HIND],
    voxel=0.0055, max_tris=9000,
    pivot="centre",
    mouth=(-1.0, -0.80, -0.002, 0.002, 0.003),
    teeth=(10, 0.007, 0.0018, -0.99, -0.83), lower_teeth=True,
    eyes=(-0.81, 0.018, 0.012, (0.85, 0.65, 0.20)),
    back=(0.22, 0.20, 0.17), flank=(0.46, 0.42, 0.36), belly=(0.86, 0.84, 0.76),
    pattern=("bands", (0.13, 0.12, 0.10), 26.0, 0.8, -0.7, 1.0),
)

if __name__ == "__main__":
    tt.run(SPEC)
