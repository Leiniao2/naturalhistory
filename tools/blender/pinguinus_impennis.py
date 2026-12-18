"""
Procedural great auk (Pinguinus impennis, Pleistocene - 1844; North Atlantic) for map colonies.

The largest auk and the original "penguin": a flightless seabird about 80 cm tall and 5 kg,
swimming with its short, stiff wings. Glossy black back, head and throat, white belly, a big
white oval patch between the eye and the bill, and a huge, deep, laterally flattened black bill
with a hooked tip and white grooves across it. Shown swimming, like the penguins.
Built as one lofted shell (nh_b2_quaternary_kit.loft) with a lofted, grooved bill and
nh_flight wings. Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/pinguinus_impennis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PinguinusImpennis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_flight  # noqa: E402
import nh_b2_quaternary_kit as qk  # noqa: E402

NAME = "PinguinusImpennis"
BLACK = (0.05, 0.045, 0.05)
BROWNISH = (0.10, 0.08, 0.07)   # the dark throat is a little browner than the back
WHITE = (0.94, 0.93, 0.90)
FOOT = (0.08, 0.07, 0.07)
EYE = (0.10, 0.06, 0.04)

# swimming pose, bill base to tail: (y, centre z, half width, up, down). A big head on a thick
# neck, the forehead rising straight from the deep bill; a long, torpedo body.
BODY = [
    (-0.318, 0.062, 0.016, 0.026, 0.026),
    (-0.302, 0.064, 0.029, 0.037, 0.034),
    (-0.278, 0.064, 0.039, 0.045, 0.040),
    (-0.248, 0.060, 0.044, 0.047, 0.044),
    (-0.212, 0.050, 0.047, 0.045, 0.050),
    (-0.166, 0.033, 0.062, 0.058, 0.070),
    (-0.100, 0.015, 0.098, 0.088, 0.110),
    (-0.020, 0.004, 0.125, 0.110, 0.132),
    (0.080, 0.000, 0.128, 0.110, 0.128),
    (0.180, 0.004, 0.105, 0.090, 0.100),
    (0.260, 0.010, 0.066, 0.058, 0.058),
    (0.320, 0.014, 0.030, 0.026, 0.024),
    (0.350, 0.015, 0.0, 0.0, 0.0),
]
BILL_BASE = Vector((0, -0.300, 0.062))
BILL_LEN = 0.105


def _at(y, k):
    st = BODY
    if y <= st[0][0]:
        return st[0][k]
    for a, b in zip(st, st[1:]):
        if y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return a[k] + (b[k] - a[k]) * t
    return st[-1][k]


def body_shell():
    return qk.loft([((0, y, z), hw, up, dn) for y, z, hw, up, dn in BODY], sides=32, sub=4)


def body_color(co, n):
    y = co.y
    zc, up, dn = _at(y, 1), _at(y, 3), _at(y, 4)
    v = (co.z - zc) / max(up if co.z > zc else dn, 1e-4)       # -1 belly .. +1 back
    # black head, neck and throat (summer); white from the breast back, the black back
    # reaching about half-way down the flanks
    head = nh.smoothstep(-0.15, -0.19, y)
    dark = max(head, nh.smoothstep(-0.30, -0.15, v), nh.smoothstep(0.31, 0.34, y))
    col = nh.lerp(WHITE, nh.lerp(BLACK, BROWNISH, head * nh.smoothstep(0.0, -0.6, v)), dark)
    # the big white oval patch in front of and above the eye
    d = ((y + 0.281) / 0.019) ** 2 + ((co.z - 0.084) / 0.014) ** 2
    col = nh.lerp(col, WHITE, nh.smoothstep(1.15, 0.85, d) * nh.smoothstep(0.018, 0.026, abs(co.x)))
    g = 1.0 + 0.05 * noise.noise(co * 40.0)
    return tuple(max(0.0, min(1.0, c * g)) for c in col)


def bill_color(co, n):
    u = (BILL_BASE.y - co.y) / BILL_LEN
    groove = any(abs(u - t) < 0.03 for t in (0.40, 0.52, 0.64)) and abs(co.x) > 0.008 and co.z > 0.03
    return WHITE if groove else BLACK


def wing_color(t, c, top):
    if top:
        return BLACK
    return nh.lerp(WHITE, BLACK, max(nh.smoothstep(0.7, 0.95, c), nh.smoothstep(0.85, 1.0, t)) * 0.8)


def build():
    parts = nh.MeshBuilder()
    parts.add(body_shell(), WHITE)
    # short pointed tail and the feet trailing under it, fused into the body
    parts.add(nh.tube([(0, 0.30, 0.018), (0, 0.37, 0.018), (0, 0.40, 0.016)], [0.03, 0.022, 0.0], sides=10,
                      scale_xy=(1.0, 0.35)), BLACK)
    mb = nh.MeshBuilder()
    mb.add(parts.fuse(voxel=0.005, smooth=4, smooth_factor=0.5, max_tris=8000), body_color)
    # the huge, deep, laterally flattened bill: hooked tip, white grooves across its side
    mb.add(qk.bill(BILL_BASE, BILL_LEN, 0.070, 0.026, hook=0.35, droop=0.010, ridge=0.5, keel=0.3, taper=0.7),
           bill_color, alpha=nh.HORN_ALPHA)
    ref = body_shell()
    qk.fix_eyes(mb, ref, (0.2, -0.262, 0.076), 0.0075, BLACK, EYE, ring=BLACK, ring_r=1.2)
    ref.free()
    # short, stiff wings used as flippers
    for side in (1, -1):
        mb.add(*nh_flight.make_wing(side, 0.20, wing_color, root_x=0.09, y0=-0.08, z0=0.02,
                                    leading=((0.0, -0.01), (0.5, 0.03), (1.0, 0.11)),
                                    chord=((0.0, 0.09), (0.4, 0.075), (0.85, 0.045), (1.0, 0.012)),
                                    dihedral=((0.0, 0.0), (0.5, -0.03), (1.0, -0.06)),
                                    thickness=((0.0, 0.022), (0.5, 0.014), (1.0, 0.005)), stations=12))
    # black webbed feet trailing back under the tail
    for sx in (-1, 1):
        a = Vector((sx * 0.05, 0.22, -0.06))
        b = Vector((sx * 0.06, 0.30, -0.05))
        mb.add(nh.tube([a, b], [0.022, 0.010], sides=8, scale_xy=(1.4, 0.5)), FOOT)
        for dx in (-0.02, 0.0, 0.02):
            mb.add(nh.tube([b, b + Vector((sx * dx, 0.05, 0.004))], [0.010, 0.003], sides=6,
                           scale_xy=(1.0, 0.5)), FOOT)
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
