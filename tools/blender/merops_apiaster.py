"""
Procedural European bee-eater (Merops apiaster), for map colonies.

A slim bird about 28 cm long with a long, slightly down-curved black bill, pointed wings and a
long tail whose two central feathers stick out 2-3 cm past the rest. Chestnut crown, nape and
mantle, golden-yellow scapulars making a pale "V" on the back, a black mask through the red eye,
a white then turquoise forehead, a bright yellow throat edged below by a thin black necklace,
turquoise-blue breast and belly, a green-blue tail. The folded wing shows a chestnut panel over
green-blue flight feathers with dark tips; in flight the upper wing has a big chestnut inner
panel and a black trailing edge, and the underwing is orange-buff edged black.

The resting model (species.json "model") sits on its perch; --flight is the flight model
(EuropeanBeeEaterFlight, "flightModel"), wings spread.

Usage:
  blender --background --python tools/blender/merops_apiaster.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/EuropeanBeeEater.fbx (EuropeanBeeEaterFlight.fbx)
Faces -Y; resting: pivot on the ground under the feet; flight: pivot at the body centre.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402

import nh_birds_raptors_kit as kit  # noqa: E402
import nh_co_birds_kit as co  # noqa: E402
import nh_model as nh  # noqa: E402

NAME = "EuropeanBeeEater"
CHESTNUT = (0.55, 0.19, 0.05)
GOLD = (0.95, 0.74, 0.22)         # scapulars
YELLOW = (1.00, 0.84, 0.10)       # throat
TURQ = (0.10, 0.62, 0.66)         # breast and belly
TURQ_PALE = (0.30, 0.75, 0.72)
GREEN_BLUE = (0.12, 0.52, 0.46)   # wings and tail
BLUE_GREEN = (0.10, 0.45, 0.62)
WHITE = (0.94, 0.94, 0.88)
BLACK = (0.04, 0.04, 0.05)
UNDERWING = (0.90, 0.60, 0.28)
BILL = (0.05, 0.05, 0.05)
FEET = (0.35, 0.28, 0.25)


def head_color(hc, r, fwd=Vector((0, -1, 0))):
    """Chestnut crown and nape, white then turquoise forehead, black mask, yellow throat with a
    black necklace below it. hc: head centre; r: head radius."""
    def fn(co_, n):
        d = Vector(co_) - hc
        f = -d.y / r          # forward
        u = d.z / r           # up
        side = abs(d.x) / r
        col = CHESTNUT
        # forehead: white at the bill base, turquoise above, both in front of the crown
        if f > 0.7 and u > 0.0:
            col = WHITE if (f > 1.05 and u < 0.25) else TURQ_PALE
        # yellow throat below the mask, its lower edge a thin black necklace
        if u < -0.2 and f > -0.6:
            col = BLACK if (u < -0.78 and f < 0.45) else YELLOW
        # the black mask from the bill through the eye to the ear coverts
        if -0.28 < u < 0.22 and side > 0.45 and f > -0.7:
            col = BLACK
        return col
    return fn


# ---------------------------------------------------------------- perched (resting model)

C = Vector((0.0, 0.0, 0.105))
TILT = math.radians(35)
PH = Vector((0.0, -0.05, 0.205))
HR = 0.036


def perched_body(co_, n):
    p = Vector(co_)
    rel = p - C
    if (p - PH).length < HR * 1.25:
        return head_color(PH, HR)(co_, n)
    front = -n.y * 0.85 - n.z * 0.35
    col = CHESTNUT
    # golden scapulars: a pale band down each side of the back, below the chestnut mantle
    scap = nh.smoothstep(0.2, 0.55, n.y + n.z * 0.2) * nh.smoothstep(0.012, 0.03, abs(rel.x)) * nh.smoothstep(0.06, 0.03, rel.z)
    col = nh.lerp(col, GOLD, scap)
    # yellow throat continuing below the head, then the black necklace, then turquoise
    if front > 0.1:
        z = rel.z
        if z > 0.07:
            col = YELLOW
        elif z > 0.06:
            col = BLACK
        else:
            col = nh.lerp(TURQ, TURQ_PALE, 0.25 * max(0.0, noise.noise(p * 50)))
    elif front > -0.15 and rel.z < 0.06:
        col = nh.lerp(col, TURQ, nh.smoothstep(-0.15, 0.1, front))
    return col


def perched_wing(pos):
    def fn(co_, n):
        t = pos(co_)
        # chestnut coverts at the shoulder, a golden-green bar, then green-blue flight feathers
        # darkening to black tips
        nn = Vector(n)
        # golden scapulars lying over the top edge of the wing
        if 0.08 < t < 0.5 and nn.y * 0.8 + nn.z * 0.6 > 0.55:
            return GOLD
        if t < 0.14:
            return GREEN_BLUE            # teal lesser coverts at the shoulder
        if t < 0.45:
            return CHESTNUT
        return nh.lerp(GREEN_BLUE, BLACK, nh.smoothstep(0.78, 0.96, t))
    return fn


def build():
    b = nh.MeshBuilder()
    bodyb = nh.ellipsoid((0, 0, 0), (0.045, 0.048, 0.08), subdivisions=4, rotation=Matrix.Rotation(TILT, 3, "X"))
    nh.transform(bodyb, Matrix.Translation(C))
    b.add(bodyb, perched_body)
    b.add(nh.ellipsoid(tuple(C + Vector((0, -0.03, 0.068))), (0.036, 0.038, 0.042), subdivisions=3), perched_body)
    b.add(nh.ellipsoid(tuple(PH), (HR * 0.95, HR * 1.15, HR), subdivisions=4), perched_body)
    fused = b.fuse(voxel=0.0042, smooth=4, smooth_factor=0.5, max_tris=5500)
    mb = nh.MeshBuilder()
    mb.add(fused, perched_body)
    for sx in (-1, 1):
        bm, pts = co.folded_wing(sx, C + Vector((sx * 0.04, -0.008, 0.05)), C + Vector((sx * 0.02, 0.1, -0.095)),
                                 0.036, thick=0.3, bulge=0.007)
        mb.add(bm, perched_wing(co.along(pts)))
    # the tail, angled down behind the perch, with the two central feathers projecting
    root = C + Vector((0, 0.055, -0.05))
    tb, tpts = co.hanging_tail(root, (0, 1, -0.62), 0.12, 0.018, 0.02, thick=0.007)
    tpos = co.along(tpts)
    mb.add(tb, lambda c_, n: nh.lerp(GREEN_BLUE, (0.25, 0.30, 0.28), nh.smoothstep(0.75, 1.0, tpos(c_)) * 0.6))
    d = Vector((0, 1, -0.62)).normalized()
    for sx in (-1, 1):
        a = root + d * 0.11 + Vector((sx * 0.003, 0, 0.002))
        mb.add(co.ribbon([a, a + d * 0.025, a + d * 0.045], [0.006, 0.005, 0.0], up=(0, d.z * -1, d.y), thick=0.004),
               (0.20, 0.32, 0.30))
    # the long, slightly down-curved black bill
    bm, _ = kit.straight_bill(PH + Vector((0, -0.036, -0.004)), 0.062, 0.009, 0.0015, curve=0.18, scale_xy=(0.8, 1.0))
    mb.add(bm, BILL, alpha=nh.HORN_ALPHA)
    for sx in (-1, 1):
        kit.bird_eye(mb, PH + Vector((sx * 0.029, -0.015, 0.006)), (sx * 0.9, -0.3, 0.15), 0.0072, BLACK,
                     iris=(0.80, 0.08, 0.06))
    co.perch_feet(mb, (0, 0.0, 0.0), FEET, spread=0.017, r=0.005, toe=0.02, top=0.05)
    obj = mb.to_object(NAME, roughness=0.45)
    nh.ground_to_zero(obj)
    return obj


# ---------------------------------------------------------------- flight model

H = Vector((0.0, -0.12, 0.02))


def flight_body(co_, n):
    p = Vector(co_)
    if (p - H).length < 0.042:
        return head_color(H, 0.034)(co_, n)
    under = nh.smoothstep(0.25, -0.35, n.z)
    col = CHESTNUT
    # golden scapulars and a paler golden-olive rump
    col = nh.lerp(col, GOLD, nh.smoothstep(-0.04, -0.01, p.y) * nh.smoothstep(0.01, 0.03, abs(p.x)))
    col = nh.lerp(col, nh.lerp(GOLD, GREEN_BLUE, 0.45), nh.smoothstep(0.03, 0.06, p.y))
    # underside: yellow throat, black necklace, turquoise below
    ub = YELLOW if p.y < -0.095 else (BLACK if p.y < -0.087 else TURQ)
    return nh.lerp(col, ub, under)


def flight_wing(t, c, top):
    if not top:
        col = nh.lerp(UNDERWING, (0.80, 0.50, 0.25), nh.smoothstep(0.3, 0.7, c))
        return nh.lerp(col, BLACK, co.feather_edge(t, c, n=9, depth=0.16))
    # upper wing: blue-green outer wing and leading edge, a big chestnut inner panel, black
    # trailing edge
    col = nh.lerp(BLUE_GREEN, GREEN_BLUE, nh.smoothstep(0.3, 0.6, c))
    inner = (1 - nh.smoothstep(0.5, 0.62, t)) * nh.smoothstep(0.18, 0.28, c)
    col = nh.lerp(col, CHESTNUT, inner)
    return nh.lerp(col, BLACK, co.feather_edge(t, c, n=9, depth=0.16 + 0.1 * t))


def flight_parts(b):
    ys = [-0.095, -0.065, -0.02, 0.03, 0.065, 0.085]
    rs = [0.03, 0.04, 0.043, 0.038, 0.028, 0.018]
    zs = [0.01, 0.004, 0.0, 0.0, 0.003, 0.005]
    b.add(nh.tube([(0, y, z) for y, z in zip(ys, zs)], rs, sides=18, scale_xy=(1.0, 0.9)), flight_body)
    b.add(nh.ellipsoid(tuple(H), (0.031, 0.038, 0.032), subdivisions=4), flight_body)
    b.add(kit.tail_tube(0.075, 0.14, 0.02, 0.026, thickness=0.008),
          lambda c_, n: nh.lerp(GREEN_BLUE, BLACK, nh.smoothstep(0.19, 0.215, c_[1]) * 0.5))


def flight_details(mb):
    bm, _ = kit.straight_bill(H + Vector((0, -0.034, -0.004)), 0.058, 0.0085, 0.0015, curve=0.15, scale_xy=(0.8, 1.0))
    mb.add(bm, BILL, alpha=nh.HORN_ALPHA)
    for sx in (-1, 1):
        kit.bird_eye(mb, H + Vector((sx * 0.026, -0.014, 0.006)), (sx * 0.9, -0.3, 0.15), 0.0065, BLACK,
                     iris=(0.80, 0.08, 0.06))
        # the two projecting central tail feathers
    mb.add(co.ribbon([(0, 0.2, 0.0), (0, 0.23, 0.0), (0, 0.255, 0.0)], [0.007, 0.006, 0.0], thick=0.004), (0.20, 0.32, 0.30))
    kit.feet(mb, (0, 0.035, -0.032), FEET, r=0.005, length=0.028, spread=0.012)


WING = dict(   # long, pointed, swept wings
    leading=((0.0, -0.06), (0.35, -0.07), (0.7, -0.03), (1.0, 0.09)),
    chord=((0.0, 0.12), (0.35, 0.115), (0.7, 0.08), (1.0, 0.012)),
    dihedral=((0.0, 0.0), (0.45, 0.012), (1.0, 0.0)),
    thickness=((0.0, 0.028), (0.45, 0.014), (1.0, 0.004)),
    stations=20,
)


def build_flight():
    return kit.flier(NAME + "Flight", flight_parts, flight_wing, 0.25, WING, flight_details, voxel=0.004,
                     max_tris=5000, root_x=0.032)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, NAME + "Flight", views=((35, 30), (0, 75), (180, -40)))
    else:
        nh.run(build, NAME, ground=(0.50, 0.42, 0.30), views=((35, 20), (-90, 6), (-20, 55)))
