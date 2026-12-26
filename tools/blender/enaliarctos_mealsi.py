"""
Procedural Enaliarctos (a bear-dog-like early pinniped with webbed limbs); video-gap pinniped set.
Built with nh_vg_pinniped.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/enaliarctos_mealsi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EnaliarctosMealsi.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_pinniped as vp  # noqa: E402

NAME = "EnaliarctosMealsi"
P = dict(
    name=NAME, stem=True, profile=[(-0.80,0.05,0),(-0.78,0.05,0.02),(-0.72,0.055,0.035),(-0.62,0.06,0.05),(-0.52,0.06,0.055),(-0.40,0.05,0.07),(-0.25,0.04,0.095),(0.0,0.03,0.105),(0.2,0.03,0.10),(0.35,0.035,0.085),(0.5,0.03,0.06),(0.62,0.03,0.035),(0.72,0.03,0.015),(0.76,0.03,0)], nose=(-0.795,0.05), nose_w=0.02, whisk=(-0.775,0.04), whisker_len=0.05,
    eye=(-0.63,0.085,0.042,0.014), ear=0.012, ear_at=(0.045,-0.52,0.10),
    sh=(-0.25,-0.02), hp=(0.28,-0.01), flimb=1.0, hlimb=1.0,
    back=(0.20,0.14,0.10), mid=(0.32,0.23,0.16), belly=(0.46,0.36,0.27), flip_col=(0.2,0.14,0.1), flip_x=9,
)

if __name__ == "__main__":
    vp.build_model(P)
