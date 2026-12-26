"""
Procedural Cape fur seal (a fur seal with pointed muzzle, long ears and long foreflippers); video-gap pinniped set.
Built with nh_vg_pinniped.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/arctocephalus_pusillus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArctocephalusPusillus.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_pinniped as vp  # noqa: E402

NAME = "ArctocephalusPusillus"
P = dict(
    name=NAME, profile=[(-0.80,0.10,0),(-0.78,0.10,0.025),(-0.70,0.105,0.036),(-0.62,0.112,0.058),(-0.52,0.10,0.07),(-0.42,0.07,0.09),(-0.30,0.04,0.14),(-0.10,0.02,0.17),(0.10,0.02,0.16),(0.30,0.025,0.11),(0.50,0.03,0.055),(0.62,0.035,0.025),(0.70,0.035,0)], nose=(-0.795,0.10), whisk=(-0.775,0.09), ear=0.035,
    ear_at=(0.058,-0.56,0.135), whisker_len=0.09, fore=(1.12,0.0,0.0),
    back=(0.22,0.18,0.14), mid=(0.34,0.28,0.21), belly=(0.46,0.38,0.28), flip_col=(0.13,0.10,0.08), flip_x=0.2,
)

if __name__ == "__main__":
    vp.build_model(P)
