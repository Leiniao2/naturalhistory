"""
Procedural Dugong dugon (dugong: down-turned muzzle with small tusks, round-lobed crescent fluke); video-gap sirenian set.
Built with nh_vg_sirenian.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/dugong_dugon.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DugongDugon.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_sirenian as vs  # noqa: E402

P = dict(name="DugongDugon",
    bend=84, back=(0.44,0.40,0.36), flank=(0.60,0.56,0.50), belly=(0.76,0.72,0.66), disc=(0.30,0.27,0.24), fluke=1.0, flip=0.9, tusk=(0.05,0.008),
)

if __name__ == "__main__":
    vs.build_model(P)
