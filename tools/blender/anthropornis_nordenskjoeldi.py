"""
Procedural Anthropornis nordenskjoeldi (Seymour Island, Antarctica, late Eocene, ~45-33 Ma)
for map colonies: "Nordenskjoeld's giant penguin", about 1.7-1.8 m tall and some 90 kg
(Wikipedia; Jadwiszczak 2012).

Shown standing upright like a living great penguin: an egg-shaped body, deepest and widest
a third of the way up, tapering through a thick neck to a small head carried a little
forward, with a long, straight, dagger-like bill (as in other Eocene giant penguins); stiff
flippers hanging down and slightly out, aerofoil in section with a rounded tip and a slight
bend at the elbow; short webbed feet in front and a short stiff tail propped behind.
Countershading of living penguins (inferred): slate-dark back, head and flipper tops, white
front, throat and flipper undersides.

The body is one lofted surface (no voxel remesh) with elliptic / egg sections; bill,
flippers, feet, tail and eyes are separate shells sunk into it.
Kumimanu biceae (kumimanu_biceae.py) imports build() from here with its own Upright spec.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/anthropornis_nordenskjoeldi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AnthropornisNordenskjoeldi.fbx
"""

import math
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402


@dataclass
class Upright:
    name: str
    height: float = 1.75          # crown height (m)
    girth: float = 1.0            # scales body width and depth
    belly: float = 1.0            # extra fullness of the lower body (heavy giants > 1)
    neck: float = 1.0             # neck thickness
    head: float = 1.0             # head size
    bill: float = 0.105           # bill length / height
    bill_depth: float = 1.0
    flipper: float = 0.29         # flipper length / height
    elbow: float = 10.0           # bend at the elbow (deg)
    back: tuple = (0.10, 0.12, 0.16)
    white: tuple = (0.93, 0.92, 0.89)
    bill_col: tuple = (0.17, 0.15, 0.14)
    foot_col: tuple = (0.30, 0.25, 0.24)
    swim: bool = False            # map pose: body horizontal, head to -Y, flippers out, feet trailing


# body profile knots over t = z / height (0 ground .. 1 crown):
# half-width, half-depth (y) and the centre's y (forward is -y), as fractions of the height
RX = [(0.035, 0.050), (0.07, 0.115), (0.14, 0.158), (0.25, 0.175), (0.36, 0.172), (0.48, 0.155),
      (0.60, 0.122), (0.70, 0.092), (0.77, 0.074), (0.83, 0.068), (0.885, 0.070), (0.935, 0.061),
      (0.975, 0.040), (1.0, 0.004)]
RY = [(0.035, 0.060), (0.07, 0.125), (0.14, 0.168), (0.25, 0.185), (0.36, 0.180), (0.48, 0.160),
      (0.60, 0.128), (0.70, 0.098), (0.77, 0.080), (0.83, 0.074), (0.885, 0.080), (0.935, 0.072),
      (0.975, 0.048), (1.0, 0.004)]
YC = [(0.035, 0.030), (0.10, 0.012), (0.30, -0.004), (0.55, 0.000), (0.72, -0.006), (0.83, -0.020),
      (0.90, -0.032), (1.0, -0.030)]
T0, T1 = 0.035, 1.0
# swimming pose: the rear tapers to the tail (fusiform, widest at the chest) instead of the
# standing bird's sagging belly
RX_SWIM = [(0.035, 0.022), (0.07, 0.052), (0.14, 0.102), (0.25, 0.150), (0.36, 0.166), (0.48, 0.156)] + RX[6:]
RY_SWIM = [(0.035, 0.026), (0.07, 0.060), (0.14, 0.112), (0.25, 0.163), (0.36, 0.176), (0.48, 0.160)] + RY[6:]
YC_SWIM = [(0.035, 0.022), (0.10, 0.012), (0.30, -0.004), (0.55, 0.000), (0.72, -0.004), (0.83, -0.012),
           (0.90, -0.018), (1.0, -0.016)]


def interp(knots, t):
    """Piecewise cubic Hermite through (t, v) knots (finite-difference tangents)."""
    if t <= knots[0][0]:
        return knots[0][1]
    if t >= knots[-1][0]:
        return knots[-1][1]
    for i in range(len(knots) - 1):
        t0, v0 = knots[i]
        t1, v1 = knots[i + 1]
        if t0 <= t <= t1:
            break

    def slope(j):
        if j == 0:
            return (knots[1][1] - knots[0][1]) / (knots[1][0] - knots[0][0])
        if j == len(knots) - 1:
            return (knots[-1][1] - knots[-2][1]) / (knots[-1][0] - knots[-2][0])
        return (knots[j + 1][1] - knots[j - 1][1]) / (knots[j + 1][0] - knots[j - 1][0])
    h = t1 - t0
    s = (t - t0) / h
    m0, m1 = slope(i) * h, slope(i + 1) * h
    s2, s3 = s * s, s * s * s
    return (2 * s3 - 3 * s2 + 1) * v0 + (s3 - 2 * s2 + s) * m0 + (-2 * s3 + 3 * s2) * v1 + (s3 - s2) * m1


