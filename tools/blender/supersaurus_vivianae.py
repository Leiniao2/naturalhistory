"""
Procedural Supersaurus vivianae (Late Jurassic, Tithonian, Morrison Formation diplodocid,
Colorado and Wyoming) for map colonies.

One of the longest dinosaurs: 33-36 m (WDC "Jimbo"), perhaps 39 m (BYU), 35-44 t (Woodruff
et al. 2024). An apatosaurine-like diplodocid, less robust than Apatosaurus, with extremely
long neck vertebrae (BYU 9024, 1.38 m): a short, deep trunk highest at the hips, shorter
forelimbs, a very long neck carried rising at about 25 degrees, a small long-snouted head
held angled down with the nostrils high, and an immensely long tail ending in a thin whiplash.
A row of keratinous midline spines (known in diplodocids). Thumb claw on the manus, three
outward claws on the hind foot. Painted rusty red-brown with darker bands, a cream belly
(colour unknown). Built with nh_sauropod (dossier: tools/dossiers/animals/supersaurus_vivianae.md).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/supersaurus_vivianae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Supersaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sauropod as sp  # noqa: E402

# (y, z, half width, half height above, half height below), metres / 10, tail tip -> skull
SPINE = [
    (2.05, 0.06, 0.0, 0.0, 0.0),
    (1.95, 0.08, 0.004, 0.004, 0.004),   # whiplash
    (1.80, 0.12, 0.007, 0.007, 0.007),
    (1.62, 0.18, 0.012, 0.012, 0.012),
    (1.42, 0.27, 0.027, 0.030, 0.030),
    (1.22, 0.35, 0.045, 0.050, 0.052),
    (1.04, 0.42, 0.064, 0.070, 0.075),
    (0.88, 0.465, 0.083, 0.088, 0.094),
    (0.74, 0.49, 0.100, 0.100, 0.108),
    (0.62, 0.505, 0.115, 0.100, 0.120),  # tail base
    (0.50, 0.50, 0.190, 0.090, 0.160),   # hips, the highest point of the back
    (0.36, 0.48, 0.215, 0.100, 0.230),
    (0.20, 0.46, 0.220, 0.110, 0.245),   # deep trunk
    (0.05, 0.445, 0.190, 0.115, 0.210),  # shoulders
    (-0.08, 0.44, 0.150, 0.100, 0.160),
    (-0.20, 0.45, 0.110, 0.090, 0.125),  # neck base
    (-0.34, 0.50, 0.085, 0.076, 0.096),
    (-0.50, 0.58, 0.070, 0.063, 0.080),
    (-0.68, 0.67, 0.060, 0.054, 0.067),
    (-0.86, 0.77, 0.052, 0.047, 0.057),
    (-1.04, 0.87, 0.045, 0.041, 0.049),
    (-1.19, 0.95, 0.038, 0.036, 0.042),
    (-1.31, 1.01, 0.030, 0.030, 0.034),
    (-1.38, 1.04, 0.025, 0.027, 0.029),  # back of the skull
]

# diplodocid skull: long and low, the orbits and the nostrils high at the back, a square snout
HEAD = [
    (0.0, 0.0, 0.027, 0.031, 0.030),
    (-0.016, 0.004, 0.029, 0.033, 0.028),
    (-0.036, 0.0, 0.025, 0.022, 0.024),
    (-0.056, -0.006, 0.023, 0.015, 0.020),
    (-0.074, -0.009, 0.022, 0.011, 0.016),
    (-0.082, -0.010, 0.017, 0.008, 0.012),
    (-0.085, -0.010, 0.0, 0.0, 0.0),
]


def make():
    return sp.Spec(
        name="Supersaurus", spine=SPINE, head=HEAD, head_pitch=35,
        head_extras=[(-0.02, 0.026, 0.02, 0.016, 0.010, 0)],     # the raised narial region over the eyes
        hind=sp.Leg(0.13, 0.50, [(0.0, 0.52, 0.115), (-0.02, 0.40, 0.095), (-0.04, 0.27, 0.075), (-0.02, 0.17, 0.060),
                                 (0.0, 0.075, 0.055), (-0.02, 0.022, 0.062)],
                    muscle=(-0.02, 0.0, 0.44, 0.075, 0.15, 0.15)),
        fore=sp.Leg(0.125, 0.03, [(0.0, 0.43, 0.095), (0.02, 0.34, 0.080), (0.03, 0.25, 0.064), (0.01, 0.16, 0.052),
                                  (0.0, 0.075, 0.048), (-0.005, 0.02, 0.052)],
                    front=True, muscle=(-0.02, 0.0, 0.40, 0.065, 0.13, 0.14)),
        stride=0.05, thumb_claw=True, claw_len=0.055,
        eye=(0.26, 0.86, 0.25, 0.0064), nostril=(0.2, 0.3, 0.95, 0.006),
        spines=(-1.28, 1.85, 120, 0.010, 0.24, (0.30, 0.18, 0.12)), neck_base_y=-0.20,
        back=(0.40, 0.24, 0.16), flank=(0.60, 0.40, 0.28), belly=(0.86, 0.78, 0.62), band=(0.30, 0.17, 0.11),
        band_freq=12.0, band_amt=0.45, mottle=0.25, tubercle=0.0018,
        voxel=0.0055, max_tris=20000,
    )


if __name__ == "__main__":
    sp.run(make, "Supersaurus")
