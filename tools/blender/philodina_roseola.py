"""
Philodina roseola, a bdelloid rotifer: a tiny, rosy, translucent animal whose spindle-shaped
body telescopes in ring-like pseudosegments, from the head with its two ciliated wheel discs
(the corona, spread for feeding, each fringed with a crown of beating cilia) and a pair of red
eyespots on the short rostrum, back through the plump trunk with its pinkish gut, to a
tapering foot ending in two spurs and small toes. Drift style: pivot at the centre, faces -Y.

Output: Assets/Resources/Models/Species/BdelloidRotifer.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.94, 0.78, 0.74)
FOLD = (0.80, 0.56, 0.54)
GUT = (0.82, 0.42, 0.40)
DISC = (0.96, 0.86, 0.80)
CILIA = (0.99, 0.96, 0.92)
EYE = (0.85, 0.08, 0.06)

# (y, radius) profile from the neck (front, -Y) to the toes
PROFILE = [(-0.42, 0.10), (-0.32, 0.13), (-0.20, 0.18), (-0.05, 0.24), (0.10, 0.25), (0.24, 0.21),
           (0.36, 0.15), (0.48, 0.10), (0.60, 0.07), (0.72, 0.05), (0.82, 0.035)]


def build():
    mb = nh.MeshBuilder()
    pts, radii = [], []
    for (y0, r0), (y1, r1) in zip(PROFILE, PROFILE[1:]):
        for k in range(6):
            u = k / 6
            pts.append(Vector((0, y0 + (y1 - y0) * u, 0.02 * math.sin((y0 + (y1 - y0) * u) * 3))))
            # pseudosegment folds: each section swells, pinches at its back edge
            radii.append((r0 + (r1 - r0) * u) * (0.9 + 0.1 * math.sin(u * math.pi)))
    pts.append(Vector((0, PROFILE[-1][0], 0)))
    radii.append(0.02)

    def col(co, n):
        c = BODY
        if -0.15 < co.y < 0.35 and n.z > -0.2:
            c = nh.lerp(BODY, GUT, 0.45)
        y = co.y
        for yy, _ in PROFILE:
            if abs(y - yy) < 0.012:
                c = FOLD
        return c
    mb.add(nh.tube(pts, radii, sides=14), col)
    # rostrum with two red eyespots
    mb.add(nh.ellipsoid((0, -0.47, 0.06), (0.05, 0.08, 0.05), subdivisions=2), BODY)
    for s in (-1, 1):
        mb.add(nh.ellipsoid((s * 0.03, -0.52, 0.09), (0.016,) * 3, subdivisions=1), EYE)
    # the two wheel discs on short stalks, facing forward
    for s in (-1, 1):
        cen = Vector((s * 0.15, -0.55, -0.01))
        mb.add(nh.tube([Vector((s * 0.05, -0.40, 0)), cen + Vector((0, 0.03, 0))], [0.07, 0.07], sides=10), BODY)
        disc = nh.uv_ellipsoid(cen, (0.13, 0.03, 0.13), segments=18, rings=6)
        mb.add(disc, DISC)
        for k in range(22):
            a = k / 22 * math.tau
            o = Vector((math.cos(a), 0, math.sin(a)))
            base = cen + o * 0.125
            tip = cen + o * 0.18 + Vector((0, -0.04, 0))
            mb.add(nh.tube([base, tip], [0.008, 0.0], sides=3), CILIA, smooth=False)
    # spurs and toes on the foot
    for s in (-1, 1):
        mb.add(nh.tube([Vector((s * 0.03, 0.56, 0)), Vector((s * 0.09, 0.66, -0.02))], [0.02, 0.0], sides=5), FOLD)
        mb.add(nh.tube([Vector((s * 0.015, 0.80, 0)), Vector((s * 0.04, 0.90, 0))], [0.015, 0.0], sides=5), FOLD)
    return ec.centre(mb.to_object("BdelloidRotifer", roughness=0.3))


if __name__ == "__main__":
    nh.run(build, "BdelloidRotifer", background=(0.08, 0.14, 0.16), views=((35, 30), (90, 5), (-30, 20)))
