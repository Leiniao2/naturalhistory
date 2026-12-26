"""
Procedural Janjucetus hunderi (Paleogene) for map colonies. Shark-toothed baleen-whale relative with huge eyes, a broad triangular snout and big grasping teeth.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/janjucetus_hunderi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/JanjucetusHunderi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="JanjucetusHunderi",
    length=2.0,
    flat=0.95, head_end=0.22, teeth=7, tooth_len=0.045, lower_teeth=7, teeth_from=0.03,
    profile=((0.0, 0.04), (0.05, 0.075), (0.14, 0.12), (0.28, 0.155), (0.42, 0.165), (0.6, 0.14), (0.8, 0.08), (0.95, 0.035), (1.0, 0.025)),
    flipper=(0.3, 0.19, 0.05), hind=(0.6, 0.0, 0.0), fluke=0.28, lower_r=0.6,
    back=(0.28, 0.29, 0.32), belly=(0.72, 0.72, 0.70), eye_r=0.034,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
