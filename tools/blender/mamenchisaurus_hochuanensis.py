"""
Procedural Mamenchisaurus hochuanensis (Late Jurassic, probably Oxfordian, Upper Shaximiao
Formation, Sichuan, China) for map colonies.

About 21-22 m long and 14-18 t (volumetric; Young & Zhao's 45 t is far too high), with a
9.3 m neck of 19 elongated vertebrae: one of the longest necks of any animal, over 40 % of
the length, held nearly straight with an upward bend at the base so the head rises to about
2.3 times hip height. A deep trunk with the shoulders about as high as the hips, a medium
tail (35 caudals), a small (~0.6 m) head with spoon-shaped teeth, pillar legs with a thumb
claw and three outward hind claws. Rusty red-brown back with darker mottling, warm tan flanks
and a cream throat and belly (colour unknown).
Built with nh_sauropod (dossier: tools/dossiers/animals/mamenchisaurus_hochuanensis.md).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/mamenchisaurus_hochuanensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mamenchisaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sauropod as sp  # noqa: E402

# (y, z, half width, half height above, half height below), metres / 10, tail tip -> skull
SPINE = [
    (1.12, 0.132, 0.0, 0.0, 0.0),
    (1.04, 0.165, 0.008, 0.008, 0.008),
    (0.92, 0.220, 0.018, 0.020, 0.020),
    (0.78, 0.286, 0.032, 0.036, 0.036),
    (0.64, 0.341, 0.048, 0.054, 0.056),
    (0.52, 0.380, 0.066, 0.070, 0.074),
    (0.41, 0.396, 0.088, 0.075, 0.090),   # tail base
    (0.30, 0.391, 0.150, 0.068, 0.115),  # hips
    (0.21, 0.380, 0.150, 0.070, 0.150),
    (0.11, 0.369, 0.155, 0.075, 0.165),  # deep trunk
    (0.02, 0.363, 0.145, 0.078, 0.155),   # shoulders, about as high as the hips
    (-0.08, 0.369, 0.115, 0.070, 0.120),
    (-0.17, 0.385, 0.085, 0.060, 0.090),  # neck base, bent upward
    (-0.28, 0.440, 0.064, 0.050, 0.068),
    (-0.40, 0.517, 0.054, 0.044, 0.058),
    (-0.52, 0.605, 0.047, 0.039, 0.050),
    (-0.64, 0.704, 0.041, 0.035, 0.044),
    (-0.75, 0.803, 0.036, 0.031, 0.039),
    (-0.85, 0.902, 0.031, 0.028, 0.034),
    (-0.92, 0.979, 0.026, 0.025, 0.029),
    (-0.97, 1.023, 0.021, 0.022, 0.024),  # back of the skull
]

# mamenchisaurid skull: deeper than a diplodocid's, a moderately broad rounded snout
HEAD = [
    (0.0, 0.0, 0.0195, 0.0205, 0.0205),
    (-0.0115, 0.0015, 0.0205, 0.023, 0.0195),
    (-0.026, 0.0025, 0.0185, 0.0205, 0.017),
    (-0.0405, -0.0025, 0.0165, 0.014, 0.015),
    (-0.0515, -0.0045, 0.016, 0.0105, 0.0125),
    (-0.0585, -0.0055, 0.0125, 0.007, 0.009),
    (-0.062, -0.0055, 0.0, 0.0, 0.0),
]


def make():
    return sp.Spec(
        name="Mamenchisaurus", spine=SPINE, head=HEAD, head_pitch=30,
        head_extras=[(-0.016, 0.013, 0.013, 0.009, 0.005, 0), (-0.03, 0.015, 0.010, 0.012, 0.006, -10)],
        hind=sp.Leg(0.10, 0.30, [(0.0, 0.418, 0.085), (-0.015, 0.330, 0.070), (-0.03, 0.231, 0.055), (-0.015, 0.143, 0.045),
                                 (0.0, 0.066, 0.041), (-0.015, 0.020, 0.046)],
                    muscle=(-0.02, 0.0, 0.33, 0.045, 0.10, 0.10)),
        fore=sp.Leg(0.095, 0.02, [(0.0, 0.385, 0.070), (0.012, 0.308, 0.058), (0.018, 0.220, 0.048), (0.008, 0.138, 0.039),
                                  (0.0, 0.064, 0.036), (-0.004, 0.017, 0.040)],
                    front=True, muscle=(-0.02, 0.0, 0.31, 0.040, 0.09, 0.10)),
        stride=0.035, thumb_claw=True, claw_len=0.04,
        eye=(0.30, 0.86, 0.30, 0.0047), nostril=(0.6, 0.38, 0.75, 0.0045),
        neck_base_y=-0.17, pebble=0.0007, tubercle=0.0008, neck_folds=0.0015, mouth_groove=0.002,
        back=(0.40, 0.22, 0.14), flank=(0.66, 0.48, 0.32), belly=(0.90, 0.84, 0.70), band=(0.26, 0.14, 0.09),
        spot_scale=9.0, mottle=0.3,
        voxel=0.004, max_tris=18000,
    )


if __name__ == "__main__":
    sp.run(make, "Mamenchisaurus")
