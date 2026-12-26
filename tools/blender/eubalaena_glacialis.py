"""
Procedural Eubalaena glacialis (Quaternary) for map colonies. North Atlantic right whale: huge arched head, long baleen curtain, rough callosities, no dorsal fin.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/eubalaena_glacialis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EubalaenaGlacialis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="EubalaenaGlacialis",
    length=2.0,
    flat=0.96, head_end=0.30, teeth=0, baleen=(24, 0.26), baleen_col=(0.20, 0.17, 0.11), lower_r=0.6, lower_z=0.62, callosity=0.9,
    profile=((0.0, 0.07), (0.04, 0.15), (0.12, 0.23), (0.25, 0.3), (0.42, 0.34), (0.62, 0.3), (0.8, 0.16), (0.93, 0.07), (1.0, 0.04)),
    flipper=(0.36, 0.2, 0.09), hind=(0.6, 0.0, 0.0), fluke=0.42,
    back=(0.09, 0.09, 0.11), belly=(0.30, 0.30, 0.32), pattern=0.2, eye_r=0.02,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
