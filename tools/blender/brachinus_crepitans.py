"""
Procedural Brachinus crepitans (bombardier beetle, Europe) for map colonies.

A small ground beetle, about 7-10 mm long, that defends itself by firing a boiling,
popping spray of benzoquinones from glands at the tip of its abdomen (mixing hydroquinone
and hydrogen peroxide with enzymes in a reaction chamber), aimed at an attacker by
swivelling the abdomen tip. A slender, long-legged runner: an orange-red head with
forward jaws, black eyes and long, thread-like orange antennae; a narrow, heart-shaped
orange-red pronotum; elongate, dark blue-black elytra with a faint metallic sheen and
fine lengthwise grooves (striae), cut off square at the back a little before the end of
the body so the abdomen tip shows; six long orange legs with five-segmented feet.
Faces -Y, pivot on the ground (feet at z = 0).

Built like tshekardocoleus_magnus.py (a ground runner, no flight model).

Usage:
  blender --background --python tools/blender/brachinus_crepitans.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BrachinusCrepitans.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

HEAD = (0.80, 0.26, 0.08)        # orange-red head and pronotum
HEAD_LIGHT = (0.95, 0.45, 0.16)
LEG = (0.92, 0.46, 0.14)
LEG_DARK = (0.62, 0.26, 0.08)
ELY = (0.03, 0.04, 0.09)         # blue-black elytra
ELY_SHEEN = (0.10, 0.16, 0.36)
ELY_GROOVE = (0.02, 0.025, 0.06)
ABDOMEN = (0.22, 0.10, 0.07)     # dark reddish-brown abdomen tip
UNDER = (0.70, 0.24, 0.08)
EYE = (0.03, 0.03, 0.03)
JAW = (0.35, 0.12, 0.05)
LIGHT_DIR = Vector((-0.45, -0.55, 0.70)).normalized()

BASE = 0.075                     # underside of the body above the ground
EL_Y0, EL_Y1 = -0.17, 0.36       # elytra base and their square-cut tip
EL_W, EL_H = 0.19, 0.12          # half width and height of the closed elytra (2026-12-17: was 0.15, 0.10)
STRIAE = 8                       # grooves per elytron


def el_row(t):
    """Elytra cross-section at t (0 base .. 1 tip): (y, centre z, half width, half height)."""
    y = EL_Y0 + (EL_Y1 - EL_Y0) * t
    # widest behind the middle (Commons dorsal photo), was widest near the base
    w = EL_W * (0.72 + 0.28 * math.sin(math.pi * min(1.0, t * 0.83)) ** 0.6) * (1.0 - 0.18 * t ** 3)
    h = EL_H * (0.75 + 0.25 * math.sin(math.pi * min(1.0, 0.15 + t)) ** 0.5) * (1.0 - 0.25 * t ** 4)
    return y, BASE + 0.045, w, h


def elytra():
    """Both elytra as one domed shell, cut off square at the back, the striae pressed in as
    shallow grooves running lengthwise; the edge (epipleuron) rolls under at the sides."""
    secs = []
    n = 18
    for k in range(n + 1):
        t = k / n
        y, zc, w, h = el_row(t)
        if k <= 2:                                       # rounded shoulders
            f = (0.55, 0.85, 0.96)[k]
            w, h = w * f, h * (0.6 + 0.4 * f)
        secs.append(((0.0, y, zc), w, h))
    bm = kit.loft(secs, sides=76, power=2.3)
    for v in bm.verts:
        y = v.co.y
        t = max(0.0, min(1.0, (y - EL_Y0) / (EL_Y1 - EL_Y0)))
        _, zc, w, h = el_row(t)
        dz = v.co.z - zc
        if dz < -h * 0.25:                               # flatten the underside onto the body
            v.co.z = zc - h * 0.25 + (dz + h * 0.25) * 0.25
        u = abs(v.co.x) / max(w, 1e-6)                   # 0 on the suture .. 1 at the edge
        if dz > -h * 0.1 and 0.04 < u < 0.92:
            g = math.cos(u * STRIAE * math.pi * 1.06) ** 12
            v.co -= Vector((math.copysign(0.25, v.co.x) * u, 0, 1.0)).normalized() * 0.0045 * g
    return bm


def ely_col(co, n):
    t = max(0.0, min(1.0, (co.y - EL_Y0) / (EL_Y1 - EL_Y0)))
    _, zc, w, h = el_row(t)
    u = abs(co.x) / max(w, 1e-6)
    c = nh.lerp(ELY, ELY_SHEEN, 0.55 * nh.smoothstep(0.1, 0.9, n.z) + 0.1 * noise.noise(co * 60.0))
    g = math.cos(u * STRIAE * math.pi * 1.06) ** 8 if 0.04 < u < 0.92 else 0.0
    c = nh.lerp(c, ELY_GROOVE, 0.95 * g)
    if u < 0.03:
        c = ELY_GROOVE                                   # the suture
    hl = max(0.0, n.dot(LIGHT_DIR)) ** 12
    return nh.lerp(c, (0.45, 0.55, 0.85), hl * 0.4)


def orange(co, n):
    c = nh.lerp(HEAD, HEAD_LIGHT, 0.4 * nh.smoothstep(0.3, 0.95, n.z) + 0.08 * noise.noise(co * 40.0))
    return nh.lerp(UNDER, c, nh.smoothstep(-0.6, 0.0, n.z))


def leg(mb, s, hip, knee, ankle, reach):
    """Coxa-femur up to the knee, a slender tibia down to the ground, then five tarsal beads."""
    femur_mid = hip.lerp(knee, 0.5) + Vector((0, 0, 0.012))
    mb.add(kit.limb([hip, femur_mid, knee], [0.016, 0.019, 0.011], sides=7), LEG)
    mb.add(kit.limb([knee, knee.lerp(ankle, 0.5), ankle], [0.010, 0.009, 0.008], sides=6),
           lambda co, n: nh.lerp(LEG, LEG_DARK, nh.smoothstep(knee.z * 0.6, 0.0, co.z)))
    d = Vector((reach.x, reach.y, 0.0)).normalized()
    p = ankle
    for k in range(5):
        ln = 0.026 if k < 4 else 0.032
        q = p + d * ln + Vector((0, 0, -0.002))
        mb.add(nh.tube([p, q], [0.0075 - 0.0008 * k, 0.006 - 0.0008 * k], sides=5), LEG)
        p = q
    mb.add(kit.cone(p, p + d * 0.014 + Vector((0, 0, -0.006)), 0.004, sides=4), LEG_DARK, smooth=False)


def build():
    mb = nh.MeshBuilder()
    # body core: thorax and the abdomen whose tip shows past the elytra
    parts = [
        (nh.uv_ellipsoid((0, 0.12, BASE + 0.04), (0.13, 0.30, 0.045), 20, 12), ABDOMEN),
        (nh.uv_ellipsoid((0, 0.39, BASE + 0.045), (0.085, 0.08, 0.04), 16, 10), ABDOMEN),
        (nh.uv_ellipsoid((0, -0.17, BASE + 0.035), (0.08, 0.08, 0.04), 14, 8), UNDER),
    ]
    # narrow, heart-shaped pronotum (widest in front), with a midline groove
    pc = Vector((0, -0.265, BASE + 0.065))
    rows = []
    for k in range(9):
        t = k / 8
        y = pc.y - 0.105 + 0.21 * t
        w = 0.074 * (0.78 + 0.32 * math.sin(math.pi * min(1.0, 0.15 + t * 1.15)) ** 0.7 - 0.12 * t * t)  # was 0.098
        rows.append((0, y, pc.z - 0.006 * math.sin(t * math.pi), w, 0.050 * (0.85 + 0.15 * math.sin(math.pi * t))))
    parts.append((kit.Spine(rows, steps=2).mesh(sides=20, power=2.4), HEAD))
    # neck and head with jaws
    hc = Vector((0, -0.43, BASE + 0.05))
    parts.append((nh.tube([(0, -0.36, BASE + 0.055), (0, -0.39, BASE + 0.05)], [0.045, 0.05], sides=12), HEAD))
    parts.append((nh.uv_ellipsoid(tuple(hc), (0.068, 0.075, 0.042), 18, 12), HEAD))
    fused = kit.fuse_parts(parts, 0.006, 3200, smooth=4)
    mb.add(fused, lambda co, n: ABDOMEN if co.y > -0.12 else orange(co, n))
    # pronotum midline groove and raised rim
    mb.add(nh.tube([(0, pc.y - 0.08, pc.z + 0.0435), (0, pc.y, pc.z + 0.0475), (0, pc.y + 0.08, pc.z + 0.042)],
                   [0.0025, 0.0025, 0.0025], sides=4), LEG_DARK)
    mb.add(elytra(), ely_col)
    # abdomen tip segments: two exposed tergites with the gland opening
    for k, y in enumerate((0.38, 0.425)):
        mb.add(nh.tube([(0, y - 0.012, BASE + 0.045), (0, y + 0.012, BASE + 0.045)],
                       [0.072 - 0.022 * k, 0.07 - 0.024 * k], sides=14, scale_xy=(1.0, 0.55)), ABDOMEN)
    mb.add(nh.ellipsoid((0, 0.465, BASE + 0.04), (0.02, 0.012, 0.012), subdivisions=1), (0.08, 0.03, 0.02))
    for s in (-1, 1):
        # eyes
        mb.add(nh.ellipsoid((s * 0.058, -0.452, BASE + 0.062), (0.022, 0.027, 0.022), subdivisions=2), EYE)
        mb.add(nh.ellipsoid((s * 0.068, -0.462, BASE + 0.074), (0.005, 0.005, 0.005), subdivisions=1), (0.55, 0.55, 0.5))
        # jaws: curved, crossing in front
        j0 = Vector((s * 0.035, -0.49, BASE + 0.035))
        mb.add(kit.limb([j0, j0 + Vector((s * 0.01, -0.04, 0.0)), j0 + Vector((-s * 0.03, -0.065, 0.0))],
                        [0.013, 0.009, 0.0], sides=6), JAW)
        # palps
        p0 = Vector((s * 0.04, -0.48, BASE + 0.02))
        mb.add(kit.limb([p0, p0 + Vector((s * 0.03, -0.04, -0.01)), p0 + Vector((s * 0.035, -0.08, -0.005))],
                        [0.006, 0.005, 0.004], sides=5), LEG)
        # long thread-like antennae of 11 segments, swept forward and out
        a0 = hc + Vector((s * 0.055, -0.045, 0.02))
        pts = []
        for k in range(12):
            t = k / 11
            pts.append(a0 + Vector((s * (0.03 * t + 0.20 * t * t), -0.52 * t + 0.10 * t * t, 0.07 * math.sin(t * math.pi * 0.9))))
        for k in range(11):
            r = 0.0085 if k == 0 else 0.0062 - 0.0012 * k / 10
            mb.add(nh.tube([pts[k], pts[k].lerp(pts[k + 1], 0.6), pts[k + 1]], [r * 0.75, r, r * 0.8], sides=5),
                   LEG_DARK if 2 <= k <= 3 else LEG)
    # six long legs splayed for running
    legs = [(-0.24, (0.20, -0.08, 0.13), (0.30, -0.22)),
            (-0.13, (0.24, 0.0, 0.14), (0.36, 0.08)),
            (-0.03, (0.24, 0.14, 0.14), (0.34, 0.36))]
    for s in (-1, 1):
        for y, (kx, kdy, kz), (fx, fdy) in legs:
            hip = Vector((s * 0.05, y, BASE + 0.01))
            knee = Vector((s * kx, y + kdy, BASE + kz))
            ankle = Vector((s * fx, y + fdy, 0.012))
            reach = ankle - hip
            leg(mb, s, hip, knee, ankle, Vector((reach.x * 0.4, reach.y + (0.3 if fdy > 0.2 else -0.1 if fdy < 0 else 0.1), 0)))
    obj = kit.finish(mb, "BrachinusCrepitans", pivot="ground", roughness=0.35)
    zs = [v.co.z for v in obj.data.vertices]
    print(f"height {max(zs):.3f}, hip {BASE + 0.01:.3f} -> mapHip {(BASE + 0.01) / max(zs):.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build, "BrachinusCrepitans", ground=(0.30, 0.26, 0.18), views=((35, 30), (0, 80), (-90, 10)))
