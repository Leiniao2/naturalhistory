"""
Procedural hoatzin (Opisthocomus hoazin, living; flooded forests and swamps of the Amazon and
Orinoco basins) for map colonies, in its laboured, clumsy flight.

A pheasant-sized bird about 65 cm long, the only bird that ferments leaves in an enlarged crop
like a cow (hence its smell, "stinkbird"): a small head on a long thin neck with a tall, spiky,
ragged rufous crest, bare bright blue facial skin round a red eye, a short, stout bill, dark
bronze-brown upperparts streaked buff, a buff throat and breast and chestnut belly, broad,
rounded wings with rufous-chestnut flight feathers, and a long, broad tail tipped buff.
Built with nh_birds_raptors_kit.flier: head, neck and body one loft (nh_b2_quaternary_kit),
broad rounded nh_flight wings, a long broad buff-tipped tail.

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
import nh_birds_raptors_kit as kit  # noqa: E402
import nh_b2_quaternary_kit as qk  # noqa: E402

NAME = "OpisthocomusHoazin"
BROWN = (0.20, 0.15, 0.10)
BUFF = (0.82, 0.66, 0.40)
CHESTNUT = (0.55, 0.25, 0.10)
RUFOUS = (0.68, 0.30, 0.12)
FACE = (0.30, 0.50, 0.85)
RED = (0.75, 0.08, 0.06)
BILL = (0.24, 0.23, 0.24)

# small head on a longish, slim neck into a slender body: (y, centre z, half width, up, down)
TRUNK = [
    (-0.300, 0.040, 0.010, 0.012, 0.010),
    (-0.292, 0.042, 0.018, 0.020, 0.017),
    (-0.276, 0.044, 0.025, 0.027, 0.023),
    (-0.256, 0.043, 0.028, 0.029, 0.026),
    (-0.233, 0.036, 0.024, 0.024, 0.027),
    (-0.200, 0.025, 0.026, 0.024, 0.033),
    (-0.160, 0.012, 0.040, 0.034, 0.046),
    (-0.100, 0.002, 0.060, 0.050, 0.062),
    (-0.020, 0.000, 0.068, 0.056, 0.062),
    (0.060, 0.002, 0.056, 0.046, 0.048),
    (0.120, 0.006, 0.034, 0.028, 0.028),
    (0.150, 0.008, 0.0, 0.0, 0.0),
]
EYE = Vector((0.2, -0.268, 0.050))


def trunk():
    return qk.loft([((0, y, z), w, u, d) for y, z, w, u, d in TRUNK], sides=24, sub=4)


def trunk_color(co, n):
    y, z = co[1], co[2]
    # bare blue face round the red eye
    d = ((y - EYE.y) ** 2 + (z - EYE.z) ** 2) ** 0.5
    if d < 0.017 and abs(co[0]) > 0.012:
        return FACE
    # buff head, throat and breast; chestnut belly; dark brown back streaked buff
    under = nh.smoothstep(0.1, -0.5, n.z)
    head = nh.smoothstep(-0.20, -0.24, y)
    col = nh.lerp(BROWN, BUFF, max(head * 0.9, under * nh.smoothstep(-0.02, -0.12, y)))
    col = nh.lerp(col, CHESTNUT, under * nh.smoothstep(-0.06, 0.04, y))
    if n.z > 0.2 and y > -0.2:
        col = nh.lerp(col, BUFF, 0.5 * nh.smoothstep(0.35, 0.6, noise.noise(Vector((co[0] * 80, y * 25, z * 80)))))
    return col


def tail_color(co, n):
    t = nh.smoothstep(0.37, 0.40, co[1])
    return nh.lerp(kit.mottle(BROWN, co, 0.15, 30), BUFF, t)


def wing_color(t, c, top):
    # brown coverts with a pale bar, rufous-chestnut flight feathers, darker tips
    if top:
        col = nh.lerp(BROWN, RUFOUS, 0.7 * nh.smoothstep(0.5, 0.75, c) * nh.smoothstep(0.35, 0.6, t))
    else:
        col = nh.lerp(CHESTNUT, RUFOUS, 0.5 * nh.smoothstep(0.4, 0.7, c))
    if top and 0.25 < c < 0.33 and t < 0.6:
        col = nh.lerp(col, BUFF, 0.7)
    return nh.lerp(col, (0.12, 0.09, 0.07), 0.6 * nh.smoothstep(0.82, 1.0, t))


def body(b):
    b.add(trunk(), trunk_color)
    b.add(kit.tail_tube(0.10, 0.30, 0.06, 0.11, z=0.004, thickness=0.014), tail_color)


def details(mb):
    # short, deep, slightly hooked dark bill
    mb.add(qk.bill((0, -0.292, 0.038), 0.032, 0.026, 0.018, hook=0.5, droop=0.006, ridge=0.35, keel=0.25),
           BILL, alpha=nh.HORN_ALPHA)
    ref = trunk()
    qk.fix_eyes(mb, ref, tuple(EYE), 0.0065, FACE, RED, ring=FACE, ring_r=1.6)
    # the tall, ragged crest of long, thin, rufous plumes with dark tips, raised up and back
    for k in range(11):
        u = k / 10
        o = Vector((0.0, -0.272 + 0.05 * u, 0.2))
        hit, nrm = qk.surface_point(ref, o, (0, 0, -1))
        if hit is None:
            continue
        a = math.radians(-35 + 70 * ((k * 0.618) % 1.0))
        lean = 0.25 + 0.9 * u
        d = Vector((0.7 * math.sin(a), lean, 1.0)).normalized()
        ln = 0.08 + 0.035 * math.sin(k * 2.1) ** 2
        r0 = hit - Vector((0, 0, 0.004))
        mb.add(nh.tube([tuple(r0), tuple(r0 + d * ln * 0.6), tuple(r0 + d * ln)], [0.0032, 0.0022, 0.0], sides=5),
               nh.horn_gradient(r0, r0 + d * ln, RUFOUS, (0.18, 0.10, 0.06), start=0.55))
    ref.free()
    kit.feet(mb, (0, 0.06, -0.045), (0.30, 0.27, 0.25), r=0.007, length=0.05, spread=0.02)


WING = dict(
    leading=((0.0, -0.08), (0.55, -0.09), (0.85, -0.07), (1.0, 0.02)),
    chord=((0.0, 0.20), (0.55, 0.19), (0.85, 0.14), (1.0, 0.04)),
    dihedral=((0.0, 0.0), (0.5, 0.01), (1.0, 0.0)),
    thickness=((0.0, 0.03), (0.5, 0.018), (1.0, 0.006)),
    stations=16,
)


def build():
    return kit.flier(NAME, body, wing_color, 0.46, WING, details, voxel=0.006, max_tris=6000, root_x=0.05)


if __name__ == "__main__":
    nh.run(build, NAME, views=((30, 35), (0, 75), (-90, 5)))
