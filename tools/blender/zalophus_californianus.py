"""
Procedural California sea lion (a fast, noisy otariid of the Pacific coast; males have a bony crest on the forehead); video-gap pinniped set.
Built with nh_vg_pinniped.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/zalophus_californianus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ZalophusCalifornianus.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_pinniped as vp  # noqa: E402

NAME = "ZalophusCalifornianus"
P = dict(
    name=NAME, profile=[(-0.80,0.10,0),(-0.78,0.10,0.025),(-0.70,0.105,0.045),(-0.62,0.115,0.065),(-0.52,0.10,0.07),(-0.42,0.07,0.09),(-0.30,0.04,0.14),(-0.10,0.02,0.17),(0.10,0.02,0.16),(0.30,0.025,0.11),(0.50,0.03,0.055),(0.62,0.035,0.025),(0.70,0.035,0)], nose=(-0.795,0.10), whisk=(-0.775,0.09), ear=0.02,
    blobs=[((0,-0.60,0.165),(0.032,0.07,0.03))],
    back=(0.20,0.13,0.085), mid=(0.31,0.21,0.14), belly=(0.44,0.32,0.22), flip_col=(0.12,0.08,0.06), flip_x=0.2,
)

if __name__ == "__main__":
    vp.build_model(P)
