"""
Procedural Southern elephant seal (a vast phocid with an inflatable proboscis); video-gap pinniped set.
Built with nh_vg_pinniped.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/mirounga_leonina.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MiroungaLeonina.fbx
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_vg_pinniped as vp  # noqa: E402

NAME = "MiroungaLeonina"
P = dict(
    name=NAME, profile=[(-0.80,0.04,0),(-0.78,0.04,0.04),(-0.70,0.045,0.08),(-0.58,0.05,0.12),(-0.42,0.03,0.17),(-0.2,0.02,0.215),(0.1,0.02,0.23),(0.35,0.02,0.16),(0.55,0.02,0.085),(0.68,0.02,0.04),(0.74,0.02,0)], nose=(-0.895,0.02), whisk=(-0.78,0.02), eye=(-0.64,0.085,0.075,0.024),
    proboscis=(-0.80,0.03), fur_mid=(0.48,0.42,0.34),
    fore=(0.9,0.0,0.07), hind=(1.0,0.0,0.0,0.30), hind_y=0.60,
    back=(0.32,0.28,0.22), mid=(0.48,0.42,0.34), belly=(0.60,0.54,0.44), flip_col=(0.28,0.24,0.20), flip_x=0.24,
)

if __name__ == "__main__":
    vp.build_model(P)
