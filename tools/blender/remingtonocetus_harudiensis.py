"""
Procedural Remingtonocetus harudiensis (Paleogene) for map colonies. Long-snouted four-legged archaeocete with a long tail, a foot-powered swimmer.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/remingtonocetus_harudiensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/RemingtonocetusHarudiensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="RemingtonocetusHarudiensis",
    length=2.0,
    flat=0.9, head_end=0.30, teeth=11, tooth_len=0.02, lower_teeth=8,
    profile=((0.0, 0.012), (0.08, 0.03), (0.2, 0.05), (0.3, 0.085), (0.42, 0.105), (0.6, 0.09), (0.8, 0.055), (0.95, 0.03), (1.0, 0.02)),
    flipper=(0.34, 0.22, 0.045), flipper_legs=True, hind=(0.62, 0.2, 0.04), fluke=0.0,
    back=(0.34, 0.30, 0.24), belly=(0.74, 0.70, 0.62), eye_r=0.014,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
