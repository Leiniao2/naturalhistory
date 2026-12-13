"""
Procedural Parasaurolophus walkeri (Late Cretaceous lambeosaurine hadrosaur, Alberta).

A duck-billed dinosaur famous for its long, hollow, backward-curving head crest - a tube of
bone up to a metre long containing the nasal passages, which probably worked as a resonating
horn for low calls. Bulky body, deep tail, standing on all fours; broad flat beak.
Rusty-brown back with pale vertical bars, a cream belly and a crest banded red and cream.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/parasaurolophus_walkeri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Parasaurolophus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_dino as dn  # noqa: E402

BACK = (0.45, 0.25, 0.14)
FLANK = (0.62, 0.42, 0.26)
BELLY = (0.88, 0.80, 0.62)
BAR = (0.85, 0.76, 0.56)
CREST = (0.70, 0.18, 0.10)
CREST2 = (0.90, 0.82, 0.62)
BILL = (0.35, 0.30, 0.25)


def make():
    s = dn.DinoSpec(
        name="Parasaurolophus",
        paint=dn.make_paint(BACK, FLANK, BELLY, stripe=BAR, freq=26.0, stripe_amt=0.45, y_range=(-0.4, 0.6)),
        hip_y=0.2, hip_z=0.58, body_len=0.60, torso_w=0.15, torso_h=0.18, belly=0.05, chest_dz=-0.12,
        tail_len=1.05, tail_r=0.6, tail_droop=-0.04, tail_flat=0.6,
        neck_len=0.26, neck_rise=0.14, neck_r=0.062, neck_s=0.03,
        # skull ~1 m without the crest on 9.5 m (0.105 of length = 0.20 here): deep at the back,
        # tapering, then a modest duck-bill (Commons skeletal "Parasaurolophus walkeri", ROM 768)
        head_rows=[(0.00, 0.0, 0.036, 0.05), (-0.04, -0.004, 0.035, 0.047), (-0.08, -0.014, 0.028, 0.034),
                   (-0.125, -0.026, 0.024, 0.024), (-0.165, -0.034, 0.031, 0.018), (-0.19, -0.038, 0.029, 0.014),
                   (-0.20, -0.040, 0.0, 0.0)],
        head_len=0.20, head_h=0.05, head_w=0.036, snout_h=0.5, snout_w=0.85, snout_drop=0.04,
        leg_r=0.12, knee_fwd=0.10, toes=3, toe_len=0.07, toe_r=0.025, claw=0.01, stride=0.05,
        fore="leg", fore_type="bent", arm_r=0.05, fore_toes=3, shoulder_dy=0.06,
        eye_r=0.012, eye_col=(0.75, 0.5, 0.15), scales=0.002, voxel=0.011, max_tris=13000,
    )
    hb = s.head_base

    def crisp(mb, s):
        # crest: tube from the snout roof sweeping back well past the skull
        # crest ~1-1.8 m: a hollow tube rising from the snout roof at ~30 deg and running back
        # nearly level, about as long again as the skull (ROM 768 skull; Commons skull photos)
        pts = cc.bezier_pts((0, hb.y - 0.075, hb.z + 0.03), (0, hb.y + 0.0, hb.z + 0.135),
                            (0, hb.y + 0.17, hb.z + 0.15), 14)
        radii = [0.019 + 0.004 * math.sin(math.pi * i / 13) for i in range(14)]
        radii[-1] = 0.010

        def col(co, n):
            t = max(0.0, min(1.0, (co.y - (hb.y - 0.075)) / 0.245))
            c = nh.lerp(FLANK, CREST, nh.smoothstep(0.0, 0.35, t))
            c = nh.lerp(c, CREST2, 0.5 * nh.smoothstep(0.85, 1.0, t))
            return nh.lerp(c, BACK, 0.35 * nh.smoothstep(0.0, -0.6, n.z))
        mb.add(nh.tube(pts, radii, sides=10), col)
        mb.add(nh.ellipsoid((0, hb.y - 0.183, hb.z - 0.04), (0.032, 0.021, 0.011), subdivisions=2), BILL)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    dn.run(make, "Parasaurolophus")
