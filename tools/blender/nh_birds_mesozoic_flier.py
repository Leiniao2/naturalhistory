"""
Shared pieces for the flying early birds of the birds batch, set "mesozoic" (Jeholornis,
Sapeornis, Longipteryx, Yanornis, Eocypselus). Built on nh_cre_flier (midline loft body,
membrane wings spread along X for the map's flap shader, crisp extras).

  * notch(trail, ...): a feathered (notched) trailing edge for nh_cre_flier.Wing
  * primaries(mb, ...): separate splayed primary feathers at a wing tip (soaring "fingers")
  * fan(mb, ...): a fan of tail feathers spreading from one point
  * frond(mb, ...): feathers in pairs along a long bony tail (Jeholornis)
  * tucked_legs(...): legs folded back under the tail in flight (fused tubes)
  * wrist_claws(mb, ...): clawed fingers on the wings' leading edge
  * barred(...): a wing colour function with dark tips, barring and a paler underside

Faces -Y, pivot at the body centre (flier).
"""

import math

from mathutils import Vector

import nh_model as nh
import nh_cre_core as cc


def notch(trail, start=0.45, depth=0.02, per=2):
    """A feathered trailing edge: resamples the trail polyline and pulls every other point
    forward by `depth` from `start` of the span outward, so the flight feathers show."""
    pts = cc.polyline([tuple(p) for p in trail], 28)
    x0, x1 = abs(pts[0][0]), abs(pts[-1][0])
    out = []
    for i, p in enumerate(pts):
        p = Vector(p)
        t = (abs(p.x) - x0) / max(1e-6, x1 - x0)
        if t > start and i % per == 1 and i < len(pts) - 1:
            p = p + Vector((0, -depth * (0.6 + 0.4 * t), 0))
        out.append(tuple(p))
    return out


def primaries(mb, tip, n, length, width, col, spread=40.0, sx=1, z=0.0, base_angle=0.0):
    """n separate primary feathers fanning out from near the tip of the right (sx=1) wing."""
    tip = Vector(tip)
    for k in range(n):
        f = k / max(1, n - 1)
        a = math.radians(base_angle - spread * 0.5 + spread * f)
        d = Vector((sx * math.cos(a), math.sin(a), 0.02 + 0.05 * (1 - f)))
        L = length * (1.0 - 0.3 * abs(f - 0.35))
        base = Vector((sx * tip.x, tip.y + (f - 0.5) * width * 2.2, tip.z + z))
        side = Vector((-d.y, sx * d.x, 0)).normalized() * width * 0.5
        pairs = []
        for j in range(6):
            u = j / 5
            p = base + d * L * u
            w = width * 0.5 * (1.0 if u < 0.7 else (1 - u) / 0.3 * 0.8 + 0.2)
            s = side.normalized() * w
            pairs.append((p - s, p + s))
        mb.add(cc.ribbon(pairs, 0.004), col)


def _feather(p0, direction, length, width, up=Vector((0, 0, 1)), rounded=True):
    d = Vector(direction).normalized()
    side = d.cross(up)
    if side.length < 1e-4:
        side = Vector((1, 0, 0))
    side.normalize()
    pairs = []
    for j in range(7):
        u = j / 6
        p = Vector(p0) + d * length * u
        w = width * 0.5 * (0.35 + 0.65 * math.sin(min(1.0, u * 1.15) * math.pi * 0.5))
        if rounded and u > 0.75:
            w *= max(0.25, 1 - (u - 0.75) / 0.25 * 0.75)
        pairs.append((p - side * w, p + side * w))
    return cc.ribbon(pairs, 0.004)


