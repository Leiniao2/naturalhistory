"""
Procedural shoebill (Balaeniceps rex) standing motionless in the swamp.

A huge, upright, stork-like wader of the papyrus swamps of East and Central Africa, up to
1.4 m tall, famous for its enormous clog-shaped bill: about 24 cm long and almost as broad as
it is deep, pale horn mottled with grey, with a sharp hooked nail at the tip. Slate blue-grey
plumage all over, darker on the folded flight feathers, a short tuft of a crest at the back of
the big head, pale yellowish eyes that stare forward, and long, dark legs. It stands still for
hours, then lunges and collapses forward onto lungfish, catfish, frogs, even baby crocodiles.

Usage:
  blender --background --python tools/blender/balaeniceps_rex.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/Shoebill.fbx (pivot on the ground, faces -Y)
--flight: ShoebillFlight.fbx, in flight: neck drawn back so the great bill rests on the chest,
broad slate wings with dark fingered tips, legs trailing; pivot at the body centre.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_birds_raptors_kit as kit  # noqa: E402
import nh_flight  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_bigbird as bb  # noqa: E402

SLATE = (0.50, 0.56, 0.62)
SLATE_DARK = (0.30, 0.34, 0.40)
SLATE_PALE = (0.62, 0.66, 0.70)
HORN = (0.78, 0.72, 0.56)
HORN_GREY = (0.55, 0.55, 0.52)
LEGS = (0.22, 0.22, 0.23)
EYE = (0.88, 0.88, 0.70)

SPEC = bb.Spec(
    name="Shoebill",
    hip=0.80, body=(0.17, 0.25, 0.22), body_tilt=30.0, leg_r=0.032,
    neck=((0, -0.16, 0.22), (0, -0.20, 0.38), (0, -0.19, 0.50)), neck_r=(0.11, 0.09, 0.08),
    head_r=0.115, beak_len=0.30, beak_h=0.20, hook=0.3,
    wing=0.32, tail=0.12,
    feather=SLATE, dark=SLATE_DARK, pale=SLATE_PALE, head_col=None, beak_col=HORN, leg_col=LEGS,
    stride=0.0, voxel=0.014, max_tris=9000, eye_col=EYE,
)


def build():
    s = SPEC
    obj = bb.build(s)
    C, hc, ax = kit.walker_frame(obj, s)
    bw, bl, bh = s.body

    def paint(co, n, c):
        p = Vector(co)
        # mottled grey blotches on the horn-coloured bill
        if p.y < hc.y - s.head_r * 0.85 and p.z > hc.z - s.head_r * 0.1 - s.beak_h * 1.2:
            k = noise.noise(p * 40)
            col = nh.lerp(HORN, HORN_GREY, nh.smoothstep(0.05, 0.35, k))
            # the dark hooked nail at the tip
            if p.y < hc.y - s.head_r * 0.8 - s.beak_len * 0.82:
                col = (0.30, 0.28, 0.25)
            return col
        # darker folded flight feathers on the flanks
        if abs(p.x) > bw * 0.6 and p.y > C.y - bl * 0.2 and p.z > C.z - bh * 0.5 and n.z < 0.6:
            return nh.lerp(SLATE_DARK, SLATE, 0.3 + 0.3 * noise.noise(p * 20))
        return None
    kit.repaint(obj, paint)

    def parts(mb):
        # thighs from the body down to the knees (the base walker's drumsticks are short)
        dz = C.z - (s.hip + bh * 0.35)
        for sx in (-1, 1):
            hipj = C + Vector((sx * bw * 0.55, 0.02, -bh * 0.3))
            knee = Vector((sx * bw * 0.6, hipj.y - s.hip * 0.18, s.hip * 0.72 + dz))
            mb.add(nh.tube([tuple(hipj + Vector((0, 0, 0.04))), tuple(hipj.lerp(knee, 0.5)), tuple(knee)],
                           [0.06, 0.045, 0.034], sides=10), nh.horn_gradient(hipj, knee, SLATE, LEGS, start=0.3))
        # the sharp hooked nail at the tip of the bill
        tip = hc + Vector((0, -s.head_r * 0.8 - s.beak_len * 0.97, -s.head_r * 0.1 - s.beak_h * 0.34))
        mb.add(nh.tube([tuple(tip + Vector((0, 0.03, 0.035))), tuple(tip + Vector((0, -0.012, 0.0))),
                        tuple(tip + Vector((0, -0.004, -0.045)))], [0.022, 0.016, 0.0], sides=8, scale_xy=(0.8, 1.0)),
               (0.32, 0.30, 0.27), alpha=nh.HORN_ALPHA)
        # the little tuft crest at the back of the head
        for k in range(5):
            sx = (k - 2) * 0.012
            base = hc + Vector((sx, s.head_r * 0.75, s.head_r * 0.45))
            tip = base + Vector((sx * 0.8, 0.06, 0.035 + 0.01 * (k % 2)))
            mb.add(nh.tube([tuple(base), tuple(tip)], [0.016, 0.0], sides=6, scale_xy=(1.0, 0.5)), SLATE)
    return kit.add_parts(obj, parts)


# ---------------------------------------------------------------- flight model

FH = Vector((0.0, -0.30, 0.05))
FHALF = 0.80
FWING = dict(
    leading=((0.0, -0.13), (0.45, -0.16), (0.8, -0.13), (1.0, -0.09)),
    chord=((0.0, 0.33), (0.45, 0.33), (0.8, 0.28), (1.0, 0.20)),
    dihedral=((0.0, 0.0), (0.45, 0.015), (1.0, 0.0)),
    thickness=((0.0, 0.05), (0.45, 0.028), (1.0, 0.008)),
    stations=18,
)


def flight_wing_color(t, c, top):
    col = SLATE if top else SLATE_PALE
    return nh.lerp(col, SLATE_DARK, nh.smoothstep(0.5, 0.8, max(c, t * 0.9)))


def flight_body(b):
    ys = [-0.26, -0.19, -0.06, 0.08, 0.18, 0.24]
    rs = [0.09, 0.12, 0.13, 0.12, 0.08, 0.04]
    b.add(nh.tube([(0, y, 0) for y in ys], rs, sides=18, scale_xy=(1.0, 0.85)), SLATE)
    b.add(nh.ellipsoid(tuple(FH), (0.085, 0.09, 0.085), subdivisions=4), SLATE)
    b.add(kit.tail_tube(0.2, 0.12, 0.05, 0.07, thickness=0.02), SLATE_DARK)


def flight_details(mb):
    bm, _ = kit.straight_bill(FH + Vector((0, -0.06, -0.02)), 0.22, 0.075, 0.04, curve=0.2, scale_xy=(0.85, 1.0))

    def bill_col(co, n):
        if co[1] < FH.y - 0.06 - 0.19:
            return (0.30, 0.28, 0.25)
        return nh.lerp(HORN, HORN_GREY, nh.smoothstep(0.05, 0.35, noise.noise(Vector(co) * 40)))
    mb.add(bm, bill_col, alpha=nh.HORN_ALPHA)
    for sx in (-1, 1):
        nh.eye(mb, FH + Vector((sx * 0.065, -0.045, 0.03)), (sx * 0.8, -0.5, 0.2), 0.014, SLATE, iris=EYE)
        a = Vector((sx * 0.05, 0.16, -0.09))
        f = a + Vector((0, 0.38, 0.02))
        mb.add(nh.tube([tuple(a), tuple(f)], [0.02, 0.016], sides=8), LEGS)
        for dx in (-0.025, 0.0, 0.025):
            mb.add(nh.tube([tuple(f), tuple(f + Vector((sx * dx, 0.09, 0.0)))], [0.01, 0.0], sides=5), LEGS)
    le = nh_flight.interp(FWING["leading"], 1.0)
    te = le + nh_flight.interp(FWING["chord"], 1.0)
    for side in (-1, 1):
        kit.fingers(mb, side, FHALF, le - 0.02, te + 0.02, 0.0, 6, 0.15,
                    lambda s_: nh.lerp(SLATE_DARK, (0.12, 0.13, 0.15), s_), width=0.028, spread=40)


def build_flight():
    return kit.flier("ShoebillFlight", flight_body, flight_wing_color, FHALF, FWING, flight_details,
                     voxel=0.009, max_tris=6000, root_x=0.09)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, "ShoebillFlight", views=((30, 35), (0, 75), (-90, 5)))
    else:
        nh.run(build, SPEC.name, ground=(0.35, 0.40, 0.28), views=((35, 15), (-90, 5), (0, 5)))
