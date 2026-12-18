"""
Procedural secretarybird (Sagittarius serpentarius) striding through the grass.

A bird of prey on stilts, about 1.3 m tall, that hunts on foot across the African savanna,
walking 20-30 km a day and killing snakes, lizards and rodents with lightning stamps of its
feet (a kick lands in about 15 milliseconds with five times the bird's weight behind it).
Pale blue-grey body, black flight feathers on the folded wings, black feathered "shorts" on the
thighs, very long bare pinkish-grey legs with short toes; a crest of long black-tipped quill
feathers on the nape (said to look like quill pens tucked behind a clerk's ear), bare orange
face skin, a short, hooked, blue-grey raptor bill, and two very long central tail feathers.

Usage:
  blender --background --python tools/blender/sagittarius_serpentarius.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/Secretarybird.fbx (pivot on the ground, faces -Y)
--flight: SecretarybirdFlight.fbx, in flight: broad fingered wings with black flight feathers,
the long legs trailing far behind the tail, pivot at the body centre.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_birds_raptors_kit as kit  # noqa: E402
import nh_flight  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_bigbird as bb  # noqa: E402
import nh_b2_quaternary_kit as qk  # noqa: E402

GREY = (0.66, 0.68, 0.70)
GREY_DARK = (0.48, 0.50, 0.53)
PALE = (0.84, 0.84, 0.82)
BLACK = (0.05, 0.05, 0.055)
ORANGE = (0.95, 0.30, 0.04)
BILL = (0.45, 0.47, 0.55)
LEGS = (0.80, 0.62, 0.55)

SPEC = bb.Spec(
    name="Secretarybird",
    hip=0.95, body=(0.15, 0.30, 0.16), body_tilt=8.0, leg_r=0.024,
    neck=((0, -0.24, 0.14), (0, -0.30, 0.30), (0, -0.30, 0.44)), neck_r=(0.08, 0.055, 0.048),
    head_r=0.062, beak_len=0.075, beak_h=0.055, hook=1.0,
    wing=0.40, tail=0.30,
    feather=GREY, dark=GREY_DARK, pale=PALE, head_col=None, beak_col=BILL, leg_col=LEGS,
    stride=0.30, voxel=0.012, max_tris=11000, eye_col=(0.45, 0.25, 0.10),
    # eagle-like head lofted from the bill base to the nape: flat crown, the forehead running
    # into the culmen, no ball head; a short keeled hooked bill
    head_stations=(
        (-0.056, -0.006, 0.020, 0.022, 0.020),
        (-0.036, -0.002, 0.034, 0.036, 0.032),
        (-0.010, 0.003, 0.044, 0.046, 0.042),
        (0.020, 0.000, 0.048, 0.047, 0.048),
        (0.048, -0.012, 0.046, 0.042, 0.050),
    ),
    eye_at=(-0.32, 0.2),
    bill_fn=lambda base, s: qk.bill(base + Vector((0, 0.012, 0.006)), 0.08, 0.042, 0.03, hook=0.7,
                                    ridge=0.35, keel=0.25, taper=0.65),
)


def build():
    s = SPEC
    obj = bb.build(s)
    C, hc, ax = kit.walker_frame(obj, s)
    bw, bl, bh = s.body
    knee_z = s.hip * 0.72

    def paint(co, n, c):
        if c == tuple(LEGS) or abs(c[0] - LEGS[0]) < 0.02 and abs(c[1] - LEGS[1]) < 0.02:
            return None
        p = Vector(co)
        # black "shorts" over the thighs
        if knee_z - 0.02 < p.z < C.z - bh * 0.35 and abs(p.x) > bw * 0.25 and abs(p.y - C.y) < bl * 0.5:
            return BLACK
        # black flight feathers: the rear half of the folded wings and the tail end
        if abs(p.x) > bw * 0.6 and p.y > C.y + bl * 0.1 and p.z > C.z - bh * 0.6:
            return BLACK
        if p.y > C.y + bl * 0.9:
            return nh.lerp(GREY_DARK, BLACK, nh.smoothstep(C.y + bl * 0.9, C.y + bl * 1.3, p.y))
        # bare orange face around and in front of the eye
        d = p - hc
        # bare orange face skin from the bill base round the eye to just behind it
        face = (-s.head_r * 0.85 < d.y < s.head_r * 0.3 and -s.head_r * 0.45 < d.z - 0.25 * d.y < s.head_r * 0.45
                and abs(p.x) > s.head_r * 0.2)
        if face:
            return ORANGE
        if abs(c[0] - BILL[0]) < 0.03 and abs(c[2] - BILL[2]) < 0.03:
            # yellow cere at the base of the grey bill
            return (0.95, 0.80, 0.25) if d.y > -s.head_r * 1.2 else None
        return None
    kit.repaint(obj, paint)

    def parts(mb):
        # feathered black thighs from the body down to the bare legs (the base walker's drumsticks
        # are too short for legs this long)
        dz = C.z - (s.hip + bh * 0.35)
        for sx in (-1, 1):
            hipj = C + Vector((sx * bw * 0.55, 0.02, -bh * 0.3))
            knee = Vector((sx * bw * 0.6, hipj.y - s.hip * 0.18, s.hip * 0.72 + dz))
            mb.add(nh.tube([tuple(hipj + Vector((0, 0, 0.03))), tuple(hipj.lerp(knee, 0.5)), tuple(knee)],
                           [0.055, 0.045, 0.026], sides=10), BLACK)
        # the quill crest: long black-tipped feathers hanging back from the nape, some raised
        for k in range(7):
            sx = (k - 3) / 3.0
            base = hc + Vector((sx * s.head_r * 0.6, s.head_r * 0.55, s.head_r * 0.35))
            lift = 0.08 + 0.06 * math.cos(sx * 1.3) + 0.025 * (k % 2)
            tip = base + Vector((sx * 0.10, 0.16 + 0.025 * (k % 3), lift))
            mid = base.lerp(tip, 0.5) + Vector((0, 0, 0.015))
            # spatulate quills: a slender shaft widening to a black paddle at the tip
            sh = [base.lerp(tip, f) + Vector((0, 0, 0.015 * math.sin(math.pi * f))) for f in (0.0, 0.35, 0.6, 0.85, 1.0)]
            mb.add(nh.tube([tuple(q) for q in sh], [0.007, 0.006, 0.013, 0.013, 0.0], sides=6, scale_xy=(1.0, 0.35)),
                   nh.horn_gradient(base, tip, GREY_DARK, BLACK, start=0.15))
        # the two long central tail feathers
        root = C - ax * bl * 0.9
        for sx in (-1, 1):
            a = root + Vector((sx * 0.012, 0, -0.02))
            b = a - ax * 0.55 + Vector((sx * 0.015, 0, -0.18))
            mb.add(nh.tube([tuple(a), tuple(a.lerp(b, 0.5) + Vector((0, 0, -0.03))), tuple(b)], [0.02, 0.018, 0.0],
                           sides=6, scale_xy=(1.0, 0.25)), nh.horn_gradient(a, b, GREY_DARK, BLACK, start=0.5))
    return kit.add_parts(obj, parts)


# ---------------------------------------------------------------- flight model

FH = Vector((0.0, -0.37, 0.03))
FWING = dict(
    leading=((0.0, -0.12), (0.45, -0.15), (0.8, -0.12), (1.0, -0.08)),
    chord=((0.0, 0.30), (0.45, 0.30), (0.8, 0.25), (1.0, 0.18)),
    dihedral=((0.0, 0.0), (0.45, 0.02), (1.0, 0.03)),
    thickness=((0.0, 0.045), (0.45, 0.025), (1.0, 0.008)),
    stations=18,
)
FHALF = 0.75


def flight_wing_color(t, c, top):
    if c > 0.5 or t > 0.7:      # black primaries and secondaries
        return BLACK
    return GREY if top else PALE


def flight_body(b):
    ys = [-0.33, -0.25, -0.10, 0.05, 0.16, 0.22]
    rs = [0.04, 0.09, 0.11, 0.10, 0.07, 0.04]
    b.add(nh.tube([(0, y, 0) for y in ys], rs, sides=18, scale_xy=(1.0, 0.85)), GREY)
    b.add(flight_head(), lambda co, n: ORANGE if -0.42 < co[1] < FH.y + 0.005 and abs(co[0]) > 0.018
          and abs(co[2] - FH.z - 0.008) < 0.022 else GREY)
    b.add(kit.tail_tube(0.18, 0.22, 0.04, 0.07, thickness=0.018),
          lambda co, n: nh.lerp(GREY_DARK, BLACK, nh.smoothstep(0.3, 0.4, co[1])))
    for sx in (-1, 1):   # black thighs
        b.add(nh.ellipsoid((sx * 0.05, 0.08, -0.07), (0.04, 0.08, 0.04), subdivisions=3), BLACK)


def flight_head():
    """Head and neck as one loft from the bill base back into the body (no ball head)."""
    st = [(-0.425, 0.028, 0.020, 0.022, 0.020), (-0.405, 0.032, 0.034, 0.036, 0.032),
          (-0.380, 0.036, 0.044, 0.046, 0.042), (-0.350, 0.032, 0.048, 0.046, 0.048),
          (-0.320, 0.020, 0.050, 0.045, 0.055), (-0.280, 0.010, 0.065, 0.060, 0.070),
          (-0.240, 0.000, 0.090, 0.080, 0.085)]
    return qk.loft([((0, y, z), w, u, d) for y, z, w, u, d in st], sides=26, sub=4)


def flight_details(mb):
    mb.add(qk.bill((0, -0.408, 0.03), 0.072, 0.04, 0.03, hook=0.7, ridge=0.35, keel=0.25, taper=0.65),
           lambda co, n: (0.95, 0.80, 0.25) if co[1] > -0.43 else BILL, alpha=nh.HORN_ALPHA)
    ref = flight_head()
    qk.fix_eyes(mb, ref, (0.3, -0.386, 0.044), 0.011, ORANGE, (0.45, 0.25, 0.10))
    ref.free()
    for sx in (-1, 1):
        # the long legs trailing straight back beyond the tail
        a = Vector((sx * 0.04, 0.12, -0.08))
        k = a + Vector((sx * 0.005, 0.30, -0.01))
        f = k + Vector((0, 0.28, 0.0))
        mb.add(nh.tube([tuple(a), tuple(k), tuple(f)], [0.016, 0.013, 0.011], sides=8), LEGS)
        for dx in (-0.015, 0.0, 0.015):
            mb.add(nh.tube([tuple(f), tuple(f + Vector((sx * dx, 0.05, -0.01)))], [0.008, 0.0], sides=5), LEGS)
        # the crest quills streaming back
        for j in range(3):
            base = FH + Vector((sx * 0.012 * (j + 1), 0.035, 0.03))
            tip = base + Vector((sx * 0.03 * (j + 1), 0.12, 0.03 + 0.012 * j))
            mb.add(nh.tube([tuple(base), tuple(tip)], [0.009, 0.0], sides=6, scale_xy=(1.0, 0.4)),
                   nh.horn_gradient(base, tip, GREY_DARK, BLACK, start=0.4))
    # long central tail feathers
    for sx in (-1, 1):
        a = Vector((sx * 0.012, 0.36, 0.0))
        mb.add(nh.tube([tuple(a), tuple(a + Vector((sx * 0.01, 0.30, -0.01)))], [0.02, 0.0], sides=6,
                       scale_xy=(1.0, 0.25)), BLACK)
    le = nh_flight.interp(FWING["leading"], 1.0)
    te = le + nh_flight.interp(FWING["chord"], 1.0)
    for side in (-1, 1):
        kit.fingers(mb, side, FHALF, le - 0.02, te + 0.02, nh_flight.interp(FWING["dihedral"], 1.0), 6, 0.15,
                    lambda s_: BLACK, width=0.026, spread=40)


def build_flight():
    return kit.flier("SecretarybirdFlight", flight_body, flight_wing_color, FHALF, FWING, flight_details,
                     voxel=0.008, max_tris=6000, root_x=0.07)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, "SecretarybirdFlight", views=((30, 35), (0, 75), (-90, 5)))
    else:
        nh.run(build, SPEC.name, ground=(0.45, 0.42, 0.30), views=((35, 15), (-90, 5), (0, 5)))
