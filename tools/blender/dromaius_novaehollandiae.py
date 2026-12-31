"""
Procedural emu (Dromaius novaehollandiae, today, across inland Australia) for map colonies.

The second-tallest living bird, about 1.5-1.9 m tall, with loose, shaggy, hair-like
grey-brown plumage (each feather shaft grows a double plume, so no wing or tail feathers
stand out and it reads as a soft fur rather than a coat), bare bluish-grey skin on the
throat, tiny wings hidden in the plumage, and long powerful legs with three forward toes
built for sustained running at up to 50 km/h. It eats mostly fruit, seeds and shoots, with
insects when it finds them; the male alone incubates the eggs and raises the chicks.
A kick from its clawed foot can injure a dingo or a person.
Built with nh_neo_bigbird.py (shaggy "hair" plumage), mid-stride (left leg forward). Faces
-Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dromaius_novaehollandiae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DromaiusNovaehollandiae.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_bigbird as q  # noqa: E402

SPEC = q.Spec(
    name="DromaiusNovaehollandiae",
    detail=True,
    hip=0.72, body=(0.165, 0.30, 0.185), body_tilt=10, leg_r=0.050,
    neck=((0, -0.22, 0.155), (0, -0.30, 0.42), (0, -0.32, 0.64)), neck_r=(0.052, 0.034, 0.026),
    head_r=0.040, beak_len=0.075, beak_h=0.030, hook=0.0, wing=0.0, tail=0.0,
    feather=(0.30, 0.26, 0.19), dark=(0.16, 0.14, 0.10), pale=(0.55, 0.50, 0.40),
    head_col=(0.14, 0.15, 0.18), beak_col=(0.26, 0.22, 0.18), leg_col=(0.45, 0.40, 0.30),
    stride=0.0, shag=0.016, hair=1.0, hair_len=0.14, voxel=0.013, max_tris=11000,
)

if __name__ == "__main__":
    q.main(SPEC)
