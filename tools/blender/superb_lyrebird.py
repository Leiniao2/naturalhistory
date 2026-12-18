"""
Procedural low-poly superb lyrebird (Menura novaehollandiae), male in display.

A pheasant-sized brown ground bird on strong grey legs with its tail raised in
the classic lyre: two broad S-curved outer feathers banded chestnut with pale
notches, framing a fan of fine silvery filamentous plumes that arch outward.
The tail leans back a little so it still reads from a high map camera.

--female: the female (SuperbLyrebirdFemale.fbx, species.json femaleModel), drawn at the male's
scale beside him: a little smaller and plainer brown, her long tail of ordinary broad brown
feathers (no lyre-shaped outer feathers, no silvery filamentous fan) trailing back and down.

Usage:
  blender --background --python tools/blender/superb_lyrebird.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/SuperbLyrebird.fbx (SuperbLyrebirdFemale.fbx; faces -Y, pivot at the feet)
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

SEED = 11

BROWN = (0.30, 0.19, 0.11)
BROWN_DARK = (0.20, 0.12, 0.07)
BELLY = (0.50, 0.48, 0.46)
GREY_BROWN = (0.30, 0.28, 0.26)
RUFOUS = (0.40, 0.20, 0.09)
THROAT = (0.55, 0.30, 0.17)    # rufous throat
LEG = (0.38, 0.38, 0.40)
BEAK = (0.12, 0.11, 0.10)
EYE = (0.03, 0.03, 0.03)
CHESTNUT = (0.42, 0.20, 0.08)
NOTCH = (0.86, 0.78, 0.62)     # pale translucent notches in the lyrate feathers
FEATHER_EDGE = (0.16, 0.08, 0.04)
SILVER = (0.86, 0.88, 0.92)
SILVER_DARK = (0.48, 0.50, 0.56)

FEMALE = "--female" in sys.argv
NAME = "SuperbLyrebirdFemale" if FEMALE else "SuperbLyrebird"
HEN_TAIL = (0.27, 0.17, 0.10)
HEN_TAIL_DARK = (0.17, 0.10, 0.06)
HEN_SCALE = 0.93               # the female is a little smaller

TAIL_TILT = math.radians(-42)  # lean the tail back (+Y) so it shows from above
TAIL_BASE = Vector((0.0, 0.24, 0.50))


def ribbon(points, widths, thickness=0.012, plane_normal=Vector((0, 1, 0))):
    """Closed flat slab along points; the broad side faces plane_normal (feather vanes)."""
    import bmesh
    bm = bmesh.new()
    pts = [Vector(p) for p in points]
    rings = []
    for i, (p, w) in enumerate(zip(pts, widths)):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        t = (b - a).normalized()
        d = t.cross(plane_normal).normalized()   # width direction, in the vane plane
        n = d.cross(t).normalized()               # thickness direction
        hw, ht = w * 0.5, thickness * 0.5
        rings.append([bm.verts.new(p + d * hw + n * ht), bm.verts.new(p - d * hw + n * ht),
                      bm.verts.new(p - d * hw - n * ht), bm.verts.new(p + d * hw - n * ht)])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(4):
            j = (k + 1) % 4
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bezier(p0, p1, p2, p3, n):
    out = []
    for i in range(n):
        t = i / (n - 1)
        u = 1 - t
        out.append(Vector(p0) * u ** 3 + Vector(p1) * 3 * u * u * t + Vector(p2) * 3 * u * t * t + Vector(p3) * t ** 3)
    return out


def tail_xf(points):
    """Tilt tail geometry back around the tail base."""
    rot = Matrix.Rotation(TAIL_TILT, 3, "X")
    return [TAIL_BASE + rot @ (Vector(p) - TAIL_BASE) for p in points]


def param_color(path, fn):
    """Colour fn(s, co) where s in 0..1 is the nearest position along `path`."""
    n = len(path) - 1

    def color(co, normal):
        best = min(range(len(path)), key=lambda i: (path[i] - co).length_squared)
        return fn(best / n, co)
    return color


def build():
    rng = random.Random(SEED)
    mb = nh.MeshBuilder()

    # ---- body, neck and head fused into one shell: a plump, slightly forward-tilted body, a
    # medium neck and a small pheasant-like head with a flat crown
    parts = nh.MeshBuilder()
    body = nh.uv_ellipsoid((0, 0.02, 0.52), (0.14, 0.25, 0.155), segments=24, rings=14)
    nh.transform(body, Matrix.Translation((0, 0.02, 0.52)) @ Matrix.Rotation(math.radians(-12), 4, "X")
                 @ Matrix.Translation((0, -0.02, -0.52)))
    parts.add(body, BROWN)
    parts.add(nh.ellipsoid((0, -0.12, 0.53), (0.12, 0.13, 0.13), subdivisions=3), BROWN)   # full breast
    parts.add(nh.tube([(0, -0.15, 0.58), (0, -0.22, 0.67), (0, -0.26, 0.76), (0, -0.28, 0.80)],
                      [0.085, 0.064, 0.052, 0.05], sides=16), BROWN)
    head_c = Vector((0, -0.30, 0.82))
    parts.add(nh.ellipsoid(head_c, (0.052, 0.07, 0.052), subdivisions=3), BROWN)
    parts.add(nh.ellipsoid(head_c + Vector((0, -0.045, -0.008)), (0.032, 0.04, 0.032), subdivisions=2), BROWN)
    # thighs, feathered down to the hock
    for sx in (-1, 1):
        parts.add(nh.ellipsoid((sx * 0.07, 0.05, 0.40), (0.05, 0.065, 0.08), subdivisions=2), BROWN)
    fused = parts.fuse(voxel=0.011, smooth=6, smooth_factor=0.5, max_tris=9000)

    def body_color(co, n):
        grain = noise.noise(co * 30.0) * 0.06
        col = nh.lerp(BELLY, GREY_BROWN, nh.smoothstep(0.38, 0.6, co.z))            # pale grey-brown below
        col = nh.lerp(col, BROWN_DARK, max(0.0, n.z) * 0.2)
        # rufous throat and foreneck
        throat = nh.smoothstep(-0.2, -0.27, co.y) * nh.smoothstep(0.58, 0.68, co.z) * nh.smoothstep(0.1, -0.6, n.z + n.y * 0.3)
        col = nh.lerp(col, THROAT, throat * 0.85)
        return tuple(max(0.0, c * (1 + grain)) for c in col)
    mb.add(fused, body_color)
    # beak: slender, slightly downcurved, longer than in r1
    mb.add(nh.tube([(0, -0.365, 0.815), (0, -0.40, 0.812), (0, -0.43, 0.805), (0, -0.455, 0.795)],
                   [0.016, 0.012, 0.008, 0.0], sides=10, scale_xy=(0.75, 1.0)), BEAK)
    for sx in (-1, 1):
        nh.eye(mb, (sx * 0.045, -0.33, 0.832), (sx * 0.9, -0.3, 0.2), 0.011, GREY_BROWN, iris=EYE, lid=False)
    # ---- folded wings on the flanks: rufous-brown, rounded and short
    for sx in (-1, 1):
        wing = nh.uv_ellipsoid((sx * 0.088, 0.06, 0.575), (0.03, 0.2, 0.095), segments=16, rings=10)
        nh.transform(wing, Matrix.Translation((sx * 0.1, 0.06, 0.57)) @ Matrix.Rotation(math.radians(-14), 4, "X")
                     @ Matrix.Translation((-sx * 0.1, -0.06, -0.57)))
        mb.add(wing, lambda co, n: nh.lerp(RUFOUS, BROWN, nh.smoothstep(0.14, 0.25, co.y) * 0.6))
    # ---- strong grey legs with long toes
    for sx in (-1, 1):
        x = sx * 0.065
        leg = [(x, 0.03, 0.42), (x * 1.1, 0.07, 0.26), (x * 1.15, 0.0, 0.10), (x * 1.15, -0.02, 0.02)]
        mb.add(nh.tube(leg, [0.03, 0.024, 0.021, 0.02], sides=10), LEG)
        foot = Vector((x * 1.15, -0.02, 0.015))
        for ang in (-28, 0, 28):
            a = math.radians(ang + sx * 6)
            tip = foot + Vector((math.sin(a) * 0.11, -math.cos(a) * 0.11, -0.01))
            mb.add(nh.tube([foot, (foot + tip) / 2 + Vector((0, 0, 0.01)), tip], [0.014, 0.011, 0.0], sides=6), LEG)
        mb.add(nh.tube([foot, foot + Vector((0, 0.07, -0.005))], [0.012, 0.0], sides=4), LEG)  # hind toe

    if FEMALE:
        # ---- her plain tail: a long, narrow fan of broad brown feathers trailing back and a
        # little down from the rump, the outer ones shorter
        count = 8
        for i in range(count):
            u = (i + 0.5) / count * 2 - 1       # -1..1 across the tail
            length = 0.62 - 0.12 * abs(u) + rng.uniform(-0.02, 0.02)
            ctrl = [(u * 0.03, 0.22, 0.52 + 0.004 * i),
                    (u * 0.08, 0.22 + length * 0.35, 0.50),
                    (u * 0.15, 0.22 + length * 0.7, 0.43),
                    (u * 0.20, 0.22 + length, 0.35)]
            path = bezier(*ctrl, 10)
            widths = [0.04 + 0.04 * math.sin(min(1.0, k / 8) * math.pi * 0.6) for k in range(10)]
            widths[-1] = 0.045
            mb.add(ribbon(path, widths, thickness=0.012, plane_normal=Vector((0, -0.25, 1)).normalized()),
                   param_color(path, lambda t, co: nh.lerp(HEN_TAIL, HEN_TAIL_DARK, nh.smoothstep(0.7, 1.0, t))),
                   smooth=False)
        obj = mb.to_object(NAME)
        nh.ground_to_zero(obj)
        for v in obj.data.vertices:
            v.co *= HEN_SCALE
        return obj

    # ---- tail: two lyrate outer feathers
    for sx in (-1, 1):
        ctrl = [(sx * 0.03, 0.24, 0.50), (sx * 0.30, 0.30, 0.75), (sx * 0.06, 0.34, 1.15), (sx * 0.24, 0.30, 1.42)]
        path = bezier(*ctrl, 20)
        # tip curls outward and down in a smooth arc
        end, rad = path[-1], 0.055
        center = end + Vector((sx * rad * 0.2, 0, -rad))
        tip_curl = [center + Vector((sx * math.sin(a) * rad, -0.01 * k, math.cos(a) * rad))
                    for k, a in enumerate([0.5, 1.0, 1.5, 2.0, 2.5], 1)]
        path = tail_xf(path + tip_curl)
        widths = [0.03 + 0.07 * math.sin(min(1.0, i / (len(path) - 3)) * math.pi * 0.9) for i in range(len(path))]
        for k in range(1, 6):
            widths[-k] = min(widths[-k], 0.015 + 0.006 * k)

        def lyre_color(s, co):
            band = (s * 18.0) % 1.0
            c = NOTCH if 0.5 < band < 0.8 and 0.1 < s < 0.82 else CHESTNUT
            if s > 0.84:
                c = FEATHER_EDGE
            return c
        mb.add(ribbon(path, widths, thickness=0.014, plane_normal=Vector((0, 1, 0.25)).normalized()),
               param_color(path, lyre_color), smooth=False)

    # ---- fan of silvery filamentous plumes arching outward between the lyrates
    count = 26
    for i in range(count):
        u = (i + 0.5) / count * 2 - 1          # -1..1 across the fan
        spread = u * 0.42
        height = 1.05 + 0.25 * (1 - abs(u)) + rng.uniform(-0.05, 0.05)
        droop = abs(u) * 0.22
        ctrl = [(u * 0.02, 0.25, 0.52),
                (spread * 0.5, 0.30 + rng.uniform(-0.03, 0.03), 0.85),
                (spread * 1.05, 0.33, height),
                (spread * 1.35, 0.30 - droop * 0.2, height - droop)]
        path = tail_xf(bezier(*ctrl, 9))
        radii = [0.011 * (1 - k / 8) + 0.003 for k in range(9)]
        radii[-1] = 0.0
        mb.add(nh.tube(path, radii, sides=3),
               param_color(path, lambda s, co: nh.lerp(SILVER, SILVER_DARK, s ** 1.5 * 0.6)))
        # a few fine side barbs for the shimmering fuzz
        for k in (2, 3, 4, 5, 6, 7):
            p = path[k]
            sgn = 1.0 if k % 2 else -1.0
            side = Vector((sgn, rng.uniform(-0.3, 0.3), rng.uniform(0.0, 0.6))).normalized()
            mb.add(nh.tube([p, p + side * rng.uniform(0.06, 0.1)], [0.005, 0.0], sides=3), SILVER)

    # two wiry median plumes standing straight up in the middle
    for sx in (-1, 1):
        path = tail_xf(bezier((sx * 0.01, 0.25, 0.52), (sx * 0.04, 0.32, 0.9), (sx * 0.02, 0.35, 1.3), (sx * 0.08, 0.32, 1.5), 10))
        mb.add(nh.tube(path, [0.012 * (1 - k / 9) + 0.002 if k < 9 else 0 for k in range(10)], sides=4), SILVER_DARK)

    obj = mb.to_object("SuperbLyrebird")
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.25, 0.38, 0.22),
           views=((35, 25), (-90, 8), (20, 65)))
