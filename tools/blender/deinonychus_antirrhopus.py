"""
Procedural Deinonychus antirrhopus (Early Cretaceous dromaeosaurid, western North America).

Bigger and heavier than Velociraptor: a deep, broad-snouted skull with a strong jaw full of
blade teeth, a thick S-neck, long feathered arms with big hand claws, a stiffened tail with a
feather fan, and the famous 'terrible claw' raised on the second toe. Slate grey with a pale
throat and belly, a rusty face and darker wing and tail quills.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/deinonychus_antirrhopus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Deinonychus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_dino as dn  # noqa: E402

BACK = (0.20, 0.21, 0.23)
FLANK = (0.38, 0.38, 0.38)
BELLY = (0.86, 0.84, 0.78)
FACE = (0.60, 0.28, 0.14)
QUILL = (0.10, 0.10, 0.12)


def make():
    s = dn.DinoSpec(
        name="Deinonychus",
        paint=dn.make_paint(BACK, FLANK, BELLY, stripe=(0.10, 0.10, 0.11), freq=20.0, stripe_amt=0.35,
                            head=FACE, head_y=-0.62, y_range=(-0.6, 1.2)),
        hip_y=0.15, hip_z=0.52, body_len=0.45, torso_w=0.11, torso_h=0.14, belly=0.03,
        tail_len=0.95, tail_r=0.62, tail_droop=0.0,
        neck_len=0.20, neck_rise=0.17, neck_r=0.055, neck_s=0.03,
        head_len=0.235, head_h=0.056, head_w=0.05, snout_h=0.6, snout_w=0.55, snout_drop=0.008,
        jaw=True, jaw_open=14, teeth=7, tooth_len=0.016,
        leg_r=0.06, knee_fwd=0.11, toes=3, toe_len=0.08, toe_r=0.015, claw=0.02, sickle=0.08,
        arm_len=0.30, arm_r=0.022, fingers=3, finger_len=0.08, hand_claw=0.035,
        eye_r=0.015, eye_col=(0.90, 0.70, 0.20), fuzz=0.004, scales=0.0, voxel=0.009, max_tris=12000,
    )

    def crisp(mb, s):
        q = lambda co, n: QUILL
        # wing: fringed fan of primaries/secondaries trailing from forearm and hand,
        # longest at the wrist, tapering to the elbow and the finger tips (not a slab)
        for sx in (1, -1):
            sh, el, wr, tip = dn.arm_points(s, sx)
            pts = cc.polyline([el, wr, tip], 13)
            pairs = []
            for i, p in enumerate(pts):
                t = i / (len(pts) - 1)
                k = 0.13 * (0.35 + 0.65 * math.sin(math.pi * min(1.0, 0.15 + 0.75 * t)) ** 0.7)
                k *= 1.0 if i % 2 == 0 else 0.86          # ragged feather tips
                pairs.append((p + Vector((sx * 0.004, 0, 0)), p + Vector((sx * 0.012, k, -k * 0.18))))
            mb.add(cc.ribbon(pairs, 0.005, normal_hint=Vector((sx, 0, 0))), q)
        # leaf-shaped frond of tail feathers along the distal two thirds
        for sx in (1, -1):
            pairs = []
            for i in range(16):
                t = i / 15
                c, r = dn.tail_point(s, 0.33 + 0.67 * t)
                w = 0.06 * math.sin(math.pi * (0.08 + 0.86 * t)) ** 0.9
                w *= 1.0 if i % 2 == 0 else 0.88
                pairs.append((c + Vector((sx * r * 0.5, 0, 0)), c + Vector((sx * (r + w), w * 0.7, -0.003))))
            mb.add(cc.ribbon(pairs, 0.005, normal_hint=Vector((0, 0, 1))), q)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    dn.run(make, "Deinonychus")
