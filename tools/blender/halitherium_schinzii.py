"""
Procedural Halitherium schinzii (Oligocene dugongid with a moderately bent snout and tusks); video-gap sirenian set.
Built with nh_vg_sirenian.py. Faces -Y, pivot at the body centre.

model-iterate 2026-12-28 (Paris MNHN mount, Wikipedia life restoration "Halitherium.jpg", dugong
face photos): the dugong-style face from dugong_dugon.sirenian_face (eyes low on the side, round
valved nostrils close together at the top of the muzzle tip); the walrus-like 10 cm tusks cut to
short tusks that barely clear the lip (restorations show none); a fuller dugong-like crescent fluke.

Usage:
  blender --background --python tools/blender/halitherium_schinzii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HalitheriumSchinzii.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_sirenian as vs  # noqa: E402
import dugong_dugon as dg  # noqa: E402

P = dict(name="HalitheriumSchinzii",
    bend=55, back=(0.40,0.36,0.31), flank=(0.55,0.50,0.43), belly=(0.70,0.65,0.57), disc=(0.28,0.25,0.22), fluke=1.0, flip=0.95, tusk=(0.035,0.009),
    # heavier, deeper barrel than the dugong (pachyostotic ribs of the Paris mount; restorations)
    girth=lambda q: 1.0 + 0.10 * max(0.0, 1.0 - abs(q + 0.1) / 0.6),
    height=lambda q: 1.0 + 0.20 * max(0.0, 1.0 - abs(q + 0.1) / 0.6),
)

if __name__ == "__main__":
    dg.sirenian_face(dict(eye_q=-0.83, eye_h=0.15, nostril_q=-0.96))
    vs.build_model(P)
