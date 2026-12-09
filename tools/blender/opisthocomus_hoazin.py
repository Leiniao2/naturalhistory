"""
Procedural hoatzin (Opisthocomus hoazin, living; flooded forests and swamps of the Amazon and
Orinoco basins) for map colonies, in its laboured, clumsy flight.

A pheasant-sized bird about 65 cm long, the only bird that ferments leaves in an enlarged crop
like a cow (hence its smell, "stinkbird"): a small head on a long thin neck with a tall, spiky,
ragged rufous crest, bare bright blue facial skin round a red eye, a short, stout bill, dark
bronze-brown upperparts streaked buff, a buff throat and breast and chestnut belly, broad,
rounded wings with rufous-chestnut flight feathers, and a long, broad tail tipped buff.
Built with nh_neo_soar.py (+ nh_birds_ratites_kit.py for the crest and face). Faces -Y, pivot
at the body centre (flier).

Usage:
  blender --background --python tools/blender/opisthocomus_hoazin.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OpisthocomusHoazin.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_soar as ns  # noqa: E402
import nh_birds_ratites_kit as kit  # noqa: E402

BROWN = (0.26, 0.19, 0.12)
BUFF = (0.80, 0.66, 0.42)
CHESTNUT = (0.58, 0.28, 0.12)
RUFOUS = (0.70, 0.35, 0.14)
FACE = (0.20, 0.45, 0.85)
RED = (0.75, 0.08, 0.06)

SPEC = ns.Spec(
    name="OpisthocomusHoazin",
    span=1.05, chord=0.27, tip_chord=0.22, fingers=5, finger_len=0.12,
    body=(0.085, 0.21, 0.085), neck_len=0.13, head_r=0.05,
    beak_len=0.05, beak_r=0.022, hook=0.4,
    tail=0.36, tail_w=0.16,
    plumage=BROWN, under=CHESTNUT, wing_top=(0.30, 0.22, 0.13), head_col=BUFF,
    beak_col=(0.22, 0.20, 0.18), voxel=0.007, max_tris=5000,
)


def build():
    s = SPEC
    bw, bl, bh = s.body
    obj = ns.build(s)
    head = Vector((0, -bl * 0.8 - s.neck_len, bh * 0.3))

    def paint(co, n, c):
        if abs(c[0] - s.beak_col[0]) < 0.02 and abs(c[2] - s.beak_col[2]) < 0.02:
            return None
        d = co - head
        # bare blue skin round the eye
        if d.length < s.head_r * 1.1 and abs(co.x) > s.head_r * 0.55 and d.z > -s.head_r * 0.2 and d.y > -s.head_r * 0.6:
            return FACE
        if abs(co.x) < bw * 1.3:
            if co.y > bl * 0.8 + s.tail * 0.75:
                return BUFF  # buff tail tip
            if co.y < -bl * 0.4 and co.y > head.y + s.head_r:
                return nh.lerp(BROWN, BUFF, nh.smoothstep(-0.2, -0.6, n.z) + 0.6 * nh.smoothstep(-0.2, 0.2, -n.z))  # buff throat and neck
            if n.z < -0.3 and co.y < bl * 0.8:
                return nh.lerp(BUFF, CHESTNUT, nh.smoothstep(-bl * 0.4, bl * 0.3, co.y))
            if n.z > 0.2:
                return nh.lerp(c, BUFF, 0.45 * nh.smoothstep(0.3, 0.6, noise.noise(co * 60)))  # buff streaks
            return None
        # wings: buff-edged coverts, rufous-chestnut flight feathers on the outer and rear wing
        t = (abs(co.x) - bw) / (s.span / 2 - bw)
        rear = nh.smoothstep(-0.02, s.chord * 0.3, co.y)
        col = nh.lerp(c, RUFOUS, max(0.5 * rear, nh.smoothstep(0.6, 0.85, t)) * (0.8 if n.z >= 0 else 0.6))
        if n.z >= 0 and abs(co.y + s.chord * 0.2) < 0.02 and t < 0.5:
            col = nh.lerp(col, BUFF, 0.7)  # pale covert bar
        return col
    kit.repaint(obj, paint)

    mb = nh.MeshBuilder()
    # tall, spiky, ragged crest of rufous-tipped plumes, raised up and back
    for k in range(7):
        a = math.radians(-30 + 10 * k)
        r0 = head + Vector((0.006 * (k % 3 - 1), s.head_r * (0.6 - 0.25 * k), s.head_r * 0.7))
        tip = r0 + Vector((0.025 * math.sin(a * 3), 0.03 + 0.022 * k, 0.10 + 0.02 * math.cos(a * 2)))
        mb.add(nh.tube([tuple(r0), tuple(r0.lerp(tip, 0.6)), tuple(tip)], [0.013, 0.010, 0.0], sides=6,
                       scale_xy=(0.5, 1.0)),
               nh.horn_gradient(r0, tip, RUFOUS, (0.30, 0.16, 0.08), start=0.5))
    # red irises
    for sx in (-1, 1):
        e = head + Vector((sx * s.head_r * 0.75, -s.head_r * 0.3, s.head_r * 0.25))
        mb.add(nh.ellipsoid(tuple(e + Vector((sx * s.head_r * 0.06, 0, 0))), (s.head_r * 0.15,) * 3, subdivisions=2), RED)
        mb.add(nh.ellipsoid(tuple(e + Vector((sx * s.head_r * 0.15, -s.head_r * 0.03, 0))), (s.head_r * 0.07,) * 3,
                            subdivisions=1), (0.02, 0.02, 0.02))
    # feet tucked under the body
    for sx in (-1, 1):
        mb.add(nh.tube([(sx * 0.03, 0.05, -bh * 0.8), (sx * 0.032, 0.14, -bh * 0.75)], [0.012, 0.007], sides=6),
               (0.30, 0.27, 0.25))
    return kit.attach(obj, mb)


if __name__ == "__main__":
    nh.run(build, SPEC.name, views=((30, 35), (0, 75), (-90, 5)))
