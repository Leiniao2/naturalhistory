"""
Procedural Walrus (a massive tusked, whiskered, wrinkled pinniped); video-gap pinniped set.
Built with nh_vg_pinniped.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/odobenus_rosmarus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OdobenusRosmarus.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_pinniped as vp  # noqa: E402

NAME = "OdobenusRosmarus"
P = dict(
    name=NAME, profile=[(-0.80,0.02,0),(-0.78,0.02,0.05),(-0.72,0.03,0.09),(-0.62,0.04,0.12),(-0.50,0.03,0.15),(-0.30,0.02,0.20),(-0.05,0.0,0.235),(0.2,0.0,0.22),(0.4,0.01,0.15),(0.55,0.02,0.08),(0.65,0.02,0.03),(0.7,0.02,0)], nose=(-0.80,0.04), nose_w=0.04, whisk=(-0.775,0.02), whisker_len=0.08, eye=(-0.62,0.09,0.085,0.016),
    blobs=[((0.045,-0.745,0.02),(0.06,0.07,0.06)),((-0.045,-0.745,0.02),(0.06,0.07,0.06))],
    tusk=(0.30,0.016,(-0.74,-0.02),0.05),
    fore=(0.95,0.0,0.0), hind=(1.0,0.0,0.0,0.55), hind_y=0.60,
    back=(0.38,0.26,0.19), mid=(0.52,0.38,0.28), belly=(0.62,0.46,0.36), flip_col=(0.34,0.24,0.18), flip_x=0.26,
)

if __name__ == "__main__":
    vp.build_model(P)
