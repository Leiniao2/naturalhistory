"""
Procedural Passaloteuthis bisulcata (Early Jurassic belemnite, known in exceptional detail
from the Holzmaden oil shale, Germany) for map colonies (Swim style, swims backward). A
squid-like coleoid about 35 cm long: a streamlined mantle with small fins, a head with large
eyes and ten arms bearing rows of tiny hooks, and inside the back end a bullet-shaped
internal guard (rostrum). Some individuals (probably males) also carry a pair of greatly
oversized hooks, nearly as long as a finger, on two of the arms - a weapon or display
structure unique among belemnites, shown here as a pair of pale curved hooks held forward of
the rest. Faces -Y (arms forward), pivot at the body centre.

Usage:
  blender --background --python tools/blender/passaloteuthis_bisulcata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PassaloteuthisBisulcata.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_foil as nf  # noqa: E402
import bmesh  # noqa: E402

PALE = (0.84, 0.68, 0.56)
DORSAL = (0.48, 0.26, 0.18)
SPOT = (0.32, 0.15, 0.10)
ARM = (0.70, 0.46, 0.36)
HOOK = (0.94, 0.90, 0.80)
MEGAHOOK = (0.97, 0.93, 0.84)
GUARD = (0.80, 0.74, 0.60)
GROOVE = (0.40, 0.34, 0.24)
EYE = (0.03, 0.03, 0.05)
IRIS = (0.60, 0.52, 0.30)

RIBS = 6


def body_col(co, n):
    up = nh.smoothstep(-0.4, 0.6, n.z)
    c = nh.lerp(PALE, DORSAL, up * 0.85)
    sp = noise.noise(co * 24.0)
    return nh.lerp(c, SPOT, nh.smoothstep(0.30, 0.50, sp) * (0.3 + 0.5 * up))


def guard_col(co, n):
    a = math.atan2(co.z, co.x)
    g = 0.5 + 0.5 * math.cos(a * RIBS)
    return nh.lerp(GUARD, GROOVE, nh.smoothstep(0.82, 0.98, g))


def bullet_guard(y0, y1, r0, rows=18, sides=32):
    """A bullet-shaped (not sharply tapered) internal guard with faint lengthwise ribs."""
    bm = bmesh.new()
    rings = []
    for i in range(rows + 1):
        t = i / rows
        y = y0 + (y1 - y0) * t
        r = r0 * math.sin(min(1.0, (1.0 - t) * 1.15) * math.pi / 2) ** 0.6
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            g = 0.5 + 0.5 * math.cos(a * RIBS)
            rr = r * (1.0 - 0.08 * nh.smoothstep(0.8, 0.98, g))
            ring.append(bm.verts.new((rr * math.cos(a), y, rr * math.sin(a))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    c = bm.verts.new((0, y0, 0))
    for k in range(sides):
        bm.faces.new([rings[0][(k + 1) % sides], rings[0][k], c])
    tip = bm.verts.new((0, y1 + 0.002, 0))
    for k in range(sides):
        bm.faces.new([rings[-1][k], rings[-1][(k + 1) % sides], tip])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build():
    parts = nh.MeshBuilder()
    g = (0.5, 0.5, 0.5)
    parts.add(nh.tube([(0, -0.30, 0), (0, -0.19, 0), (0, -0.04, 0), (0, 0.11, 0), (0, 0.20, 0), (0, 0.27, 0)],
                      [0.075, 0.084, 0.084, 0.072, 0.054, 0.036], sides=26), g)
    parts.add(nh.ellipsoid((0, -0.37, 0.0), (0.072, 0.086, 0.062), 3), g)
    for s in (-1, 1):
        parts.add(nh.ellipsoid((s * 0.048, -0.37, 0.014), (0.038, 0.043, 0.038), 3), g)
    parts.add(nh.ellipsoid((0, -0.45, 0.0), (0.05, 0.045, 0.045), 3), g)
    fused = parts.fuse(voxel=0.008, smooth=6, smooth_factor=0.5, max_tris=6500)
    mb = nh.MeshBuilder()
    mb.add(fused, body_col)
    mb.add(bullet_guard(0.23, 0.72, 0.040), guard_col)
    for s in (-1, 1):
        fin = nf.foil((s * 0.042, 0.03, 0.0), (0, 1, 0), (s, 0, 0),
                      [(0.0, -0.02, 0.23), (0.04, 0.01, 0.215), (0.08, 0.05, 0.185), (0.10, 0.09, 0.155)],
                      0.016, rows=9, nc=8)
        mb.add(fin, lambda co, n: nh.lerp(PALE, DORSAL, 0.25 + 0.5 * nh.smoothstep(-0.3, 0.8, n.z)))
        c = Vector((s * 0.084, -0.374, 0.018))
        mb.add(nh.ellipsoid(c, (0.020, 0.030, 0.028), 2), lambda co, n, s=s: EYE if n.x * s > 0.5 else IRIS)
    # ten arms, most with ~40 micro-hooks; two (probably male) carry one oversized mega-hook each
    MEGA = (2, 7)
    for k in range(10):
        a = k / 10 * math.tau + math.pi / 10
        long = k in MEGA
        L = (0.33 if long else 0.27) + 0.03 * math.cos(a * 2.0)
        pts, rad = [], []
        for i in range(11):
            t = i / 10
            spread = 0.038 * (1.0 + 1.0 * math.sin(t * math.pi * 0.85)) * (1.0 - 0.2 * t)
            pts.append((math.cos(a) * spread, -0.45 - L * t, math.sin(a) * spread * 0.9 - 0.014 * t))
            rad.append((0.017 if long else 0.014) * (1.0 - 0.85 * t) + 0.0015)
        rad[-1] = 0.0
        mb.add(nh.tube(pts, rad, sides=6, cap_start=False), ARM)
        if long:
            # one big, strongly hooked mega-hook near the tip
            p = Vector(pts[8])
            inward = Vector((-math.cos(a), 0, -math.sin(a)))
            hook_pts = [p, p + inward * 0.012 + Vector((0, -0.01, 0.012)),
                        p + inward * 0.030 + Vector((0, -0.006, 0.030)),
                        p + inward * 0.034 + Vector((0, 0.01, 0.040))]
            mb.add(nh.tube([tuple(h) for h in hook_pts], [0.008, 0.0075, 0.006, 0.002], sides=8), MEGAHOOK)
        else:
            for i in range(2, 9, 2):
                p = Vector(pts[i])
                inward = Vector((-math.cos(a), 0, -math.sin(a))) * rad[i]
                mb.add(nh.ellipsoid(tuple(p + inward), (0.0035, 0.0035, 0.0035), 1), HOOK)
    obj = mb.to_object("PassaloteuthisBisulcata", roughness=0.35)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, "PassaloteuthisBisulcata", background=(0.05, 0.16, 0.22), views=((35, 25), (-90, 8), (150, 35)))
