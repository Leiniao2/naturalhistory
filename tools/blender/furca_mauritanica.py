"""
Procedural Furca mauritanica (Early Ordovician marrellomorph arthropod of the Fezouata
biota, Morocco) for map colonies (Swim style).

A small, delicate arthropod a few centimetres across, a late relative of the Cambrian
Marrella: a flat, rounded head shield from which three pairs of long, slender spines
spread out sideways and backwards, each forking and bearing short side branches (furca
is Latin for fork), so the animal looked like a lacy, many-pointed star. Under the shield
a short body of many small segments carried feathery limbs, with long antennae in front.
It probably lived and fed just above the sea floor. Pale amber shield, translucent spines.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/furca_mauritanica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/FurcaMauritanica.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b2_ordovician_kit as kit  # noqa: E402

NAME = "FurcaMauritanica"
SHIELD = (0.84, 0.60, 0.32)
SHIELD_DARK = (0.58, 0.36, 0.18)
RACHIS = (0.72, 0.44, 0.20)
SETA = (0.90, 0.70, 0.44)
SETA_TIP = (0.46, 0.30, 0.18)
BODY = (0.70, 0.48, 0.30)
LIMB = (0.90, 0.72, 0.52)
EYE = (0.40, 0.24, 0.13)

# Fezouata marrellid (Laibl et al. 2023; Van Roy's "Furca mauretanica"): a small, elongated
# subtrapezoidal head shield (~0.25 of the overall length) with three pairs of long primary
# spines that sweep backwards, all fringed on both edges with long falcate secondary spines,
# so each looks like a feather plume (FossilEra and MHNT specimens, Wikipedia diagram).
# Spine centre lines as cubic Beziers in (x, y) for the right side (front = -y):
SPINES = [
    # anterolateral: from the front corners, arching out and forward, then curving back (outermost)
    (((0.07, -0.40), (0.30, -0.66), (0.54, -0.22), (0.38, 0.34)), 0.030, 0.125),
    # mediolateral: sub-lateral at first, then curving back
    (((0.10, -0.27), (0.30, -0.33), (0.30, -0.02), (0.21, 0.42)), 0.027, 0.115),
    # posterolateral: from the back margin, pointing back, curving slightly to the midline
    (((0.05, -0.15), (0.08, 0.02), (0.09, 0.26), (0.05, 0.46)), 0.024, 0.100),
]
SETAE = 40          # secondary spines per edge


def bez(P, t):
    return (P[0] * (1 - t) ** 3 + P[1] * 3 * t * (1 - t) ** 2 + P[2] * 3 * t * t * (1 - t) + P[3] * t ** 3)


def plume(mb, ctrl, sx, r, seta_len):
    """One primary spine: a tapering rachis drooping slightly towards the tip, fringed on both
    edges with falcate secondary spines angled towards the tip, longest mid-way."""
    P = [Vector((sx * x, y, 0.0)) for x, y in ctrl]
    n = 14
    pts = []
    for i in range(n + 1):
        t = i / n
        q = bez(P, t)
        q.z = 0.012 - 0.05 * t * t
        pts.append(q)
    mb.add(nh.tube(pts, [r * (1.0 - 0.85 * (i / n) ** 1.2) for i in range(n)] + [0.0], sides=8,
                   scale_xy=(1.0, 0.45)), RACHIS)   # broad, flattened primary spine
    for k in range(SETAE):
        t = 0.10 + 0.88 * (k + 0.5) / SETAE
        q = bez(P, t)
        q.z = 0.012 - 0.05 * t * t
        fwd = (bez(P, min(1.0, t + 0.01)) - bez(P, max(0.0, t - 0.01)))
        fwd.z = 0.0
        fwd.normalize()
        side = Vector((-fwd.y, fwd.x, 0.0))
        L = seta_len * (0.35 + 0.65 * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.6)
        for sg in (-1, 1):
            d = (side * sg * 0.88 + fwd * 0.48).normalized()
            p1 = q + d * L * 0.55 + Vector((0, 0, -0.004))
            p2 = q + (d * 0.85 + fwd * 0.32).normalized() * L + Vector((0, 0, -0.01))
            mb.add(nh.tube([q, p1, p2], [0.0055, 0.0040, 0.0], sides=3),
                   lambda co, nrm, q=q, L=L: nh.lerp(SETA, SETA_TIP, nh.smoothstep(0.3 * L, L, (co - q).length)))


def shield():
    """Elongated subtrapezoidal head shield: narrower in front, gently domed, with a low
    median ridge and small eye bulges near the mediolateral spine bases."""
    sh = nh.uv_ellipsoid((0, -0.27, 0.0), (0.115, 0.15, 0.045), 24, 10)
    for v in sh.verts:
        t = (v.co.y + 0.27) / 0.15          # -1 front .. 1 back
        v.co.x *= 0.78 + 0.22 * (t + 1) / 2
        v.co.x = math.copysign(abs(v.co.x) ** 0.95 * 0.115 ** 0.05, v.co.x)
    return sh


def build():
    mb = nh.MeshBuilder()
    mb.add(shield(), lambda co, n: nh.lerp(SHIELD, SHIELD_DARK,
                                          0.5 * nh.smoothstep(0.06, 0.12, abs(co.x)) + 0.3 * nh.smoothstep(0.0, 0.03, -n.z)))
    mb.add(nh.uv_ellipsoid((0, -0.26, 0.035), (0.03, 0.11, 0.02), 10, 6), SHIELD_DARK)   # median ridge
    for sx in (-1, 1):
        mb.add(nh.uv_ellipsoid((sx * 0.085, -0.24, 0.025), (0.022, 0.026, 0.016), 10, 6), EYE)  # eye bulge
        for ctrl, r, L in SPINES:
            plume(mb, ctrl, sx, r, L)
    # trunk of >22 small segments, diminishing backwards, partly under the shield, with
    # short feathery exopods
    y, w = -0.20, 0.060
    for i in range(24):
        mb.add(nh.uv_ellipsoid((0, y, -0.04), (w, 0.014, 0.010), 8, 4), BODY if i % 2 else LIMB)
        if i % 2 == 0:
            for sx in (-1, 1):
                b = Vector((sx * w * 0.9, y, -0.035))
                mb.add(nh.tube([b, b + Vector((sx * 0.045, 0.02, -0.006))], [0.006, 0.0], sides=3), LIMB)
        y += 0.020
        w = max(0.010, w * 0.93)
    # long antennules from under the front of the shield
    for sx in (-1, 1):
        p = Vector((sx * 0.03, -0.40, -0.02))
        mb.add(nh.tube([p, p + Vector((sx * 0.04, -0.10, 0.0)), p + Vector((sx * 0.10, -0.20, 0.01))],
                       [0.008, 0.005, 0.0], sides=4), LIMB)
    return kit.finish_swim(mb, NAME, roughness=0.45)


if __name__ == "__main__":
    nh.run(build, NAME, **kit.SWIM_VIEWS)
