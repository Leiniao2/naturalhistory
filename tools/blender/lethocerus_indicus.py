"""
Procedural Lethocerus indicus (giant water bug, South and Southeast Asia) swimming, for map
colonies.

A huge true bug up to about 8 cm long: a flat, elongate-oval olive-brown body about 2.3
times as long as wide; a small triangular head with big dark eyes at its rear corners and a
short, stout, piercing beak; a trapezoidal pronotum, a triangular scutellum and the folded
forewings (leathery corium, darker overlapping membrane at the tip) forming the back. The
thick raptorial front legs (swollen femur, tibia and one-clawed tarsus folding against it like
a jackknife) are held open ahead to seize fish, frogs and tadpoles; the middle and hind legs
are long, with flattened tibiae and tarsi fringed with swimming hairs. Two short breathing
straps at the tail tip.
Faces -Y, pivot at the body centre (swimmer).

Usage:
  blender --background --python tools/blender/lethocerus_indicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GiantWaterBug.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

OLIVE = (0.42, 0.31, 0.17)
OLIVE_DARK = (0.25, 0.17, 0.09)
MEMBRANE = (0.30, 0.22, 0.12)
PALE = (0.62, 0.52, 0.30)
LEG = (0.46, 0.36, 0.18)
HAIR = (0.66, 0.56, 0.34)
EYE = (0.12, 0.08, 0.05)

Z = 0.0        # body mid-plane
TOP = 0.06     # back height at the widest point


def _scutellum(co):
    return -0.12 < co.y < 0.03 and abs(co.x) < 0.05 * (0.03 - co.y) / 0.15


def body_col(co, n):
    c = nh.lerp(OLIVE, OLIVE_DARK, 0.5 + 0.5 * noise.noise(Vector(co) * 10.0))
    if n.z > 0.3:
        if co.y < -0.30:                                  # head
            c = nh.lerp(c, OLIVE_DARK, 0.3)
        elif co.y < -0.12:                                # pronotum, paler front margin
            c = nh.lerp(c, PALE, 0.35 * nh.smoothstep(-0.24, -0.30, co.y))
        elif _scutellum(co):
            c = nh.lerp(c, OLIVE_DARK, 0.45)
        elif co.y > 0.30 - 0.25 * abs(co.x):              # overlapping wing membranes
            c = nh.lerp(MEMBRANE, OLIVE_DARK, 0.4 + 0.4 * noise.noise(Vector(co) * 25.0))
    if n.z < -0.2:
        c = nh.lerp(PALE, OLIVE, 0.35)
    elif abs(n.x) > 0.75:                                 # pale lateral margin (connexivum)
        c = nh.lerp(c, PALE, 0.4)
    return nh.lerp(c, (0.9, 0.85, 0.7), max(0.0, n.dot(ik.LIGHT_DIR)) ** 10 * 0.3)


ROWS = [(0, -0.46, -0.005, 0.0, 0.0), (0, -0.445, -0.004, 0.022, 0.014), (0, -0.40, 0.0, 0.048, 0.026),
        (0, -0.34, 0.004, 0.068, 0.032), (0, -0.31, 0.004, 0.066, 0.030), (0, -0.295, 0.006, 0.086, 0.040),
        (0, -0.20, 0.010, 0.125, 0.052), (0, -0.12, 0.012, 0.155, 0.058), (0, 0.00, 0.012, 0.172, 0.060),
        (0, 0.15, 0.010, 0.178, 0.056), (0, 0.29, 0.006, 0.148, 0.046), (0, 0.39, 0.002, 0.085, 0.032),
        (0, 0.445, -0.002, 0.032, 0.016), (0, 0.465, -0.004, 0.0, 0.0)]


def back_z(x, y, p=2.2):
    """Height of the back at (x, y), from the body rows (so plate seams sit on the skin)."""
    for a, b in zip(ROWS, ROWS[1:]):
        if a[1] <= y <= b[1]:
            f = (y - a[1]) / (b[1] - a[1])
            z, hw, hh = (a[k] + (b[k] - a[k]) * f for k in (2, 3, 4))
            return z + hh * max(0.0, 1 - min(1.0, abs(x) / max(hw, 1e-6)) ** p) ** (1 / p)
    return 0.0


def seam(mb, pts, r=0.004, col=OLIVE_DARK, n=8):
    """A thin groove line laid on the back through the (x, y) points."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for k in range(n):
            f = k / n
            x, y = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
            out.append(Vector((x, y, back_z(x, y) + r * 0.2)))
    x, y = pts[-1]
    out.append(Vector((x, y, back_z(x, y) + r * 0.2)))
    mb.add(nh.tube(out, [r] * len(out), sides=4), col)


