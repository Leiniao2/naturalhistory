"""
Procedural rainbow lorikeet (Trichoglossus moluccanus), for map colonies.

A slim, fast parrot about 28 cm long, half of it the pointed, graduated tail. A violet-blue head
with fine paler shaft streaks, a yellow-green collar on the nape, a breast of orange-red feathers
grading to yellow at the sides with narrow dark blue-black edges, a deep violet-blue belly, green
and yellow thighs and vent, and bright grass-green back, wings and tail. Coral-red bill, red-orange
eye, grey feet. In flight the underwing shows red-orange coverts and a broad yellow bar across
the blackish flight feathers.

The resting model (species.json "model") sits on its perch leaning forward, the breast and belly
to the front; --flight is the flight model (RainbowLorikeetFlight, "flightModel"), wings spread.

Usage:
  blender --background --python tools/blender/trichoglossus_moluccanus.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/RainbowLorikeet.fbx (RainbowLorikeetFlight.fbx)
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

NAME = "RainbowLorikeet"
BLUE = (0.16, 0.20, 0.70)          # violet-blue head
BLUE_STREAK = (0.38, 0.45, 0.90)
BELLY = (0.10, 0.10, 0.48)         # deep violet-blue belly
COLLAR = (0.55, 0.80, 0.08)        # yellow-green nape collar
ORANGE = (0.98, 0.40, 0.04)
RED_ORANGE = (0.92, 0.18, 0.04)
YELLOW = (1.00, 0.80, 0.08)
BAR = (0.10, 0.08, 0.30)           # dark edges of the breast feathers
GREEN = (0.14, 0.58, 0.10)
GREEN_DARK = (0.06, 0.38, 0.08)
YELLOW_GREEN = (0.60, 0.78, 0.12)
BILL = (0.92, 0.20, 0.07)
FEET = (0.42, 0.42, 0.44)
BLACK = (0.06, 0.06, 0.07)


def head_paint(hc, r):
    """Violet-blue head with paler streaks, green-yellow collar where it meets the nape."""
    def fn(co_, n):
        d = Vector(co_) - hc
        col = nh.lerp(BLUE, BLUE_STREAK, 0.6 * nh.smoothstep(0.5, 0.95, math.sin(d.y * 300 + d.x * 80)))
        col = nh.lerp(col, (0.10, 0.12, 0.45), 0.3 * nh.smoothstep(0.3, -0.6, n.z))
        return col
    return fn


# ---------------------------------------------------------------- perched (resting model)

C = Vector((0.0, 0.0, 0.115))
TILT = math.radians(32)
PH = Vector((0.0, -0.055, 0.215))


def perched_body(co_, n):
    p = Vector(co_)
    rel = p - C
    front = -n.y * 0.85 - n.z * 0.3
    # head colour runs down onto the throat; the nape collar behind and below the head
    dh = (p - PH).length
    if dh < 0.05 or (rel.z > 0.06 and front > 0.2):
        col = head_paint(PH, 0.04)(co_, n)
    else:
        col = GREEN
    collar = nh.smoothstep(0.03, 0.06, rel.z) * nh.smoothstep(-0.1, 0.4, n.y + n.z * 0.3) * (1 - nh.smoothstep(0.075, 0.095, rel.z))
    col = nh.lerp(col, COLLAR, collar)
    # breast: orange-red centre, yellow at the sides, dark-edged feathers; violet belly below
    breast = nh.smoothstep(0.0, 0.35, front) * nh.smoothstep(0.075, 0.055, rel.z) * nh.smoothstep(-0.02, 0.0, rel.z)
    if breast > 0:
        side = nh.smoothstep(0.015, 0.045, abs(rel.x))
        b = nh.lerp(nh.lerp(RED_ORANGE, ORANGE, nh.smoothstep(0.0, 0.05, rel.z)), YELLOW, side)
        # narrow dark edges to the breast feathers, in rows curving round the breast
        if math.sin(rel.z * 380 - (rel.x * 30) ** 2 * 40) > 0.8:
            b = nh.lerp(b, BAR, 0.45)
        col = nh.lerp(col, b, breast)
    belly = nh.smoothstep(0.0, 0.35, front) * nh.smoothstep(0.005, -0.015, rel.z) * nh.smoothstep(-0.08, -0.05, rel.z)
    col = nh.lerp(col, BELLY, belly)
    # green-and-yellow thighs and vent
    vent = nh.smoothstep(-0.05, -0.075, rel.z) * nh.smoothstep(-0.2, 0.2, front)
    if vent > 0:
        col = nh.lerp(col, nh.lerp(GREEN, YELLOW_GREEN, 0.5 + 0.5 * math.sin(rel.z * 300)), vent)
    return nh.lerp(col, GREEN_DARK, 0.25 * max(0.0, noise.noise(p * 60)) * (1 - breast))


def perched_wing(pos):
    def fn(co_, n):
        t = pos(co_)
        col = nh.lerp(GREEN, GREEN_DARK, nh.smoothstep(0.5, 0.95, t) * 0.7)
        # feather rows
        if math.sin(t * 40) > 0.85:
            col = nh.lerp(col, GREEN_DARK, 0.4)
        return col
    return fn


def build():
    b = nh.MeshBuilder()
    bodyb = nh.ellipsoid((0, 0, 0), (0.05, 0.052, 0.085), subdivisions=4, rotation=Matrix.Rotation(TILT, 3, "X"))
    nh.transform(bodyb, Matrix.Translation(C))
    b.add(bodyb, perched_body)
    b.add(nh.ellipsoid(tuple(C + Vector((0, -0.035, 0.07))), (0.04, 0.042, 0.045), subdivisions=3), perched_body)  # neck
    b.add(nh.ellipsoid(tuple(PH), (0.038, 0.044, 0.038), subdivisions=4), head_paint(PH, 0.04))
    fused = b.fuse(voxel=0.0045, smooth=4, smooth_factor=0.5, max_tris=5500)
    mb = nh.MeshBuilder()
    mb.add(fused, perched_body)
    for sx in (-1, 1):
        bm, pts = co.folded_wing(sx, C + Vector((sx * 0.043, -0.005, 0.055)), C + Vector((sx * 0.022, 0.095, -0.1)),
                                 0.034, thick=0.3, bulge=0.006)
        mb.add(bm, perched_wing(co.along(pts)))
    # long pointed graduated tail: green above, yellow-olive below
    tb, tpts = co.hanging_tail(C + Vector((0, 0.05, -0.055)), (0, 1, -0.42), 0.22, 0.03, 0.005, thick=0.008)
    tpos = co.along(tpts)
    mb.add(tb, lambda c_, n: nh.lerp(GREEN, GREEN_DARK, 0.3 * tpos(c_)) if n.z > -0.2
           else nh.lerp(YELLOW_GREEN, (0.75, 0.65, 0.15), tpos(c_)))
    # coral-red hooked bill
    bm, _ = kit.hooked_bill(PH + Vector((0, -0.036, -0.004)), 0.03, 0.03, 0.02, hook=1.0)
    mb.add(bm, BILL, alpha=nh.HORN_ALPHA)
    for sx in (-1, 1):
        kit.bird_eye(mb, PH + Vector((sx * 0.031, -0.02, 0.008)), (sx * 0.9, -0.3, 0.15), 0.0085, BLUE,
                     iris=(0.95, 0.30, 0.05))
    co.perch_feet(mb, (0, 0.0, 0.0), FEET, spread=0.02, r=0.006, toe=0.024, top=0.055)
    obj = mb.to_object(NAME, roughness=0.45)
    nh.ground_to_zero(obj)
    return obj


# ---------------------------------------------------------------- flight model

H = Vector((0.0, -0.13, 0.025))


def flight_body(co_, n):
    p = Vector(co_)
    y = p.y
    under = nh.smoothstep(0.2, -0.4, n.z)
    col = GREEN
    # the blue head colour reaches back over the nape to the collar
    if (p - H).length < 0.05:
        col = head_paint(H, 0.035)(co_, n)
    col = nh.lerp(col, COLLAR, nh.smoothstep(-0.115, -0.1, y) * nh.smoothstep(-0.075, -0.09, y) * (1 - under))
    # underside: orange breast, violet belly, green-yellow vent
    ub = nh.lerp(nh.lerp(RED_ORANGE, YELLOW, nh.smoothstep(0.02, 0.045, abs(p.x))), BELLY, nh.smoothstep(-0.04, -0.02, y))
    ub = nh.lerp(ub, YELLOW_GREEN, nh.smoothstep(0.03, 0.06, y))
    if -0.1 < y < -0.04 and math.sin(y * 420) > 0.75:
        ub = nh.lerp(ub, BAR, 0.5)
    if y > -0.105:
        col = nh.lerp(col, ub, under)
    return col


def flight_wing(t, c, top):
    if top:
        col = nh.lerp(GREEN, GREEN_DARK, nh.smoothstep(0.55, 0.95, max(t, c)) * 0.7)
        return nh.lerp(col, BLACK, co.feather_edge(t, c, n=8, depth=0.12) * nh.smoothstep(0.4, 0.8, t) * 0.6)
    # underwing: red-orange coverts, a broad yellow bar across the flight feathers, blackish tips
    col = RED_ORANGE if c < 0.38 - 0.2 * t else BLACK
    if 0.45 - 0.2 * t < c < 0.68 - 0.15 * t and t < 0.85:
        col = YELLOW
    return col


def flight_parts(b):
    ys = [-0.1, -0.07, -0.02, 0.03, 0.07, 0.09]
    rs = [0.034, 0.045, 0.048, 0.043, 0.032, 0.022]
    zs = [0.012, 0.005, 0.0, 0.0, 0.003, 0.006]
    b.add(nh.tube([(0, y, z) for y, z in zip(ys, zs)], rs, sides=18, scale_xy=(1.0, 0.92)), flight_body)
    b.add(nh.ellipsoid(tuple(H), (0.034, 0.04, 0.034), subdivisions=4), flight_body)
    # pointed graduated tail, as long as the body
    tail = nh.tube([(0, 0.08, 0.004), (0, 0.15, 0.002), (0, 0.22, 0.0), (0, 0.27, -0.002)],
                   [0.026, 0.024, 0.014, 0.0], sides=12, scale_xy=(1.0, 0.25))
    b.add(tail, lambda c_, n: GREEN if n.z > -0.2 else YELLOW_GREEN)


def flight_details(mb):
    bm, _ = kit.hooked_bill(H + Vector((0, -0.033, -0.004)), 0.027, 0.027, 0.018, hook=1.0)
    mb.add(bm, BILL, alpha=nh.HORN_ALPHA)
    for sx in (-1, 1):
        kit.bird_eye(mb, H + Vector((sx * 0.028, -0.018, 0.008)), (sx * 0.9, -0.3, 0.15), 0.0075, BLUE,
                     iris=(0.95, 0.30, 0.05))
    kit.feet(mb, (0, 0.04, -0.035), FEET, r=0.006, length=0.03, spread=0.014)


WING = dict(
    leading=((0.0, -0.06), (0.4, -0.075), (0.75, -0.04), (1.0, 0.06)),
    chord=((0.0, 0.13), (0.4, 0.125), (0.75, 0.09), (1.0, 0.015)),
    dihedral=((0.0, 0.0), (0.45, 0.015), (1.0, 0.01)),
    thickness=((0.0, 0.03), (0.45, 0.016), (1.0, 0.004)),
    stations=18,
)


def build_flight():
    return kit.flier(NAME + "Flight", flight_parts, flight_wing, 0.24, WING, flight_details, voxel=0.004,
                     max_tris=5000, root_x=0.035)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, NAME + "Flight", views=((35, 30), (0, 75), (180, -40)))
    else:
        nh.run(build, NAME, ground=(0.30, 0.42, 0.22), views=((35, 20), (-90, 6), (-20, 55)))
