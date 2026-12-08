"""
Shared helpers for the batch-3 annelid models (bristle worms, tube worms, earthworms) in
tools/blender/. Builds on nh_model / nh_edicam:

  * spline(ctrl, per)            Catmull-Rom curve through control points (head first)
  * resample(pts, n)             n evenly spaced points along a polyline
  * frames(pts)                  per-point (fwd, side, up) frame; side ~ +X when the worm faces -Y
  * worm_body(mb, pts, ...)      segmented, pinched body tube along a path, coloured per segment
                                 by color(t, seg, up) with t = 0 at the head, 1 at the tail
  * parapodia(mb, body, ...)     paired lobes with bristle fans (and optional cirri) per segment
  * spike / blade                tapered cone, flat bristle blade
  * rock(...)                    lumpy stone / chimney / bone base for sessile worms
  * plume(...)                   a feathery radiole (gill filament with side branches)

All animals face -Y, Z up, colour in vertex colours.
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.kdtree import KDTree  # noqa: E402

centre = ec.centre
ground = ec.ground
export = ec.export
SEA = ec.SEA
SEABED = ec.SEABED


def spline(ctrl, per=16):
    ctrl = [Vector(c) for c in ctrl]
    c = [ctrl[0]] + ctrl + [ctrl[-1]]
    pts = []
    for i in range(1, len(c) - 2):
        p0, p1, p2, p3 = c[i - 1], c[i], c[i + 1], c[i + 2]
        for k in range(per):
            t = k / per
            t2, t3 = t * t, t * t * t
            pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    pts.append(ctrl[-1])
    return pts


def resample(pts, n):
    pts = [Vector(p) for p in pts]
    lens = [0.0]
    for a, b in zip(pts, pts[1:]):
        lens.append(lens[-1] + (b - a).length)
    total = lens[-1]
    out, j = [], 0
    for i in range(n):
        d = total * i / (n - 1)
        while j < len(lens) - 2 and lens[j + 1] < d:
            j += 1
        seg = max(lens[j + 1] - lens[j], 1e-9)
        out.append(pts[j].lerp(pts[j + 1], (d - lens[j]) / seg))
    return out


def frames(pts):
    out = []
    for i in range(len(pts)):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        fwd = (b - a).normalized()
        ref = Vector((0, 0, 1)) if abs(fwd.z) < 0.95 else Vector((0, -1, 0))
        side = fwd.cross(ref).normalized()
        up = side.cross(fwd).normalized()
        out.append((fwd, side, up))
    return out


class Body:
    """A worm's centre line: points (head first), frames, radius per point, segment count."""

    def __init__(self, pts, radius, segments):
        self.pts, self.fr, self.segments = pts, frames(pts), segments
        self.r = [radius(i / (len(pts) - 1)) for i in range(len(pts))]

    def at(self, t):
        """(point, (fwd, side, up), radius) at fraction t along the body."""
        f = max(0.0, min(1.0, t)) * (len(self.pts) - 1)
        i = min(int(f), len(self.pts) - 2)
        k = f - i
        p = self.pts[i].lerp(self.pts[i + 1], k)
        return p, self.fr[i if k < 0.5 else i + 1], self.r[i] + (self.r[i + 1] - self.r[i]) * k

    def seg_t(self, s):
        return (s + 0.5) / self.segments


def worm_body(mb, ctrl, radius, segments, color, sides=10, flat=(1.0, 0.75), pinch=0.14,
              per_seg=3, smooth=True):
    """Body tube along spline(ctrl): radius(t) (t 0 head .. 1 tail), a groove between segments
    (pinch), colour from color(t, seg, up) where up is the normal's upward component (-1..1).
    Returns a Body for placing parapodia and heads."""
    n = segments * per_seg + 1
    pts = resample(spline(ctrl, 20), n)
    radii = []
    for i in range(n):
        t = i / (n - 1)
        ph = (i % per_seg) / per_seg               # 0 at a segment boundary
        groove = 1.0 - pinch * (0.5 + 0.5 * math.cos(ph * math.tau))
        radii.append(radius(t) * groove)
    body = Body(pts, radius, segments)
    kd = KDTree(n)
    for i, p in enumerate(pts):
        kd.insert(p, i)
    kd.balance()

    def fn(co, nrm):
        _, i, _ = kd.find(co)
        t = i / (n - 1)
        return color(t, min(int(t * segments), segments - 1), nrm.dot(body.fr[i][2]))
    mb.add(nh.tube(pts, radii, sides=sides, scale_xy=flat), fn, smooth=smooth)
    return body


