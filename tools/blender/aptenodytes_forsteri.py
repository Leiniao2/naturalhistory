"""
Procedural emperor penguin (Aptenodytes forsteri, Pleistocene to today,
Antarctica) for map colonies.

The largest living penguin, about 1.1-1.3 m tall and 22-45 kg, which breeds on
the sea ice through the Antarctic winter and dives to over 500 m: blue-black
back, flippers and head, a white belly washed pale yellow on the breast, golden
ear patches on the sides of the neck and an orange-pink plate on the long,
slightly decurved bill. Shown swimming with its flippers spread.

The bird is one lofted shell from the bill base to the tail (nh_b2_quaternary_kit.loft):
the small, flat-crowned head runs straight into the thick neck and the torpedo body, the
forehead slopes into the culmen, and the bill is its own decurved lofted wedge. Flippers are
stiff, swept-back airfoils (nh_flight.make_wing); the black feet trail under the short tail.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/aptenodytes_forsteri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AptenodytesForsteri.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_flight  # noqa: E402
import nh_b2_quaternary_kit as kit  # noqa: E402

NAME = "AptenodytesForsteri"
BLACK = (0.035, 0.04, 0.06)
SLATE = (0.20, 0.24, 0.30)      # blue-grey back of the adult
WHITE = (0.95, 0.94, 0.90)
CREAM = (1.0, 0.90, 0.58)       # yellow wash of the upper breast
GOLD = (0.98, 0.70, 0.12)       # ear patch
BILL = (0.05, 0.05, 0.06)
PLATE = (0.95, 0.52, 0.38)      # mandibular plate
FOOT = (0.06, 0.06, 0.07)
EYE = (0.12, 0.06, 0.04)

# body stations, bill base to tail: (y, centre z, half width, up, down)
BODY = [
    (-0.470, 0.050, 0.030, 0.026, 0.024),
    (-0.445, 0.046, 0.046, 0.040, 0.036),
    (-0.405, 0.040, 0.062, 0.058, 0.052),
    (-0.355, 0.034, 0.072, 0.068, 0.066),
    (-0.300, 0.028, 0.080, 0.074, 0.080),
    (-0.235, 0.018, 0.100, 0.090, 0.110),
    (-0.150, 0.006, 0.145, 0.130, 0.160),
    (-0.040, 0.000, 0.178, 0.160, 0.186),
    (0.080, 0.000, 0.180, 0.160, 0.180),
    (0.200, 0.004, 0.160, 0.140, 0.150),
    (0.310, 0.010, 0.120, 0.104, 0.104),
    (0.410, 0.016, 0.072, 0.064, 0.060),
    (0.480, 0.020, 0.036, 0.032, 0.030),
    (0.530, 0.022, 0.0, 0.0, 0.0),
]


def _at(y, k):
    """Linear interpolation of station field k at y."""
    st = BODY
    if y <= st[0][0]:
        return st[0][k]
    for a, b in zip(st, st[1:]):
        if y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return a[k] + (b[k] - a[k]) * t
    return st[-1][k]


def body_shell():
    return kit.loft([((0, y, z), hw, up, dn) for y, z, hw, up, dn in BODY], sides=32, sub=4)


def bill_shell():
    """Long, slender, slightly decurved bill: deep at the gape, pointed, culmen ridged."""
    st = []
    n = 8
    for i in range(n + 1):
        t = i / n
        y = -0.43 - 0.155 * t
        z = 0.048 - 0.030 * t ** 1.6
        w = 0.024 * (1 - t) ** 0.9 + 0.002
        up = 0.022 * (1 - t) ** 0.9 + 0.002
        dn = 0.020 * (1 - t) ** 0.9 + 0.002
        if i == n:
            w = up = dn = 0.0
        st.append(((0, y, z), w, up, dn))
    return kit.loft(list(reversed(st)), sides=16, sub=2, ridge=0.3, keel=0.25)


def body_color(co, n):
    y = co.y
    zc, hw, up, dn = _at(y, 1), _at(y, 2), _at(y, 3), _at(y, 4)
    v = (co.z - zc) / max(up if co.z > zc else dn, 1e-4)    # -1 belly .. +1 back
    s = abs(co.x) / max(hw, 1e-4)                            # 0 mid-line .. 1 flank
    # black hood: the whole head and chin; the dark back reaches down the flanks to about
    # mid-height on the body, a dark line runs down the side of the breast from the flipper
    head = nh.smoothstep(-0.27, -0.31, y)
    line = -0.25 + 0.15 * nh.smoothstep(-0.1, 0.35, y)
    chin = head * nh.smoothstep(-0.95, -0.75, v + 0.5 * nh.smoothstep(-0.33, -0.27, y) - 0.5 * nh.smoothstep(-0.33, -0.38, y))
    dark = max(chin, nh.smoothstep(line - 0.08, line + 0.08, v), nh.smoothstep(0.46, 0.5, y))
    back = nh.lerp(BLACK, SLATE, nh.smoothstep(-0.25, 0.0, y) * nh.smoothstep(0.2, 0.7, v) * 0.6)
    belly = nh.lerp(WHITE, CREAM, nh.smoothstep(-0.02, -0.18, y) * nh.smoothstep(-0.2, -0.6, v))
    col = nh.lerp(belly, back, dark)
    # golden ear patch: a comma behind the eye, widening down the neck side and fading into the
    # yellow of the upper breast
    top = 0.25 - 5.0 * (y + 0.37)          # upper edge drops toward the back: a comma
    ear = nh.smoothstep(-0.385, -0.365, y) * nh.smoothstep(-0.25, -0.29, y) * nh.smoothstep(0.5, 0.75, s) \
        * nh.smoothstep(top, top - 0.15, v) * nh.smoothstep(top - 0.75, top - 0.55, v)
    col = nh.lerp(col, GOLD, ear)
    g = 1.0 + 0.05 * noise.noise(co * 40.0)
    return tuple(max(0.0, min(1.0, c * g)) for c in col)


def flipper_color(t, c, top):
    if top:
        return nh.lerp(BLACK, SLATE, 0.3)
    return nh.lerp(WHITE, BLACK, max(nh.smoothstep(0.75, 0.95, c), nh.smoothstep(0.85, 1.0, t)) * 0.8)


def build():
    parts = nh.MeshBuilder()
    parts.add(body_shell(), WHITE)
    # short stiff tail and the feet trailing under it, fused into the body
    parts.add(nh.tube([(0, 0.44, 0.02), (0, 0.53, 0.02), (0, 0.60, 0.018)], [0.035, 0.03, 0.0], sides=10,
                      scale_xy=(1.0, 0.35)), BLACK)
    fused = parts.fuse(voxel=0.006, smooth=4, smooth_factor=0.5, max_tris=9500)
    mb = nh.MeshBuilder()
    mb.add(fused, body_color)
    bill = bill_shell()

    def bill_color(co, n):
        # pink-orange plate along the basal two thirds of the lower mandible
        lower = nh.smoothstep(0.004, -0.004, co.z - (0.048 - 0.030 * ((-0.43 - co.y) / 0.155) ** 1.6 if co.y < -0.43 else 0.048))
        return nh.lerp(BILL, PLATE, lower * nh.smoothstep(-0.56, -0.53, co.y) * nh.smoothstep(0.004, 0.012, abs(co.x) + 0.01))
    mb.add(bill, bill_color)
    # small dark eyes high on the side of the head, just behind the gape
    ref = body_shell()
    for sx in (-1, 1):
        o = Vector((sx * 0.3, -0.405, 0.062))
        hit, nrm = kit.surface_point(ref, o, (-sx, 0.0, -0.05))
        if hit is not None:
            nh.eye(mb, hit, nrm, 0.0105, BLACK, iris=EYE, lid=False)
    ref.free()
    # stiff, swept flippers
    for side in (1, -1):
        mb.add(*nh_flight.make_wing(side, 0.42, flipper_color, root_x=0.12, y0=-0.16, z0=0.02,
                                    leading=((0.0, -0.01), (0.5, 0.05), (1.0, 0.17)),
                                    chord=((0.0, 0.12), (0.35, 0.10), (0.8, 0.065), (1.0, 0.02)),
                                    dihedral=((0.0, 0.0), (0.5, -0.04), (1.0, -0.09)),
                                    thickness=((0.0, 0.026), (0.5, 0.016), (1.0, 0.006)), stations=12))
    # black feet trailing back under the tail
    for sx in (-1, 1):
        a = Vector((sx * 0.06, 0.36, -0.07))
        b = Vector((sx * 0.07, 0.48, -0.06))
        mb.add(nh.tube([a, b], [0.03, 0.012], sides=8, scale_xy=(1.4, 0.5)), FOOT)
        for dx in (-0.025, 0.0, 0.025):
            mb.add(nh.tube([b, b + Vector((sx * dx, 0.05, 0.004))], [0.012, 0.004], sides=6, scale_xy=(1.0, 0.6)), FOOT)
    obj = mb.to_object(NAME, roughness=0.5)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.05, 0.22, 0.32), views=((35, 25), (-90, 5), (0, 80)))
