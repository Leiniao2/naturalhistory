"""
Procedural Encrinus liliiformis (Middle Triassic sea lily, ~1 m tall) for map colonies.

The classic "stone lily" of the German Muschelkalk sea, about 240 million years old: a long
stem of round, coin-like columnals, a small bowl-shaped cup and a crown of ten thick arms,
each made of a double zig-zag row of plates, which closed together into a tulip-like bud and
opened into a fan to strain food from the current. Shown half open. Fixed, pivot on the
ground (at the base of its small root-like holdfast).

Output: Assets/Resources/Models/Species/Encrinus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

STEM = (0.78, 0.70, 0.56)
STEM_DARK = (0.50, 0.42, 0.30)
CUP = (0.70, 0.58, 0.42)
ARM = (0.86, 0.76, 0.58)
ARM_DARK = (0.58, 0.46, 0.32)
PINNULE = (0.92, 0.84, 0.68)


def arm_col(co, n):
    # biserial arms: alternating plates, a zig-zag of seams
    k = 0.5 + 0.5 * math.sin(co.z * 260.0 + math.atan2(co.y, co.x) * 40.0)
    return nh.lerp(ARM, ARM_DARK, 0.6 * nh.smoothstep(0.7, 1.0, k))


def build():
    mb = nh.MeshBuilder()
    for k in range(4):        # small holdfast
        a = k / 4 * math.tau + 0.4
        mb.add(nh.tube([(0, 0, 0.03), (math.cos(a) * 0.08, math.sin(a) * 0.08, 0.015),
                        (math.cos(a + 0.4) * 0.15, math.sin(a + 0.4) * 0.15, 0.005)], [0.028, 0.016, 0.0], sides=6),
               STEM_DARK)
    # stem of round, coin-like columnals (a slight ridge at each joint)
    n = 190
    stem_h = 1.15   # crown ~10 cm on a stem several times longer (de.wikipedia; Muschelkalk slabs)
    pts, rads = [], []
    for i in range(n + 1):
        t = i / n
        pts.append(Vector((0.10 * math.sin(t * 2.0) * t, 0.04 * math.sin(t * 3.1) * t, 0.02 + stem_h * t)))
        rads.append(0.030 * (1.05 - 0.15 * t) * (1.0 if i % 2 else 0.86))
    mb.add(nh.tube(pts, rads, sides=14), ec._columnal_color(STEM, STEM_DARK))
    top = pts[-1]
    up = (pts[-1] - pts[-3]).normalized()
    # low, bowl-shaped cup of stout plates
    mb.add(nh.tube([top - up * 0.01, top + up * 0.02, top + up * 0.045, top + up * 0.065],
                   [0.030, 0.045, 0.060, 0.064], sides=20), CUP)
    base = top + up * 0.055
    # ten thick biserial arms pressed together into a closed, tulip-shaped crown
    H = 0.40
    prof = [(0.0, 0.058), (0.30, 0.088), (0.62, 0.082), (0.86, 0.052), (1.0, 0.010)]

    def crown_r(t):
        for (t0, r0), (t1, r1) in zip(prof, prof[1:]):
            if t <= t1:
                k = (t - t0) / (t1 - t0)
                k = k * k * (3 - 2 * k)
                return r0 + (r1 - r0) * k
        return prof[-1][1]

    steps = 26
    for k in range(10):
        a = k / 10 * math.tau
        out = Vector((math.cos(a), math.sin(a), 0.0))
        out = (out - up * out.dot(up)).normalized()
        arm_pts, rad = [], []
        for i in range(steps + 1):
            t = i / steps
            rc = crown_r(t)
            arm_pts.append(base + up * (H * t) + out * (rc * 0.80))
            plate = 0.90 + 0.10 * abs(math.sin((t * 13.0 + 0.5 * (k % 2)) * math.pi))  # brachial plates
            rad.append(rc * 0.30 * plate)
        rad[-1] = 0.004
        mb.add(nh.tube(arm_pts, rad, sides=10, scale_xy=(1.15, 0.9)), arm_col)
    return ec._finish(mb, "Encrinus")


if __name__ == "__main__":
    nh.run(build, "Encrinus", **ec.VIEWS)
