"""
Procedural resplendent quetzal (Pharomachrus mocinno), a male in flight, for map colonies.

A trogon about 38 cm long with, in the breeding male, two (and a pair of shorter) upper tail
coverts grown into streamers up to 65 cm long that ripple behind him in flight. Iridescent
emerald plumage that shifts from golden to blue-green with the light on the head, the rounded
bristly crest, the breast, the back and the long drooping wing coverts; a crimson lower breast,
belly and vent; a short tail white from below; blackish flight feathers and a dark underwing;
a small yellow bill half hidden by the crest feathers and a big dark eye.

The resting model (what the map mostly shows, species.json "model") sits upright as on a low
perch: the crimson belly to the front under the green breast, the drooping green coverts over the
blackish wings, the white underside of the short tail, and the streamers draped behind him to
the ground. --flight: the flight model (ResplendentQuetzalFlight, "flightModel"), wings spread,
the streamers rippling behind.

Usage:
  blender --background --python tools/blender/pharomachrus_mocinno.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/ResplendentQuetzal.fbx (ResplendentQuetzalFlight.fbx)
Faces -Y; resting: pivot on the ground under the feet; flight: pivot at the body centre.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_birds_raptors_kit as kit  # noqa: E402
import nh_co_birds_kit as co  # noqa: E402
import nh_model as nh  # noqa: E402

FEMALE = "--female" in sys.argv    # femaleModel / femaleFlightModel: duller, grey breast, no streamers
NAME = "ResplendentQuetzalFemale" if FEMALE else "ResplendentQuetzal"
GREEN = (0.10, 0.62, 0.22)        # emerald, facing the light
GOLD_GREEN = (0.38, 0.68, 0.10)   # the golden sheen
BLUE_GREEN = (0.03, 0.42, 0.42)   # the blue sheen, turned away
RED = (0.80, 0.03, 0.06)
RED_DEEP = (0.58, 0.02, 0.05)
WHITE = (0.93, 0.93, 0.90)
BLACK = (0.05, 0.05, 0.06)
DARK = (0.12, 0.12, 0.13)
BILL = (0.98, 0.76, 0.12)
GREY = (0.50, 0.50, 0.48)          # the female's breast
BRONZE = (0.30, 0.42, 0.18)        # the female's duller bronze-green head and back
if FEMALE:
    BILL = (0.16, 0.15, 0.14)
    GREEN = (0.16, 0.48, 0.20)
    GOLD_GREEN = BRONZE
    BLUE_GREEN = (0.06, 0.34, 0.30)

H = Vector((0.0, -0.175, 0.035))
HR = (0.048, 0.054, 0.050)


def green(co_, n):
    c = co.shimmer(GREEN, BLUE_GREEN, co_, n, amount=0.7, grain=0.2)
    return nh.lerp(c, GOLD_GREEN, 0.35 * max(0.0, noise.noise(Vector(co_) * 9.0)))


def body_color(co_, n):
    x, y, z = co_
    # crimson from the lower breast back to the vent, on the underside
    red = nh.smoothstep(-0.12, -0.08, y) * nh.smoothstep(0.6, 0.3, n.z)
    if FEMALE:
        grey = nh.smoothstep(0.6, 0.3, n.z) * nh.smoothstep(-0.17, -0.13, y)
        c = nh.lerp(green(co_, n), GREY, grey)
        return nh.lerp(c, RED, nh.smoothstep(0.05, 0.1, y) * nh.smoothstep(0.3, -0.2, n.z))
    if red > 0:
        r = nh.lerp(RED, RED_DEEP, 0.3 * max(0.0, noise.noise(Vector(co_) * 50)))
        return nh.lerp(green(co_, n), r, red)
    return green(co_, n)


def tail_color(co_, n):
    # short tail: green central feathers above, white outer feathers seen from below, dark tips
    if n.z < -0.2:
        return nh.lerp(WHITE, DARK, nh.smoothstep(0.26, 0.29, co_[1]) * 0.6)
    return nh.lerp(green(co_, n), BLACK, nh.smoothstep(0.035, 0.05, abs(co_[0])) * 0.8)


def body(b):
    ys = [-0.15, -0.11, -0.05, 0.02, 0.08, 0.12]
    rs = [0.044, 0.058, 0.064, 0.058, 0.044, 0.028]
    zs = [0.018, 0.008, 0.0, 0.0, 0.004, 0.008]
    b.add(nh.tube([(0, y, z) for y, z in zip(ys, zs)], rs, sides=18, scale_xy=(1.0, 0.92)), body_color)
    b.add(nh.ellipsoid(tuple(H), HR, subdivisions=4), green)
    # the rounded, laterally flattened bristly crest from the forehead over the crown, overhanging
    # the bill base
    b.add(nh.ellipsoid(tuple(H + Vector((0, -0.012, 0.042))), (0.016, 0.062, 0.036), subdivisions=3,
                       deform=lambda u: 1.0 + 0.12 * max(0.0, math.sin(u.y * 30.0))), green)
    b.add(kit.tail_tube(0.11, 0.18, 0.03, 0.045, thickness=0.012), tail_color)


def wing_color(t, c, top):
    if not top:
        return nh.lerp(DARK, BLACK, nh.smoothstep(0.4, 0.8, c))
    # long green coverts drooping over the inner wing, blackish flight feathers beyond
    cov = (1 - nh.smoothstep(0.45 - 0.25 * t, 0.6 - 0.25 * t, c)) * (1 - nh.smoothstep(0.62, 0.78, t))
    col = nh.lerp(BLACK, GREEN, cov)
    # the coverts' scalloped tips, a bluer sheen toward their ends
    return nh.lerp(col, BLUE_GREEN, 0.4 * co.feather_edge(t, min(1.0, c + 0.45), n=7, depth=0.25) * cov)


WING = dict(
    leading=((0.0, -0.07), (0.45, -0.085), (0.8, -0.06), (1.0, 0.0)),
    chord=((0.0, 0.17), (0.45, 0.17), (0.8, 0.13), (1.0, 0.05)),
    dihedral=((0.0, 0.0), (0.45, 0.02), (1.0, 0.015)),
    thickness=((0.0, 0.035), (0.45, 0.02), (1.0, 0.006)),
    stations=18,
    z0=0.028,
)

# streamers: (x at root, length, half-width, sideways wave, droop)
STREAMERS = [(0.008, 0.74, 0.016, 0.04, -0.10), (-0.008, 0.70, 0.016, -0.045, -0.07),
             (0.018, 0.38, 0.014, 0.02, -0.05), (-0.018, 0.36, 0.014, -0.02, -0.04)]


def details(mb):
    # small yellow bill, half hidden by the crest
    bm, _ = kit.straight_bill(H + Vector((0, -0.042, -0.006)), 0.035, 0.016, 0.003, curve=0.25, scale_xy=(1.0, 1.1))
    mb.add(bm, BILL, alpha=nh.HORN_ALPHA)
    for sx in (-1, 1):
        at = H + Vector((sx * 0.042, -0.02, 0.008))
        kit.bird_eye(mb, at, (sx * 0.9, -0.3, 0.15), 0.0105, GREEN, iris=(0.06, 0.04, 0.03))
    kit.feet(mb, (0, 0.05, -0.045), (0.55, 0.45, 0.30), r=0.007, length=0.035, spread=0.016)
    # the streamers: long green upper tail coverts trailing and rippling behind (male only)
    for x0, L, w, wave, droop in ([] if FEMALE else STREAMERS):
        pts = co.curve((x0, 0.10, 0.03), (x0 * 3, 1, 0.02), L, bend=(0, 0, droop), wave=wave, wave_n=2.2, n=22)
        ws = [w * (0.5 + 0.5 * nh.smoothstep(0.0, 0.12, i / 22)) * (1 - nh.smoothstep(0.82, 1.0, i / 22) * 0.9)
              for i in range(23)]
        ws[-1] = 0.0
        pos = co.along(pts)

        def col(c_, n, pos=pos):
            s = pos(c_)
            return nh.lerp(co.shimmer(GREEN, BLUE_GREEN, c_, n, amount=0.6, grain=0.15),
                           BLUE_GREEN, 0.35 * nh.smoothstep(0.5, 1.0, s))
        mb.add(co.ribbon(pts, ws, thick=0.004), col, smooth=True)


def build_flight():
    return kit.flier(NAME.replace("Female", "FlightFemale") if FEMALE else NAME + "Flight", body, wing_color, 0.34, WING, details, voxel=0.0055, max_tris=6000, root_x=0.045)


# ---------------------------------------------------------------- perched (resting model)

C = Vector((0.0, 0.0, 0.135))          # body centre, feet at z = 0
TILT = math.radians(14)               # the upright body leans its top forward a little
PH = Vector((0.0, -0.03, 0.265))       # head centre


def perched_body_color(co_, n):
    rel = Vector(co_) - C
    front = -n.y
    # crimson belly and lower breast facing forward, under a green upper breast
    red = nh.smoothstep(-0.1, 0.25, front) * nh.smoothstep(0.05, -0.0, rel.z - 0.02 * rel.x * 0)
    red *= nh.smoothstep(0.045, 0.015, rel.z)
    if FEMALE:
        # grey breast and belly, red only low on the belly and under the tail
        grey = nh.smoothstep(-0.1, 0.25, front) * nh.smoothstep(0.06, 0.03, rel.z)
        c = nh.lerp(green(co_, n), GREY, grey)
        return nh.lerp(c, RED, nh.smoothstep(-0.05, -0.09, rel.z) * nh.smoothstep(-0.3, 0.2, front))
    if red > 0:
        r = nh.lerp(RED, RED_DEEP, 0.25 * max(0.0, noise.noise(Vector(co_) * 50)) + 0.3 * nh.smoothstep(-0.05, -0.12, rel.z))
        return nh.lerp(green(co_, n), r, red)
    return green(co_, n)


def perched_wing_color(pos):
    def fn(co_, n):
        t = pos(co_)
        # the long green coverts hang over the upper wing in pointed "fingers"; blackish below
        edge = 0.5 + 0.12 * math.sin(Vector(co_).y * 260 + Vector(co_).z * 40)
        if t < edge:
            return green(co_, n)
        return nh.lerp(BLACK, DARK, 0.4 * max(0.0, noise.noise(Vector(co_) * 70)))
    return fn


def build():
    b = nh.MeshBuilder()
    bodyb = nh.ellipsoid((0, 0, 0), (0.058, 0.062, 0.105), subdivisions=4,
                         rotation=nh.Matrix.Rotation(TILT, 3, "X"))
    nh.transform(bodyb, nh.Matrix.Translation(C))
    b.add(bodyb, perched_body_color)
    b.add(nh.ellipsoid(tuple(C + Vector((0, -0.022, 0.085))), (0.05, 0.05, 0.055), subdivisions=3), green)  # neck
    b.add(nh.ellipsoid(tuple(PH), (0.047, 0.052, 0.048), subdivisions=4), green)
    # the bristly crest, flattened sideways, from the forehead over the crown
    b.add(nh.ellipsoid(tuple(PH + Vector((0, -0.01, 0.04 if not FEMALE else 0.03))),
                       (0.017, 0.058, 0.034) if not FEMALE else (0.014, 0.04, 0.022), subdivisions=3,
                       deform=lambda u: 1.0 + 0.15 * max(0.0, math.sin(u.y * 26.0))), green)
    fused = b.fuse(voxel=0.005, smooth=4, smooth_factor=0.5, max_tris=6000)

    mb = nh.MeshBuilder()
    mb.add(fused)
    for sx in (-1, 1):
        bm, pts = co.folded_wing(sx, C + Vector((sx * 0.05, 0.012, 0.075)), C + Vector((sx * 0.032, 0.085, -0.13)),
                                 0.046, thick=0.32, bulge=0.012)
        mb.add(bm, perched_wing_color(co.along(pts)))
    # the short tail hanging straight down: white below (seen from the front), green-black behind
    tb, tpts = co.hanging_tail(C + Vector((0, 0.06, -0.07)), (0, 1, -0.5), 0.15, 0.026, 0.034, thick=0.01)
    tpos = co.along(tpts)
    mb.add(tb, lambda c_, n: (nh.lerp(WHITE, BLACK, 0.8 * (math.sin(tpos(c_) * 40) > 0.3)) if FEMALE else
                              nh.lerp(WHITE, DARK, nh.smoothstep(0.85, 0.95, tpos(c_)) * 0.5)) if n.y < 0.1
           else nh.lerp(BLUE_GREEN, BLACK, 0.4))
    # bill and eyes
    bm, _ = kit.straight_bill(PH + Vector((0, -0.044, -0.008)), 0.032, 0.015, 0.003, curve=0.3, scale_xy=(1.0, 1.1))
    mb.add(bm, BILL, alpha=nh.HORN_ALPHA)
    for sx in (-1, 1):
        kit.bird_eye(mb, PH + Vector((sx * 0.04, -0.022, 0.008)), (sx * 0.9, -0.35, 0.1), 0.0105, GREEN,
                     iris=(0.06, 0.04, 0.03))
    co.perch_feet(mb, (0, -0.005, 0.0), (0.50, 0.42, 0.30), spread=0.022, r=0.006, toe=0.026, top=0.05)
    # the streamers: from over the tail, curving down behind him and trailing along the ground
    for x0, L, w, wave, k in ((0.008, 0.80, 0.016, 0.05, 1.0), (-0.008, 0.74, 0.016, -0.06, 0.95),
                              (0.018, 0.42, 0.014, 0.03, 0.6), (-0.018, 0.40, 0.014, -0.03, 0.55)) if not FEMALE else ():
        root = C + Vector((x0, 0.07, -0.05))
        pts = []
        for i in range(25):
            t = i / 24
            y = root.y + L * t
            drop = nh.smoothstep(0.0, 0.5 * k, t)
            z = root.z + (0.012 - root.z) * (1 - (1 - drop) ** 2)
            pts.append((x0 * (1 + 4 * t) + wave * math.sin(t * math.pi * 1.6) * t, y, z))
        ws = [w * (0.5 + 0.5 * nh.smoothstep(0.0, 0.1, i / 24)) * (1 - 0.9 * nh.smoothstep(0.8, 1.0, i / 24)) for i in range(25)]
        ws[-1] = 0.0
        pos = co.along(pts)
        mb.add(co.ribbon(pts, ws, up=(0, -0.3, 1), thick=0.004),
               lambda c_, n, pos=pos: nh.lerp(co.shimmer(GREEN, BLUE_GREEN, c_, n, amount=0.6, grain=0.15),
                                              BLUE_GREEN, 0.35 * nh.smoothstep(0.5, 1.0, pos(c_))))
    obj = mb.to_object(NAME, roughness=0.45)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, NAME.replace("Female", "FlightFemale") if FEMALE else NAME + "Flight", views=((35, 30), (0, 75), (-90, 5)))
    else:
        nh.run(build, NAME, ground=(0.30, 0.42, 0.22), views=((35, 20), (-90, 6), (-20, 55)))
