"""
Procedural Panenka canadensis (a Devonian bivalve of eastern North America, family
Praecardiidae) for map colonies (Fixed).

Big, round, strongly swollen thin-shelled clams about 6-8 cm across with the beaks in the middle
of the hinge, covered by many fine, crowded radial ribs. They lay reclined on the soft mud of
the Devonian sea floor on one valve, the gape just clear of the mud, filtering water: three
shells tilted as they lay (no mud modelled, only the animals). Pivot on the sea floor, facing -Y.

Usage:
  blender --background --python tools/blender/panenka_canadensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PanenkaCanadensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_bivalves_shell as sh  # noqa: E402

NAME = "PanenkaCanadensis"
# living colour unknown (inferred): a dull tan-brown periostracum, paler worn beaks
SHELL = (0.68, 0.58, 0.44)
GROOVE = (0.42, 0.34, 0.25)
BAND = (0.52, 0.42, 0.30)
BEAK = (0.82, 0.76, 0.64)

# Ovate, slightly oblique outline (Barrande pl. 336; NM Prague P. bohemica): the beak projects
# above a short hinge just in front of the middle, the margin is a broad rounded oval below.
UMBO = (-0.04, 0.44)  # rib centre = inflation peak, so the mesh rays run along the ribs (no moire)
OUT = sh.outline_from_pts([(-0.04, 0.55), (-0.20, 0.45), (-0.40, 0.28), (-0.50, 0.02), (-0.44, -0.27),
                           (-0.20, -0.45), (0.10, -0.47), (0.38, -0.33), (0.49, -0.04), (0.42, 0.24), (0.18, 0.44)])
# Many fine crowded radial ribs: ~11 per radian (~32 over the fan), each spread over ~4 of the
# 264 margin vertices (was 40/rad on 120 vertices: aliased into ~25 broad false zebra stripes).
N_A = 264
RIBS = N_A // 4      # whole rib cycles round the margin parameter (~50 over the visible fan)
# The valve mesh is a fan of rays from the peak to margin points spaced evenly in the outline's
# angle a about the origin. Ribs are put in that parameter (angle about the peak -> a), so every
# rib spans exactly 4 vertices: no moire, at any position on the valve.
_TAB = sorted((math.atan2(OUT(a) * math.sin(a) - UMBO[1], OUT(a) * math.cos(a) - UMBO[0]), a)
              for a in (j / 1440 * math.tau for j in range(1440)))


def rib(u, v):
    q = math.atan2(v - UMBO[1], u - UMBO[0])
    lo, hi = 0, len(_TAB) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _TAB[mid][0] <= q:
            lo = mid
        else:
            hi = mid
    (q0, a0), (q1, a1) = _TAB[lo], _TAB[hi]
    f = 0.0 if q1 == q0 else min(1.0, max(0.0, (q - q0) / (q1 - q0)))
    if abs(a1 - a0) > math.pi:
        a1 += math.tau if a1 < a0 else -math.tau
    return 0.5 + 0.5 * math.cos((a0 + f * (a1 - a0)) * RIBS)


def sculpt(u, v, t):
    return 0.007 * (rib(u, v) - 0.5) * nh.smoothstep(0.15, 0.5, t)


def col(p, n):
    u, v = p.y, p.z
    d = sh.dist(u, v, UMBO)
    c = nh.lerp(GROOVE, SHELL, 0.6 + 0.4 * nh.smoothstep(0.2, 0.8, rib(u, v)))
    c = nh.lerp(c, BAND, 0.45 * nh.smoothstep(0.7, 1.0, 0.5 + 0.5 * math.sin(d * 26 + noise.noise(p * 5))))
    c = nh.lerp(c, BEAK, nh.smoothstep(0.14, 0.04, d))
    return nh.lerp(c, (0.30, 0.26, 0.22), nh.smoothstep(0.02, 0.008, abs(p.x)))


def build():
    mb = nh.MeshBuilder()
    for x, y, yaw, lean, k in ((0.05, -0.25, -30, 60, 1.0), (-0.50, 0.35, 60, 55, 0.7), (0.45, 0.40, -120, 62, 0.75)):
        m = (Matrix.Translation((x, y, 0.20 * k)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @
             Matrix.Rotation(math.radians(lean), 4, "Y") @ Matrix.Scale(k * 0.75, 4))
        sh.clam(mb, m, OUT, 0.24, col, peak=UMBO, power=0.40, sculpt=sculpt, n_r=6, n_a=N_A, inner=False)
    return sh.finish_buried(mb, NAME, roughness=0.6)


if __name__ == "__main__":
    nh.run(build, NAME, **sh.VIEWS)
