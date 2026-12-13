"""
Procedural Styracosaurus albertensis (Late Cretaceous centrosaurine ceratopsian, Alberta).

A 5.5-metre horned dinosaur: a huge head with a deep parrot beak, one long upright nose
horn, small brow bumps, and a short frill crowned with six long spikes fanning up and back;
a bulky body on stout legs and a short tail. Olive-tan with darker dappling, a pale belly,
the horns and frill spikes pale keratin darkening to near-black tips.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/styracosaurus_albertensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Styracosaurus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_dino as dn  # noqa: E402

BACK = (0.36, 0.33, 0.22)
FLANK = (0.56, 0.50, 0.34)
BELLY = (0.86, 0.80, 0.64)
FRILL = (0.62, 0.48, 0.30)
HORN = nh.contrast((0.76, 0.70, 0.56), BACK, 0.25)   # keratin (HORN_ALPHA): pale root ...
HORN_TIP = (0.14, 0.12, 0.10)                         # ... near-black tip
BEAK = (0.18, 0.16, 0.14)


def make():
    s = dn.DinoSpec(
        name="Styracosaurus",
        paint=dn.make_paint(BACK, FLANK, BELLY, spot=(0.24, 0.22, 0.14), spot_scale=10.0),
        hip_y=0.30, hip_z=0.51, body_len=0.62, torso_w=0.235, torso_h=0.24, belly=0.05, chest_dz=-0.06,
        tail_len=0.80, tail_r=0.62, tail_droop=-0.16, tail_flat=0.62,
        neck_len=0.06, neck_rise=0.02, neck_r=0.115, neck_s=0.0,
        # deep, narrow ceratopsian skull: as deep at the nose horn as at the cheeks, the
        # rostrum compressed sideways and ending in a hooked parrot beak
        head_rows=[(0.0, 0.0, 0.12, 0.13), (-0.09, -0.01, 0.115, 0.14), (-0.19, -0.04, 0.078, 0.125),
                   (-0.28, -0.08, 0.052, 0.095), (-0.335, -0.13, 0.03, 0.055), (-0.37, -0.165, 0.0, 0.0)],
        head_len=0.37, head_h=0.13, head_w=0.12,
        leg_r=0.10, leg_type="column", toes=4, toe_len=0.05, toe_r=0.024, claw=0.012, stride=0.04,
        fore="leg", fore_type="bent", arm_r=0.075, fore_toes=4, shoulder_dy=0.05,
        eye_r=0.015, eye_pos=(-0.11, 0.045, 0.85), eye_col=(0.75, 0.45, 0.12), scales=0.002, voxel=0.01,
        max_tris=13000,
    )
    hb = s.head_base

    def crisp(mb, s):
        # nose horn: long and upright, slightly curved back
        base = Vector((0, hb.y - 0.245, hb.z + 0.04))
        tip = base + Vector((0, 0.06, 0.30))
        dn.horn(mb, cc.curved_cone(base, base + Vector((0, -0.01, 0.16)), tip, 0.04, sides=10), base, tip, HORN, HORN_TIP)
        for sx in (1, -1):
            p = Vector((sx * 0.06, hb.y - 0.10, hb.z + 0.10))
            tip = p + Vector((sx * 0.01, 0.0, 0.03))
            dn.horn(mb, cc.cone(p, tip, 0.014, sides=6), p, tip, HORN, HORN_TIP)
        # short frill shield
        lead, trail = [], []
        n = 11
        for i in range(n):
            a = math.pi * i / (n - 1)
            x = math.cos(a)
            lead.append((x * 0.085, hb.y - 0.01, hb.z + 0.05 + 0.03 * math.sin(a)))
            trail.append((x * 0.22, hb.y + 0.19, hb.z + 0.13 + 0.12 * math.sin(a)))
        mb.add(cc.membrane(lead, trail, nv=5, thickness=0.022, normal_hint=Vector((0, 0.6, 0.8)).normalized()), FRILL)
        # six great spikes radiating from the frill edge, plus small knobs
        for k, a in enumerate((0.18, 0.30, 0.42, 0.58, 0.70, 0.82)):
            a *= math.pi
            p = Vector((math.cos(a) * 0.20, hb.y + 0.18, hb.z + 0.12 + 0.11 * math.sin(a)))
            d = Vector((math.cos(a) * 0.65, 0.75, math.sin(a) * 0.75)).normalized()
            ln = 0.24 if 1 <= k <= 4 else 0.16
            tip = p + d * ln + Vector((0, 0.03, 0))
            dn.horn(mb, cc.curved_cone(p, p + d * ln * 0.5, tip, 0.022, sides=7), p, tip, HORN, HORN_TIP)
        for a in (0.05, 0.95):
            a *= math.pi
            p = Vector((math.cos(a) * 0.22, hb.y + 0.18, hb.z + 0.13 + 0.06 * math.sin(a)))
            d = Vector((math.cos(a), 0, math.sin(a))) * 0.015
            dn.horn(mb, nh.ellipsoid(tuple(p), (0.015, 0.015, 0.015), subdivisions=1), p - d, p + d, HORN, HORN_TIP)
        mb.add(nh.ellipsoid((0, hb.y - 0.35, hb.z - 0.14), (0.028, 0.045, 0.06), subdivisions=2), BEAK)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    dn.run(make, "Styracosaurus")
