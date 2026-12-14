"""
Procedural Weygoldtina anglica (formerly Graeophonus anglicus; Late Carboniferous Coal
Measures of Coseley, England, a whip spider 11-13 mm long) for map colonies (Ground style).

Rebuilt after the tomographic and illustrated reconstructions of Garwood et al. 2017 (BMC
Evol. Biol. 17: 105): a flat amblypygid with a broad, rounded carapace wider than long
(central depression, radial grooves, a median eye tubercle near the front and lateral eye
groups at the front corners), a small waist, an elongate oval abdomen of ~11 tergites;
short, raptorial pedipalps with spiny femur and tibia folded in front of the carapace (like
the living Paracharon); the first legs turned into very long, thin, many-jointed whips
sweeping out to the sides and forward; three pairs of long, splayed, crab-like walking legs.
Dark brown, legs banded (colour inferred from living amblypygids).
Built in the lofted-body style of mastigoproctus_giganteus.py (nh_ar_living_spider +
nh_b3_insects_living_kit). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/weygoldtina_anglica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Weygoldtina.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ar_living_spider as sp  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "Weygoldtina"
BROWN = (0.22, 0.14, 0.08)
DARK = (0.05, 0.03, 0.02)
RIM = (0.36, 0.24, 0.14)
PALP = (0.28, 0.17, 0.09)
LEG = (0.38, 0.27, 0.16)
LEG_BAND = (0.16, 0.10, 0.06)
EYE = (0.55, 0.50, 0.40)

BASE = 0.05
Y0, Y1 = -0.30, 0.34
CAR = 0.36                      # carapace fraction of the body length
WAIST = 0.40
N_TERG = 11


def gl(c, d=DARK, g=0.45):
    return sp.glossy(c, d, gloss=g)


def _hw(t):
    if t < CAR:                 # broad, rounded, a little wider at the back of the eye region
        u = t / CAR
        return 0.105 + 0.040 * math.sin(math.pi * 0.5 * min(1.0, u / 0.55)) - 0.035 * max(0.0, (u - 0.85) / 0.15) ** 1.5
    if t < WAIST:
        return 0.06
    u = (t - WAIST) / (1.0 - WAIST)
    return 0.010 + 0.100 * math.sin(math.pi * (0.03 + 0.95 * u)) ** 0.45


def _hh(t):
    if t < CAR:
        return 0.014 + 0.010 * math.sin(math.pi * t / CAR)
    if t < WAIST:
        return 0.014
    u = (t - WAIST) / (1.0 - WAIST)
    return 0.010 + 0.020 * math.sin(math.pi * (0.04 + 0.92 * u)) ** 0.8


def _terg(t):
    u = (t - WAIST) / (1.0 - WAIST)
    return u * N_TERG


def body_col(co, n):
    t = max(0.0, min(1.0, (co.y - Y0) / (Y1 - Y0)))
    c = BROWN
    if t < CAR and n.z > 0.3:
        # carapace: dark central depression and radial grooves
        cx, cy = 0.0, Y0 + (Y1 - Y0) * CAR * 0.55
        r = math.hypot(co.x, co.y - cy)
        a = math.atan2(co.y - cy, co.x)
        if r < 0.03:
            c = nh.lerp(c, DARK, 0.7)
        elif abs(math.sin(a * 4)) < 0.18 and r < 0.11:
            c = nh.lerp(c, DARK, 0.5)
    elif t > WAIST and n.z > -0.3:
        ph = _terg(t) % 1.0
        if ph > 0.82:
            c = nh.lerp(c, RIM, 0.6)            # pale rear rims of the tergites
        hw = _hw(t)
        if abs(abs(co.x) - hw * 0.45) < 0.005 and n.z > 0.5:
            c = nh.lerp(c, DARK, 0.5)           # muscle-scar rows
    if n.z < -0.3:
        c = nh.lerp(c, (0.30, 0.20, 0.12), 0.5)
    return gl(c)(co, n)


def banded(base, band):
    f = gl(base, DARK, 0.3)
    fb = gl(band, DARK, 0.3)

    def col(co, n):
        return fb(co, n) if (math.hypot(co.x, co.y) * 22.0) % 1.0 < 0.3 else f(co, n)
    return col


def build():
    mb = nh.MeshBuilder()
    rows = []
    n = 120
    for k in range(n + 1):
        t = k / n
        step = 1.0
        if t > WAIST:
            ph = _terg(t) % 1.0
            step = 0.90 + 0.10 * min(1.0, ph / 0.8)
        rows.append((0.0, Y0 + (Y1 - Y0) * t, BASE + 0.004 + _hh(t) * 0.9, _hw(t) * (0.98 + 0.02 * step), _hh(t) * step))
    mb.add(ik.body(rows, sides=28, power=2.0, steps=1), body_col)

    # eyes: median pair on a small tubercle near the front, lateral triads at the front corners
    ey = Y0 + 0.03
    mb.add(nh.uv_ellipsoid((0, ey, BASE + 0.030), (0.014, 0.013, 0.008), 10, 6), gl(BROWN))
    for s in (-1, 1):
        mb.add(nh.ellipsoid((s * 0.007, ey - 0.004, BASE + 0.036), (0.005,) * 3, 2), EYE)
        for k in range(3):
            mb.add(nh.ellipsoid((s * (0.072 + 0.004 * k), Y0 + 0.030 + 0.007 * k, BASE + 0.024),
                                (0.004,) * 3, 1), EYE)

    # ---- pedipalps: short, raptorial, spiny; folded up in front of the carapace
    pal = gl(PALP, DARK, 0.5)
    for s in (-1, 1):
        root = Vector((s * 0.025, Y0 + 0.02, BASE + 0.010))
        troch = Vector((s * 0.050, Y0 - 0.010, BASE + 0.020))
        femur = Vector((s * 0.095, Y0 - 0.105, BASE + 0.070))      # femur angled up and forward
        patella = Vector((s * 0.080, Y0 - 0.130, BASE + 0.066))
        tibia = Vector((s * 0.040, Y0 - 0.085, BASE + 0.040))      # tibia folded back and in
        tars = Vector((s * 0.018, Y0 - 0.045, BASE + 0.022))
        pts = [root, troch, femur, patella, tibia, tars]
        rad = [0.013, 0.016, 0.015, 0.016, 0.013, 0.006]
        for a, b, ra, rb in zip(pts, pts[1:], rad, rad[1:]):
            mb.add(nh.tube([a, a.lerp(b, 0.5), b], [ra, max(ra, rb) * 1.05, rb], sides=8), pal)
        # spines on the inner face of femur and tibia, angled at ~90 degrees to each other
        for k in range(3):
            a = troch.lerp(femur, 0.35 + 0.25 * k)
            mb.add(nh.tube([a, a + Vector((-s * 0.020, -0.006, 0.004))], [0.004, 0.0], sides=4), DARK)
            b = patella.lerp(tibia, 0.25 + 0.25 * k)
            mb.add(nh.tube([b, b + Vector((-s * 0.006, 0.016, -0.004))], [0.004, 0.0], sides=4), DARK)

    # ---- legs I: very long, thin whips sweeping out to the sides and forward
    whip = banded(LEG, LEG_BAND)
    feet = []
    for s in (-1, 1):
        hip = Vector((s * 0.085, Y0 + 0.06, BASE + 0.012))
        knee = Vector((s * 0.200, Y0 + 0.03, BASE + 0.080))
        sp.segment_leg(mb, [hip, knee], [0.009, 0.008], whip, DARK, 6)
        ik.antenna(mb, [knee, Vector((s * 0.33, Y0 - 0.06, BASE + 0.075)), Vector((s * 0.43, Y0 - 0.25, BASE + 0.045)),
                        Vector((s * 0.44, Y0 - 0.48, BASE + 0.015)), Vector((s * 0.38, Y0 - 0.66, 0.004))],
                   0.007, 0.0018, whip, segs=32, sides=5)
        # legs II-IV: long, splayed, crab-like (femora raised), hind pair reaching back
        for hy, (kx, ky, kz), (fx, fy), r, pair in ((Y0 + 0.09, (0.25, Y0 + 0.02, 0.12), (0.44, Y0 - 0.06), 0.013, 0),
                                                    (Y0 + 0.13, (0.27, Y0 + 0.18, 0.12), (0.50, Y0 + 0.28), 0.013, 1),
                                                    (Y0 + 0.17, (0.24, Y0 + 0.36, 0.12), (0.42, Y0 + 0.62), 0.014, 2)):
            h = Vector((s * 0.075, hy, BASE + 0.010))
            k_ = Vector((s * kx, ky, BASE + kz - 0.04))
            f = Vector((s * fx, fy, 0.0))
            an = k_.lerp(f, 0.62) + Vector((0, 0, 0.010))
            ik.leg(mb, [h, k_, an, f], [r, r * 0.9, r * 0.6, r * 0.3], banded(LEG, LEG_BAND), tarsi=4)
            feet.append((pair, f))
    return sp.finish(mb, NAME, BASE + 0.02)


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.30, 0.27, 0.18), background=(0.20, 0.28, 0.18),
           views=((35, 35), (-90, 8), (0, 85)))
