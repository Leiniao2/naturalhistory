"""
Procedural Coronodon havensteini (Paleogene) for map colonies. Early filter-feeding whale with a wide rostrum and densely packed multi-cusped cheek teeth acting as a sieve.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/coronodon_havensteini.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CoronodonHavensteini.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="CoronodonHavensteini",
    length=2.0,
    flat=0.97, head_end=0.27, teeth=14, tooth_len=0.026, lower_teeth=14, teeth_from=0.04, lower_r=0.6,
    profile=((0.0, 0.035), (0.06, 0.075), (0.16, 0.12), (0.28, 0.16), (0.44, 0.18), (0.62, 0.155), (0.8, 0.09), (0.95, 0.038), (1.0, 0.028)),
    flipper=(0.3, 0.2, 0.055), hind=(0.6, 0.0, 0.0), fluke=0.3,
    back=(0.24, 0.26, 0.30), belly=(0.70, 0.70, 0.68), eye_r=0.016,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
