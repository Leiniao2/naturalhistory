"""
Procedural Weddell seal (a fat, mottled phocid with a blunt face, diving under Antarctic ice); video-gap pinniped set.
Built with nh_vg_pinniped.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/leptonychotes_weddellii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LeptonychotesWeddellii.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_pinniped as vp  # noqa: E402

NAME = "LeptonychotesWeddellii"
P = dict(
    name=NAME, profile=[(-0.80,0.03,0),(-0.78,0.03,0.03),(-0.70,0.035,0.065),(-0.60,0.04,0.095),(-0.45,0.03,0.14),(-0.2,0.02,0.18),(0.1,0.02,0.18),(0.35,0.02,0.125),(0.55,0.02,0.07),(0.68,0.02,0.035),(0.74,0.02,0)], nose=(-0.78,0.03), whisk=(-0.76,0.02), eye=(-0.66,0.065,0.062,0.021),
    fore=(0.85,0.0,0.07), hind=(1.0,0.0,0.0,0.30), hind_y=0.60,
    back=(0.20,0.19,0.19), mid=(0.40,0.38,0.35), belly=(0.62,0.58,0.52), spots=(0.68,0.66,0.62), flip_col=(0.20,0.19,0.19), flip_x=0.2,
)

if __name__ == "__main__":
    vp.build_model(P)
