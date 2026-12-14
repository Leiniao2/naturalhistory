"""
Procedural Aulacoceras sulcatum (Late Triassic aulacocerid coleoid, ~50 cm with guard).

A squid-like relative of the belemnites from the Alpine seas of the Late Triassic: a
streamlined mantle with small fins, a head with large eyes and ten hooked arms, and inside
the back end a chambered shell sheathed in a long, slender, pointed guard (rostrum) whose
surface is scored with deep lengthwise grooves (sulcatum means "furrowed"). The guard
pokes out behind as a long spike. Faces -Y (arms forward), pivot at the body centre.

Output: Assets/Resources/Models/Species/Aulacoceras.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_foil as nf  # noqa: E402
import bmesh  # noqa: E402

PALE = (0.86, 0.70, 0.58)
DORSAL = (0.50, 0.28, 0.20)
SPOT = (0.34, 0.16, 0.10)
ARM = (0.72, 0.48, 0.38)
HOOK = (0.94, 0.90, 0.80)
GUARD = (0.82, 0.76, 0.62)
GROOVE = (0.42, 0.36, 0.26)
EYE = (0.03, 0.03, 0.05)
IRIS = (0.62, 0.56, 0.36)


def body_col(co, n):
    up = nh.smoothstep(-0.4, 0.6, n.z)
    c = nh.lerp(PALE, DORSAL, up * 0.85)
    sp = noise.noise(co * 24.0)
    return nh.lerp(c, SPOT, nh.smoothstep(0.30, 0.50, sp) * (0.3 + 0.5 * up))


def guard_col(co, n):
    a = math.atan2(co.z, co.x)
    g = 0.5 + 0.5 * math.cos(a * RIBS)
    return nh.lerp(GUARD, GROOVE, nh.smoothstep(0.75, 0.98, g))


RIBS = 10


def ribbed_guard(y0, y1, r0, rows=20, sides=40):
    """The rostrum: a long, slowly tapering cone scored by RIBS deep lengthwise grooves."""
    bm = bmesh.new()
    rings = []
    for i in range(rows + 1):
        t = i / rows
        y = y0 + (y1 - y0) * t
        r = r0 * (1.0 - t) ** 0.75 + 0.0008
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            g = 0.5 + 0.5 * math.cos(a * RIBS)
            rr = r * (1.0 - 0.14 * nh.smoothstep(0.65, 0.98, g) * min(1.0, 4.0 * (1.0 - t)))
            ring.append(bm.verts.new((rr * math.cos(a), y, rr * math.sin(a))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    c = bm.verts.new((0, y0, 0))
    for k in range(sides):
        bm.faces.new([rings[0][(k + 1) % sides], rings[0][k], c])
    tip = bm.verts.new((0, y1 + 0.004, 0))
    for k in range(sides):
        bm.faces.new([rings[-1][k], rings[-1][(k + 1) % sides], tip])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build():
    parts = nh.MeshBuilder()
    g = (0.5, 0.5, 0.5)
    # torpedo mantle, round in section, tapering smoothly onto the guard at the back
    parts.add(nh.tube([(0, -0.31, 0), (0, -0.20, 0), (0, -0.05, 0), (0, 0.10, 0), (0, 0.20, 0), (0, 0.28, 0),
                       (0, 0.33, 0)],
                      [0.080, 0.088, 0.088, 0.078, 0.060, 0.042, 0.030], sides=28), g)
    parts.add(nh.ellipsoid((0, -0.38, 0.0), (0.075, 0.09, 0.065), 3), g)
    for s in (-1, 1):
        parts.add(nh.ellipsoid((s * 0.05, -0.38, 0.015), (0.04, 0.045, 0.04), 3), g)
    parts.add(nh.ellipsoid((0, -0.47, 0.0), (0.055, 0.05, 0.05), 3), g)
    fused = parts.fuse(voxel=0.008, smooth=6, smooth_factor=0.5, max_tris=7000)
    mb = nh.MeshBuilder()
    mb.add(fused, body_col)
    # long grooved guard projecting behind
    mb.add(ribbed_guard(0.24, 0.92, 0.040), guard_col)
    # rhomboid aerofoil fins on the rear of the mantle (as in belemnites, inferred)
    for s in (-1, 1):
        fin = nf.foil((s * 0.045, 0.04, 0.0), (0, 1, 0), (s, 0, 0),
                      [(0.0, -0.02, 0.27), (0.04, 0.01, 0.255), (0.08, 0.06, 0.22), (0.115, 0.11, 0.185),
                       (0.13, 0.135, 0.165)], 0.018, rows=10, nc=9)
        mb.add(fin, lambda co, n: nh.lerp(PALE, DORSAL, 0.25 + 0.5 * nh.smoothstep(-0.3, 0.8, n.z)))
        c = Vector((s * 0.088, -0.385, 0.02))
        mb.add(nh.ellipsoid(c, (0.022, 0.032, 0.03), 2), lambda co, n, s=s: EYE if n.x * s > 0.5 else IRIS)
    # ten arms reaching forward with rows of pale hooks
    for k in range(10):
        a = k / 10 * math.tau + math.pi / 10
        L = 0.30 + 0.03 * math.cos(a * 2.0)
        pts, rad = [], []
        for i in range(11):
            t = i / 10
            spread = 0.04 * (1.0 + 1.0 * math.sin(t * math.pi * 0.85)) * (1.0 - 0.2 * t)
            pts.append((math.cos(a) * spread, -0.48 - L * t, math.sin(a) * spread * 0.9 - 0.015 * t))
            rad.append(0.016 * (1.0 - 0.85 * t) + 0.0015)
        rad[-1] = 0.0
        mb.add(nh.tube(pts, rad, sides=6, cap_start=False), ARM)
        for i in range(2, 9, 2):
            p = Vector(pts[i])
            inward = Vector((-math.cos(a), 0, -math.sin(a))) * rad[i]
            mb.add(nh.ellipsoid(tuple(p + inward), (0.004, 0.004, 0.004), 1), HOOK)
    return kit.finish(mb, "Aulacoceras", pivot="center", roughness=0.35)


if __name__ == "__main__":
    nh.run(build, "Aulacoceras", background=(0.05, 0.16, 0.22), views=((35, 25), (-90, 8), (150, 35)))
