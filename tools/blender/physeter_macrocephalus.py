"""
Procedural Physeter macrocephalus (Neogene to present) for map colonies. Sperm whale: a vast squared-off head holding the spermaceti organ, a narrow lower jaw with teeth only below, wrinkled skin, a low hump instead of a dorsal fin.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/physeter_macrocephalus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PhyseterMacrocephalus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="PhyseterMacrocephalus",
    length=2.0,
    flat=0.92, head_end=0.30, teeth=0, lower_teeth=18, tooth_len=0.04, lower_start=0.07, lower_r=0.2, lower_z=1.0,
    profile=((0.0, 0.10), (0.03, 0.19), (0.10, 0.26), (0.22, 0.29), (0.40, 0.27), (0.60, 0.21), (0.78, 0.12), (0.92, 0.055), (1.0, 0.035)),
    case=(0.14, 0.26, 0.10), blowhole=0.05, hump=0.05, dorsal_t=0.68, pattern=0.25,
    flipper=(0.30, 0.13, 0.05), hind=(0.6, 0.0, 0.0), fluke=0.42,
    back=(0.30, 0.30, 0.33), belly=(0.58, 0.58, 0.58), eye_r=0.022,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
