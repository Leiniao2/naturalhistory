"""
Procedural North Island brown kiwi (Apteryx mantelli, Pleistocene to today; New Zealand) for map
colonies.

A chicken-sized, flightless, nocturnal ratite about 45 cm long: a round, pear-shaped body with
no visible wings or tail, covered in coarse, shaggy, hair-like feathers streaked dark and
reddish brown, short, stout pale legs with strong claws for digging, a small head with tiny
eyes and long whisker-like bristles, and a very long, thin, slightly down-curved pale bill with
the nostrils at its very tip, for sniffing out earthworms and grubs in the leaf litter.
Built with nh_pal_bird.py (+ nh_birds_ratites_kit.py for the bristles). Faces -Y, pivot on
the ground.

Usage:
  blender --background --python tools/blender/apteryx_mantelli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ApteryxMantelli.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_pal_bird as nb  # noqa: E402
import nh_birds_ratites_kit as kit  # noqa: E402

SPEC = nb.Spec(
    name="ApteryxMantelli",
    body=(0.20, 0.27, 0.20), body_z=0.30, body_pitch=-6,
    neck_len=0.10, neck_r=0.10, neck_lean=60, head_r=0.075,
    beak_len=0.34, beak_h=0.042, beak_w=0.034, beak_hook=0.12,
    leg_len=0.15, leg_r=0.035, thigh_r=0.075, toe_len=0.09,
    wing=0.0, tail=0.0,
    plumage=(0.36, 0.25, 0.15), back=(0.32, 0.22, 0.13), pale=(0.50, 0.38, 0.25),
    beak_col=(0.82, 0.74, 0.60), leg_col=(0.62, 0.55, 0.45), eye_r=0.010, shaggy=1.0,
    voxel=0.008, max_tris=7000, ground=(0.30, 0.26, 0.18),
)


def build():
    obj = nb.build(SPEC)

    def streaks(co, n, c):
        if abs(c[0] - SPEC.beak_col[0]) < 0.03 or c[0] > 0.55:
            return None  # bill, legs
        if co.z < SPEC.leg_len * 0.6:
            return None
        s = noise.noise(Vector((co.x * 60, co.y * 25, co.z * 60)))
        col = nh.lerp(c, (0.18, 0.12, 0.07), 0.6 * max(0.0, s))
        return nh.lerp(col, (0.52, 0.34, 0.18), 0.5 * max(0.0, -s))
    kit.repaint(obj, streaks)

    # long rictal bristles fanning from the base of the bill
    vs = obj.data.vertices
    ymin = min(v.co.y for v in vs)
    base_y = ymin + SPEC.beak_len + 0.01
    head_z = max(v.co.z for v in vs if v.co.y < base_y + 0.08) - SPEC.head_r * 0.9
    mb = nh.MeshBuilder()
    for sx in (-1, 1):
        for k in range(3):
            a = math.radians(-20 + 20 * k)
            root = Vector((sx * 0.025, base_y + 0.01, head_z - 0.01 + 0.01 * k))
            tip = root + Vector((sx * 0.07, -0.05, 0.03 * math.sin(a) - 0.01))
            mb.add(nh.tube([tuple(root), tuple(tip)], [0.003, 0.0], sides=4), (0.15, 0.11, 0.08))
    return kit.attach(obj, mb)


if __name__ == "__main__":
    nh.run(build, SPEC.name, ground=SPEC.ground, views=((35, 20), (-90, 5), (150, 35)))
