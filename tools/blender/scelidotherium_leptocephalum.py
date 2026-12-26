"""
Procedural Scelidotherium leptocephalum (Pleistocene of South America) for map
colonies: a ground sloth about 2.5 m long, lighter-built and quicker-moving
than its bulkier relatives Mylodon and Glossotherium.

A lean quadruped, knuckle-walking on clawed forefeet, with a long, narrow,
almost anteater-like snout (its signature trait: a very elongated skull and
lower jaw), small ears and a tapering tail. Short, dark grey-brown coat.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/scelidotherium_leptocephalum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ScelidotheriumLeptocephalum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="ScelidotheriumLeptocephalum",
    leg_f=0.28, leg_h=0.30, length=0.92, girth=(0.21, 0.21), belly=1.0,
    leg_r=(0.075, 0.082), leg_taper=0.68, foot="knuckle", foot_r=1.1, stride=0.10,
    neck_len=0.22, neck_angle=16, neck_r=(0.135, 0.11),
    # the signature: a very long, narrow, almost anteater-like snout
    head_len=0.52, head_r=(0.075, 0.070), snout_r=(0.034, 0.032), head_pitch=26, jaw=0.9, cranium=0.9,
    eye_t=0.30, eye_u=0.5, eye_r=0.016,
    ears="round", ear_size=0.028,
    tail_len=0.40, tail_r=0.055, tail_droop=0.8,
    coat=(0.33, 0.28, 0.22), dark=(0.21, 0.17, 0.13), pale=(0.52, 0.46, 0.36), skin=(0.28, 0.24, 0.20),
    countershade=0.3, shag=0.008, voxel=0.015, max_tris=8000,
)

if __name__ == "__main__":
    q.main(SPEC)
