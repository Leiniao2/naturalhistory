"""
Procedural Raggiana bird-of-paradise (Paradisaea raggiana), an adult male, for map colonies.

A crow-sized bird of paradise, about 34 cm long. Yellow crown and nape, a dark iridescent
emerald-green face and throat, a narrow yellow collar below it, a velvety blackish-brown breast
shield, maroon-brown body and wings; a pale blue-grey bill and yellow eye. From under each wing
springs a cascade of long, filmy flank plumes, rich red-orange at the base fading to orange and
pinkish buff at the tips, and two long bare tail wires curl down behind.

The resting model (species.json "model") is the male displaying on his perch: leaning forward,
the plumes raised over his back in an arching red-orange fountain. --flight is the flight model
(RaggianaBirdOfParadiseFlight, "flightModel"), the plumes streaming behind.

Usage:
  blender --background --python tools/blender/paradisaea_raggiana.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/RaggianaBirdOfParadise.fbx (...Flight.fbx)
Faces -Y; resting: pivot on the ground under the feet; flight: pivot at the body centre.
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402

import nh_birds_raptors_kit as kit  # noqa: E402
import nh_co_birds_kit as co  # noqa: E402
import nh_model as nh  # noqa: E402

FEMALE = "--female" in sys.argv   # femaleModel / femaleFlightModel: drab maroon-brown, no plumes or wires
NAME = "RaggianaBirdOfParadiseFemale" if FEMALE else "RaggianaBirdOfParadise"
YELLOW = (0.98, 0.80, 0.18)
GREEN = (0.04, 0.42, 0.20)        # emerald throat, dark iridescent
GREEN_HI = (0.10, 0.62, 0.30)
SHIELD = (0.12, 0.05, 0.04)       # blackish-brown breast shield
MAROON = (0.34, 0.14, 0.07)
BROWN = (0.40, 0.21, 0.10)
PLUME_BASE = (0.86, 0.16, 0.04)
PLUME_MID = (0.97, 0.38, 0.08)
PLUME_TIP = (0.95, 0.66, 0.48)
BILL = (0.66, 0.73, 0.80)
FEET = (0.42, 0.45, 0.52)
WIRE = (0.20, 0.12, 0.08)
if FEMALE:  # "comparatively drab maroonish-brown", darker brown face; same grey-blue bill, yellow iris
    YELLOW = (0.36, 0.20, 0.10)
    GREEN = (0.16, 0.09, 0.06)
    GREEN_HI = (0.22, 0.12, 0.08)
    SHIELD = (0.30, 0.15, 0.08)


def head_color(hc, r):
    """Yellow crown and nape; emerald face (forehead to throat); a yellow collar under it."""
    def fn(co_, n):
        d = Vector(co_) - hc
        f, u = -d.y / r, d.z / r
        # yellow crown and nape; the emerald covers the forehead, face, chin and throat
        if (u > 0.5 and f < 0.55) or (f < -0.15 and u > -0.6) or u > 0.75:
            return YELLOW
        return co.shimmer(GREEN_HI, GREEN, co_, n, amount=0.8, grain=0.15)
    return fn


# ---------------------------------------------------------------- perched display (resting model)

C = Vector((0.0, 0.0, 0.13))
TILT = math.radians(20 if FEMALE else 40)   # the male leans forward in display
PH = Vector((0.0, -0.08, 0.23))
HR = 0.04


def perched_body(co_, n):
    p = Vector(co_)
    rel = p - C
    if (p - PH).length < HR * 1.2:
        return head_color(PH, HR)(co_, n)
    front = -n.y * 0.7 - n.z * 0.5
    col = nh.lerp(MAROON, BROWN, 0.3 * max(0.0, noise.noise(p * 40)))
    # yellow mantle band behind the head (the yellow of the nape spreads over the upper back)
    if (p - PH).length < HR * 1.9 and n.z > 0.1 and front < 0.2:
        col = YELLOW
    # the yellow collar under the green throat, then the dark breast shield
    if front > 0.25:
        dz = (p - PH).length
        col = YELLOW if dz < HR * 1.45 else SHIELD
        if dz > HR * 2.6:
            col = nh.lerp(SHIELD, MAROON, nh.smoothstep(HR * 2.6, HR * 3.2, dz))
    return col


def plume_color(pos):
    def fn(co_, n):
        t = pos(co_)
        c = nh.lerp(PLUME_BASE, PLUME_MID, nh.smoothstep(0.0, 0.45, t))
        c = nh.lerp(c, PLUME_TIP, nh.smoothstep(0.55, 1.0, t))
        return nh.lerp(c, (c[0] * 0.8, c[1] * 0.7, c[2] * 0.7), 0.3 * max(0.0, noise.noise(Vector(co_) * 90)))
    return fn


def plumes(mb, display=True):
    """The flank plumes: a spray of long, thin, filmy feathers from under each wing. display:
    raised over the back in an arching fountain; else streaming behind (in flight)."""
    rng = random.Random(7)
    for sx in (-1, 1):
        for k in range(22):
            f = k / 21
            if display:
                root = C + Vector((sx * 0.035, 0.03 + 0.02 * f, -0.005))
                spread = 0.5 + 1.4 * f                      # outer plumes fan wider
                d = Vector((sx * spread * 0.55, 0.55 + 0.5 * f, 1.0 - 0.35 * f))
                L = 0.30 + 0.08 * rng.random() - 0.06 * f
                bend = Vector((sx * 0.25 * f, 0.9, -2.3 - 0.4 * f))
            else:
                root = Vector((sx * 0.03, 0.03 + 0.01 * f, -0.01))
                d = Vector((sx * (0.05 + 0.35 * f), 1.0, 0.05 - 0.12 * f))
                L = 0.34 + 0.08 * rng.random() - 0.08 * f
                bend = Vector((sx * 0.2 * f, 0.0, -0.25 - 0.2 * f))
            pts = co.curve(root, d, L, bend=bend, wave=0.012 * (rng.random() - 0.5), n=14)
            ws = [0.013 * (0.6 + 0.4 * nh.smoothstep(0.0, 0.2, i / 14)) * (1 - 0.85 * nh.smoothstep(0.7, 1.0, i / 14))
                  for i in range(15)]
            ws[-1] = 0.0
            mb.add(co.ribbon(pts, ws, up=(0, -0.3 if display else 0, 1), thick=0.003, sides=5),
                   plume_color(co.along(pts)))


def tail_wires(mb, root, display=True):
    for sx in (-1, 1):
        if display:
            pts = co.curve(root + Vector((sx * 0.004, 0, 0)), (sx * 0.08, 1, -1.1), 0.42,
                           bend=(sx * 0.5, 0.3, 1.55), n=18)
        else:
            pts = co.curve(root + Vector((sx * 0.004, 0, 0)), (sx * 0.05, 1, -0.05), 0.45, bend=(sx * 0.4, 0, -0.3), n=18)
        mb.add(nh.tube([tuple(p) for p in pts], [0.0022] * (len(pts) - 1) + [0.0], sides=4), WIRE)


def build():
    b = nh.MeshBuilder()
    bodyb = nh.ellipsoid((0, 0, 0), (0.05, 0.055, 0.09), subdivisions=4, rotation=Matrix.Rotation(TILT, 3, "X"))
    nh.transform(bodyb, Matrix.Translation(C))
    b.add(bodyb, perched_body)
    b.add(nh.ellipsoid(tuple(C + Vector((0, -0.055, 0.055))), (0.04, 0.045, 0.045), subdivisions=3), perched_body)
    b.add(nh.ellipsoid(tuple(PH), (HR * 0.92, HR * 1.1, HR * 0.95), subdivisions=4), perched_body)
    fused = b.fuse(voxel=0.0045, smooth=4, smooth_factor=0.5, max_tris=5000)
    mb = nh.MeshBuilder()
    mb.add(fused, perched_body)
    # wings half raised in display, held out from the flanks
    for sx in (-1, 1):
        bm, pts = co.folded_wing(sx, C + Vector((sx * 0.045, -0.04, 0.04)), C + Vector((sx * 0.07, 0.09, 0.0)),
                                 0.045, thick=0.28, bulge=0.012)
        pos = co.along(pts)
        mb.add(bm, lambda c_, n, pos=pos: nh.lerp(BROWN, (0.22, 0.11, 0.06), nh.smoothstep(0.6, 1.0, pos(c_))))
    if not FEMALE:
        plumes(mb, display=True)
        tail_wires(mb, C + Vector((0, 0.07, -0.04)), display=True)
    # short tail under the plumes
    tb, _ = co.hanging_tail(C + Vector((0, 0.06, -0.035)), (0, 1, -0.35), 0.09, 0.022, 0.024, thick=0.008)
    mb.add(tb, BROWN)
    bm, _ = kit.straight_bill(PH + Vector((0, -0.04, -0.004)), 0.042, 0.012, 0.002, curve=0.12, scale_xy=(0.85, 1.0))
    mb.add(bm, BILL, alpha=nh.HORN_ALPHA)
    for sx in (-1, 1):
        kit.bird_eye(mb, PH + Vector((sx * 0.032, -0.02, 0.008)), (sx * 0.9, -0.3, 0.15), 0.0075, GREEN,
                     iris=(0.95, 0.85, 0.20))
    co.perch_feet(mb, (0, 0.005, 0.0), FEET, spread=0.02, r=0.006, toe=0.025, top=0.06)
    obj = mb.to_object(NAME, roughness=0.5)
    nh.ground_to_zero(obj)
    return obj


# ---------------------------------------------------------------- flight model

H = Vector((0.0, -0.14, 0.025))


def flight_body(co_, n):
    p = Vector(co_)
    if (p - H).length < 0.048:
        return head_color(H, 0.04)(co_, n)
    if p.y < -0.09 and n.z > 0.0:
        return YELLOW               # the yellow nape running onto the mantle
    if p.y < -0.06 and n.z < -0.1:
        return SHIELD
    return nh.lerp(MAROON, BROWN, 0.3 * max(0.0, noise.noise(p * 40)))


def flight_wing(t, c, top):
    col = nh.lerp(BROWN, MAROON, nh.smoothstep(0.3, 0.7, c))
    return nh.lerp(col, (0.18, 0.09, 0.05), co.feather_edge(t, c, n=8, depth=0.2) * 0.7)


def flight_parts(b):
    ys = [-0.11, -0.08, -0.03, 0.02, 0.06, 0.09]
    rs = [0.038, 0.05, 0.054, 0.05, 0.038, 0.024]
    zs = [0.012, 0.005, 0.0, 0.0, 0.003, 0.006]
    b.add(nh.tube([(0, y, z) for y, z in zip(ys, zs)], rs, sides=18, scale_xy=(1.0, 0.92)), flight_body)
    b.add(nh.ellipsoid(tuple(H), (0.037, 0.045, 0.038), subdivisions=4), flight_body)
    b.add(kit.tail_tube(0.08, 0.1, 0.025, 0.028, thickness=0.01), BROWN)


def flight_details(mb):
    bm, _ = kit.straight_bill(H + Vector((0, -0.04, -0.004)), 0.04, 0.012, 0.002, curve=0.1, scale_xy=(0.85, 1.0))
    mb.add(bm, BILL, alpha=nh.HORN_ALPHA)
    for sx in (-1, 1):
        kit.bird_eye(mb, H + Vector((sx * 0.03, -0.02, 0.008)), (sx * 0.9, -0.3, 0.15), 0.0072, GREEN,
                     iris=(0.95, 0.85, 0.20))
    if not FEMALE:
        plumes(mb, display=False)
        tail_wires(mb, Vector((0, 0.15, 0.0)), display=False)
    kit.feet(mb, (0, 0.04, -0.04), FEET, r=0.006, length=0.032, spread=0.014)


WING = dict(   # broad, rounded wings
    leading=((0.0, -0.075), (0.45, -0.085), (0.8, -0.06), (1.0, 0.0)),
    chord=((0.0, 0.16), (0.45, 0.16), (0.8, 0.13), (1.0, 0.05)),
    dihedral=((0.0, 0.0), (0.45, 0.02), (1.0, 0.015)),
    thickness=((0.0, 0.032), (0.45, 0.018), (1.0, 0.005)),
    stations=16,
    z0=0.015,
)


FLIGHT_NAME = "RaggianaBirdOfParadiseFlightFemale" if FEMALE else "RaggianaBirdOfParadiseFlight"


def build_flight():
    return kit.flier(FLIGHT_NAME, flight_parts, flight_wing, 0.3, WING, flight_details, voxel=0.0045,
                     max_tris=5000, root_x=0.04)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, FLIGHT_NAME, views=((35, 30), (0, 75), (-90, 5)))
    else:
        nh.run(build, NAME, ground=(0.30, 0.42, 0.22), views=((35, 20), (-90, 6), (-20, 55)))