def fan(mb, root, length, spread, n, width, col, z_tilt=0.0, fork=0.0, center_len=1.0):
    """n tail feathers spreading backwards (+Y) from root over `spread` degrees.
    fork > 0 lengthens the outer feathers (a forked tail); center_len scales the middle ones."""
    root = Vector(root)
    for k in range(n):
        f = k / max(1, n - 1) - 0.5
        a = math.radians(spread * f)
        d = Vector((math.sin(a), math.cos(a), z_tilt))
        L = length * (center_len + (1 - center_len) * abs(f) * 2) * (1 + fork * abs(f) * 2)
        mb.add(_feather(root + Vector((f * width * 0.4, 0, 0.002 * k)), d, L, width), col)


def frond(mb, tail_pts, length, width, col, angle=40.0, start=0.35, per_seg=1, z=0.0):
    """Pairs of feathers along a bony tail (tail_pts: list of points from base to tip), from
    `start` of the way along; they grow longer toward the tip, as in Archaeopteryx and
    Jeholornis (a frond-shaped fan)."""
    pts = [Vector(p) for p in tail_pts]
    n = len(pts)
    for i in range(n - 1):
        t = i / (n - 1)
        if t < start:
            continue
        for j in range(per_seg):
            p = pts[i].lerp(pts[i + 1], j / per_seg)
            g = (t - start) / (1 - start)
            L = length * (0.55 + 0.45 * g)
            a = math.radians(angle * (1 - 0.6 * g))
            for sx in (1, -1):
                d = Vector((sx * math.sin(a), math.cos(a), z))
                mb.add(_feather(p + Vector((0, 0, 0.002)), d, L, width), col)
    # the tip feather
    d = (pts[-1] - pts[-2]).normalized()
    mb.add(_feather(pts[-1], d, length * 0.9, width), col)


def tucked_legs(hip, length, r, foot_col=None):
    """(points, radii, mirror) tubes for nh_cre_flier.Flier.tubes: thighs down from the hip
    then shanks folded back under the tail."""
    hx, hy, hz = hip
    knee = (hx, hy - length * 0.15, hz - length * 0.45)
    ankle = (hx * 0.8, hy + length * 0.45, hz - length * 0.55)
    return [([(hx, hy, hz), knee, ankle], [r * 1.6, r * 1.1, r * 0.8], True)]


def toes(mb, ankle, length, r, col, sx=1):
    """Small toes trailing behind a tucked ankle (crisp)."""
    a = Vector((sx * ankle[0], ankle[1], ankle[2]))
    for k in (-1, 0, 1):
        d = Vector((sx * 0.25 * k, 1.0, -0.15)).normalized()
        mb.add(nh.tube([tuple(a), tuple(a + d * length)], [r, r * 0.4], sides=5), col)


def wrist_claws(mb, at, n=2, length=0.03, r=0.006, col=cc.CLAW):
    """Clawed fingers sticking forward from the wing's leading edge at `at` (right wing; mirrored)."""
    for sx in (1, -1):
        base = Vector((sx * at[0], at[1], at[2]))
        for k in range(n):
            off = Vector((sx * 0.012 * k, 0.004 * k, 0))
            p = base + off
            mb.add(cc.curved_cone(p, p + Vector((0, -length * 0.6, 0.0)),
                                  p + Vector((0, -length, -length * 0.4)), r, sides=5), col)


def barred(base, dark, under, tip_x=None, bars=0.0, bar_freq=40.0, pale=None, pale_spots=0.0):
    """Wing colour fn(co, n): base colour, darker toward the tip (from tip_x), optional
    cross-barring, pale spots and a paler underside."""
    def fn(co, n):
        x = abs(co.x)
        c = base
        if tip_x:
            c = nh.lerp(c, dark, nh.smoothstep(tip_x[0], tip_x[1], x))
        if bars:
            k = 0.5 + 0.5 * math.sin(co.y * bar_freq + x * bar_freq * 0.3)
            c = nh.lerp(c, dark, bars * nh.smoothstep(0.55, 0.8, k))
        if pale and pale_spots:
            c = nh.lerp(c, pale, pale_spots * cc.spots(co, 16.0, 0.2))
        if n.z < -0.3:
            c = nh.lerp(c, under, 0.55)
        return cc.mottle(c, co, 0.05)
    return fn
