"""
Procedural Borhyaena tuberata (Early-Middle Miocene of Patagonia) for map colonies:
a wolf-sized sparassodont, a marsupial-related meat-eater, about 1.3 m long.

A lean, long-bodied, short-legged predator with a deep, heavy skull and jaw (the
sparassodont's bone-cracking bite), small rounded ears, a long tail and a civet-like
low-slung gait on wide paws. Grey-brown coat, darker back, paler belly.
Built with nh_neo_quad.py / nh_sabretooth.py's carnivoran kit. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/borhyaena_tuberata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BorhyaenaTuberata.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402


def saddle(co, n, c, s):
    """A darker saddle over the back, fading to a paler belly and throat."""
    L = q.Layout(s)
    zc = L.axis_z(co.y)
    k = q.nh.smoothstep(zc - s.girth[1] * 0.3, zc + s.girth[1] * 0.9, co.z)
    return q.nh.lerp(c, s.pale, 0.5 * (1.0 - k))


SPEC = q.Spec(
    name="BorhyaenaTuberata",
    leg_f=0.24, leg_h=0.23, length=0.62, girth=(0.145, 0.155), belly=1.0,
    leg_r=(0.050, 0.054), leg_taper=0.62, foot="paw", foot_r=1.15, stride=0.11,
    neck_len=0.17, neck_angle=10, neck_r=(0.11, 0.105),
    head_len=0.32, head_r=(0.095, 0.088), snout_r=(0.055, 0.050), head_pitch=12, jaw=1.3,
    eye_t=0.45, eye_u=0.5, eye_r=0.020,
    ears="round", ear_size=0.042,
    tail_len=0.42, tail_r=0.034, tail_droop=0.55,
    coat=(0.40, 0.33, 0.24), dark=(0.25, 0.20, 0.14), pale=(0.62, 0.55, 0.44), skin=(0.30, 0.24, 0.19),
    countershade=0.3, pattern=saddle, shag=0.007, voxel=0.013, max_tris=7000,
)

if __name__ == "__main__":
    q.main(SPEC)
