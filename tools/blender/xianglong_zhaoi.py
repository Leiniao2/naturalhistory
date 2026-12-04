"""
Procedural Xianglong zhaoi (Early Cretaceous gliding lizard, Yixian Formation, Liaoning, China).

A small acrodontan lizard about 15 centimetres long with a gliding membrane (patagium)
stretched over eight greatly elongated ribs on each side, spread like the wings of a
living Draco "flying dragon": a short triangular head with big eyes, a slim body, four
slender sprawling legs and a very long, whip-like tail. Green-brown above with dark cross
bars, the wing membranes barred orange and dark brown, a pale belly (colours conjectural).
Faces -Y, pivot at the body centre (Soar style, gliding).

Usage:
  blender --background --python tools/blender/xianglong_zhaoi.py -- [--walk] [--render out.png]

Output: Assets/Resources/Models/Species/Xianglong.fbx
--walk: XianglongWalk.fbx, the same animal (same body, same units) standing on the ground in a
sprawling lizard stance, wings folded: the eight long ribs swept back along the flanks so the
membrane furls into a narrow pleated band (nh_folded_wing), like a Draco at rest. Pivot on the
ground; only the legs reach below the belly.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_flier as fl  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_folded_wing as fw  # noqa: E402

BACK = (0.30, 0.36, 0.20)
FLANK = (0.48, 0.50, 0.32)
BELLY = (0.88, 0.86, 0.74)
BAR = (0.16, 0.18, 0.10)
WING = (0.86, 0.50, 0.14)
WING_BAR = (0.26, 0.15, 0.08)
RIB = (0.40, 0.26, 0.12)


def body_paint(co, n):
    c = cc.countershade(n, BELLY, FLANK, BACK)
    bar = cc.stripes(co, 28.0, warp=0.6) * nh.smoothstep(0.0, 0.6, n.z)
    return cc.mottle(nh.lerp(c, BAR, 0.6 * bar), co, 0.1)


def wing_col(co, n):
    r = math.hypot(co.x, co.y + 0.02)
    c = nh.lerp(WING, WING_BAR, nh.smoothstep(0.55, 0.85, 0.5 + 0.5 * math.sin(r * 38.0)))
    if n.z < -0.3:
        c = nh.lerp(c, BELLY, 0.5)
    return c


AXIS = [(1.05, 0.0, 0.0, 0.0), (0.95, 0.0, 0.006, 0.006), (0.60, 0.0, 0.012, 0.012), (0.30, 0.0, 0.022, 0.02),
        (0.14, 0.0, 0.045, 0.035), (0.0, 0.0, 0.055, 0.04), (-0.14, 0.0, 0.05, 0.038),
        (-0.22, 0.005, 0.035, 0.03), (-0.27, 0.01, 0.045, 0.035), (-0.34, 0.008, 0.035, 0.026),
        (-0.40, 0.0, 0.015, 0.012), (-0.42, -0.002, 0.0, 0.0)]
EYE = (0.036, -0.31, 0.022, 0.013)


def make():
    f = fl.Flier(name="Xianglong", axis=AXIS, paint=body_paint, eye=EYE,
                 eye_col=(0.85, 0.55, 0.12), disp=cc.scales_disp(0.0015, 60.0), voxel=0.007)
    # the patagium: spread on the elongated ribs from the flank
    lead = [(0.04, -0.11, 0.005), (0.16, -0.135, 0.01), (0.29, -0.11, 0.013), (0.37, -0.05, 0.015), (0.40, 0.01, 0.015)]
    trail = [(0.04, 0.11, 0.0), (0.16, 0.13, 0.005), (0.29, 0.105, 0.01), (0.37, 0.05, 0.013), (0.40, 0.015, 0.015)]
    f.wings.append(fl.Wing(lead, trail, wing_col, thickness=0.008, nv=6, billow=0.006))
    # four slender sprawling legs
    f.tubes.append(([(0.04, -0.16, -0.005), (0.10, -0.18, -0.02), (0.14, -0.24, -0.03)], [0.012, 0.008, 0.005], True))
    f.tubes.append(([(0.04, 0.14, -0.005), (0.11, 0.18, -0.02), (0.14, 0.26, -0.03)], [0.014, 0.009, 0.005], True))

    def crisp(mb, f):
        # the eight long ribs through the membrane
        for sx in (1, -1):
            for k in range(8):
                yb = -0.09 + 0.18 * k / 7
                base = Vector((sx * 0.04, yb, 0.006))
                tip = Vector((sx * (0.04 + 0.33 * math.sqrt(1 - (yb / 0.13) ** 2)), yb * 0.9, 0.014))
                mb.add(nh.tube([base, tip], [0.004, 0.0015], sides=4), RIB)
            for y in (-0.24, 0.26):
                foot = Vector((sx * 0.14, y, -0.03))
                for k in range(5):
                    d = Vector((sx * math.cos(math.radians(-60 + 30 * k)), -math.sin(math.radians(-60 + 30 * k)) * sx * 0.0 - 0.6 + 0.3 * k, 0)).normalized()
                    mb.add(nh.tube([foot, foot + d * 0.03], [0.003, 0.0], sides=4), BACK)
    f.crisp = crisp
    return f


# ---------------------------------------------------------------- walking (--walk)

WALK_H = 0.062        # body axis height above the ground when standing


def _axis_at(rows, y):
    """(z, half width, half height) of the body rows at y (linear)."""
    rs = sorted(rows, key=lambda r: r[0])
    if y <= rs[0][0]:
        return rs[0][1:]
    for a, b in zip(rs, rs[1:]):
        if a[0] <= y <= b[0]:
            k = (y - a[0]) / max(b[0] - a[0], 1e-9)
            return tuple(a[j] + (b[j] - a[j]) * k for j in (1, 2, 3))
    return rs[-1][1:]


def _flank_x(rows, y, z):
    cz, hw, hh = _axis_at(rows, y)
    dz = (z - cz) / max(hh, 1e-6)
    return hw * math.sqrt(max(0.0, 1.0 - min(1.0, dz * dz)))


def _walk_rows():
    # raised onto the legs; the long tail sinks a little toward its tip
    return [(y, z + WALK_H - 0.016 * nh.smoothstep(0.25, 1.05, y), hw, hh) for y, z, hw, hh in AXIS]


def _walk_ribs(rows):
    """Spread (base, tip) and folded polylines of the eight right-side ribs, front -> rear."""
    spread, folded = [], []
    for k in range(8):
        j = k / 7                                   # 0 = front rib, 1 = rear rib
        yb = -0.09 + 0.18 * j
        base = Vector((0.04, yb, 0.006))
        tip = Vector((0.04 + 0.33 * math.sqrt(1 - (yb / 0.13) ** 2), yb * 0.9, 0.014))
        spread.append((base, tip))
        length = (tip - base).length * 0.85         # the furled membrane pulls the ribs in a little
        pts = []
        for i in range(9):
            t = i / 8
            y = yb + length * t
            # stacked like a closed fan: front ribs on top and outside, rear ribs below
            z = WALK_H + 0.006 + 0.032 * (0.5 - j) * min(1.0, 0.3 + t * 2.5) - 0.005 * t
            gap = -0.002 + 0.007 * min(1.0, t * 4.0)  # roots tucked into the flank
            x = _flank_x(rows, y, z) + gap + 0.003 * (1 - j) * t + 0.004 * math.sin(math.pi * t) * (1 - t * 0.5)
            pts.append(Vector((x, y, z)))
        folded.append(pts)
    return spread, folded


def make_walk():
    H = WALK_H
    rows = _walk_rows()
    spread, folded = _walk_ribs(rows)

    def crisp(mb, sp):
        for sx in (1, -1):
            mb.add(fw.folded_fan(spread, folded, wing_col, sx=sx, thickness=0.0035, pleat=0.004), None, smooth=False)
            # the long ribs, just proud of the furled membrane
            for pts in folded:
                rib = [Vector((sx * (p.x + 0.002), p.y, p.z)) for p in pts[1::2]]
                mb.add(nh.tube(rib, [0.0032, 0.0026, 0.0018, 0.0008], sides=5), RIB, smooth=False)

    # four slender sprawling legs: upper limb out sideways, lower limb down to the ground
    fore = tp.Limb(joints=[(0.040, -0.16, H - 0.014), (0.098, -0.168, H - 0.012), (0.114, -0.19, 0.010)],
                   radii=[0.012, 0.008, 0.005], toes=5, toe_len=0.03, toe_r=0.0048, spread=0.75, claw=0.005,
                   ground=0.003)
    hind = tp.Limb(joints=[(0.040, 0.14, H - 0.022), (0.108, 0.13, H - 0.024), (0.126, 0.17, 0.010)],
                   radii=[0.014, 0.009, 0.005], toes=5, toe_len=0.036, toe_r=0.005, spread=0.8, claw=0.005,
                   ground=0.003)
    x, y, z, r = EYE
    return tp.Spec(name="XianglongWalk", axis=rows, limbs=[fore, hind],
                   paint=lambda co, n: body_paint(co - Vector((0, 0, H)), n),
                   crisp=crisp, eye=(x, y, z + H, r), eye_col=(0.85, 0.55, 0.12),
                   disp=cc.scales_disp(0.0015, 60.0), voxel=0.0055, max_tris=9000, pivot="ground")


if __name__ == "__main__":
    if "--walk" in sys.argv:
        tp.run(make_walk, "XianglongWalk",
               dict(ground=(0.42, 0.36, 0.26), views=((35, 22), (-90, 6), (25, 65), (0, 8)), size=640))
    else:
        fl.run(make, "Xianglong")
