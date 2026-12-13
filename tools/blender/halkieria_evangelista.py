"""
Procedural Halkieria evangelista (early Cambrian, Sirius Passet, Greenland, ~8 cm).

An elongate, slug-like animal with a flat sole, its whole back armoured with a coat of mail of
small, overlapping, leaf-shaped sclerites set in rows (bigger, upturned blade-like ones along
the flanks), and a rounded, growth-ringed shell plate at each end of the back, the front one
smaller. Bronze-grey sclerites, paler shells with darker growth rings, pale sole.
Swim style (a slow seafloor crawler): pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/halkieria_evangelista.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Halkieria.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.40, 0.34, 0.26)
SOLE = (0.80, 0.70, 0.58)
SCL = (0.56, 0.50, 0.40)
SCL_EDGE = (0.78, 0.72, 0.58)
FLANK = (0.48, 0.40, 0.28)
SHELL = (0.86, 0.78, 0.62)
RING = (0.56, 0.46, 0.32)
# After Conway Morris & Peel 1995 (fossil refs: Commons "Halkieria.jpg") and the scale-zone
# diagram (Commons "Halkieria scale zones color coded"): elongate slug, w/l ~0.34, cross
# section a rounded trapezoid (flat palmate top, sloping cultrate flanks, a flared margin of
# siculate spines), ~2000 small imbricated sclerites, a small cap shell at the front and a
# larger, broader shell with concentric growth lines at the rear.
L, W, H = 0.5, 0.17, 0.10
NU, NV = 84, 42
ROWS = 46            # sclerite rows along the body (per side, imbricated toward the rear)


def half_w(u):
    return W * max(0.0, 1 - abs(u) ** 4.5) ** (1 / 4.5)


def half_h(u):
    return H * max(0.0, 1 - abs(u) ** 3.5) ** (1 / 3.5)


def section(u, a):
    """a in [0, 2pi): 0 = right margin, pi/2 = top, pi = left margin, 3pi/2 = sole."""
    w, h = half_w(u), half_h(u)
    c, sn = math.cos(a), math.sin(a)
    if sn >= 0:
        x = w * math.copysign(abs(c) ** 0.75, c)
        z = 0.008 + (h - 0.008) * sn ** 0.55
        # imbricated sclerite steps: rows slanting back toward the flanks
        col = int(abs(c) ** 0.75 * 9)
        ph = (u * ROWS * 0.5 + abs(c) * 3.0 + 0.5 * (col % 2)) % 1.0
        bump = 0.005 * (ph ** 1.6) * min(1.0, sn * 4 + 0.3)
        z += bump * sn
        x += bump * c
    else:
        x = w * 0.96 * math.copysign(abs(c) ** 0.6, c)
        z = 0.008 * (1 + sn)          # flat sole
    return Vector((x, u * L, z))


def top_z(x, y):
    u = max(-0.999, min(0.999, y / L))
    w, h = half_w(u), half_h(u)
    c = min(1.0, abs(x) / max(w, 1e-4)) ** (1 / 0.75)
    sn = math.sqrt(max(0.0, 1 - c * c))
    return 0.008 + (h - 0.008) * sn ** 0.55


def build():
    mb = nh.MeshBuilder()
    bm = bmesh.new()
    rows = []
    for i in range(NU + 1):
        u = -0.995 + 1.99 * i / NU
        rows.append([bm.verts.new(section(u, k / NV * math.tau)) for k in range(NV)])
    for a, b in zip(rows, rows[1:]):
        for k in range(NV):
            q = (k + 1) % NV
            bm.faces.new([a[k], b[k], b[q], a[q]])
    for ring, rev in ((rows[0], False), (rows[-1], True)):
        c = bm.verts.new(sum((v.co for v in ring), Vector()) / NV)
        for k in range(NV):
            q = (k + 1) % NV
            f = [ring[k], ring[q], c]
            bm.faces.new(list(reversed(f)) if rev else f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def body_col(co, n):
        u = co.y / L
        w = max(half_w(u), 1e-3)
        sx = abs(co.x) / w
        if co.z < 0.006:
            return SOLE
        cx = min(1.0, sx) ** (1 / 0.75)
        ph = (u * ROWS * 0.5 + cx * 3.0 + 0.5 * (int(sx * 9) % 2)) % 1.0
        shade = 0.35 * nh.smoothstep(0.75, 1.0, ph)
        zone = nh.lerp(SCL, FLANK, nh.smoothstep(0.35, 0.6, sx))         # palmate -> cultrate
        zone = nh.lerp(zone, SCL_EDGE, nh.smoothstep(0.85, 1.0, sx))      # siculate margin
        return nh.lerp(zone, BODY, shade)

    mb.add(bm, body_col)
    # siculate spines fringing the margin, pointing out and back
    n = 52
    for i in range(n):
        u = -0.93 + 1.86 * (i + 0.5) / n
        w = half_w(u)
        for sd in (-1, 1):
            p = Vector((sd * w * 0.97, u * L, 0.01))
            mb.add(ec.spike(p, p + Vector((sd * 0.03, 0.014, -0.004)), r=0.0055, sides=3), SCL_EDGE, smooth=False)
    for u in (-0.985, 0.985):
        for k in range(-3, 4):
            a = math.radians(k * 22)
            p = Vector((math.sin(a) * W * 0.5, u * L, 0.01))
            d = Vector((math.sin(a) * 0.5, math.copysign(1, u) * math.cos(a), -0.1)).normalized()
            mb.add(ec.spike(p, p + d * 0.025, r=0.005, sides=3), SCL_EDGE, smooth=False)

    def shell(y, rx, ry, h, apex, rings):
        """limpet-like cap with concentric growth lines, apex shifted toward apex (y)."""
        sh = nh.uv_ellipsoid((0, 0, 0), (rx, ry, h), segments=28, rings=14)
        for v in sh.verts:
            rr = math.hypot(v.co.x / rx, v.co.y / ry)
            x, yy = v.co.x, v.co.y + y
            base = top_z(x, yy)
            if v.co.z < 0:
                v.co.z = base - 0.008
            else:
                # low dome draped on the back, thin edge
                v.co.z = base + 0.003 + h * max(0.0, 1 - rr * rr) ** 0.7
            v.co.y = yy

        def col(co, n, y=y):
            rr = math.hypot(co.x / rx, (co.y - y) / ry)
            return nh.lerp(SHELL, RING, nh.smoothstep(0.55, 1.0, math.cos(rr * math.pi * rings) * 0.5 + 0.5) * 0.6)
        mb.add(sh, col)
    shell(-0.405, 0.08, 0.085, 0.032, -0.35, 6)     # small anterior cap shell
    shell(0.355, 0.135, 0.14, 0.042, -0.45, 9)       # larger posterior shell
    return ec.centre(mb.to_object("Halkieria", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "Halkieria")
