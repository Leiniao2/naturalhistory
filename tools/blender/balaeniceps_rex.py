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
import nh_b2_quaternary_kit as qk  # noqa: E402
import math  # noqa: E402

SLATE = (0.42, 0.47, 0.53)
SLATE_DARK = (0.30, 0.34, 0.40)
SLATE_PALE = (0.56, 0.60, 0.64)
HORN = (0.80, 0.64, 0.55)
HORN_GREY = (0.55, 0.55, 0.52)
LEGS = (0.22, 0.22, 0.23)
EYE = (0.88, 0.88, 0.70)

HEAD_R = 0.115
BILL_TILT = math.radians(48)        # the bill rests pointing down onto the chest
BILL_LEN = 0.27
BILL_D = Vector((0, -math.cos(BILL_TILT), -math.sin(BILL_TILT)))
BILL_BASE = Vector((0, -HEAD_R * 0.8 + 0.035, -HEAD_R * 0.1 + 0.012))   # from the head centre


def shoe_bill(base, s=None):
    """The shoe: a huge, broad bill nearly as wide as the face, flat-topped with a median keel on
    the culmen, its sides bulging, rounding at the end into a small hooked nail; lofted from the
    tip back into the face so the forehead runs straight into it."""
    st = []
    n = 12
    for i in range(n + 1):
        u = i / n
        c = Vector(base) + BILL_D * BILL_LEN * u + Vector((0, 0, 0.012 * math.sin(math.pi * u)))
        hw = 0.078 * (1 - 0.10 * u)
        if u > 0.62:
            hw *= math.sqrt(max(0.0, 1 - ((u - 0.62) / 0.40) ** 2))
        up = 0.062 * (1 - 0.55 * u) + 0.008
        dn = 0.080 * (1 - 0.62 * u) + 0.008
        if i == n:
            hw = up = dn = 0.0
        st.append((tuple(c), hw, up, dn))
    return qk.loft(list(reversed(st)), sides=28, sub=2, ridge=0.22, square=0.35)


SPEC = bb.Spec(
    name="Shoebill",
    hip=0.80, body=(0.17, 0.25, 0.22), body_tilt=30.0, leg_r=0.032,
    neck=((0, -0.17, 0.20), (0, -0.20, 0.32), (0, -0.19, 0.41)), neck_r=(0.125, 0.11, 0.10),
    head_r=HEAD_R, beak_len=BILL_LEN, beak_h=0.20, hook=0.3,
    wing=0.0, tail=0.12,
    feather=SLATE, dark=SLATE_DARK, pale=SLATE_PALE, head_col=None, beak_col=HORN, leg_col=LEGS,
    stride=0.0, voxel=0.012, max_tris=12000, eye_col=EYE,
    # big, broad-crowned head lofted from the bill base to the nape (no ball head)
    head_stations=(
        (-0.092, -0.006, 0.076, 0.070, 0.066),
        (-0.065, 0.002, 0.095, 0.090, 0.082),
        (-0.025, 0.006, 0.108, 0.102, 0.092),
        (0.015, 0.002, 0.110, 0.102, 0.098),
        (0.050, -0.018, 0.100, 0.088, 0.098),
        (0.080, -0.050, 0.090, 0.070, 0.090),
    ),
    eye_at=(-0.42, 0.38), eye_r=0.13,
    bill_fn=lambda base, s: shoe_bill(base + Vector((0, 0.035, 0.012))),
    gape=((0, -0.07, -0.035), tuple(BILL_BASE + Vector((0, -0.8 * HEAD_R * 0, 0)) + BILL_D * BILL_LEN * 0.92
                                     + Vector((0, 0, -0.01))), 0.07),
)


def bill_u(p, hc):
    """0 at the bill base .. 1 at the tip, for a point p."""
    return (Vector(p) - (hc + BILL_BASE)).dot(BILL_D) / BILL_LEN


def build():
    s = SPEC
    obj = bb.build(s)
    C, hc, ax = kit.walker_frame(obj, s)
    bw, bl, bh = s.body

    def paint(co, n, c):
        p = Vector(co)
        # mottled grey blotches on the pinkish-horn bill, the dark hooked nail at its tip
        if abs(c[0] - HORN[0]) < 0.05 and abs(c[1] - HORN[1]) < 0.05 and abs(c[2] - HORN[2]) < 0.05:
            k = noise.noise(p * 40)
            col = nh.lerp(HORN, HORN_GREY, nh.smoothstep(0.05, 0.3, k) * 0.9)
            if noise.noise(p * 120) > 0.45:
                col = nh.lerp(col, (0.35, 0.30, 0.30), 0.6)      # dark freckles
            # the cutting edge: a dark line along each side of the gape
            if bill_u(p, hc) > 0.92:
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
        # the sharp hooked nail at the tip of the bill, curling down
        tip = hc + BILL_BASE + BILL_D * BILL_LEN
        mb.add(nh.tube([tuple(tip - BILL_D * 0.035 + Vector((0, 0, 0.012))), tuple(tip + BILL_D * 0.008),
                        tuple(tip + Vector((0, 0.006, -0.03)))], [0.02, 0.014, 0.0], sides=8, scale_xy=(0.8, 1.0)),
               (0.32, 0.30, 0.27), alpha=nh.HORN_ALPHA)
        # folded wings lying along the flanks from the shoulder to over the tail
        for sx in (-1, 1):
            top = C + Vector((sx * bw * 0.82, -bl * 0.45, bh * 0.45))
            end = C + Vector((sx * bw * 0.55, bl * 1.05, -bh * 0.55))
            pts = [top.lerp(end, k / 6) + Vector((sx * 0.025 * math.sin(math.pi * k / 6), 0, 0)) for k in range(7)]
            mb.add(nh.tube([tuple(q) for q in pts], [0.07, 0.10, 0.10, 0.09, 0.07, 0.04, 0.0], sides=14,
                           scale_xy=(0.28, 1.0)),
                   lambda co, n, a=top, b=end: nh.lerp(SLATE, SLATE_DARK, nh.smoothstep(0.4, 0.9, (Vector(co) - a).length / (b - a).length)))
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
    b.add(flight_head(), SLATE)
    b.add(kit.tail_tube(0.2, 0.12, 0.05, 0.07, thickness=0.02), SLATE_DARK)


def flight_head():
    """The same lofted head as the standing bird, at FH (no ball head)."""
    return qk.loft([(tuple(FH + Vector((0, dy, dz))), w, u, d) for dy, dz, w, u, d in SPEC.head_stations],
                   sides=28, sub=4)


def flight_details(mb):
    def bill_col(co, n):
        if bill_u(co, FH) > 0.92:
            return (0.30, 0.28, 0.25)
        return nh.lerp(HORN, HORN_GREY, nh.smoothstep(0.05, 0.35, noise.noise(Vector(co) * 40)))
    mb.add(shoe_bill(FH + BILL_BASE), bill_col, alpha=nh.HORN_ALPHA)
    ref = flight_head()
    qk.fix_eyes(mb, ref, (0.4, FH.y - 0.42 * HEAD_R, FH.z + 0.38 * HEAD_R), 0.014, SLATE, EYE)
    ref.free()
    for sx in (-1, 1):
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
