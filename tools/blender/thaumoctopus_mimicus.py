"""
Procedural mimic octopus (Thaumoctopus mimicus, Indo-Pacific sand and mud flats) for map
colonies. A slender, long-armed octopus with a small mantle, foraging boldly over open
sand. Sandy brown-and-white banded arms (the pattern it flattens into waves to mimic a
venomous sea snake, or spreads wide to suggest a lionfish). Shown with two arms held
stiffly out and the rest drawn in, mid-mimicry. Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/thaumoctopus_mimicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ThaumoctopusMimicus.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

SAND = (0.86, 0.72, 0.52)
BAND = (0.30, 0.18, 0.12)
UNDER = (0.92, 0.84, 0.70)
EYE = (0.04, 0.03, 0.03)
IRIS = (0.50, 0.36, 0.20)


def arm_points(k, n_arms=8, extended=False):
    """Long, slender arm; two (extended) stretched straight out and flattened, the rest
    curled in close to the body, as in the mimic's sea-snake display."""
    a = (k + 0.5) / n_arms * math.tau
    d = Vector((math.cos(a), math.sin(a), 0))
    curl = 1 if k % 2 else -1
    length = 0.62 if extended else 0.34
    pts, radii = [], []
    n = 22
    for i in range(n):
        t = i / (n - 1)
        r = 0.045 + length * t
        if extended:
            bend = Vector((-d.y, d.x, 0)) * 0.015 * math.sin(t * math.pi * 2.2)
            z = -0.015 - 0.01 * t
        else:
            bend = Vector((-d.y, d.x, 0)) * curl * 0.10 * t * t
            z = -0.02 - 0.05 * math.sin(t * math.pi * 0.8) - 0.04 * nh.smoothstep(0.6, 1.0, t)
        p = d * r + bend + Vector((0, -0.01, z))
        pts.append(tuple(p))
        radii.append(0.014 * (1 - t) ** 1.0 + 0.0018)
    radii[-1] = 0.0
    return pts, radii, extended


def arm_color(extended):
    def fn(co, n):
        if extended:
            band = 0.5 + 0.5 * math.sin(co.length * 55.0)
            return nh.lerp(SAND, BAND, nh.smoothstep(0.35, 0.65, band))
        up = nh.smoothstep(-0.2, 0.4, n.z)
        return nh.lerp(UNDER, SAND, up)
    return fn


def body_color(co, n):
    up = nh.smoothstep(-0.2, 0.5, n.z)
    col = nh.lerp(UNDER, SAND, up)
    m = noise.noise(co * 20.0)
    return nh.lerp(col, BAND, nh.smoothstep(0.35, 0.55, m) * 0.25 * up)


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    parts.add(nh.ellipsoid((0, 0.065, 0.02), (0.075, 0.095, 0.07), subdivisions=4), grey)
    parts.add(nh.ellipsoid((0, -0.02, 0.0), (0.062, 0.055, 0.05), subdivisions=3), grey)
    for sx in (-1, 1):
        parts.add(nh.ellipsoid((sx * 0.044, -0.014, 0.03), (0.026, 0.026, 0.026), subdivisions=3), grey)
    EXT = (1, 5)
    arm_data = []
    for k in range(8):
        pts, radii, ext = arm_points(k, extended=(k in EXT))
        arm_data.append((pts, radii, ext))
        parts.add(nh.tube(pts, radii, sides=7, cap_start=False), grey)
    fused = parts.fuse(voxel=0.0055, smooth=5, smooth_factor=0.5, max_tris=8500)
    mb = nh.MeshBuilder()
    mb.add(fused, color=body_color)
    for pts, radii, ext in arm_data:
        mb.add(nh.tube(pts, radii, sides=7, cap_start=False), color=arm_color(ext))
    for sx in (-1, 1):
        at = Vector((sx * 0.046, -0.014, 0.05))
        nh.eye(mb, at, (sx * 0.8, -0.3, 0.45), 0.013, SAND, iris=IRIS)
    obj = mb.to_object("ThaumoctopusMimicus", roughness=0.35)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "ThaumoctopusMimicus", background=(0.12, 0.22, 0.2),
           views=((35, 20), (-90, 8), (0, 80)))
