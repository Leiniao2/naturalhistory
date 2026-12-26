"""
Procedural peacock mantis shrimp (Odontodactylus scyllarus, Indo-Pacific reefs) for the map.

A stomatopod about 10-18 cm long: a long, flattened, segmented body - a small carapace,
three short exposed thoracic segments, five broad abdominal segments and a spiny telson
with paddle-like uropods beside it. Mostly bright olive-green, each segment's front edge
dark; the carapace with a leopard pattern of dark rings. On the head two big oval eyes
on blue stalks (pinkish-grey with a dark mid-band), three-branched antennules and flaring
orange-red antennal scales. The raptorial forelimbs are folded under the head like a
mantis's: a stout red-orange arm spotted cream (leopard pattern) ending in a heavy pink
club. Slender red walking legs, red swimmerets, a tail fan red and orange with blue.

Faces -Y, pivot at the body centre (Swim style, like the other crustaceans).

Usage:
  blender --background --python tools/blender/odontodactylus_scyllarus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OdontodactylusScyllarus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

GREEN = (0.32, 0.60, 0.20)
GREEN_LIGHT = (0.55, 0.76, 0.30)
DARK = (0.08, 0.22, 0.10)
BELLY = (0.62, 0.66, 0.40)
RED = (0.78, 0.10, 0.08)
ORANGE = (0.95, 0.42, 0.10)
CREAM = (0.96, 0.92, 0.78)
PINK = (0.95, 0.55, 0.62)
BLUE = (0.10, 0.42, 0.82)
EYE = (0.50, 0.70, 0.60)          # greenish compound eye (photos)
EYE_BAND = (0.12, 0.16, 0.15)

HEAD_Y, CARA_Y1, THOR_Y1, ABD_Y1 = -0.44, -0.16, -0.02, 0.36
SEGS = 5


def axis_z(y):
    return 0.02 * math.sin((y - HEAD_Y) / (ABD_Y1 - HEAD_Y) * math.pi) - 0.02 * nh.smoothstep(0.25, 0.45, y)


def body_col(co, n):
    co = Vector(co)
    c = nh.lerp(GREEN, GREEN_LIGHT, 0.3 + 0.3 * noise.noise(co * 14.0))
    y = co.y
    if y < CARA_Y1:      # carapace: leopard rings
        dist, _p = noise.voronoi(Vector((co.x * 26.0, co.y * 26.0, co.z * 26.0)))
        d = dist[1] - dist[0]
        if d < 0.09:
            c = nh.lerp(DARK, GREEN, 0.25)
        elif dist[0] < 0.12:
            c = nh.lerp(GREEN_LIGHT, CREAM, 0.4)
    elif y < THOR_Y1:    # exposed thoracic segments
        f = ((y - CARA_Y1) / ((THOR_Y1 - CARA_Y1) / 3)) % 1.0
        c = nh.lerp(c, DARK, 0.85 * (1.0 - nh.smoothstep(0.0, 0.3, f)))
    elif y < ABD_Y1:     # abdominal segments: dark front edge, a pale band behind it
        f = ((y - THOR_Y1) / ((ABD_Y1 - THOR_Y1) / SEGS)) % 1.0
        c = nh.lerp(c, DARK, 0.9 * (1.0 - nh.smoothstep(0.0, 0.18, f)))
        c = nh.lerp(c, GREEN_LIGHT, 0.5 * nh.smoothstep(0.18, 0.3, f) * (1.0 - nh.smoothstep(0.3, 0.45, f)))
        if abs(co.x) > 0.08 and n.z < 0.5:   # blue spots low on the side plates
            sp = noise.noise(Vector((co.x * 3.0, (f - 0.6) * 4.0, co.z * 30.0)))
            if 0.35 < f < 0.85 and sp > -0.1:
                c = nh.lerp(c, BLUE, 0.8)
    else:                # telson: green with orange spines along its ridges
        c = nh.lerp(GREEN, ORANGE, 0.5 * nh.smoothstep(0.4, 0.46, y))
    return nh.lerp(BELLY, c, nh.smoothstep(-0.75, -0.1, n.z))


def body():
    rows = [(0, HEAD_Y - 0.03, axis_z(HEAD_Y) + 0.01, 0.0, 0.0),
            (0, HEAD_Y, axis_z(HEAD_Y) + 0.01, 0.035, 0.03),
            (0, HEAD_Y + 0.05, axis_z(HEAD_Y + 0.05), 0.065, 0.05),
            (0, -0.30, axis_z(-0.30), 0.085, 0.06),
            (0, CARA_Y1 + 0.02, axis_z(CARA_Y1), 0.095, 0.062),
            (0, CARA_Y1 + 0.03, axis_z(CARA_Y1), 0.08, 0.055)]
    seg = (THOR_Y1 - CARA_Y1) / 3
    for s in range(3):
        y = CARA_Y1 + seg * (s + 0.6)
        rows.append((0, y, axis_z(y), 0.085 + 0.006 * s, 0.056))
    aseg = (ABD_Y1 - THOR_Y1) / SEGS
    for s in range(SEGS):
        for f, k in ((0.15, 0.94), (0.65, 1.0)):
            y = THOR_Y1 + aseg * (s + f)
            rows.append((0, y, axis_z(y), (0.105 - 0.004 * s) * k, (0.065 - 0.003 * s) * k))
    rows += [(0, ABD_Y1 + 0.03, axis_z(ABD_Y1 + 0.03), 0.07, 0.035),
             (0, ABD_Y1 + 0.09, axis_z(ABD_Y1 + 0.09), 0.055, 0.022),
             (0, ABD_Y1 + 0.12, axis_z(ABD_Y1 + 0.12), 0.0, 0.0)]
    spine = kit.Spine(rows, steps=3)
    parts = [spine.mesh(sides=22, power=2.4)]
    # dorsal ridges (carinae) on the telson
    for sx in (-1, 0, 1):
        y0 = ABD_Y1 + 0.01
        parts.append(nh.tube([(sx * 0.025, y0, axis_z(y0) + 0.03), (sx * 0.03, y0 + 0.09, axis_z(y0 + 0.09) + 0.02)],
                             [0.008, 0.004], sides=6))
    return kit.fuse_parts(parts, 0.006, 6000, smooth=5)


def leopard_limb(co, _n):
    dist, _p = noise.voronoi(Vector(co) * 55.0)
    return CREAM if dist[0] < 0.28 else RED


def raptorial(mb, sx):
    """The folded smashing limb: a stout spotted merus reaching forward under the head, the
    club (propodus with the dactyl's swollen heel) folded back beneath it."""
    base = Vector((sx * 0.045, -0.36, -0.04))
    knee = Vector((sx * 0.075, -0.465, -0.085))
    mb.add(kit.limb([base, base.lerp(knee, 0.5) + Vector((sx * 0.01, 0, 0.005)), knee], [0.022, 0.030, 0.026], sides=12), leopard_limb)
    # club: a heavy rounded knob at the front, the propodus folded back along the merus
    club = knee + Vector((sx * 0.005, -0.015, -0.012))
    mb.add(nh.ellipsoid(tuple(club), (0.032, 0.040, 0.034), subdivisions=3),
           lambda co, n: nh.lerp(PINK, CREAM, 0.4 * max(0.0, n.z)))
    back = knee + Vector((-sx * 0.01, 0.12, -0.035))
    mb.add(kit.limb([club + Vector((0, 0.02, -0.01)), club.lerp(back, 0.5), back], [0.022, 0.018, 0.010], sides=10),
           lambda co, n: nh.lerp(PINK, RED, 0.4))
    # small orange spines along the folded dactyl
    for t in (0.3, 0.55, 0.8):
        p = club.lerp(back, t) + Vector((0, 0, -0.015))
        mb.add(nh.tube([tuple(p), tuple(p + Vector((0, -0.01, -0.02)))], [0.004, 0.0], sides=4), ORANGE)


def eye(mb, sx):
    stalk0 = Vector((sx * 0.018, HEAD_Y - 0.01, 0.04))
    stalk1 = Vector((sx * 0.036, HEAD_Y - 0.045, 0.082))
    mb.add(kit.limb([stalk0, stalk0.lerp(stalk1, 0.5), stalk1], [0.012, 0.010, 0.013], sides=10), BLUE)
    c = stalk1 + Vector((sx * 0.004, -0.004, 0.022))

    def col(co, n, c=c):
        dz = co.z - c.z
        if abs(dz) < 0.0045:
            return EYE_BAND       # the mid-band of the eye
        return nh.lerp(EYE, (0.36, 0.52, 0.50), 0.4 * nh.smoothstep(0.0, -0.02, dz))
    mb.add(nh.ellipsoid(tuple(c), (0.02, 0.022, 0.028), subdivisions=3), col)
    mb.add(nh.ellipsoid(tuple(c + Vector((sx * 0.007, -0.017, 0.0))), (0.005, 0.004, 0.004), subdivisions=1), (0.05, 0.03, 0.05))


def antennae(mb, sx):
    # antennules: a stalk splitting into three whips, banded orange
    b = Vector((sx * 0.012, HEAD_Y - 0.02, 0.03))
    j = b + Vector((sx * 0.03, -0.10, 0.05))
    mb.add(kit.limb([b, b.lerp(j, 0.5), j], [0.008, 0.007, 0.006], sides=6), ORANGE)
    for k in range(3):
        a = (k - 1) * 0.35
        tip = j + Vector((sx * (0.06 + 0.08 * a), -0.22, 0.10 + 0.05 * k))
        pts = [j.lerp(tip, i / 10) + Vector((0, 0, 0.03 * math.sin(i / 10 * math.pi))) for i in range(11)]
        mb.add(nh.tube([tuple(p) for p in pts], [0.004] * 10 + [0.0], sides=4),
               lambda co, n, j=j: ORANGE if ((Vector(co) - j).length * 40.0) % 1.0 < 0.5 else CREAM)
    # antennal scale: a flat oval paddle flaring to the side, orange-red with a yellow rim
    root = Vector((sx * 0.05, HEAD_Y + 0.01, 0.0))
    out = Vector((sx * 0.9, -0.5, 0.25)).normalized()
    c = root + out * 0.06
    up = Vector((0, 0, 1))
    rot_x = out
    rot_y = up.cross(out).normalized()
    rot_z = rot_x.cross(rot_y)
    from mathutils import Matrix
    m = Matrix((rot_x, rot_y, rot_z)).transposed()
    mb.add(nh.ellipsoid(tuple(c), (0.06, 0.03, 0.006), subdivisions=3, rotation=m),
           lambda co, n, c=c: (0.98, 0.78, 0.15) if (Vector(co) - c).length > 0.045 else RED)
    # the antenna's own whip
    w0 = root + out * 0.02
    mb.add(nh.tube([tuple(w0), tuple(w0 + Vector((sx * 0.04, -0.14, 0.03)))], [0.005, 0.0], sides=4), ORANGE)


def legs(mb, sx):
    for k, y in enumerate((-0.12, -0.075, -0.03)):
        hip = Vector((sx * 0.06, y, -0.035))
        knee = hip + Vector((sx * 0.05, -0.01, -0.03))
        foot = knee + Vector((sx * 0.02, 0.0, -0.06))
        mb.add(kit.limb([hip, knee, foot], [0.010, 0.008, 0.004], sides=6), RED)
    # swimmerets under the abdomen
    aseg = (ABD_Y1 - THOR_Y1) / SEGS
    for s in range(SEGS):
        y = THOR_Y1 + aseg * (s + 0.5)
        p = Vector((sx * 0.04, y, axis_z(y) - 0.05))
        mb.add(nh.ellipsoid(tuple(p + Vector((sx * 0.012, 0.01, -0.018))), (0.026, 0.02, 0.006), subdivisions=2), RED)


def tail_fan(mb, sx):
    """Uropods: a two-part paddle each side of the telson, red-orange with blue."""
    root = Vector((sx * 0.06, ABD_Y1 + 0.01, axis_z(ABD_Y1) - 0.01))
    for k, (dx, ln, col) in enumerate(((0.035, 0.15, ORANGE), (0.085, 0.12, RED))):
        c = root + Vector((sx * dx, 0.05 + 0.01 * k, -0.005))
        mb.add(nh.ellipsoid(tuple(c), (0.038, ln * 0.6, 0.008), subdivisions=3),
               lambda co, n, c=c, col=col: BLUE if (Vector(co) - c).length < 0.03 else col)
        # spines on the outer branch
        if k == 1:
            for t in range(3):
                p = c + Vector((sx * 0.025, -0.02 + 0.03 * t, 0))
                mb.add(nh.tube([tuple(p), tuple(p + Vector((sx * 0.02, 0.03, 0)))], [0.004, 0.0], sides=4), ORANGE)


def build():
    mb = nh.MeshBuilder()
    fused = body()
    mb.add(fused, body_col)
    for sx in (1, -1):
        raptorial(mb, sx)
        eye(mb, sx)
        antennae(mb, sx)
        legs(mb, sx)
        tail_fan(mb, sx)
    obj = mb.to_object("OdontodactylusScyllarus", roughness=0.35)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "OdontodactylusScyllarus", background=(0.05, 0.16, 0.22), views=((35, 30), (-90, 8), (0, 85)))
