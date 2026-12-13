"""
Procedural Pteridinium simplex (Ediacaran petalonamid / erniettomorph, Nama Group, Namibia) for
the map, Fixed style.

An elongate, canoe-shaped body (12 cm, sizeCm 12) of three vanes joined along a common midline
seam (Wikipedia; Grazhdankin & Seilacher 2002; Elliott et al. 2016): the two outer vanes bow out
and curve back inward at their free edges like the sides of a canoe, the central vane stands up
between them, giving a W-shaped cross-section. Each vane is one continuous sheet quilted into
narrow, parallel tube-like units running across it (about 3-4 mm wide, keeping their width), the
units of neighbouring vanes offset in a zig-zag. Width stays nearly constant along most of the body
and tapers only near the ends. It lived semi-infaunally, so the keel and the lower third are
buried and only the vane edges stand above the sand. Sandy ochre with darker unit grooves.
Faces -Y (long axis along Y), pivot on the seabed.

Output: Assets/Resources/Models/Species/Pteridinium.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

CREST = (0.82, 0.70, 0.50)
TUBE = (0.70, 0.58, 0.40)
GROOVE = (0.36, 0.28, 0.18)
SEAM = (0.42, 0.33, 0.22)

LENGTH = 0.12         # sizeCm 12
WIDTH = 0.022         # half-width of the outer vanes at their widest (w/l ~0.37)
HEIGHT = 0.034        # vane height above the keel
UNITS = 32            # tube units along each vane (~3.75 mm)
SINK = 0.36           # fraction of the height buried
NU = 8                # grid points up each face of a vane
ROWS_PER = 3


def envelope(s):
    """Height/width factor along the body (s = -1..1): nearly constant, tapering at the ends."""
    return max(0.0, 1.0 - abs(s) ** 3.5) ** 0.55


def curve(side, u, e):
    """Cross-section of a vane at height fraction u (0 keel .. 1 free edge): (x, z, dx, dz)."""
    if side == 0:
        return 0.0, HEIGHT * 0.95 * e * u, 0.0, 1.0
    a = math.pi * 0.78 * u
    x = side * WIDTH * e * math.sin(a)
    z = HEIGHT * e * u
    dx = side * WIDTH * e * math.pi * 0.78 * math.cos(a)
    return x, z, dx, HEIGHT * e


def vane(side, offset):
    rows = []
    n = UNITS * ROWS_PER
    for j in range(n + 1):
        s = -1.0 + 2.0 * j / n
        e = max(envelope(s), 0.02)
        y = s * LENGTH * 0.5
        row = []
        loop = [(k / (NU - 1), 1) for k in range(NU)] + [(1 - k / (NU - 1), -1) for k in range(1, NU - 1)]
        for u, face in loop:
            x, z, dx, dz = curve(side, u, e)
            ln = math.hypot(dx, dz) or 1.0
            nx, nz = dz / ln, -dx / ln                         # sheet normal in the cross-section
            ph = (s + 1.0) * 0.5 * UNITS + offset + 0.25 * u * u   # units curve slightly at the edge
            p = ph - math.floor(ph)
            tube = math.sin(math.pi * p) ** 0.6
            t = LENGTH * 0.008 * (0.30 + 0.70 * tube) * (1.0 - 0.5 * u ** 3) * e
            co = Vector((x + face * nx * t, y, z + face * nz * t))
            c = nh.lerp(GROOVE, TUBE, nh.smoothstep(0.0, 0.55, tube))
            c = nh.lerp(c, CREST, nh.smoothstep(0.75, 1.0, tube) * 0.7)
            c = nh.lerp(c, SEAM, nh.smoothstep(0.15, 0.0, u) * 0.6)
            k = 1.0 + 0.06 * noise.noise(co * 90.0 + Vector((side * 3.0, 0, 0)))
            row.append((co, tuple(min(1.0, a * k) for a in c)))
        rows.append(row)
    return ep.grid(rows, closed=True)


def build():
    mb = nh.MeshBuilder()
    for side, offset in ((-1, 0.0), (0, 0.5), (1, 0.0)):   # zig-zag: central units offset by half
        bm, vcol = vane(side, offset)
        for v in bm.verts:
            v.co.z = max(v.co.z - HEIGHT * SINK, -0.0004)   # buried part flattened at the sand line
        ep.add(mb, (bm, vcol))
    return ep.finish(mb, "Pteridinium")


if __name__ == "__main__":
    ep.export(build, "Pteridinium", views=((35, 40), (0, 80)))
