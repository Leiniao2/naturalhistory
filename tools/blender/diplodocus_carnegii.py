"""
Procedural Diplodocus carnegii (Late Jurassic, Kimmeridgian-Tithonian, Morrison Formation
sauropod) for map colonies.

About 24-26 m long and 11-15 t (Carnegie Museum holotype CM 84/94): a long, low sauropod with
the hips higher than the shoulders, a short deep trunk, a ~6.5 m neck held out nearly level,
a small (~0.6 m) long, low head with the nostrils high above the eyes and peg teeth at the
front of a square muzzle, angled down from the neck, and a ~14 m tail of about 80 vertebrae
tapering into a thin whiplash. A row of keratinous spines along the midline (Czerkas 1992).
Pillar legs: one big thumb claw on the hands, three outward claws on the feet. Grey-brown
with darker bands across the back and a pale belly (colour unknown).
Built with nh_sauropod (dossier: tools/dossiers/animals/diplodocus_carnegii.md).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/diplodocus_carnegii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Diplodocus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sauropod as sp  # noqa: E402

# (y, z, half width, half height above, half height below), metres / 10, tail tip -> skull
SPINE = [
    (1.72, 0.13, 0.0, 0.0, 0.0),
    (1.62, 0.15, 0.003, 0.003, 0.003),   # whiplash
    (1.48, 0.18, 0.005, 0.005, 0.005),
    (1.30, 0.225, 0.009, 0.010, 0.010),
    (1.12, 0.27, 0.016, 0.018, 0.018),
    (0.95, 0.315, 0.026, 0.030, 0.030),
    (0.80, 0.335, 0.038, 0.044, 0.046),
    (0.66, 0.373, 0.052, 0.058, 0.062),
    (0.54, 0.389, 0.066, 0.068, 0.075),
    (0.44, 0.394, 0.095, 0.070, 0.085),  # tail base
    (0.34, 0.389, 0.142, 0.058, 0.105),   # hips, the highest point of the back
    (0.24, 0.373, 0.140, 0.060, 0.140),
    (0.12, 0.356, 0.135, 0.065, 0.160),   # deep belly
    (0.00, 0.346, 0.125, 0.068, 0.150),   # shoulders, lower than the hips
    (-0.08, 0.340, 0.100, 0.062, 0.110),
    (-0.15, 0.346, 0.075, 0.055, 0.080),  # neck base
    (-0.25, 0.377, 0.058, 0.046, 0.062),
    (-0.36, 0.413, 0.048, 0.040, 0.050),
    (-0.48, 0.449, 0.041, 0.035, 0.043),
    (-0.60, 0.482, 0.035, 0.031, 0.037),
    (-0.70, 0.501, 0.030, 0.027, 0.032),
    (-0.77, 0.510, 0.024, 0.023, 0.026),
    (-0.81, 0.505, 0.019, 0.020, 0.022),  # back of the skull
]

# long, low skull: the orbits and nostrils high at the back, a square muzzle
HEAD = [
    (0.0, 0.0, 0.020, 0.023, 0.022),
    (-0.012, 0.003, 0.021, 0.024, 0.020),
    (-0.026, 0.0, 0.018, 0.016, 0.018),
    (-0.041, -0.004, 0.017, 0.011, 0.015),
    (-0.054, -0.007, 0.016, 0.008, 0.012),
    (-0.060, -0.007, 0.012, 0.006, 0.009),
    (-0.062, -0.007, 0.0, 0.0, 0.0),
]


def make():
    return sp.Spec(
        name="Diplodocus", spine=SPINE, head=HEAD, head_pitch=40,
        head_extras=[(-0.015, 0.019, 0.014, 0.012, 0.007, 0)],     # the raised narial region over the eyes
        hind=sp.Leg(0.082, 0.34, [(0.0, 0.400, 0.080), (-0.015, 0.313, 0.066), (-0.03, 0.216, 0.052), (-0.015, 0.135, 0.042),
                                 (0.0, 0.059, 0.038), (-0.015, 0.017, 0.043)],
                    muscle=(-0.02, 0.0, 0.335, 0.042, 0.10, 0.10)),
        fore=sp.Leg(0.076, 0.02, [(0.0, 0.324, 0.065), (0.015, 0.259, 0.055), (0.02, 0.189, 0.045), (0.008, 0.119, 0.036),
                                  (0.0, 0.056, 0.033), (-0.004, 0.015, 0.036)],
                    front=True, muscle=(-0.02, 0.0, 0.30, 0.036, 0.09, 0.095)),
        stride=0.035, thumb_claw=True, claw_len=0.04,
        eye=(0.26, 0.86, 0.25, 0.0047), nostril=(0.2, 0.3, 0.95, 0.0045),
        spines=(-0.78, 1.60, 130, 0.008, 0.24, (0.28, 0.24, 0.20)), neck_base_y=-0.15,
        back=(0.36, 0.34, 0.30), flank=(0.52, 0.49, 0.42), belly=(0.82, 0.78, 0.68), band=(0.22, 0.21, 0.18),
        band_freq=14.0, band_amt=0.5, mottle=0.25, pebble=0.0006, tubercle=0.0006, neck_folds=0.0015,
        mouth_groove=0.0018, voxel=0.004, max_tris=18000,
    )


if __name__ == "__main__":
    sp.run(make, "Diplodocus")
