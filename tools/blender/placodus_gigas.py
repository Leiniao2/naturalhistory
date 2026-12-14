"""
Procedural Placodus gigas (Middle Triassic placodont, ~2 m) for map colonies (Swim style).

A stocky, slow marine reptile of the Muschelkalk sea of Germany (about 243 million years
ago). A short, deep skull with forward-jutting, peg-like front teeth for prising shellfish
off the sea floor and great flat crushing tooth-plates in the jaws and palate; a short
neck, a heavy, barrel-shaped body with a row of bony knobs down the spine, short paddle
limbs with webbed toes and a long, deep, flattened tail. Its dense, heavy bones worked as
ballast for feeding on the bottom. Built with the shared Triassic tetrapod recipe
(nh_tri_tetrapod.py). Painted brown-grey with a darker back and a pale belly
(speculative). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/placodus_gigas.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Placodus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.2) / 0.8)
    return 0.09 * s * s


# Proportions from Nobu Tamura's lateral restoration, the Placodus/Cyamodus plate, the
# Muschelkalk mount (front-quarter) and the AMNH 4985 skull cast: skull ~0.12 L, deep and
# broad behind (width ~0.8 skull length) with a short blunt rounded snout and big orbits
# high on the side; short neck; deep barrel trunk (depth ~0.14 L, width ~0.18 L); long tail
# ~0.45 L, laterally flattened into an oar. Short limbs with five webbed, clawed toes.
AXIS = [
    (-1.00, -0.010, 0.046, 0.028),
    (-0.975, -0.004, 0.068, 0.046),
    (-0.93, 0.004, 0.084, 0.064),
    (-0.86, 0.012, 0.094, 0.078),
    (-0.79, 0.016, 0.104, 0.084),
    (-0.75, 0.016, 0.096, 0.084),
    (-0.70, 0.016, 0.098, 0.090),
    (-0.60, 0.018, 0.130, 0.115),
    (-0.45, 0.020, 0.172, 0.140),
    (-0.20, 0.020, 0.182, 0.145),
    (0.02, 0.015, 0.155, 0.124),
    (0.16, 0.010, 0.095, 0.092),
    (0.32, 0.004, 0.048, 0.078, sway(0.32)),
    (0.55, -0.002, 0.030, 0.064, sway(0.55)),
    (0.78, -0.006, 0.018, 0.044, sway(0.78)),
    (0.92, -0.008, 0.009, 0.022, sway(0.92)),
    (1.00, -0.010, 0.002, 0.004, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.12, -0.48, -0.06), (0.22, -0.46, -0.10), (0.27, -0.44, -0.13), (0.28, -0.45, -0.135)],
               radii=[0.042, 0.034, 0.027, 0.022], toes=5, toe_len=0.05, toe_r=0.010, toe_spread=70,
               toe_yaw=40, toe_drop=0.004, claws=True, claw_len=0.012, sole=(0.040, 0.034, 0.009))
HIND = tt.Limb(pts=[(0.10, 0.05, -0.05), (0.19, 0.10, -0.09), (0.24, 0.15, -0.12), (0.25, 0.16, -0.125)],
               radii=[0.044, 0.035, 0.028, 0.023], toes=5, toe_len=0.058, toe_r=0.011, toe_spread=70,
               toe_yaw=65, toe_drop=0.004, claws=True, claw_len=0.012, sole=(0.042, 0.038, 0.009))


def front_teeth(mb, surf, spec):
    # procumbent, chisel-like premaxillary "incisors" jutting forward out of the blunt snout
    for sx in (-0.021, -0.007, 0.007, 0.021):
        base = Vector((sx, -0.975, -0.018))
        mb.add(tt.cone(base, base + Vector((sx * 0.3, -0.042, -0.018)), 0.0075), tt.TOOTH, smooth=False)


SPEC = tt.TetrapodSpec(
    name="Placodus",
    axis=AXIS,
    limbs=[FORE, HIND],
    voxel=0.01, max_tris=10000,
    pivot="centre",
    mouth=(-1.0, -0.80, -0.016, -0.004, 0.005),
    eyes=(-0.875, 0.040, 0.019, (0.70, 0.55, 0.20)),
    plates=[dict(xs=(0.0,), y0=-0.62, y1=0.55, step=0.06, size=0.020, kind="knob", height=0.8, taper=0.5,
                 follow=sway, col=(0.24, 0.20, 0.15))],
    back=(0.30, 0.30, 0.22), flank=(0.52, 0.50, 0.38), belly=(0.84, 0.80, 0.66),
    pattern=("bands", (0.36, 0.20, 0.14), 18.0, 0.35, -0.70, 0.95),
    post=front_teeth,
)

if __name__ == "__main__":
    tt.run(SPEC)
