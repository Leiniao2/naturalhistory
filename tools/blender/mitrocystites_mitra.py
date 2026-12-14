"""
Procedural Mitrocystites mitra (Middle Ordovician mitrate stylophoran, Bohemia) for map
colonies (Fixed style).

One of the strangest echinoderms: no five-fold symmetry at all. A flattened, mitre-shaped
body (theca) a few centimetres long, flat underneath and gently domed on top, armoured with
large plates, bearing a single jointed appendage, the aulacophore, at its front: a stout,
ringed base, then a short stiff piece and a long tapering arm with a groove roofed by
little cover plates, used to gather food (some even argue the animal was an early
chordate relative). It lay on the soft sea floor with its arm curving down to the mud (only the animal is
modelled, no mud).
Pale ochre with darker sutures. Pivot on the sea floor (z = 0), facing -Y.

Usage:
  blender --background --python tools/blender/mitrocystites_mitra.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MitrocystitesMitra.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b2_ordovician_kit as kit  # noqa: E402

NAME = "MitrocystitesMitra"
PLATE = (0.82, 0.68, 0.44)
PLATE_DARK = (0.62, 0.48, 0.28)
SUTURE = (0.34, 0.24, 0.14)
ARM = (0.74, 0.60, 0.38)
ARM_DARK = (0.46, 0.34, 0.20)


Y0, Y1 = -0.45, 0.35   # theca front (aulacophore end) .. back


def half_w(y):
    """Theca outline: nearly parallel-sided box-like mitre, a little narrower at the
    aulacophore end, with rounded back corners."""
    t = (y - Y0) / (Y1 - Y0)
    if t < 0 or t > 1:
        return 0.0
    w = 0.19 + 0.10 * nh.smoothstep(0.0, 0.35, t) + 0.02 * t
    w *= max(0.0, 1 - max(0.0, (t - 0.86) / 0.14) ** 2) ** 0.5
    return max(0.0, w)


def outline(n=64):
    """Star-shaped outline around the theca centre (polar march, outline sampled densely)."""
    cy = (Y0 + Y1) / 2
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        dx, dy = math.sin(a), -math.cos(a)
        lo, hi = 0.0, 1.0          # bisect the boundary along the ray
        for _ in range(30):
            m = (lo + hi) / 2
            x, y = dx * m, cy + dy * m
            if Y0 <= y <= Y1 and abs(x) <= half_w(y):
                lo = m
            else:
                hi = m
        pts.append((dx * lo, cy + dy * lo))
    return pts


def theca_h(x, y, rho):
    t = (y - Y0) / (Y1 - Y0)
    h = 0.17 * (1 - rho ** 2) ** 0.5
    h *= 0.8 + 0.2 * math.sin(min(1.0, max(0.0, t)) * math.pi)
    return h + 0.015


def theca():
    """Domed upper surface, nearly flat underside, edges rounded to a thin margin."""
    pts = outline()
    c = (0.0, (Y0 + Y1) / 2)
    bm = bmesh.new()
    rings = 14
    n = len(pts)
    top, bot = [], []
    for k in range(1, rings + 1):
        rho = k / rings
        rt, rb = [], []
        for (ox, oy) in pts:
            x, y = c[0] + (ox - c[0]) * rho, c[1] + (oy - c[1]) * rho
            h = theca_h(x, y, rho)
            rt.append(bm.verts.new((x, y, h + 0.008)))
            rb.append(bm.verts.new((x, y, 0.015 + 0.012 * (1 - rho ** 2) - 0.008)))
        top.append(rt)
        bot.append(rb)
    ct = bm.verts.new((c[0], c[1], theca_h(*c, 0.0) + 0.008))
    cb = bm.verts.new((c[0], c[1], 0.019))
    for j in range(n):
        j2 = (j + 1) % n
        bm.faces.new([ct, top[0][j], top[0][j2]])
        bm.faces.new([cb, bot[0][j2], bot[0][j]])
        for k in range(rings - 1):
            bm.faces.new([top[k][j], top[k + 1][j], top[k + 1][j2], top[k][j2]])
            bm.faces.new([bot[k][j2], bot[k + 1][j2], bot[k + 1][j], bot[k][j]])
        bm.faces.new([top[-1][j], bot[-1][j], bot[-1][j2], top[-1][j2]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def theca_col(co, n):
    # big marginal frame plates and a few large central plates, darker sutures
    w = half_w(co.y) or 1e-3
    u = co.x / w
    t = (co.y - Y0) / (Y1 - Y0)
    c = PLATE
    for r in (0.22, 0.5, 0.78):
        c = nh.lerp(c, SUTURE, 1 - nh.smoothstep(0.0, 0.015, abs(t - r)))
    c = nh.lerp(c, SUTURE, (1 - nh.smoothstep(0.0, 0.05, abs(u))) * (t > 0.22))
    c = nh.lerp(c, SUTURE, 1 - nh.smoothstep(0.0, 0.05, abs(abs(u) - 0.62)))
    c = nh.lerp(c, PLATE_DARK, 0.5 * nh.smoothstep(0.75, 0.95, abs(u)))
    if n.z < -0.5:
        c = PLATE_DARK
    return c


def ringed(co, a, freq):
    return nh.lerp(ARM, ARM_DARK, 0.65 * nh.smoothstep(0.7, 1.0, 0.5 + 0.5 * math.sin((co.y - a) * freq)))


def build():
    mb = nh.MeshBuilder()
    mb.add(theca(), theca_col)
    # posterior processes: a pair of short curved spines at the back corners
    for sx in (-1, 1):
        mb.add(nh.tube([(sx * 0.27, Y1 - 0.08, 0.05), (sx * 0.31, Y1 + 0.02, 0.04),
                        (sx * 0.29, Y1 + 0.12, 0.03), (sx * 0.24, Y1 + 0.18, 0.025)],
                       [0.035, 0.026, 0.014, 0.0], sides=8), PLATE_DARK)
    # aulacophore: broad imbricate-ringed proximal part tapering like a cone, short stiff
    # stylocone, then the long slender distal arm with cover plates, curving to the mud
    y0, y1 = Y0 + 0.03, Y0 - 0.32
    nr = 8
    for i in range(nr):   # imbricate rings: each a short frustum flaring at its distal rim
        ya = y0 + (y1 - y0) * i / nr
        yb = y0 + (y1 - y0) * (i + 1.25) / nr
        ra = 0.15 - 0.10 * i / nr
        rb = 0.15 - 0.10 * (i + 1.25) / nr
        za = 0.11 - 0.015 * i / nr
        mb.add(nh.tube([Vector((0, ya, za)), Vector((0, (ya + yb) / 2, za)), Vector((0, yb, za))],
                       [ra * 0.9, ra * 1.02, rb * 0.8], sides=16, scale_xy=(1.0, 0.62)),
               lambda co, n, ya=ya, yb=yb: nh.lerp(ARM, ARM_DARK, 0.6 * nh.smoothstep(0.6, 1.0, (co.y - ya) / (yb - ya))))
    sty = [Vector((0, y1 + 0.02, 0.095)), Vector((0, y1 - 0.09, 0.09))]
    mb.add(nh.tube(sty, [0.05, 0.035], sides=10), ARM_DARK)
    ys = y1 - 0.09
    arm = [Vector((0, ys, 0.09)), Vector((0.01, ys - 0.15, 0.08)), Vector((0.03, ys - 0.30, 0.055)),
           Vector((0.05, ys - 0.43, 0.03)), Vector((0.06, ys - 0.53, 0.012))]
    mb.add(nh.tube(arm, [0.033, 0.027, 0.02, 0.012, 0.0], sides=8),
           lambda co, n: ringed(co, 0.0, 230))
    return kit.finish_fixed(mb, NAME)


if __name__ == "__main__":
    nh.run(build, NAME, **kit.VIEWS)