def spike(a, b, r=0.004, sides=4, r_tip=0.0):
    return nh.tube([Vector(a), Vector(b)], [r, r_tip], sides=sides, cap_start=False)


def blade(a, b, width, thick=0.25, normal=None):
    """A flat, pointed bristle blade (palea / scale) from a to b."""
    a, b = Vector(a), Vector(b)
    m = a.lerp(b, 0.45)
    return nh.tube([a, m, b], [width * 0.6, width, 0.0], sides=4, scale_xy=(1.0, thick))


def parapodia(mb, body, para_col, chaeta_col, t0=0.06, t1=0.98, length=1.0, chaetae=4,
              chaeta_len=1.6, biramous=True, cirrus_col=None, spread=50, droop=0.0,
              lift=0.0, skip=1, chaeta_r=0.15, every=None):
    """A pair of parapodia on each segment from t0 to t1 (lengths relative to the local
    radius): a lobe pointing sideways with a fan of `chaetae` bristles, upper and lower
    branches if biramous, and a finger-like dorsal cirrus if cirrus_col."""
    for s in range(0, body.segments, skip):
        t = body.seg_t(s)
        if not (t0 <= t <= t1):
            continue
        p, (fwd, side, up), r = body.at(t)
        for sg in (-1, 1):
            sd = side * sg
            branches = ((1, 0.35), (-1, -0.3)) if biramous else ((0, -0.05),)
            for lvl, dz in branches:
                root = p + sd * r * 0.75 + up * (r * dz)
                d = (sd + up * (lvl * 0.25 + lift) - up * droop + fwd * 0.15).normalized()
                tip = root + d * r * length
                mb.add(nh.tube([root, tip], [r * 0.36, r * 0.22], sides=5), para_col)
                if every is not None and s % every:
                    continue
                for k in range(chaetae):
                    a = math.radians(-spread / 2 + spread * k / max(chaetae - 1, 1))
                    cd = (d * math.cos(a) + fwd * math.sin(a) + up * lvl * 0.25).normalized()
                    mb.add(spike(tip, tip + cd * r * chaeta_len, r=r * chaeta_r, sides=3),
                           chaeta_col, smooth=False)
            if cirrus_col is not None:
                c0 = p + sd * r * 0.6 + up * r * 0.55
                mb.add(nh.tube([c0, c0 + (sd * 0.7 + up * 0.6 + fwd * 0.2).normalized() * r * 1.1],
                               [r * 0.22, 0.0], sides=4), cirrus_col)


def rock(center, radii, seed=1, amp=0.25, freq=2.2, subdiv=3, flat_base=True):
    """A lumpy stone: noise-deformed icosphere; the bottom flattened at its centre z."""
    off = Vector((seed * 13.1, seed * 7.7, seed * 3.3))

    def deform(n):
        return 1.0 + amp * noise.noise(n * freq + off)
    bm = nh.ellipsoid(center, radii, subdivisions=subdiv, deform=deform)
    if flat_base:
        z0 = Vector(center).z
        for v in bm.verts:
            if v.co.z < z0:
                v.co.z = z0 + (v.co.z - z0) * 0.15
    return bm


def mottled(a, b, scale=6.0, seed=0):
    off = Vector((seed * 3.1, seed * 1.7, seed * 2.3))

    def fn(co, _n):
        return nh.lerp(a, b, nh.smoothstep(-0.3, 0.4, noise.noise(Vector(co) * scale + off)))
    return fn


def plume(mb, base, direction, length, col, tip_col=None, pinnules=8, r=0.006, curl=None, rng=None):
    """One feathery radiole: a tapered filament with short side branches (pinnules)."""
    d = Vector(direction).normalized()
    base = Vector(base)
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 1e-4:
        side = Vector((1, 0, 0))
    side.normalize()
    pts = [base + d * length * i / 4 + (curl or Vector()) * (i / 4) ** 2 * length for i in range(5)]
    tip_col = tip_col or col
    mb.add(nh.tube(pts, [r, r * 0.85, r * 0.7, r * 0.5, 0.0], sides=4),
           lambda co, n: nh.lerp(col, tip_col, min(1.0, (Vector(co) - base).length / length)))
    for k in range(pinnules):
        t = 0.2 + 0.75 * k / max(pinnules - 1, 1)
        p = pts[0].lerp(pts[-1], t)
        for sg in (-1, 1):
            q = p + (side * sg * 0.8 + d * 0.5).normalized() * length * 0.14 * (1.1 - t * 0.5)
            mb.add(spike(p, q, r=r * 0.45, sides=3), nh.lerp(col, tip_col, t), smooth=False)


