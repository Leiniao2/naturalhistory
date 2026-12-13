"""
Procedural Constellaria florida (Late Ordovician bryozoan, Cincinnati region) for map
colonies (Fixed style).

A colony of tiny filter-feeding zooids growing as flattened, branching fronds a few
centimetres tall. Its surface is dotted with regularly spaced, star-shaped patches
(maculae) where no feeding zooids grew: these "constellations", which gave the genus its
name, were vents where filtered water flowed out of the colony. Built as a cluster of
forking, ribbon-flat branches on a holdfast, painted with pale stars on a finely pitted
surface. Purple-brown with cream stars. Pivot on the sea floor (z = 0), facing -Y.

Usage:
  blender --background --python tools/blender/constellaria_florida.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ConstellariaFlorida.fbx
"""

import math
import sys

import bmesh
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b2_ordovician_kit as kit  # noqa: E402

NAME = "ConstellariaFlorida"
BASE = (0.62, 0.44, 0.46)
DARK = (0.44, 0.28, 0.30)
STAR = (0.90, 0.80, 0.66)


def col(co, n):
    # evenly spaced maculae: a pale star-shaped patch with a small dark (exhalant) centre
    pit = 0.5 + 0.5 * noise.noise(co * 140)
    c = nh.lerp(BASE, DARK, 0.25 * pit)
    s = kit.stars(co, n, cell=0.06, r=0.024, rays=6, seed=3.0)
    core = kit.stars(co, n, cell=0.06, r=0.009, rays=1, seed=3.0)
    return nh.lerp(nh.lerp(c, STAR, 0.8 * s), DARK, 0.8 * core)


def ribbon(points, radii, wide, flat=0.32, sides=14):
    """nh.tube with the broad axis of the flattened section kept along `wide` (the frond's
    fan plane), so the ribbons are broad face-on and thin edge-on like the real fronds."""
    bm = bmesh.new()
    pts = [Vector(p) for p in points]
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        j0, j1 = max(i - 1, 0), min(i + 1, len(pts) - 1)
        fwd = (pts[j1] - pts[j0]).normalized()
        side = (wide - fwd * wide.dot(fwd)).normalized()
        up = side.cross(fwd).normalized()
        rings.append([bm.verts.new(p + side * math.cos(a) * r + up * math.sin(a) * r * flat)
                      for a in (k / sides * math.tau for k in range(sides))])
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def build():
    mb = nh.MeshBuilder()
    rnd = kit.seeded(11)

    def branch(p, d, L, w, level, side=Vector((1, 0, 0))):
        steps = 5
        pts = [p]
        q = Vector(p)
        dd = Vector(d)
        for i in range(steps):
            dd = (dd + Vector((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.03, 0.03), 0.08))).normalized()
            q = q + dd * (L / steps)
            pts.append(q.copy())
        radii = [w * (1.0 - 0.15 * i / steps) for i in range(steps + 1)]
        if level == 2:
            pts.append(q + dd * w * 0.6)
            radii.append(w * 0.35)
        mb.add(ribbon(pts, radii, side), BASE)
        if level < 2:
            # each frond forks within its own plane, the planes differ between fronds
            for sg in (-1, 1):
                nd = (dd + side * sg * 0.55 + Vector((0, 0, rnd.uniform(-0.1, 0.1)))).normalized()
                branch(q - dd * 0.03, nd, L * 0.75, w * 0.85, level + 1, side)

    for k, (a, tilt, L, pa) in enumerate(((0.0, 0.25, 0.40, 0.0), (math.pi, 0.30, 0.36, 1.1),
                                          (1.6, 0.45, 0.30, 2.0), (4.4, 0.40, 0.26, 0.6))):
        d = Vector((math.cos(a) * tilt, math.sin(a) * tilt, 1.0)).normalized()
        side = Vector((math.cos(pa), math.sin(pa), 0.0))
        branch(Vector((math.cos(a) * 0.05, math.sin(a) * 0.05, 0.02)), d, L, 0.11, 0 if k < 2 else 1, side)
    mb.add(nh.ellipsoid((0, 0, 0.03), (0.16, 0.16, 0.06), 2), BASE)
    fused = mb.fuse(voxel=0.017, smooth=4, max_tris=10000)
    out = nh.MeshBuilder()
    out.add(fused, col)
    return kit.finish_fixed(out, NAME, roughness=0.7)


if __name__ == "__main__":
    nh.run(build, NAME, **kit.VIEWS)
