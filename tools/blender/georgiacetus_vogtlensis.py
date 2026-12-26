"""
Procedural Georgiacetus vogtlensis (Paleogene) for map colonies. Large protocetid with big hips and functional hind legs but no tail fluke, swimming by undulating hips and trunk.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/georgiacetus_vogtlensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GeorgiacetusVogtlensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="GeorgiacetusVogtlensis",
    length=2.0,
    flat=0.88, head_end=0.26, teeth=10, tooth_len=0.028, lower_teeth=7,
    profile=((0.0, 0.015), (0.08, 0.04), (0.2, 0.075), (0.3, 0.12), (0.42, 0.145), (0.6, 0.13), (0.8, 0.075), (0.95, 0.035), (1.0, 0.022)),
    flipper=(0.31, 0.22, 0.06), hind=(0.62, 0.13, 0.035), fluke=0.1,
    back=(0.26, 0.28, 0.31), belly=(0.74, 0.73, 0.70), eye_r=0.016,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
