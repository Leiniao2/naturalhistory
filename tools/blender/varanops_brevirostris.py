"""
Procedural Varanops brevirostris (Early Permian varanopid synapsid, ~1.2 m) for map colonies.

A slender, long-legged, monitor-lizard-like hunter: a narrow, fairly long head with sharp,
recurved teeth, a supple body held higher off the ground than in other early synapsids and
a long whip-like tail. Sandy buff with rows of dark brown spots and banded tail.
Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/varanops_brevirostris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Varanops.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402

SPEC = pt.Spec(
    name="Varanops",
    # monitor-lizard build (Tamura and Bogdanov restorations; living Varanus for the top view):
    # trunk wider than deep, long tail (~0.5 L), a fairly short, deep skull ("brevirostris"),
    # long sprawling limbs with long clawed toes
    torso=[
        (-0.45, 0.25, 0.055, 0.056),
        (-0.36, 0.25, 0.095, 0.092),
        (-0.20, 0.24, 0.12, 0.104),
        (0.00, 0.235, 0.122, 0.104),
        (0.15, 0.232, 0.10, 0.09),
        (0.25, 0.222, 0.068, 0.062),
        # relaxed tail: sags to the ground in a soft curve and sweeps off to one side
        (0.50, 0.15, 0.038, 0.036, 0.008),
        (0.80, 0.072, 0.021, 0.020, 0.045),
        (1.05, 0.034, 0.008, 0.008, 0.10),
        (1.12, 0.03, 0.0, 0.0, 0.12),
    ],
    head=[
        (-0.43, 0.272, 0.064, 0.062),
        (-0.49, 0.276, 0.060, 0.060),
        (-0.57, 0.262, 0.040, 0.046),
        (-0.63, 0.25, 0.028, 0.030),
        (-0.655, 0.245, 0.0, 0.0),
    ],
    jaw=[
        (-0.45, 0.228, 0.052, 0.022),
        (-0.57, 0.222, 0.032, 0.016),
        (-0.645, 0.224, 0.0, 0.0),
    ],
    teeth=[(-0.64, -0.49, 10, 0.014, 0.0035, True)],
    fore=pt.Limb(y=-0.24, z=0.20, x=0.11, upper=0.13, lower=0.14, sprawl=0.75, r=0.032,
                 foot=(0.03, 0.04, 0.012), toe_len=0.045, toe_r=0.0065),
    hind=pt.Limb(y=0.12, z=0.20, x=0.10, upper=0.14, lower=0.15, sprawl=0.7, r=0.038,
                 foot=(0.032, 0.045, 0.012), toe_len=0.052, toe_r=0.007),
    eye=(0.042, -0.51, 0.292, 0.014), nostril=(0.018, -0.635, 0.262),
    back=(0.52, 0.38, 0.27), flank=(0.66, 0.50, 0.37), belly=(0.84, 0.78, 0.62), mark=(0.28, 0.17, 0.11),
    pattern="bands", pattern_freq=38.0, pattern_amount=0.7,   # dark cross-bands (inferred, as Bogdanov)
    voxel=0.006, max_tris=8000, drop=0.035,
)

if __name__ == "__main__":
    pt.main(SPEC)
