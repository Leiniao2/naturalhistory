"""
Procedural Eopelobates wagneri (middle Eocene, ~47 Ma, the Messel lake, Germany) for map
colonies.

An extinct spadefoot toad (Pelobatidae), about 6-8 cm long: a squat, rounded toad-like
body with smooth skin, a short blunt head, big bulging eyes with vertical, cat-like
pupils, short arms and strong hind legs folded at the sides. Its living relatives dig
backwards into soil with a horny spade on each hind foot. Colour (unknown, after living
spadefoots): olive-brown with darker brown blotches, a cream belly and golden eyes.
Faces -Y, pivot on the ground (Ground, Hop).

Usage:
  blender --background --python tools/blender/eopelobates_wagneri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EopelobatesWagneri.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, Matrix  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402

OLIVE = (0.46, 0.42, 0.24)
BACK = (0.38, 0.33, 0.18)
BLOTCH = (0.24, 0.17, 0.09)
BELLY = (0.88, 0.84, 0.68)
SPADE = (0.15, 0.12, 0.08)
IRIS = (0.85, 0.66, 0.22)
PUPIL = (0.02, 0.02, 0.02)


def paint(co, n):
    c = cc.countershade(n, BELLY, OLIVE, BACK, lo=-0.6, mid=-0.2, hi=0.7)
    top = nh.smoothstep(-0.1, 0.3, n.z)
    c = nh.lerp(c, BLOTCH, 0.85 * cc.spots(co, 17.0, 0.27) * top)
    return cc.mottle(c, co, 0.06)


def parts():
    p = []
    # oval, slightly pear-shaped trunk (widest behind the middle), the back rising to the sacral hump
    p.append(nh.uv_ellipsoid((0, 0.02, 0.085), (0.125, 0.16, 0.085), 32, 20,
                             deform=lambda v: 1.0 + 0.07 * max(0.0, v.y) * (1 - abs(v.z))))
    p.append(nh.uv_ellipsoid((0, 0.09, 0.105), (0.07, 0.07, 0.06), 20, 12))             # sacral hump
    # broad, flat head with a short rounded snout, about as wide as the trunk at the eyes
    p.append(nh.uv_ellipsoid((0, -0.10, 0.095), (0.115, 0.095, 0.06), 28, 16,
                             deform=lambda v: 1.0 - 0.12 * max(0.0, -v.y) * abs(v.x)))
    p.append(nh.uv_ellipsoid((0, -0.09, 0.065), (0.105, 0.09, 0.045), 20, 12))           # throat
    for sx in (1, -1):
        # eyelid mound: the big eye sits in the head, under a skin brow, not on top of it
        p.append(nh.ellipsoid((sx * 0.07, -0.115, 0.14), (0.036, 0.04, 0.026), subdivisions=3))
        # arm: upper arm hidden at the side, forearm down, hand turned in
        p.append(nh.tube([(sx * 0.09, -0.05, 0.065), (sx * 0.125, -0.085, 0.04), (sx * 0.115, -0.13, 0.014),
                          (sx * 0.11, -0.14, 0.006)], [0.026, 0.021, 0.016, 0.013], sides=12))
        p.append(nh.uv_ellipsoid((sx * 0.11, -0.153, 0.005), (0.02, 0.018, 0.006), 12, 8))
        # hind leg folded Z-wise at the side (Eopelobates had long, slender hind legs)
        p.append(nh.tube([(sx * 0.07, 0.15, 0.075), (sx * 0.13, 0.08, 0.065), (sx * 0.175, -0.005, 0.05)],
                         [0.048, 0.04, 0.026], sides=14))
        p.append(nh.tube([(sx * 0.175, -0.005, 0.05), (sx * 0.17, 0.10, 0.035), (sx * 0.125, 0.20, 0.022)],
                         [0.026, 0.023, 0.016], sides=12))
        p.append(nh.tube([(sx * 0.125, 0.20, 0.014), (sx * 0.18, 0.13, 0.008), (sx * 0.215, 0.05, 0.006)],
                         [0.017, 0.015, 0.01], sides=10, scale_xy=(1.0, 0.6)))
    return p


def build():
    body = cc.fuse(parts(), voxel=0.0055, smooth=5, max_tris=10000, disp=cc.scales_disp(0.0008, 30.0))
    mb = nh.MeshBuilder()
    mb.add(body, paint)
    for sx in (1, -1):
        for a in (-0.5, 0.0, 0.5, 0.9):
            d = Matrix.Rotation(a * sx, 3, "Z") @ Vector((0, -1, 0))
            base = Vector((sx * 0.11, -0.158, 0.006))
            mb.add(nh.tube([base, base + d * 0.03], [0.006, 0.0035], sides=6), OLIVE)
        for i, a in enumerate((-0.6, -0.3, 0.0, 0.25, 0.45)):
            d = Matrix.Rotation(a * sx, 3, "Z") @ Vector((sx * 0.35, -0.94, 0)).normalized()
            base = Vector((sx * 0.215, 0.05, 0.006))
            mb.add(nh.tube([base, base + d * (0.035 + 0.012 * min(i, 3))], [0.0065, 0.0035], sides=6), OLIVE)
        # the dark horny spade on the inner side of each hind foot
        mb.add(nh.ellipsoid((sx * 0.145, 0.185, 0.008), (0.013, 0.02, 0.007), subdivisions=2), SPADE)
        # big golden eye set into the head under the lid, vertical slit pupil facing out and forward
        e = Vector((sx * 0.077, -0.125, 0.14))
        mb.add(nh.ellipsoid(tuple(e), (0.029, 0.031, 0.025), subdivisions=3), IRIS)
        po = e + Vector((sx * 0.024, -0.014, 0.004))
        mb.add(nh.ellipsoid(tuple(po), (0.0045, 0.0045, 0.016),
                            rotation=Matrix.Rotation(-0.5 * sx, 3, "Z"), subdivisions=2), PUPIL)
    obj = mb.to_object("EopelobatesWagneri", roughness=0.4)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "EopelobatesWagneri", ground=(0.36, 0.40, 0.22), views=((35, 25), (-90, 8), (160, 55)), size=640)
