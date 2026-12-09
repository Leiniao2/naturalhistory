"""
Procedural southern cassowary (Casuarius casuarius, Pleistocene to today; rainforests of New
Guinea and north-eastern Australia) for map colonies.

A heavy flightless ratite up to 1.8 m tall and 60 kg: a domed body of coarse, glossy black,
hair-like plumage, a bare bright blue neck and face, two long red wattles hanging from the
front of the neck (and red on the nape), a tall, laterally flattened brown horny casque on the
head, and thick grey legs whose inner toe carries a dagger-like claw up to 12 cm long.
Built with nh_neo_bigbird.py (+ nh_birds_ratites_kit.py for the casque and wattles).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/casuarius_casuarius.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CasuariusCasuarius.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_bigbird as q  # noqa: E402
import nh_birds_ratites_kit as kit  # noqa: E402

BLUE = (0.10, 0.38, 0.85)
BLUE_DEEP = (0.10, 0.18, 0.62)
RED = (0.85, 0.06, 0.05)
CASQUE = (0.42, 0.30, 0.18)

SPEC = q.Spec(
    name="CasuariusCasuarius",
    hip=0.82, body=(0.27, 0.44, 0.32), body_tilt=-4, leg_r=0.075,
    neck=((0, -0.30, 0.22), (0, -0.40, 0.46), (0, -0.44, 0.66)), neck_r=(0.12, 0.08, 0.065),
    head_r=0.07, beak_len=0.13, beak_h=0.05, hook=0.15, wing=0.0, tail=0.10,
    feather=(0.05, 0.05, 0.06), dark=(0.02, 0.02, 0.03), pale=(0.10, 0.10, 0.11),
    head_col=BLUE,
    beak_col=(0.18, 0.16, 0.14), leg_col=(0.36, 0.38, 0.33), eye_col=(0.45, 0.25, 0.08), stride=0.22,
    shag=0.02, hair=0.8, hair_len=0.20, max_tris=11000, voxel=0.015,
)


def build():
    obj = q.build(SPEC)
    hc = kit.bigbird_head(SPEC)
    bw, bl, bh = SPEC.body
    body_top = SPEC.hip + bh * 1.2

    def paint(co, n, c):
        # bare blue neck and face (deeper blue low down, red on the nape) above the black plumage
        if co.y > -0.12 or co.z < body_top - 0.04:
            return None
        if abs(c[0] - SPEC.beak_col[0]) < 0.03 and abs(c[2] - SPEC.beak_col[2]) < 0.03:
            return None  # bill
        if c[0] > 0.3 and c[2] < 0.3:
            return None  # eye
        t = nh.smoothstep(body_top - 0.04, hc.z - 0.05, co.z)
        col = nh.lerp(BLUE_DEEP, BLUE, t)
        if n.y > 0.3 and co.z < hc.z - 0.10:  # back of the neck
            col = nh.lerp(col, RED, 0.85 * nh.smoothstep(0.3, 0.65, n.y))
        k = nh.smoothstep(body_top - 0.04, body_top + 0.10, co.z)  # black plumage fades into the bare neck
        return nh.lerp(c, col, k)
    kit.repaint(obj, paint)

    mb = nh.MeshBuilder()
    # casque: a tall, laterally flattened helmet from the bill base back over the crown
    r = SPEC.head_r
    pts = [hc + Vector((0, -r * 1.25, r * 0.3)), hc + Vector((0, -r * 0.7, r * 1.4)),
           hc + Vector((0, r * 0.1, r * 2.5)), hc + Vector((0, r * 0.6, r * 2.9))]
    mb.add(nh.tube([tuple(p) for p in pts], [r * 0.45, r * 0.95, r * 0.8, 0.0], sides=14, scale_xy=(0.42, 1.0)),
           nh.horn_gradient(pts[0], pts[-1], (0.30, 0.22, 0.14), CASQUE), alpha=nh.HORN_ALPHA)
    # two red wattles hanging from the front of the neck
    for sx in (-1, 1):
        w0 = hc + Vector((sx * 0.022, -0.035, -0.08))
        w1 = w0 + Vector((sx * 0.012, -0.03, -0.17))
        mb.add(nh.tube([tuple(w0), tuple(w0.lerp(w1, 0.5) + Vector((0, -0.012, 0))), tuple(w1)],
                       [0.024, 0.028, 0.014], sides=8, scale_xy=(0.7, 1.0)), RED, alpha=kit.BARE)
    # the dagger claw on each inner toe
    for sx, sw in ((-1, 1), (1, -1)):
        foot = Vector((sx * bw * 0.45, 0.05 - sw * SPEC.stride, 0.0))
        d = Vector((-sx * 0.42, -0.9, 0)).normalized()
        tip = foot + d * SPEC.hip * 0.16
        mb.add(nh.tube([tuple(tip - d * 0.01 + Vector((0, 0, 0.015))), tuple(tip + d * 0.09 + Vector((0, 0, 0.0)))],
                       [0.016, 0.0], sides=6), (0.12, 0.11, 0.10))
    return kit.attach(obj, mb)


if __name__ == "__main__":
    nh.run(build, SPEC.name, ground=(0.30, 0.40, 0.22), views=((35, 15), (-90, 5), (0, 5)))
