"""
Procedural Iocrinus subcrassus (Late Ordovician disparid crinoid of the Cincinnati region)
for the map. A stalked sea lily: a root-like holdfast, a long column of pentagonal,
ridged columnals, a small cup, and five robust arms that fork repeatedly into a fan for
catching food particles from the current. Pale mauve-grey (colour conjectural).
Built with nh_ord_echino.py.

Usage:
  blender --background --python tools/blender/iocrinus_subcrassus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/IocrinusSubcrassus.fbx (Fixed style: pivot on the sea floor, z = 0)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_echino as ec  # noqa: E402

from mathutils import Vector  # noqa: E402
import math  # noqa: E402

NAME = "IocrinusSubcrassus"
BODY = (0.70, 0.62, 0.66)
DARK = (0.44, 0.36, 0.42)
ARM = (0.76, 0.66, 0.70)
ARM_DARK = (0.52, 0.43, 0.48)

# Proportions from complete specimens (Commons: Tokyo NMNS slab, Kope/McMillan Fm. crowns):
# stem ~2.5-3x the crown length, crown ~3x longer than wide when closed, 5 rays forking
# isotomously 3 times close above the cup -> 40 long, stout, unbranched-tip arms of blocky
# uniserial brachials, NO pinnules (disparid); small conical cup; a plicate anal sac.
STEM_H = 1.45
STEM_R = 0.020
CUP_H = 0.075
CUP_R = 0.05
ARM_LEN = 0.62


def _stem_col(co, n):
    k = 0.5 + 0.5 * math.sin(co.z * 260.0)
    return nh.lerp(BODY, DARK, 0.55 * nh.smoothstep(0.75, 1.0, k))


def _brach_col(co, n):
    # blocky uniserial brachials: dark sutures every ~1.5 arm widths
    k = 0.5 + 0.5 * math.sin(co.z * 330.0 + co.x * 40.0)
    return nh.lerp(ARM, ARM_DARK, 0.6 * nh.smoothstep(0.8, 1.0, k))


def _arm(mb, p, d, length, r0, level, out):
    """One arm segment; forks isotomously at `level` < 3. Directions open into a funnel and
    the last segment curls slightly inward at the tip."""
    seg = (0.08, 0.09, 0.12, 0.71)[level] * length
    steps = 2 if level < 3 else 9
    pts = [p.copy()]
    q = p.copy()
    dd = d.copy()
    for i in range(steps):
        if level == 3:  # long free arm: bend up, then tips curl in a little
            t = (i + 1) / steps
            dd = (dd + Vector((0, 0, 0.10)) - out * (0.05 * t)).normalized()
        q = q + dd * (seg / steps)
        pts.append(q.copy())
    r1 = r0 * (0.88 if level < 3 else 0.45)
    rr = [r0 + (r1 - r0) * i / steps for i in range(steps + 1)]
    if level == 3:
        rr[-1] = 0.0
    mb.add(nh.tube(pts, rr, sides=6), _brach_col)
    if level < 3:
        perp = dd.cross(Vector((0, 0, 1)))
        if perp.length < 1e-4:
            perp = Vector((1, 0, 0))
        perp.normalize()
        spread = (0.27, 0.14, 0.07)[level]
        for sg in (-1, 1):
            _arm(mb, pts[-1], (dd + perp * sg * spread).normalized(), length, r1, level + 1, out)


def build():
    mb = nh.MeshBuilder()
    # holdfast: root-like radix branches
    for k in range(5):
        a = k / 5 * math.tau + 0.3
        mb.add(nh.tube([(0, 0, 0.03), (math.cos(a) * 0.09, math.sin(a) * 0.09, 0.018),
                        (math.cos(a + 0.35) * 0.17, math.sin(a + 0.35) * 0.17, 0.006)],
                       [0.024, 0.014, 0.0], sides=5), DARK)
    # long slender stem of short columnals, gentle sway, slightly thicker at the base
    n = 22
    pts = [Vector((0.07 * math.sin(t * 2.4) * t, 0.0, 0.02 + STEM_H * t)) for t in [i / n for i in range(n + 1)]]
    mb.add(nh.tube(pts, [STEM_R * (1.25 - 0.3 * i / n) for i in range(n + 1)], sides=7), _stem_col)
    top = pts[-1]
    # small conical cup
    rings = 5
    cpts, crad = [], []
    for i in range(rings + 1):
        h = i / rings
        cpts.append(top + Vector((0, 0, CUP_H * h)))
        crad.append(STEM_R * 1.0 + (CUP_R - STEM_R) * h ** 0.9)
    mb.add(nh.tube(cpts, crad, sides=15, cap_end=False),
           lambda co, nn: nh.lerp(BODY, DARK, 0.4 * nh.smoothstep(0.85, 1.0, abs(math.cos(math.atan2(co.y, co.x) * 2.5)))))
    rim = top + Vector((0, 0, CUP_H))
    mb.add(nh.ellipsoid(tuple(rim), (CUP_R * 0.95, CUP_R * 0.95, CUP_H * 0.25), subdivisions=2), DARK)
    # plicate anal sac: a ridged tube rising in the posterior interray inside the crown
    sac = [rim + Vector((0, CUP_R * 0.3, 0)), rim + Vector((0, 0.035, 0.12)), rim + Vector((0, 0.03, 0.26)),
           rim + Vector((0, 0.01, 0.34))]
    mb.add(nh.tube(sac, [0.022, 0.024, 0.018, 0.0], sides=10),
           lambda co, nn: nh.lerp(BODY, DARK, 0.5 * nh.smoothstep(0.6, 1.0, 0.5 + 0.5 * math.sin(co.z * 200.0))))
    # five rays, each forking 3 times -> 40 arms in an open funnel
    for k in range(5):
        a = k / 5 * math.tau - math.pi / 2 + math.pi / 5
        out = Vector((math.cos(a), math.sin(a), 0))
        d = (out * 0.42 + Vector((0, 0, 1.0))).normalized()
        _arm(mb, rim + out * CUP_R * 0.85, d, ARM_LEN, 0.026, 0, out)
    return ec._finish(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **ec.VIEWS)