def eunicid_head(mb, body, head_col, jaw_col, ant_col=None, antennae=5, ant_len=1.6,
                 jaw_len=1.4, jaw_open=0.5, eyes=True, alpha=1.0, jaw_r=0.2):
    """Head of a jawed worm (Eunicida): a rounded, two-lobed prostomium, a crown of
    `antennae` slender antennae, and a pair of curved, toothed jaws (maxillae) pushed out of
    the mouth beneath it, opened by jaw_open (0..1). Sizes relative to the head radius."""
    hp, (fwd, side, up), r = body.at(0.0)
    r = max(r, 1e-3)
    front = hp - fwd * r * 0.5
    for sg in (-1, 1):
        mb.add(nh.uv_ellipsoid(front + side * sg * r * 0.35 - up * r * 0.1, (r * 0.55, r * 0.7, r * 0.5),
                               segments=10, rings=6), head_col)
    mb.add(nh.uv_ellipsoid(hp, (r * 1.0, r * 0.8, r * 0.75), segments=10, rings=6), head_col)
    ant_col = ant_col or head_col
    for k in range(antennae):
        x = (k - (antennae - 1) / 2) / max(antennae - 1, 1)
        b = hp - fwd * r * 0.2 + side * x * r * 1.2 + up * r * 0.6
        L = r * ant_len * (1.0 - 0.35 * abs(x) * 2 if antennae > 1 else 1)
        d = (-fwd * 0.8 + up * 0.55 + side * x * 0.7).normalized()
        pts = [b, b + d * L * 0.5, b + (d - up * 0.25).normalized() * L]
        mb.add(nh.tube(pts, [r * 0.16, r * 0.12, 0.0], sides=5), ant_col)
    if eyes:
        for sg in (-1, 1):
            mb.add(nh.uv_ellipsoid(hp - fwd * r * 0.3 + side * sg * r * 0.55 + up * r * 0.55,
                                   (r * 0.12,) * 3, 6, 4), (0.04, 0.03, 0.03))
    mouth = front - up * r * 0.45 - fwd * r * 0.4
    for sg in (-1, 1):
        ang = jaw_open * 0.9
        d0 = (-fwd * math.cos(ang) + side * sg * math.sin(ang)).normalized()
        pts = []
        for i in range(6):
            u = i / 5
            # curve inward toward the tip like a pincer
            bend = side * (-sg) * math.sin(u * math.pi * 0.6) * 0.7 * u
            pts.append(mouth + side * sg * r * 0.2 + (d0 + bend) * r * jaw_len * u)
        rr = [r * jaw_r * (1 - 0.8 * (i / 5)) for i in range(6)]
        rr[-1] = 0.0
        mb.add(nh.tube(pts, rr, sides=6, scale_xy=(1.0, 0.55)), jaw_col, alpha=alpha)
        for i in range(1, 5):  # teeth along the inner edge
            q = Vector(pts[i])
            inner = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized().cross(up) * sg
            mb.add(spike(q, q + inner * r * jaw_r * 0.9, r=r * jaw_r * 0.3, sides=3), jaw_col, smooth=False, alpha=alpha)
    return hp, fwd, side, up, r


def gills(mb, body, col, t0, t1, length=1.4, filaments=3, r_frac=0.12):
    """Dorsal gills (branchiae): small tufts of red filaments above each parapodium."""
    for s in range(body.segments):
        t = body.seg_t(s)
        if not (t0 <= t <= t1):
            continue
        p, (fwd, side, up), r = body.at(t)
        for sg in (-1, 1):
            root = p + side * sg * r * 0.55 + up * r * 0.6
            for k in range(filaments):
                a = (k - (filaments - 1) / 2) * 0.45
                d = (up * 1.0 + side * sg * 0.6 + fwd * a).normalized()
                q = root + d * r * length
                mb.add(nh.tube([root, root.lerp(q, 0.5) + fwd * r * 0.1, q], [r * r_frac, r * r_frac * 0.8, 0.0],
                               sides=4), col)
