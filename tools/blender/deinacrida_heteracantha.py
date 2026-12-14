"""
Procedural Deinacrida heteracantha (wetapunga, Little Barrier Island giant weta) standing, for
map colonies. Modelled as the adult female (the large, iconic sex; ~65 mm head to abdomen tip,
up to 70 g), with her straight ovipositor.

Proportions measured on the Auckland Museum specimens (AMNZ88535, AMNZ21862, dorsal) and live
side / three-quarter photos (iNaturalist, Wikimedia): body width / length ~0.41; head ~0.16 of
the body, rounded and face-down with forward-facing black eyes; a saddle-shaped pronotum
shield; ten overlapping chestnut tergites with pale rear edges; hind femur ~0.55 and hind tibia
~0.7 of the body, the tibia with two rows of large spines; long front and middle legs;
ovipositor ~0.3 of the body; very long thin antennae swept back over the body.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/deinacrida_heteracantha.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Wetapunga.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import nh_b4_hemimetabola_kit as hk  # noqa: E402
from mathutils import Vector  # noqa: E402

BROWN = (0.30, 0.165, 0.075)     # tergites, dark chestnut
PALE = (0.56, 0.40, 0.19)        # pale rear edge of each tergite
BELLY = (0.62, 0.48, 0.24)       # "beneath yellow" (White 1842)
HEAD = (0.38, 0.22, 0.10)
LEG = (0.42, 0.25, 0.11)
DARK = (0.14, 0.07, 0.03)
SPINE = (0.12, 0.06, 0.03)
ZC = 0.18                        # body axis height; belly clears the ground by ~0.05
Y0, Y1, NSEG = -0.14, 0.39, 10   # meso/metanotum + 8 abdominal tergites


def _profile(y):
    """Smooth half width / half height of the trunk at y (thorax -> abdomen tip)."""
    pts = [(-0.30, 0.055, 0.055), (-0.20, 0.095, 0.090), (-0.10, 0.120, 0.110), (0.02, 0.150, 0.125),
           (0.14, 0.165, 0.130), (0.26, 0.150, 0.115), (0.34, 0.110, 0.085), (0.39, 0.060, 0.050),
           (0.41, 0.0, 0.0)]
    for (ya, wa, ha), (yb, wb, hb) in zip(pts, pts[1:]):
        if ya <= y <= yb:
            t = (y - ya) / (yb - ya)
            t = t * t * (3 - 2 * t)
            return wa + (wb - wa) * t, ha + (hb - ha) * t
    return pts[-1][1:]


def _zc(y):
    return ZC - max(0.0, y - 0.20) * 0.15


def body_col():
    def fn(co, n):
        t = (co.y - Y0) / (Y1 - Y0)
        c = BROWN
        if 0.0 <= t <= 1.0 and (t * NSEG) % 1.0 > 0.70:
            c = PALE
        c = ik.darker(c, 1.0 + 0.12 * math.sin(co.x * 60.0 + co.y * 23.0))
        if n.z < -0.25:   # yellowish underside
            c = nh.lerp(c, BELLY, min(1.0, (-n.z - 0.25) * 2.0))
        return nh.lerp(c, (1, 1, 1), max(0.0, n.dot(ik.LIGHT_DIR)) ** 14 * 0.45)
    return fn


def trunk():
    """Overlapping tergites: each band swells toward its rear edge, then steps down."""
    rows = [(0, -0.30, _zc(-0.30), 0.0, 0.0)]
    for y in (-0.295, -0.25, -0.20, -0.17):
        w, h = _profile(y)
        rows.append((0, y, _zc(y), w, h))
    seg = (Y1 - Y0) / NSEG
    for k in range(NSEG):
        ya = Y0 + k * seg
        for f, s in ((0.06, 0.965), (0.5, 0.995), (0.68, 1.01), (0.74, 1.02), (0.92, 1.035)):
            y = ya + seg * f
            w, h = _profile(y)
            rows.append((0, y, _zc(y) + h * (s - 1) * 0.5, w * s, h * s))
    rows.append((0, 0.405, _zc(0.405), 0.035, 0.03))
    rows.append((0, 0.412, _zc(0.412), 0.0, 0.0))
    return ik.body(rows, sides=22, steps=1)


def hind_leg(mb, s):
    hip = Vector((s * 0.10, -0.01, ZC - 0.05))
    knee = Vector((s * 0.23, 0.30, 0.40))
    ankle = Vector((s * 0.30, 0.70, 0.03))
    foot = Vector((s * 0.31, 0.81, 0.0))
    # stout club-shaped femur, swollen near the base, tapering to the knee
    mb.add(kit.limb([hip, hip.lerp(knee, 0.25) + Vector((s * 0.015, 0, 0.01)), hip.lerp(knee, 0.6), knee],
                    [0.040, 0.050, 0.036, 0.020], sides=12), ik.shade(LEG, 0.4, power=10))
    mb.add(nh.uv_ellipsoid(tuple(knee), (0.019, 0.019, 0.019), 8, 5), DARK)
    # quadrangular-looking tibia: slightly flattened, broadest behind
    mb.add(nh.tube([knee, knee.lerp(ankle, 0.5), ankle], [0.019, 0.017, 0.013], sides=8), ik.shade(LEG, 0.3))
    d = (ankle - knee).normalized()
    out = Vector((s, 0, 0))
    up = d.cross(out).normalized()
    if up.z < 0:
        up = -up
    for k in range(7):   # two rows of big alternating spines along the rear edges
        t = 0.12 + 0.12 * k
        for side, off in ((1, 0.0), (-1, 0.06)):
            b = knee.lerp(ankle, min(0.95, t + off))
            tip = b + (out * side * 0.55 + up * 0.75 + d * 0.45).normalized() * 0.055
            hk.stub(mb, b, tip, 0.0075, SPINE)
    mb.add(nh.tube([ankle, ankle.lerp(foot, 0.5) + Vector((0, 0, 0.008)), foot], [0.011, 0.010, 0.006], sides=6), LEG)
    for c in (-1, 1):
        mb.add(kit.cone(tuple(foot), tuple(foot + Vector((c * 0.012, 0.022, -0.004))), 0.004, sides=4), DARK, smooth=False)
    return foot


def build():
    mb = nh.MeshBuilder()
    mb.add(trunk(), body_col())
    # saddle-shaped pronotum shield wrapping over the thorax
    mb.add(nh.uv_ellipsoid((0, -0.215, ZC + 0.012), (0.108, 0.085, 0.100), 20, 12,
                           deform=lambda v: 1.0 + 0.06 * v.z - 0.05 * abs(v.y) ** 3),
           ik.shade(nh.lerp(BROWN, DARK, 0.25), 0.5, power=14, mottle=0.25, mscale=40))
    # rounded head, face pointing down-forward (hypognathous)
    mb.add(nh.uv_ellipsoid((0, -0.335, ZC + 0.0), (0.088, 0.076, 0.100), 18, 12,
                           deform=lambda v: 1.0 + 0.06 * max(0.0, -v.y) * max(0.0, -v.z)),
           ik.shade(HEAD, 0.45, power=12))
    # clypeus, labrum and short mandibles under the face
    mb.add(nh.uv_ellipsoid((0, -0.398, ZC - 0.07), (0.044, 0.026, 0.032), 10, 6), ik.shade(HEAD, 0.3))
    for s in (-1, 1):
        mb.add(nh.uv_ellipsoid((s * 0.024, -0.395, ZC - 0.10), (0.022, 0.018, 0.020), 8, 5), DARK)
        # maxillary palps
        mb.add(nh.tube([(s * 0.035, -0.385, ZC - 0.09), (s * 0.05, -0.42, ZC - 0.12), (s * 0.055, -0.43, 0.02)],
                       [0.007, 0.006, 0.005], sides=5), LEG)
        # black, forward-facing eyes high on the front of the head
        ik.compound_eye(mb, (s * 0.054, -0.392, ZC + 0.045), (0.020, 0.017, 0.022), (0.03, 0.025, 0.02))
        # very long, thin antennae: up from between the eyes and swept back over the body
        ik.antenna(mb, [(s * 0.022, -0.410, ZC + 0.025), (s * 0.05, -0.47, ZC + 0.12), (s * 0.16, -0.48, ZC + 0.24),
                        (s * 0.30, -0.32, ZC + 0.26), (s * 0.42, -0.04, ZC + 0.17), (s * 0.50, 0.28, ZC + 0.06),
                        (s * 0.55, 0.58, 0.07)], 0.0075, 0.0025, LEG, segs=40)
        # short cerci beside the ovipositor
        mb.add(nh.tube([(s * 0.03, 0.395, _zc(0.395) + 0.01), (s * 0.06, 0.44, _zc(0.44) + 0.02)], [0.009, 0.002], sides=5),
               ik.shade(BROWN, 0.3))
    # the female's long, slightly up-curved ovipositor
    ov = kit.catmull([(0, 0.38, _zc(0.38) - 0.02), (0, 0.46, _zc(0.46) - 0.025), (0, 0.55, _zc(0.55) - 0.01),
                      (0, 0.63, _zc(0.63) + 0.02)], 4)
    mb.add(nh.tube(ov, [0.014 - 0.010 * i / (len(ov) - 1) for i in range(len(ov))], sides=7, scale_xy=(0.7, 1.0)),
           ik.shade(DARK, 0.5, power=16))
    feet = hk.six_legs(mb, [
        ((0.06, -0.22), (0.24, -0.34, 0.25), (0.36, -0.56, 0.03), (0.38, -0.64), 0),
        ((0.08, -0.10), (0.30, -0.06, 0.25), (0.44, 0.06, 0.03), (0.48, 0.12), 1),
    ], ZC - 0.06, LEG, radii=(0.024, 0.019, 0.012, 0.006), tarsi=3, spines=4, spine_col=SPINE)
    for s in (-1, 1):
        feet.append((2, hind_leg(mb, s)))
    return ik.ground_finish(mb, "Wetapunga", ZC - 0.06, roughness=0.4, feet=feet)


if __name__ == "__main__":
    nh.run(build, "Wetapunga", **ik.GROUND_VIEWS)
