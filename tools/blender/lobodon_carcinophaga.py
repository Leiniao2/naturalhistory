"""
Procedural Crabeater seal (a slim, pale silvery phocid with a long snout); video-gap pinniped set.
Built with nh_vg_pinniped.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/lobodon_carcinophaga.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LobodonCarcinophaga.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_pinniped as vp  # noqa: E402

NAME = "LobodonCarcinophaga"
P = dict(
    name=NAME, profile=[(-0.80,0.03,0),(-0.78,0.03,0.025),(-0.68,0.035,0.05),(-0.58,0.04,0.07),(-0.44,0.03,0.105),(-0.2,0.02,0.145),(0.1,0.02,0.15),(0.35,0.02,0.11),(0.55,0.02,0.06),(0.68,0.02,0.03),(0.74,0.02,0)], nose=(-0.795,0.03), whisk=(-0.775,0.02), eye=(-0.66,0.065,0.05,0.019),
    fore=(0.85,0.0,0.07), hind=(1.0,0.0,0.0,0.30), hind_y=0.60,
    back=(0.50,0.44,0.36), mid=(0.68,0.62,0.52), belly=(0.86,0.83,0.76), flip_col=(0.48,0.42,0.34), flip_x=0.17,
)

if __name__ == "__main__":
    vp.build_model(P)
