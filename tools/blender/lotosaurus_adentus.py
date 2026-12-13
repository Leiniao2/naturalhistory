"""
Procedural Lotosaurus adentus (Middle Triassic poposauroid pseudosuchian, ~2.5 m).

A toothless, sail-backed relative of crocodiles from Hunan, China: a short head ending in
a sharp horny beak (the name means "toothless"), a long neck, a deep body carrying a tall
sail of long spines over the back and hips, a long tail and upright legs. Built with
nh_tri_tetrapod; painted ochre with a rust-red, banded sail. Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Lotosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402


BEAK = (0.26, 0.22, 0.16)
SAIL = (0.62, 0.24, 0.12)
SAIL_DARK = (0.30, 0.12, 0.07)


def sway(y):
    s = max(0.0, (y - 0.2) / 0.8)
    return 0.08 * s * s


# After the Beijing Museum of Natural History mount: skull large and deep (0.13 L), neck short
# (0.08 L), head carried at back level, trunk deep, tail 0.47 L, hip joint ~0.23 L.
AXIS = [
    (-1.00, 0.415, 0.008, 0.012),
    (-0.975, 0.425, 0.020, 0.030),
    (-0.93, 0.440, 0.031, 0.045),
    (-0.87, 0.455, 0.040, 0.055),
    (-0.80, 0.470, 0.046, 0.060),
    (-0.75, 0.476, 0.044, 0.056),
    (-0.70, 0.466, 0.040, 0.048),
    (-0.64, 0.452, 0.052, 0.062),
    (-0.54, 0.430, 0.082, 0.098),
    (-0.34, 0.410, 0.112, 0.134),
    (-0.14, 0.415, 0.114, 0.130),
    (0.04, 0.430, 0.094, 0.100),
    (0.18, 0.420, 0.062, 0.066),
    (0.38, 0.385, 0.038, 0.040, sway(0.38)),
    (0.62, 0.330, 0.022, 0.022, sway(0.62)),
    (0.86, 0.280, 0.010, 0.010, sway(0.86)),
    (1.00, 0.255, 0.002, 0.002, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.08, -0.42, 0.40), (0.11, -0.40, 0.24), (0.11, -0.44, 0.07), (0.11, -0.46, 0.014)],
               radii=[0.050, 0.036, 0.026, 0.020], toes=5, toe_len=0.035, toe_r=0.009, toe_spread=55,
               stride=10, claw_len=0.014)
HIND = tt.Limb(pts=[(0.085, 0.06, 0.44), (0.11, -0.02, 0.27), (0.11, 0.08, 0.08), (0.11, 0.04, 0.014)],
               radii=[0.070, 0.046, 0.031, 0.022], toes=4, toe_len=0.050, toe_r=0.011, toe_spread=50,
               stride=-10, claw_len=0.016)


SAIL_Y0, SAIL_Y1, SAIL_STEP = -0.56, 0.62, 0.036


def back_z(y):
    """Top of the body (axis z + half height) at y, linear between axis rows."""
    rows = AXIS
    for r0, r1 in zip(rows, rows[1:]):
        if r0[0] <= y <= r1[0]:
            t = (y - r0[0]) / (r1[0] - r0[0])
            return (r0[1] + r0[3]) * (1 - t) + (r1[1] + r1[3]) * t
    return rows[-1][1]


def sail_h(y):
    """Neural-spine sail: from the shoulders over the back to the first third of the tail,
    tallest over the hips (Beijing mount: spines about as tall as the trunk is deep)."""
    import math
    if y < SAIL_Y0 or y > SAIL_Y1:
        return 0.0
    ya, yb = -0.36, 0.12                 # plateau over the back and hips
    if y < ya:
        t = (y - SAIL_Y0) / (ya - SAIL_Y0)
        return 0.06 + 0.15 * math.sin(0.5 * math.pi * t)
    if y <= yb:
        return 0.21 + 0.015 * math.sin(math.pi * (y - ya) / (yb - ya))
    t = (y - yb) / (SAIL_Y1 - yb)
    return 0.02 + 0.19 * (1.0 - t) ** 1.3


def sail(b, spec):
    """Individual tapering spines joined by a thin skin web with a scalloped top edge."""
    n = int(round((SAIL_Y1 - SAIL_Y0) / SAIL_STEP))
    tops, base = [], []
    for i in range(n + 1):
        y = SAIL_Y0 + SAIL_STEP * i
        z0 = back_z(y) - 0.03
        h = sail_h(y) + 0.03
        lean = 0.012 * h / 0.25          # spines lean back a little
        b.add(nh.tube([tt.Vector((0, y, z0)), tt.Vector((0, y + lean * 0.5, z0 + h * 0.6)),
                       tt.Vector((0, y + lean, z0 + h))], [0.011, 0.009, 0.007], sides=8), spec.flank)
        tops.append(tt.Vector((0, y + lean, z0 + h - 0.006)))
        if i < n:
            ym = y + SAIL_STEP * 0.5
            tops.append(tt.Vector((0, ym + lean, back_z(ym) - 0.03 + (sail_h(ym) + 0.03) * 0.80)))
        base.append(tt.Vector((0, y, z0)))
    # web in quads between consecutive spines (convex pieces keep the panel fan clean)
    for i in range(n):
        q = [base[i], tops[2 * i], tops[2 * i + 1], tops[2 * i + 2], base[i + 1]]
        b.add(tt.panel(q, 0.016), spec.flank)


def paint_extra(co, n, c, spec):
    import math
    c = nh.lerp(c, BEAK, nh.smoothstep(-0.94, -0.97, co.y))
    if SAIL_Y0 - 0.02 < co.y < SAIL_Y1 + 0.04:
        k = nh.smoothstep(0.012, 0.04, co.z - back_z(co.y))
        if k > 0:
            ph = (co.y - SAIL_Y0) / SAIL_STEP
            spine = 0.5 + 0.5 * math.cos(ph * math.tau)
            sc = nh.lerp(SAIL, SAIL_DARK, nh.smoothstep(0.55, 0.95, spine))
            c = nh.lerp(c, sc, k)
    return c


SPEC = tt.TetrapodSpec(
    name="Lotosaurus",
    axis=AXIS,
    blobs=[((0.07, 0.05, 0.42), (0.055, 0.12, 0.10), 25)],
    limbs=[FORE, HIND],
    voxel=0.009, max_tris=12000,
    mouth=(-0.995, -0.80, 0.408, 0.432, 0.004),
    eyes=(-0.79, 0.495, 0.017, (0.80, 0.55, 0.12)),
    nostrils=(-0.955, 0.448),
    back=(0.44, 0.30, 0.14), flank=(0.70, 0.54, 0.30), belly=(0.92, 0.84, 0.64),
    paint_extra=paint_extra,
    pre=sail,
)

if __name__ == "__main__":
    tt.run(SPEC)