def loft(rings, cap_start=None, cap_end=None):
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for a, b in zip(vr, vr[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([a[k], a[j], b[j], b[k]])
    if cap_start is not None:
        c = bm.verts.new(cap_start)
        for k in range(n):
            bm.faces.new([vr[0][(k + 1) % n], vr[0][k], c])
    if cap_end is not None:
        c = bm.verts.new(cap_end)
        for k in range(n):
            bm.faces.new([vr[-1][k], vr[-1][(k + 1) % n], c])
    return bm


class Body:
    def __init__(self, s):
        self.s = s
        self.H = s.height

    def k(self, t):
        """Girth multiplier: belly fullness low down, neck / head scaling higher up."""
        s = self.s
        kb = 1.0 + (s.belly - 1.0) * math.exp(-((t - 0.28) / 0.2) ** 2)
        kn = 1.0 + (s.neck - 1.0) * math.exp(-((t - 0.78) / 0.07) ** 2)
        kh = 1.0 + (s.head - 1.0) * nh.smoothstep(0.82, 0.88, t)
        return s.girth * kb * kn * kh

    def rx(self, t):
        return interp(RX_SWIM if self.s.swim else RX, t) * self.H * self.k(t)

    def ry(self, t):
        return interp(RY_SWIM if self.s.swim else RY, t) * self.H * self.k(t)

    def yc(self, t):
        return interp(YC_SWIM if self.s.swim else YC, t) * self.H

    def point(self, t, a):
        """Surface point at t and angle a (0 = +x side, -pi/2 = front / -y). Egg section:
        the belly front bulges more than the back."""
        sn = math.sin(a)
        egg = 1.06 if sn < 0 else 0.95
        return Vector((self.rx(t) * math.cos(a), self.yc(t) + self.ry(t) * sn * egg, t * self.H))

    def mesh(self, rings=72, sides=48):
        ts = [T0 + (T1 - T0) * (0.5 - 0.5 * math.cos(math.pi * i / (rings - 1))) for i in range(rings)]
        ts = [min(t, 0.996) for t in ts]
        rr = [[self.point(t, 2 * math.pi * k / sides) for k in range(sides)] for t in ts]
        bot = Vector((0, self.yc(T0), T0 * self.H - 0.004 * self.H))
        top = Vector((0, self.yc(1.0), self.H))
        return nh.outward(loft(rr, cap_start=bot, cap_end=top))


def blade(root, span_dir, chord_dir, length, chords, thick, n_span=22, n_sec=20, bend=None):
    """Tapered aerofoil (flipper, foot web): rounded thick leading edge, thin trailing edge,
    rounded tip. chords: knots (u, chord); thick: thickness / chord. bend: (u, deg) kinks
    the span toward the chord direction beyond u (the elbow)."""
    S, C = span_dir.normalized(), chord_dir.normalized()
    C = (C - S * C.dot(S)).normalized()
    N = S.cross(C).normalized()
    rings = []
    for i in range(n_span):
        u = i / (n_span - 1) * 0.985
        c = interp(chords, u)
        if u > 0.70:
            q = (u - 0.70) / 0.30
            c *= math.sqrt(max(0.0, 1 - q * q)) * 0.85 + 0.15 * (1 - q)
        c = max(c, 0.004)
        sweep = 0.12 * u * u * length
        off = 0.0
        if bend and u > bend[0]:
            off = math.tan(math.radians(bend[1])) * (u - bend[0]) * length
        base = root + S * (u * length) + C * (sweep + off)
        ring = []
        for k in range(n_sec):
            a = 2 * math.pi * k / n_sec
            x = 0.5 - 0.5 * math.cos(a)
            yt = 5 * thick * (0.2969 * math.sqrt(x) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1015 * x ** 4)
            yt = max(yt, 0.0012 / max(c, 1e-3))
            side = 1 if a < math.pi else -1
            ring.append(base + C * (x * c - 0.25 * c) + N * (side * yt * c))
        rings.append(ring)
    off = math.tan(math.radians(bend[1])) * (1 - bend[0]) * length if bend else 0.0
    tip = root + S * length + C * (0.12 * length + off)
    return nh.outward(loft(rings, cap_end=tip))


def build(s):
    B = Body(s)
    H = s.height
    mb = nh.MeshBuilder()
    DARK, WHITE = s.back, s.white

    def body_colour(co, _n):
        t = co.z / H
        tt = min(max(t, T0), 1.0)
        fwd = -(co.y - B.yc(tt)) / max(B.ry(tt), 1e-4)     # +1 front .. -1 back
        side = abs(co.x) / max(B.rx(tt), 1e-4)
        # white front on the trunk; the edge creeps forward up the neck; head dark with a white throat
        edge = -0.05 + 0.45 * nh.smoothstep(0.62, 0.80, t)
        white = nh.smoothstep(edge - 0.06, edge + 0.06, fwd)
        throat = nh.smoothstep(0.30, 0.45, fwd) * (1 - nh.smoothstep(0.855, 0.875, t))
        white = white * (1 - nh.smoothstep(0.80, 0.83, t)) + throat * nh.smoothstep(0.80, 0.83, t)
        white *= 1 - 0.0 * side
        c = nh.lerp(DARK, WHITE, white)
        # pale grey band where the dark meets the white on the upper chest (living great penguins)
        band = math.exp(-((fwd - edge) / 0.09) ** 2) * nh.smoothstep(0.55, 0.70, t) * (1 - nh.smoothstep(0.80, 0.84, t))
        return nh.lerp(c, (0.55, 0.57, 0.60), 0.45 * band)
    mb.add(B.mesh(), body_colour)

    # bill: long, straight and dagger-like, from the front of the head, pointing forward and a little down
    tb = 0.905
    base = B.point(tb, -math.pi / 2) + Vector((0, B.ry(tb) * 0.55, 0))
    L = s.bill * H
    d0 = B.ry(tb) * 0.42 * s.bill_depth
    w0 = B.rx(tb) * 0.36
    dirv = Vector((0, -math.cos(math.radians(8)), -math.sin(math.radians(8))))
    DV, DROOP = Vector((0, 0, 1)), Vector((0, 0, -1))   # bill depth axis, decurve direction
    if s.swim:
        # head stretched forward in line with the body: the bill continues the crown axis
        tb = 0.935
        base = Vector((0, B.yc(tb) - B.ry(tb) * 0.12, tb * H))
        d0 = B.ry(0.905) * 0.42 * s.bill_depth
        w0 = B.rx(0.905) * 0.36
        dirv = Vector((0, -math.sin(math.radians(7)), math.cos(math.radians(7))))
        DV, DROOP = Vector((0, 1, 0)), Vector((0, -1, 0))
    rings = []
    m = 18
    for i in range(m):
        u = i / (m - 1)
        p = base + dirv * (u * (L + B.ry(tb) * 0.55)) + DROOP * (0.012 * H * u * u)
        d = d0 * interp([(0.0, 1.0), (0.3, 0.80), (0.6, 0.55), (0.85, 0.30), (1.0, 0.06)], u)
        w = w0 * interp([(0.0, 1.0), (0.3, 0.72), (0.6, 0.48), (0.85, 0.28), (1.0, 0.06)], u)
        ring = []
        for k in range(16):
            a = 2 * math.pi * k / 16
            ring.append(p + Vector((w * math.cos(a), 0, 0)) + DV * (d * math.sin(a)))
        rings.append(ring)
    tip = base + dirv * (L + B.ry(tb) * 0.55 + 0.004 * H) + DROOP * (0.013 * H)
    mb.add(nh.outward(loft(rings, cap_end=tip)), s.bill_col)

    # flippers: stiff aerofoils from the shoulder, hanging down and out ~20 deg, slightly back,
    # leading edge forward, elbow bend about a third of the way along
    for sx in (-1, 1):
        t = 0.66
        rp = B.point(t, 0.0 if sx > 0 else math.pi)
        root = Vector((rp.x * 0.92, B.yc(t) + B.ry(t) * 0.05, rp.z))
        S = Vector((sx * math.sin(math.radians(30)), math.sin(math.radians(8)), -1.0))
        C = Vector((0, 1, 0.12))
        col = (lambda co, n, sx=sx: WHITE if n.x * sx < -0.35 else DARK)
        if s.swim:
            # held out to the side, swept ~25 deg back and a little down; leading edge forward
            # (toward the head, +z here), blade flat in the swimming plane
            root = Vector((rp.x * 0.90, B.yc(t) - B.ry(t) * 0.10, rp.z))
            S = Vector((sx * 1.0, -0.10, -0.47))
            C = Vector((0, 0.10, -1.0))
            col = (lambda co, n: WHITE if n.y < -0.35 else DARK)   # pale underside (belly side)
        mb.add(blade(root, S, C, s.flipper * H,
                     [(0.0, 0.105 * H), (0.18, 0.112 * H), (0.45, 0.095 * H), (0.75, 0.068 * H), (1.0, 0.038 * H)],
                     0.13, bend=(0.35, s.elbow)), col)

    # feet: short, broad webbed feet in front, toes splayed; a short stiff tail propped behind
    for sx in (-1, 1) if not s.swim else ():
        root = Vector((sx * B.rx(0.07) * 0.42, B.yc(0.07) - B.ry(0.07) * 0.62, 0.014 * H))
        # short, thick tarsus from the belly down to the foot
        hip = Vector((sx * B.rx(0.10) * 0.45, B.yc(0.10) - B.ry(0.10) * 0.35, 0.10 * H))
        mb.add(nh.tube([tuple(hip), tuple(root + Vector((0, 0.004 * H, 0.004 * H)))], [0.032 * H, 0.024 * H],
                       sides=12), s.foot_col)
        for toe in (-1, 0, 1):
            d = Vector((sx * 0.22 + toe * 0.42, -1.0, -0.05)).normalized()
            tipp = root + d * 0.085 * H
            mb.add(nh.tube([tuple(root), tuple(root.lerp(tipp, 0.6) + Vector((0, 0, 0.004 * H))), tuple(tipp)],
                           [0.016 * H, 0.011 * H, 0.005 * H], sides=10), s.foot_col)
        # webbing between the toes: a thin fan
        mb.add(nh.ellipsoid(tuple(root + Vector((sx * 0.006 * H, -0.045 * H, 0.0))),
                            (0.045 * H, 0.04 * H, 0.007 * H)), s.foot_col)
    if not s.swim:
        tr = Vector((0, B.yc(0.08) + B.ry(0.08) * 0.85, 0.08 * H))
        mb.add(nh.tube([tuple(tr), tuple(tr + Vector((0, 0.07 * H, -0.065 * H)))], [0.035 * H, 0.008 * H],
                       sides=10, scale_xy=(1.6, 0.6)), DARK)
    else:
        # swimming: feet trail behind beside the short tail, toes pointing back, webs flat
        for sx in (-1, 1):
            hip = Vector((sx * B.rx(0.15) * 0.50, B.yc(0.15) - B.ry(0.15) * 0.45, 0.15 * H))
            root = Vector((sx * B.rx(0.06) * 0.80, B.yc(0.06) - B.ry(0.06) * 0.25, 0.015 * H))
            mb.add(nh.tube([tuple(hip), tuple(root)], [0.030 * H, 0.022 * H], sides=12), s.foot_col)
            for toe in (-1, 0, 1):
                d = Vector((sx * 0.06 + toe * 0.20, 0.05, -1.0)).normalized()
                tipp = root + d * 0.085 * H
                mb.add(nh.tube([tuple(root), tuple(root.lerp(tipp, 0.6)), tuple(tipp)],
                               [0.015 * H, 0.010 * H, 0.005 * H], sides=10), s.foot_col)
            mb.add(nh.ellipsoid(tuple(root + Vector((sx * 0.004 * H, 0.0, -0.048 * H))),
                                (0.026 * H, 0.006 * H, 0.046 * H)), s.foot_col)
        tr = Vector((0, B.yc(0.07) + B.ry(0.07) * 0.30, 0.07 * H))
        mb.add(nh.tube([tuple(tr), tuple(tr + Vector((0, 0.012 * H, -0.095 * H)))], [0.030 * H, 0.008 * H],
                       sides=10, scale_xy=(0.6, 1.6)), DARK)

    # eyes: small, high on the side of the head
    for sx in (-1, 1):
        t, a = 0.93, math.radians(-38)
        out = Vector((sx * 0.85, -0.45, 0.25)).normalized()
        if s.swim:
            t, a = 0.915, math.radians(12)
            out = Vector((sx * 0.88, 0.15, 0.40)).normalized()
        p = B.point(t, a if sx > 0 else math.pi - a)
        nh.eye(mb, tuple(p), tuple(out), 0.0095 * H, DARK, iris=(0.42, 0.22, 0.10), lid=False,
               socket=(0.25, 0.26, 0.30))

    obj = mb.to_object(s.name)
    if s.swim:
        # crown (+z) -> forward (-y), belly (-y) -> down (-z)
        from mathutils import Matrix
        obj.data.transform(Matrix.Rotation(math.radians(90), 4, 'X'))
        obj.data.update()
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


def main(spec):
    nh.run(lambda: build(spec), spec.name, background=(0.05, 0.22, 0.32), views=((35, 15), (-90, 5), (0, 80)))


SPEC = Upright(name="AnthropornisNordenskjoeldi", height=1.75, girth=1.04, bill=0.17, bill_depth=0.75, flipper=0.33,
               swim=True)

if __name__ == "__main__":
    main(SPEC)
