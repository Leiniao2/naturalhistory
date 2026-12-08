"""
Shared helpers for the batch-3 worm models of the nematodes_minor clade (nematodes, horsehair
worm, bootlace worm): a smooth round worm swept along a Catmull-Rom curve, with the radius and
the colour given as functions of the position along the body (t = 0 at the head, 1 at the tail).

  worm(mb, ctrl, radius_fn, color_fn, rings=160, sides=10) -> (pts, frames)
      ctrl: control points (Vector) head first; radius_fn(t) -> radius;
      color_fn(t, co, n, ring) -> rgb. Returns the evenly spaced midline points and a
      frame(t) function -> (centre, tangent, side, up) for placing details.

Pivot conventions are left to the species script (nh_edicam.centre for Drift/Swim).
"""

import math

from mathutils import Vector
from mathutils.kdtree import KDTree

import nh_model as nh


def catmull(ctrl, per_span=24):
    c = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    pts = []
    for i in range(1, len(c) - 2):
        p0, p1, p2, p3 = c[i - 1], c[i], c[i + 1], c[i + 2]
        for k in range(per_span):
            t = k / per_span
            t2, t3 = t * t, t * t * t
            pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    pts.append(Vector(ctrl[-1]))
    return pts


def resample(pts, count):
    lens = [0.0]
    for a, b in zip(pts, pts[1:]):
        lens.append(lens[-1] + (b - a).length)
    total = lens[-1]
    out, j = [], 0
    for k in range(count + 1):
        d = total * k / count
        while j < len(lens) - 2 and lens[j + 1] < d:
            j += 1
        seg = lens[j + 1] - lens[j] or 1.0
        out.append(pts[j].lerp(pts[j + 1], (d - lens[j]) / seg))
    return out, total


def worm(mb, ctrl, radius_fn, color_fn, rings=160, sides=10, smooth=True):
    pts, _ = resample(catmull([Vector(p) for p in ctrl]), rings)
    radii = [max(radius_fn(k / rings), 0.0) for k in range(rings + 1)]
    bm = nh.tube(pts, radii, sides=sides)
    kd = KDTree(len(pts))
    for k, p in enumerate(pts):
        kd.insert(p, k)
    kd.balance()

    def col(co, n):
        _p, k, _d = kd.find(co)
        return color_fn(k / rings, co, n, k)
    mb.add(bm, col, smooth=smooth)

    def frame(t):
        k = max(0, min(rings - 1, int(round(t * rings))))
        c = pts[k]
        d = (pts[k + 1] - pts[k]).normalized()
        ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        side = d.cross(ref).normalized()
        up = side.cross(d).normalized()
        return c, d, side, up
    return pts, frame


def taper(t, head=0.06, tail=0.12, head_min=0.35, tail_min=0.05, tail_pow=1.0):
    """A nematode outline: blunt rounded head, long even body, tapering pointed tail."""
    r = 1.0
    if t < head:
        r *= head_min + (1 - head_min) * math.sin(t / head * math.pi / 2)
    if t > 1 - tail:
        u = (t - (1 - tail)) / tail
        r *= tail_min + (1 - tail_min) * (1 - u) ** tail_pow
    return r


def annuli(c, ring, every=2, k=0.88):
    """Darken every `every`-th ring: fine cuticle annulation."""
    return tuple(x * k for x in c) if ring % every == 0 else c


def underside(c, n, amount=0.25):
    return nh.lerp(c, tuple(min(1.0, x * 1.2) for x in c), max(0.0, -n.z) * amount)
