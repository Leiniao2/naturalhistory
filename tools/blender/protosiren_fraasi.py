"""
Procedural Protosiren fraasi (Eocene protosirenid with a short bent snout and a stout tail, no true fluke); video-gap sirenian set.
Built with nh_vg_sirenian.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/protosiren_fraasi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProtosirenFraasi.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_sirenian as vs  # noqa: E402

P = dict(name="ProtosirenFraasi",
    bend=28, girth=lambda q: 1.05, back=(0.40,0.38,0.33), flank=(0.52,0.49,0.43), belly=(0.66,0.62,0.55), disc=(0.30,0.27,0.24), fluke=0.0, flip=1.0, disc_lobes=False,
)

if __name__ == "__main__":
    vs.build_model(P)
