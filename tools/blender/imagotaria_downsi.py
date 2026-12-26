"""
Procedural Imagotaria (a sea-lion-shaped early walrus with enlarged canines); video-gap pinniped set.
Built with nh_vg_pinniped.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/imagotaria_downsi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ImagotariaDownsi.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_pinniped as vp  # noqa: E402

NAME = "ImagotariaDownsi"
P = dict(
    name=NAME, profile=[(-0.80,0.10,0),(-0.78,0.10,0.025),(-0.70,0.105,0.045),(-0.62,0.115,0.065),(-0.52,0.10,0.07),(-0.42,0.07,0.09),(-0.30,0.04,0.14),(-0.10,0.02,0.17),(0.10,0.02,0.16),(0.30,0.025,0.11),(0.50,0.03,0.055),(0.62,0.035,0.025),(0.70,0.035,0)], nose=(-0.795,0.10), whisk=(-0.775,0.09), ear=0.0,
    tusk=(0.075,0.0085,(-0.755,0.082),0.012),
    back=(0.20,0.15,0.10), mid=(0.33,0.25,0.17), belly=(0.46,0.37,0.27), flip_col=(0.14,0.11,0.08), flip_x=0.2,
)

if __name__ == "__main__":
    vp.build_model(P)
