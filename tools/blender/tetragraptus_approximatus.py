"""
Procedural Tetragraptus approximatus (Early Ordovician, Floian, planktonic graptolite;
its first appearance defines the base of the Floian Stage) for the map (Drift style).

A small floating colony shaped like a long narrow H: four slender horizontal stipes, two
from each end of a short funicle, bending sharply out and running parallel in pairs
5-8 mm apart ("approximate" pairs). Each stipe is a
common canal along which inclined thecal tubes bud in a row, all opening on the same
(lower) side with dark apertures. A fine nema thread rises from the sicula. Pale amber,
modelled thick so it reads on the map (see didymograptellus_eobifidus.py).

Usage:
  blender --background --python tools/blender/tetragraptus_approximatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TetragraptusApproximatus.fbx (pivot at the colony centre)
"""

import math
import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

AMBER = (0.82, 0.58, 0.28)
AMBER_PALE = (0.95, 0.80, 0.50)
AMBER_DARK = (0.44, 0.26, 0.10)
THREAD = (0.90, 0.82, 0.64)

STIPE_LEN = 0.85      # each stipe; real stipes 20-45+ mm, ~1 mm wide, 8-10 thecae per 10 mm
THECAE = 18
HALF_GAP = 0.11       # half the funicle: the two parallel stipes of a pair run 5-8 mm apart
# H-shaped colony: from each end of the funicle two stipes bend sharply out to +X and -X
STIPES = ((1, 1), (1, -1), (-1, 1), (-1, -1))


def fusellar(co, n):
    band = 0.5 + 0.5 * math.sin((co.x + co.y) * 150.0)
    return nh.lerp(AMBER, AMBER_PALE, 0.2 + 0.45 * band)


def build():
    mb = nh.MeshBuilder()
    # sicula: short cone, aperture down
    mb.add(nh.tube([Vector((0, 0, 0.03)), Vector((0, 0, -0.03)), Vector((0, 0, -0.09))],
                   [0.008, 0.016, 0.022], sides=10), fusellar)
    mb.add(nh.tube([Vector((0, 0, -0.087)), Vector((0, 0, -0.097))], [0.024, 0.024], sides=10), AMBER_DARK)
    pts = [Vector((0.01 * math.sin(k * 0.8), 0.0, 0.03 + 0.22 * k / 6)) for k in range(7)]
    mb.add(nh.tube(pts, [0.005] * 6 + [0.0], sides=4, cap_start=False), THREAD)
    # funicle: the short crossbar of the H, carrying the sicula at its middle
    mb.add(nh.tube([Vector((0, -HALF_GAP, -0.02)), Vector((0, 0, -0.02)), Vector((0, HALF_GAP, -0.02))],
                   [0.014, 0.016, 0.014], sides=8), fusellar)
    down = Vector((0, 0, -1))
    for sx, sy in STIPES:
        # sharp bend out of the funicle end, then straight and parallel to its partner
        def at(t):
            bend = 1 - math.exp(-t / 0.035)
            return Vector((sx * STIPE_LEN * t, sy * (HALF_GAP + 0.035 * bend), -0.02 - 0.015 * t * t))
        path = [at(0.0), at(0.02), at(0.06)] + [at(k / 8) for k in range(1, 9)]
        mb.add(nh.tube(path, [0.015] * (len(path) - 1) + [0.011], sides=8), fusellar)
        d = Vector((sx, 0, 0))
        for k in range(THECAE):
            t = (k + 0.6) / (THECAE + 0.4)
            base = at(t)
            g = 1.0 - 0.15 * t
            # theca: inclined ~40 deg to the stipe, free for half its length, aperture down/out
            p1 = base + d * 0.022 * g + down * 0.010 * g
            ap = base + d * 0.042 * g + down * 0.032 * g
            mb.add(nh.tube([base, p1, ap], [0.010 * g, 0.012 * g, 0.014 * g], sides=6,
                           cap_start=False, cap_end=False), fusellar)
            ld = (ap - p1).normalized()
            mb.add(nh.tube([ap - ld * 0.003, ap + ld * 0.004], [0.0145 * g, 0.016 * g], sides=6,
                           cap_start=True, cap_end=False), AMBER_DARK)
    obj = mb.to_object("TetragraptusApproximatus", roughness=0.35)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, "TetragraptusApproximatus", views=((30, 35), (0, 85), (90, 10)))
