"""
Procedural Eryops megacephalus (Early Permian temnospondyl, ~2 m) for map colonies.

A big, heavy, crocodile-like amphibian: a huge, broad, flattened, triangular head (about a
quarter of its length) with eyes on top and a mouth lined with sharp teeth, a squat,
broad body low to the ground on short strong sprawling legs (four fingers, five toes) and
a short, thick tail. Dark grey-brown with blotchy darker spots and a dull yellowish belly.
Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/eryops_megacephalus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Eryops.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402

def _fused(b, spec):
    """Short tabular horns at the back corners of the skull table, either side of the otic notch."""
    for sx in (1, -1):
        b.add(pt.cone(pt.V((sx * 0.160, -0.385, 0.262)), pt.V((sx * 0.170, -0.335, 0.258)), 0.022, sides=8),
              spec.flank)


SPEC = pt.Spec(
    name="Eryops",
    # deep, barrel-like trunk (egg cross-section), a stout tapering tail ~30% of the length
    torso=[
        (-0.40, 0.215, 0.13, 0.085),
        (-0.32, 0.22, 0.18, 0.13),
        (-0.15, 0.23, 0.20, 0.145),
        (0.05, 0.23, 0.195, 0.14),
        (0.22, 0.22, 0.15, 0.115),
        (0.36, 0.20, 0.095, 0.09),
        (0.52, 0.16, 0.06, 0.065),
        (0.70, 0.11, 0.035, 0.04),
        (0.84, 0.08, 0.015, 0.018),
        (0.90, 0.07, 0.0, 0.0),
    ],
    torso_power=2.0,
    # broad parabolic skull (width at the back ~0.77 of its length, Sawin 1941 via ToL),
    # blunt rounded snout, ~25% of total length
    head=[
        (-0.36, 0.235, 0.175, 0.068),
        (-0.42, 0.236, 0.190, 0.064),
        (-0.52, 0.230, 0.180, 0.056),
        (-0.62, 0.220, 0.155, 0.048),
        (-0.70, 0.210, 0.125, 0.040),
        (-0.76, 0.202, 0.092, 0.033),
        (-0.79, 0.198, 0.055, 0.027),
        (-0.80, 0.197, 0.0, 0.0),
    ],
    head_power=3.4,
    jaw=[
        (-0.38, 0.167, 0.175, 0.030),
        (-0.52, 0.165, 0.170, 0.024),
        (-0.68, 0.166, 0.120, 0.018),
        (-0.775, 0.170, 0.050, 0.012),
        (-0.79, 0.171, 0.0, 0.0),
    ],
    teeth=[(-0.78, -0.42, 18, 0.014, 0.0045, True)],
    fore=pt.Limb(y=-0.25, z=0.17, x=0.15, upper=0.13, lower=0.13, sprawl=0.9, r=0.05, toes=4,
                 foot=(0.042, 0.045, 0.016), toe_len=0.042, toe_r=0.012, toe_fan=70, claw=0.4),
    hind=pt.Limb(y=0.25, z=0.17, x=0.13, upper=0.14, lower=0.14, sprawl=0.85, r=0.058,
                 foot=(0.048, 0.056, 0.016), toe_len=0.048, toe_r=0.013, claw=0.4),
    # small orbits close together on the skull roof, a little behind mid-skull
    eye=(0.06, -0.55, 0.278, 0.016), eye_col=(0.45, 0.33, 0.12), brow=0.45, eye_sink=0.5, nostril=(0.04, -0.775, 0.225),
    fused=_fused,
    back=(0.22, 0.21, 0.17), flank=(0.33, 0.31, 0.24), belly=(0.66, 0.60, 0.38), mark=(0.10, 0.09, 0.07),
    pattern="spots", pattern_freq=14.0, pattern_amount=0.6,
    voxel=0.0065, max_tris=12000,
)

if __name__ == "__main__":
    pt.main(SPEC)
