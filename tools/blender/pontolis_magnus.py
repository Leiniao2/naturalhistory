"""
Procedural Giant walrus (a huge long-skulled walrus without long tusks); video-gap pinniped set.
Built with nh_vg_pinniped.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/pontolis_magnus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PontolisMagnus.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_pinniped as vp  # noqa: E402

NAME = "PontolisMagnus"
P = dict(
    name=NAME, profile=[(-0.80,0.02,0),(-0.78,0.02,0.05),(-0.72,0.03,0.09),(-0.62,0.04,0.12),(-0.50,0.03,0.15),(-0.30,0.02,0.20),(-0.05,0.0,0.235),(0.2,0.0,0.22),(0.4,0.01,0.15),(0.55,0.02,0.08),(0.65,0.02,0.03),(0.7,0.02,0)], nose=(-0.80,0.04), nose_w=0.04, whisk=(-0.775,0.02), whisker_len=0.07, eye=(-0.62,0.09,0.085,0.016),
    blobs=[((0,-0.72,0.04),(0.07,0.12,0.065))],
    tusk=(0.07,0.017,(-0.74,-0.01),0.02),
    fore=(1.0,0.0,0.0), hind=(1.0,0.0,0.0,0.7), hind_y=0.60,
    back=(0.24,0.18,0.14), mid=(0.36,0.27,0.20), belly=(0.48,0.38,0.30), flip_col=(0.20,0.15,0.12), flip_x=0.26,
)

if __name__ == "__main__":
    vp.build_model(P)
