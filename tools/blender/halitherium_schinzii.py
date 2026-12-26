"""
Procedural Halitherium schinzii (Oligocene dugongid with a moderately bent snout and tusks); video-gap sirenian set.
Built with nh_vg_sirenian.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/halitherium_schinzii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HalitheriumSchinzii.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_sirenian as vs  # noqa: E402

P = dict(name="HalitheriumSchinzii",
    bend=55, back=(0.40,0.36,0.31), flank=(0.55,0.50,0.43), belly=(0.70,0.65,0.57), disc=(0.28,0.25,0.22), fluke=0.8, flip=0.95, tusk=(0.10,0.013),
)

if __name__ == "__main__":
    vs.build_model(P)
