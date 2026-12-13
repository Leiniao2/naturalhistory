"""
Procedural Tarbosaurus bataar (Late Cretaceous tyrannosaurid, Mongolia).

A 10-metre tyrannosaur: a massive, deep skull (narrower than T. rex's) with banana teeth and
rough bosses over the eyes, a thick S-neck, minute two-fingered arms, a deep barrel chest on
long pillar legs and a heavy tail. Dusty olive-brown with darker transverse bands, a pale
cream throat and belly and a rusty face.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/tarbosaurus_bataar.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Tarbosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_cre_dino as dn  # noqa: E402

BACK = (0.30, 0.29, 0.20)
FLANK = (0.50, 0.46, 0.32)
BELLY = (0.86, 0.80, 0.64)
BAND = (0.16, 0.14, 0.10)
FACE = (0.40, 0.30, 0.20)


def make():
    s = dn.DinoSpec(
        name="Tarbosaurus",
        paint=dn.make_paint(BACK, FLANK, BELLY, stripe=BAND, freq=16.0, stripe_amt=0.6,
                            head=FACE, head_y=-0.62, y_range=(-0.70, 1.3)),
        hip_y=0.22, hip_z=0.60, body_len=0.52, torso_w=0.135, torso_h=0.17, belly=0.05,
        tail_len=1.02, tail_r=0.62, tail_droop=-0.03,
        neck_len=0.14, neck_rise=0.11, neck_r=0.095, neck_s=0.03,
        # skull ~1.3 m on ~10 m (0.13 of length, as T. rex 0.14), deep (~0.45 of its length with
        # the jaw) and narrower than T. rex's: ~0.35 of its length across the back (Hurum &
        # Sabath 2003; Commons "Tarbosaurus skeletal", skull MPC-D 107/2)
        head_rows=[(0.00, 0.0, 0.05, 0.064), (-0.06, -0.006, 0.048, 0.061), (-0.12, -0.016, 0.038, 0.052),
                   (-0.18, -0.025, 0.030, 0.044), (-0.23, -0.031, 0.027, 0.037), (-0.255, -0.034, 0.018, 0.026),
                   (-0.26, -0.035, 0.0, 0.0)],
        head_len=0.26, head_h=0.064, head_w=0.05, snout_h=0.6, snout_w=0.6, snout_drop=0.03,
        jaw=True, jaw_open=10, jaw_h=0.5, teeth=8, tooth_len=0.02,
        leg_r=0.10, knee_fwd=0.12, toes=3, toe_len=0.10, toe_r=0.024, claw=0.028, stride=0.06,
        arm_len=0.07, arm_r=0.016, fingers=2, finger_len=0.02, hand_claw=0.012,
        eye_r=0.014, eye_col=(0.85, 0.55, 0.10), scales=0.002, voxel=0.01, max_tris=14000,
    )
    # brow bosses and a rugose ridge along the snout
    c, hw, hh = s.head_at(0.24)
    s.blobs.append(((hw * 0.65, c.y, c.z + hh * 0.85), (0.016, 0.025, 0.014), True))
    for k in range(4):
        c, hw, hh = s.head_at(0.45 + 0.11 * k)
        s.blobs.append(((hw * 0.3, c.y, c.z + hh * 0.9), (0.008, 0.014, 0.008), True))
    return s


if __name__ == "__main__":
    dn.run(make, "Tarbosaurus")