def flat_leg(mb, s, pts, radii, width, fringe=True, claws=2):
    """Coxa-femur (round), tibia and tarsus flattened into an oar with a hair fringe behind."""
    hip, knee, ankle, tip = [Vector(p) for p in pts]
    fn = ik.shade(LEG, 0.3)
    mb.add(nh.tube([hip, hip.lerp(knee, 0.5), knee], [radii[0], radii[0] * 1.1, radii[1]], sides=8,
                   scale_xy=(1.0, 0.7)), fn)
    mb.add(nh.uv_ellipsoid(knee, (radii[1] * 1.05,) * 3, 6, 4), ik.darker(LEG, 0.7))
    mb.add(nh.tube([knee, knee.lerp(ankle, 0.5), ankle], [radii[1], width, width * 0.9], sides=8,
                   scale_xy=(1.0, 0.3)), fn)
    mb.add(nh.tube([ankle, ankle.lerp(tip, 0.5), tip], [width * 0.8, width * 0.75, width * 0.3], sides=8,
                   scale_xy=(1.0, 0.3)), fn)
    d = (tip - ankle).normalized()
    for c in range(claws):
        side = Vector((-d.y, d.x, 0)) * (0.5 - c) * 0.6
        mb.add(kit.cone(tip, tip + (d + side) * 0.025, 0.004, sides=4), OLIVE_DARK)
    if fringe:
        dd = (tip - knee)
        back = Vector((-dd.y, dd.x, 0)).normalized()
        if back.y < 0:
            back = -back
        fr = [knee.lerp(tip, f) + back * width * 1.15 for f in (0.2, 0.5, 0.8, 1.0)]
        mb.add(nh.tube(fr, [0.004, 0.009, 0.008, 0.002], sides=5, scale_xy=(1.0, 0.25)), HAIR)


def build():
    mb = nh.MeshBuilder()
    # (x, y, z, half width, half height): small triangular head, trapezoid pronotum, long oval back
    rows = ROWS
    mb.add(ik.body(rows, sides=28, power=2.2, steps=4), body_col)
    # plate edges: pronotum hind margin, scutellum, wing overlap and corium/membrane line
    seam(mb, [(-0.148, -0.12), (-0.06, -0.125), (0.06, -0.125), (0.148, -0.12)])
    seam(mb, [(-0.05, -0.115), (0.0, 0.03), (0.05, -0.115)], r=0.0035)
    seam(mb, [(0.0, 0.03), (0.0, 0.20), (0.0, 0.35), (0.0, 0.44)], r=0.003)
    for s in (-1, 1):
        seam(mb, [(s * 0.15, 0.25), (s * 0.10, 0.29), (s * 0.03, 0.31)], r=0.003)
        seam(mb, [(s * 0.02, 0.0), (s * 0.09, 0.22)], r=0.0025)              # clavus suture
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.058, -0.345, 0.022), (0.026, 0.04, 0.024), EYE)
    mb.add(kit.cone((0, -0.43, -0.012), (0, -0.48, -0.04), 0.012, sides=6), ik.shade(OLIVE_DARK, 0.3))  # beak
    for s in (-1, 1):
        mb.add(nh.tube([(s * 0.015, 0.44, -0.002), (s * 0.02, 0.50, 0.006)], [0.007, 0.004], sides=5), OLIVE_DARK)
        # raptorial forelegs: stout femur reaching forward, tibia+tarsus folded inward like a jackknife
        cx = Vector((s * 0.05, -0.27, -0.035))
        knee = Vector((s * 0.17, -0.47, -0.03))
        wrist = Vector((s * 0.075, -0.53, -0.03))
        fn = ik.shade(LEG, 0.35)
        mb.add(kit.limb([cx, cx.lerp(knee, 0.45) + Vector((s * 0.012, 0, 0)), knee], [0.028, 0.038, 0.02], sides=10), fn)
        mb.add(nh.uv_ellipsoid(knee, (0.021,) * 3, 6, 4), ik.darker(LEG, 0.7))
        mb.add(nh.tube([knee, knee.lerp(wrist, 0.5), wrist], [0.018, 0.015, 0.012], sides=8), fn)
        mb.add(kit.limb([wrist, wrist + Vector((-s * 0.02, 0.012, 0)), wrist + Vector((-s * 0.03, 0.035, -0.002))],
                        [0.008, 0.006, 0.0], sides=6), OLIVE_DARK)                     # the hook claw
        # middle and hind legs: long swimming legs, flattened fringed tibiae and tarsi
        flat_leg(mb, s, [(s * 0.07, -0.04, -0.045), (s * 0.27, -0.03, -0.045), (s * 0.42, 0.10, -0.045),
                         (s * 0.49, 0.19, -0.045)], (0.02, 0.016), 0.018)
        flat_leg(mb, s, [(s * 0.08, 0.09, -0.045), (s * 0.29, 0.17, -0.045), (s * 0.42, 0.37, -0.045),
                         (s * 0.47, 0.50, -0.045)], (0.024, 0.018), 0.026)
    return ik.flier_finish(mb, "GiantWaterBug", roughness=0.55)


if __name__ == "__main__":
    nh.run(build, "GiantWaterBug", **ik.WATER_VIEWS)
