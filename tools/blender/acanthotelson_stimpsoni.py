"""
Procedural Acanthotelson stimpsoni (Late Carboniferous of Mazon Creek, Illinois, a syncarid
crustacean about 6 cm long) for map colonies (Swim style).

A shrimp without a carapace, so every segment shows: a small head with two pairs of long
antennae (the inner pair split in two) and stalked dark eyes, eight similar thoracic segments
carrying long, spiny walking legs that hang down and forward, six abdominal segments curving
gently down, small swimming legs beneath, and a tail fan of four paddle-shaped uropods
round a long, spiny telson. Translucent tan-orange with darker segment margins.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/acanthotelson_stimpsoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Acanthotelson.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "Acanthotelson"
BODY = (0.86, 0.56, 0.32)
EDGE = (0.56, 0.30, 0.16)
BELLY = (0.95, 0.80, 0.62)
LEG = (0.84, 0.58, 0.36)
SPINE = (0.98, 0.88, 0.70)
EYE = (0.05, 0.04, 0.04)
ANT = (0.70, 0.44, 0.24)


def centre(t):
    """Body centre line: t = 0 head .. 1 telson base; the abdomen curves down."""
    y = -0.55 + t * 1.05
    z = 0.03 * math.sin(t * math.pi) - 0.08 * max(0.0, (t - 0.55) / 0.45) ** 2
    return Vector((0, y, z))


def segcol(c, L):
    def col(co, n):
        d = co.y - c.y
        if n.z < -0.3:
            return BELLY
        return EDGE if d > L * 0.55 else BODY
    return col


# segment lengths (fractions of head-to-telson-base length): head, 8 short thoracic
# segments, 6 longer abdominal ones, the sixth the longest (Packard 1885 pl. 1; ISM 14824)
_SEGL = [0.09] + [0.05] * 8 + [0.068] * 5 + [0.10]
_SEGT = [0.0]
for _l in _SEGL:
    _SEGT.append(_SEGT[-1] + _l / sum(_SEGL))


def _wh(t):
    """Half width and half height of the trunk at t (egg section, deeper than wide in front)."""
    w = 0.050 - 0.020 * max(0.0, (t - 0.50) / 0.50) ** 1.3
    h = 0.060 - 0.028 * max(0.0, (t - 0.45) / 0.55) ** 1.2
    if t < 0.07:                                   # head narrows to a short rostrum
        k = t / 0.07
        w, h = w * (0.62 + 0.38 * k), h * (0.65 + 0.35 * k)
    return w, h


def build():
    import nh_jur_kit as kit
    mb = nh.MeshBuilder()
    nseg = len(_SEGL)
    # trunk: one smooth loft, each tergite's rear rim slightly proud of the next (no beads)
    rows = []
    for i in range(nseg):
        t0, t1 = _SEGT[i], _SEGT[i + 1]
        for k, u in enumerate((0.0, 0.12, 0.5, 0.88, 1.0)):
            t = t0 + (t1 - t0) * u
            w, h = _wh(t)
            g = 1.0 if i == 0 else (0.93 + 0.07 * min(1.0, u / 0.12)) if u < 0.5 else 1.0
            c = centre(t)
            rows.append((0.0, c.y, c.z, w * g, h * g))
    rows.insert(0, (0.0, centre(0).y - 0.012, centre(0).z - 0.005, 0.012, 0.012))
    trunk = kit.Spine(rows, steps=1).mesh(sides=20, power=2.0)

    def body_col(co, n):
        t = (co.y + 0.55) / 1.05
        f = 0.5
        for i in range(nseg):
            if t <= _SEGT[i + 1]:
                f = (t - _SEGT[i]) / (_SEGT[i + 1] - _SEGT[i])
                break
        if n.z < -0.45:
            return BELLY
        c = EDGE if f > 0.84 else BODY
        return nh.lerp(c, BELLY, 0.35 * nh.smoothstep(0.0, -0.4, n.z))
    mb.add(trunk, body_col)

    for i in range(1, nseg):
        tm = (_SEGT[i] + _SEGT[i + 1]) / 2
        c = centre(tm)
        w, h = _wh(tm)
        if 1 <= i <= 8:
            # thoracic walking legs: long, slender, spiny, hanging down and slightly back
            for sx in (-1, 1):
                root = c + Vector((sx * w * 0.6, 0, -h * 0.75))
                knee = root + Vector((sx * 0.11, -0.03 + 0.008 * i, -0.035))
                foot = knee + Vector((sx * 0.07, 0.01 + 0.008 * i, -0.12))
                rr = [0.008, 0.006, 0.002]
                if i == 1:                         # first thoracic limb reduced
                    knee, foot = root.lerp(knee, 0.6), root.lerp(knee, 0.6) + (foot - knee) * 0.45
                elif i in (2, 3):                  # 2nd-3rd robust, spiny, held forward to seize prey
                    knee = root + Vector((sx * 0.09, -0.06, -0.02))
                    foot = knee + Vector((sx * 0.03, -0.07, -0.08))
                    rr = [0.011, 0.009, 0.003]
                mb.add(nh.tube([root, knee, foot], rr, sides=5), LEG)
                for k in (0.25, 0.5, 0.75):
                    q = knee.lerp(foot, k)
                    mb.add(nh.tube([q, q + Vector((sx * 0.010, 0.012, 0.004))], [0.0025, 0.0], sides=3), SPINE)
        elif i < nseg - 1:
            # abdominal swimming legs (pleopods), small
            for sx in (-1, 1):
                root = c + Vector((sx * w * 0.4, 0, -h * 0.85))
                mb.add(nh.tube([root, root + Vector((sx * 0.012, 0.03, -0.035))], [0.006, 0.002], sides=4), LEG)

    # head: eyes on stalks, antennae
    h0 = centre(0.0)
    for sx in (-1, 1):
        b = h0 + Vector((sx * 0.035, -0.03, 0.02))
        tip = b + Vector((sx * 0.022, -0.015, 0.008))
        mb.add(nh.tube([b, tip], [0.010, 0.009], sides=5), BODY)
        mb.add(nh.ellipsoid(tuple(tip + Vector((sx * 0.006, -0.004, 0))), (0.011, 0.012, 0.011), 2), EYE)
        # outer antenna (long)
        a0 = h0 + Vector((sx * 0.04, -0.05, -0.01))
        pts = [a0]
        d = Vector((sx * 0.25, -1, 0.1)).normalized()
        for k in range(8):
            d = (d + Vector((sx * 0.07, 0.05, 0.0))).normalized()
            pts.append(pts[-1] + d * 0.09)
        mb.add(nh.tube(pts, [0.006] + [0.004] * (len(pts) - 2) + [0.0], sides=4), ANT)
        # inner antenna: two flagella
        a1 = h0 + Vector((sx * 0.018, -0.055, 0.0))
        for f in (0, 1):
            pts = [a1]
            d = Vector((sx * (0.1 + 0.15 * f), -1, 0.15 - 0.1 * f)).normalized()
            for k in range(4):
                d = (d + Vector((sx * 0.05, 0.03, 0))).normalized()
                pts.append(pts[-1] + d * 0.07)
            mb.add(nh.tube(pts, [0.004] * (len(pts) - 1) + [0.0], sides=3), ANT)
        # antennal scale
        mb.add(nh.ellipsoid(tuple(h0 + Vector((sx * 0.05, -0.08, -0.01))), (0.018, 0.04, 0.006), 1), BODY)

    # tail fan: a long, narrow, spiny telson between two pairs of long narrow lanceolate
    # uropods held close (the three-pronged "fork" of the fossils); no marked bristles
    tb = centre(1.0) + Vector((0, -0.01, 0))
    dirn = (centre(1.0) - centre(0.97)).normalized()
    tel_tip = tb + dirn * 0.25
    mb.add(nh.tube([tb, tb.lerp(tel_tip, 0.5), tel_tip], [0.022, 0.014, 0.0], sides=8, scale_xy=(1.0, 0.45)), BODY)
    for k in range(5):
        q = tb.lerp(tel_tip, 0.25 + 0.15 * k)
        for sx in (-1, 1):
            mb.add(nh.tube([q, q + Vector((sx * 0.018, 0.014, 0))], [0.003, 0.0], sides=3), SPINE)
    for sx in (-1, 1):
        for k, (ang, L, wd) in enumerate(((0.16, 0.27, 0.022), (0.30, 0.24, 0.019))):
            d = (dirn * math.cos(ang) + Vector((sx * math.sin(ang), 0, 0))).normalized()
            base = tb + Vector((sx * 0.018, 0.0, -0.004 - 0.004 * k))
            pts = [base + d * L * f for f in (0.0, 0.2, 0.55, 0.85, 1.0)]
            rad = [wd * 0.45, wd, wd * 0.95, wd * 0.55, 0.0]
            mb.add(nh.tube(pts, rad, sides=8, scale_xy=(1.0, 0.18)), EDGE if k else BODY)
            side = Vector((sx * math.cos(ang), -math.sin(ang), 0)).normalized()

    obj = mb.to_object(NAME, roughness=0.35)
    vs = obj.data.vertices
    mn = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    mx = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (mn + mx) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.06, 0.18, 0.22), views=((35, 25), (0, 85), (-90, 8)))
