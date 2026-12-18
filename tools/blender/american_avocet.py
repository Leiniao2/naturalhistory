"""
Procedural low-poly American avocet (Recurvirostra americana) in breeding plumage.

An elegant wader on very long blue-grey legs: slim white body, bold black-and-
white back (black scapular stripes, white wing patch, black primaries), a
cinnamon head and neck, and a long, thin, sharply upcurved black bill.

Usage:
  blender --background --python tools/blender/american_avocet.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/AmericanAvocet.fbx
Faces -Y, pivot at the feet (ground). About 0.75 long (bill to tail), 0.75 tall.
--flight: AmericanAvocetFlight.fbx, in flight (nh_flight): neck stretched out, long legs trailing
behind the tail, wings spread (black primaries and a black bar across the coverts on white),
pivot at the body centre.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_flight  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402

WHITE = (0.94, 0.94, 0.92)
WHITE_SHADE = (0.78, 0.79, 0.80)
BLACK = (0.05, 0.05, 0.06)
CINNAMON = (0.80, 0.42, 0.18)
CINNAMON_PALE = (0.92, 0.66, 0.45)
LEG = (0.48, 0.60, 0.72)
BILL = (0.06, 0.06, 0.07)
EYE = (0.12, 0.03, 0.02)

BODY_Z = 0.44  # height of the body axis above the ground


def body_color(co, n):
    col = nh.lerp(WHITE, WHITE_SHADE, nh.smoothstep(0.1, -0.9, n.z) * 0.5)
    # cinnamon wash creeping down from the neck onto the upper breast
    front = nh.smoothstep(-0.10, -0.20, co.y) * nh.smoothstep(BODY_Z - 0.02, BODY_Z + 0.06, co.z)
    return nh.lerp(col, CINNAMON_PALE, front * 0.8)


def wing_color(side):
    """Folded wing seen from above: black scapular stripe along the inner edge,
    white wing patch on the outside, black primaries at the rear."""
    def fn(co, n):
        across = (co.x * side - 0.035) / 0.07  # 0 = inner edge, 1 = outer edge
        primaries = nh.smoothstep(0.09, 0.15, co.y)
        outer = nh.smoothstep(0.75, 0.95, across) * nh.smoothstep(-0.02, 0.06, co.y)  # black outer coverts
        stripe = 1.0 - nh.smoothstep(0.35, 0.5, across)
        stripe *= nh.smoothstep(0.0, 0.4, n.z)  # only on top
        lower = nh.smoothstep(0.1, -0.5, n.z)  # underside of the wing stays pale
        col = nh.lerp(WHITE, BLACK, max(stripe, primaries, outer))
        return nh.lerp(col, WHITE_SHADE, lower * (1 - primaries))
    return fn


def neck_color(co, n):
    # cinnamon head and neck, fading to white low on the breast
    return nh.lerp(CINNAMON_PALE, CINNAMON, nh.smoothstep(BODY_Z + 0.04, BODY_Z + 0.16, co.z))


def build():
    mb = nh.MeshBuilder()

    # Slim boat-shaped body: breast at -Y, tapering into a short tail at +Y
    # (y, radius, axis height): plump breast, deepest belly mid-body, slim tail
    profile = [(-0.185, 0.0, 0.03), (-0.175, 0.03, 0.025), (-0.155, 0.052, 0.018), (-0.12, 0.068, 0.01),
               (-0.07, 0.078, 0.0), (-0.01, 0.081, -0.004), (0.05, 0.079, -0.004), (0.11, 0.071, 0.0),
               (0.17, 0.056, 0.01), (0.22, 0.038, 0.022), (0.26, 0.022, 0.032), (0.29, 0.0, 0.04)]
    mb.add(nh.tube([(0, y, BODY_Z + dz) for y, _, dz in profile], [r for _, r, _ in profile],
                   sides=16, scale_xy=(0.85, 1.0)), body_color)

    # Folded wings lying along the back, crossing slightly over the tail
    for side in (-1, 1):
        wing = nh.ellipsoid((side * 0.043, 0.08, BODY_Z + 0.045), (0.046, 0.20, 0.035), subdivisions=3,
                            deform=lambda v: 1.0 - 0.15 * max(0.0, v.y) ** 2)
        mb.add(wing, wing_color(side))
        # wing tips extending past the tail
        mb.add(nh.tube([(side * 0.04, 0.22, BODY_Z + 0.05), (side * 0.025, 0.31, BODY_Z + 0.055),
                        (side * 0.012, 0.36, BODY_Z + 0.055)], [0.028, 0.016, 0.0], sides=6,
                       scale_xy=(1.0, 0.45)), BLACK)

    # Neck, head and body fused into one shell: a moderately long, fairly thick neck in a soft S,
    # a small elongated head with a sloping forehead running into the bill
    neck = [(0, -0.12, BODY_Z + 0.01), (0, -0.16, BODY_Z + 0.06), (0, -0.18, BODY_Z + 0.11),
            (0, -0.19, BODY_Z + 0.16), (0, -0.205, BODY_Z + 0.2), (0, -0.225, BODY_Z + 0.225)]
    hc = Vector((0, -0.245, BODY_Z + 0.235))
    hp = nh.MeshBuilder()
    hp.add(nh.tube(neck, [0.055, 0.036, 0.027, 0.025, 0.025, 0.027], sides=14), WHITE)
    hp.add(nh.ellipsoid(hc, (0.03, 0.05, 0.032), subdivisions=3), WHITE)
    hp.add(nh.ellipsoid(hc + Vector((0, -0.035, -0.006)), (0.018, 0.03, 0.018), subdivisions=2), WHITE)
    hp.add(nh.tube([(0, y, BODY_Z + dz) for y, _, dz in profile[:7]], [r for _, r, _ in profile[:7]],
                   sides=16, scale_xy=(0.85, 1.0)), WHITE)
    fused = hp.fuse(voxel=0.0045, smooth=5, smooth_factor=0.5, max_tris=7000)

    def head_neck_color(co, n):
        if co.z < BODY_Z + 0.03 or (co.y > -0.15 and co.z < BODY_Z + 0.1):
            return body_color(co, n)
        col = neck_color(co, n)
        # a pale eye-ring area and whiter face toward the bill base
        return nh.lerp(col, CINNAMON_PALE, nh.smoothstep(-0.25, -0.28, co.y) * 0.4)
    mb.add(fused, head_neck_color)
    for sx in (-1, 1):
        nh.eye(mb, (sx * 0.026, -0.262, BODY_Z + 0.245), (sx * 0.9, -0.3, 0.25), 0.0068, CINNAMON, iris=EYE)

    # Long, thin, sharply upcurved bill
    bill = []
    for i in range(9):
        t = i / 8
        y = -0.285 - 0.235 * t
        z = BODY_Z + 0.228 - 0.012 * t + 0.072 * t ** 2.4
        bill.append((0, y, z))
    mb.add(nh.tube(bill, [0.0105, 0.009, 0.0075, 0.0062, 0.0052, 0.0043, 0.0034, 0.0022, 0.0], sides=10,
                   scale_xy=(0.75, 1.0)), BILL)

    # Very long legs: thigh hidden in the belly, backward-bending "knee" (ankle), long shin
    for sx in (-1, 1):
        x = sx * 0.028
        leg = [(x, 0.04, BODY_Z - 0.04), (x * 1.1, 0.05, BODY_Z - 0.12), (x * 1.2, 0.075, 0.22),
               (x * 1.25, 0.04, 0.10), (x * 1.3, 0.01, 0.012)]
        mb.add(nh.tube(leg, [0.013, 0.009, 0.0095, 0.0075, 0.007], sides=8), LEG)
        # three forward toes and one small hind toe
        foot = Vector((x * 1.3, 0.01, 0.008))
        for ang in (-28, 0, 28):
            a = math.radians(ang)
            tip = foot + Vector((math.sin(a) * 0.06, -math.cos(a) * 0.06, -0.004))
            mb.add(nh.tube([foot, (foot + tip) / 2, tip], [0.006, 0.005, 0.0], sides=4), LEG)
        mb.add(nh.tube([foot, foot + Vector((0, 0.025, 0))], [0.005, 0.0], sides=4), LEG)

    obj = mb.to_object("AmericanAvocet", roughness=0.65)
    nh.ground_to_zero(obj)
    return obj


def flight_wing_color(t, c, top):
    """Spread wing: white, black primaries at the outer hand, and on top a black bar
    across the coverts from the shoulder toward the wrist."""
    primaries = nh.smoothstep(0.55, 0.68, t)
    if not top:
        return nh.lerp(WHITE_SHADE, BLACK, primaries * nh.smoothstep(0.2, 0.6, c) * 0.9)
    bar = nh.smoothstep(0.08, 0.18, t) * (1 - nh.smoothstep(0.5, 0.58, t)) * (1 - nh.smoothstep(0.35, 0.5, c))
    return nh.lerp(WHITE, BLACK, max(primaries, bar))


def build_flight():
    mb = nh.MeshBuilder()

    # The same slim body, level, its axis through the pivot
    profile = [(-0.185, 0.0, 0.03), (-0.175, 0.03, 0.025), (-0.155, 0.052, 0.018), (-0.12, 0.068, 0.01),
               (-0.07, 0.078, 0.0), (-0.01, 0.081, -0.004), (0.05, 0.079, -0.004), (0.11, 0.071, 0.0),
               (0.17, 0.056, 0.01), (0.22, 0.038, 0.022), (0.26, 0.022, 0.032), (0.29, 0.0, 0.04)]
    # Body, neck and head as one fused shell; neck stretched forward, head leading
    parts = nh.MeshBuilder()
    parts.add(nh.tube([(0, y, dz - 0.01) for y, _, dz in profile], [r for _, r, _ in profile],
                      sides=16, scale_xy=(0.85, 1.0)), WHITE)
    neck = [(0, -0.14, 0.01), (0, -0.20, 0.03), (0, -0.26, 0.05), (0, -0.31, 0.062)]
    parts.add(nh.tube(neck, [0.05, 0.032, 0.026, 0.027], sides=14), WHITE)
    hc = Vector((0, -0.34, 0.072))
    parts.add(nh.ellipsoid(hc, (0.03, 0.05, 0.032), subdivisions=3), WHITE)
    parts.add(nh.ellipsoid(hc + Vector((0, -0.035, -0.006)), (0.018, 0.03, 0.018), subdivisions=2), WHITE)
    fused = parts.fuse(voxel=0.0045, smooth=5, smooth_factor=0.5, max_tris=6000)

    def fcol(co, n):
        w = nh.smoothstep(-0.12, -0.17, co.y)
        return nh.lerp(body_color(co + Vector((0, 0, BODY_Z)), n), CINNAMON, w)
    mb.add(fused, fcol)
    for sx in (-1, 1):
        nh.eye(mb, (sx * 0.026, -0.357, 0.082), (sx * 0.9, -0.3, 0.25), 0.0068, CINNAMON, iris=EYE)
    bill = []
    for i in range(9):
        t = i / 8
        bill.append((0, -0.38 - 0.24 * t, 0.066 + 0.06 * t ** 2.4))
    mb.add(nh.tube(bill, [0.0105, 0.009, 0.0075, 0.0062, 0.0052, 0.0043, 0.0034, 0.0022, 0.0], sides=10,
                   scale_xy=(0.75, 1.0)), BILL)

    # Long legs trailing straight out behind the tail, toes together
    for sx in (-1, 1):
        x = sx * 0.022
        leg = [(x, 0.06, -0.05), (x, 0.16, -0.045), (x, 0.32, -0.02), (x, 0.47, -0.005), (x, 0.53, 0.0)]
        mb.add(nh.tube(leg, [0.013, 0.01, 0.008, 0.007, 0.0], sides=8), LEG)

    # Wings spread, about 1.25 across: broad inner wing, pointed hand
    for side in (1, -1):
        mb.add(*nh_flight.make_wing(side, 0.62, flight_wing_color, root_x=0.045, y0=0.03, z0=0.02,
                                    leading=((0.0, -0.10), (0.45, -0.12), (0.8, -0.04), (1.0, 0.08)),
                                    chord=((0.0, 0.20), (0.45, 0.17), (0.8, 0.11), (1.0, 0.02)),
                                    thickness=((0.0, 0.05), (0.45, 0.025), (1.0, 0.005)),
                                    stations=24))

    return mb.to_object("AmericanAvocetFlight", roughness=0.65)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, "AmericanAvocetFlight", views=((35, 25), (20, 70), (180, -35)))
    else:
        nh.run(build, "AmericanAvocet", ground=(0.45, 0.52, 0.36), views=((40, 22), (-90, 5), (25, 65)))
