"""
Procedural Aetiocetus weltoni (Paleogene) for map colonies. Toothed baleen whale: keeps teeth in both jaws and also grew baleen.
Built with nh_cet_gap.py (shared cetacean builder for the video-gap batch). Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/aetiocetus_weltoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AetiocetusWeltoni.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cet_gap as w  # noqa: E402

SPEC = w.Spec(
    name="AetiocetusWeltoni",
    length=2.0,
    flat=0.95, head_end=0.26, teeth=6, tooth_len=0.026, lower_teeth=6, teeth_from=0.05, baleen=(10, 0.09), baleen_col=(0.55, 0.45, 0.28),
    profile=((0.0, 0.03), (0.06, 0.06), (0.15, 0.1), (0.28, 0.14), (0.42, 0.16), (0.6, 0.14), (0.8, 0.08), (0.95, 0.035), (1.0, 0.025)),
    flipper=(0.3, 0.2, 0.05), hind=(0.6, 0.0, 0.0), fluke=0.3, lower_r=0.6,
    back=(0.26, 0.28, 0.32), belly=(0.74, 0.74, 0.72), eye_r=0.018,
    voxel=0.01, max_tris=14000, sides=32, rings=80, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
