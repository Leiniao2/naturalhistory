"""
Procedural Puijila (an otter-like walking seal ancestor with a long tail); video-gap pinniped set.
Built with nh_vg_pinniped.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/puijila_darwini.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PuijilaDarwini.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_pinniped as vp  # noqa: E402

NAME = "PuijilaDarwini"
P = dict(
    name=NAME, stem=True, profile=[(-0.80,0.05,0),(-0.78,0.05,0.02),(-0.72,0.055,0.035),(-0.62,0.06,0.05),(-0.52,0.06,0.055),(-0.40,0.05,0.07),(-0.25,0.04,0.09),(0.0,0.03,0.10),(0.2,0.03,0.095),(0.4,0.03,0.075),(0.6,0.03,0.062),(0.8,0.02,0.05),(1.0,0.0,0.035),(1.15,-0.02,0)], nose=(-0.795,0.05), nose_w=0.02, whisk=(-0.775,0.04), whisker_len=0.05,
    eye=(-0.63,0.085,0.042,0.014), ear=0.01, ear_at=(0.045,-0.52,0.10),
    sh=(-0.25,-0.02), hp=(0.28,-0.01), flimb=0.8, hlimb=0.9,
    back=(0.18,0.12,0.08), mid=(0.30,0.21,0.14), belly=(0.50,0.40,0.30), flip_col=(0.2,0.14,0.1), flip_x=9,
)

if __name__ == "__main__":
    vp.build_model(P)
