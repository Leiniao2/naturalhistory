"""
Procedural Prosalirus bitis (Early Jurassic frog, Kayenta Formation, Arizona) for map colonies.

The oldest known true frog that could jump, about 5 cm long: long hip bones (ilia), long hind
legs and fused ankle bones show the frog leaping build already in place 190 million years ago.
Modelled sitting, frog fashion: a short, tailless body with a sacral hump where the long ilia
meet the spine, a broad, flattish head with a rounded snout, eyes set into the head under skin
lids, slender arms, and long hind legs folded Z-wise along the sides (thigh forward, shin
back, long foot forward). Proportions and look after the living leiopelmatid frogs (Ascaphus,
Leiopelma), the closest living look-alikes. Colour unknown: olive-brown with dark blotches,
a pale belly and golden eyes.
Faces -Y, pivot on the ground (Ground, Hop).

Usage:
  blender --background --python tools/blender/prosalirus_bitis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Prosalirus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, Matrix  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402

OLIVE = (0.44, 0.40, 0.25)
BACK = (0.36, 0.31, 0.19)
BLOTCH = (0.20, 0.15, 0.09)
BELLY = (0.86, 0.82, 0.66)
IRIS = (0.80, 0.62, 0.24)
PUPIL = (0.02, 0.02, 0.02)
STRIPE = (0.16, 0.12, 0.08)


def paint(co, n):
    c = cc.countershade(n, BELLY, OLIVE, BACK, lo=-0.6, mid=-0.2, hi=0.7)
    top = nh.smoothstep(-0.1, 0.3, n.z)
    c = nh.lerp(c, BLOTCH, 0.85 * cc.spots(co, 19.0, 0.27) * top)
    # dark stripe from the snout through the eye to the shoulder (as in Ascaphus and Leiopelma)
    if -0.26 < co.y < -0.02 and 0.06 < abs(co.x) < 0.11 and 0.07 < co.z < 0.115:
        c = nh.lerp(c, STRIPE, 0.7)
    return cc.mottle(c, co, 0.06)


def parts():
    p = []
    # trunk: oval, longer and slimmer than a toad's, the back rising to the sacral hump
    p.append(nh.uv_ellipsoid((0, 0.03, 0.085), (0.105, 0.17, 0.072), 32, 20,
                             deform=lambda v: 1.0 + 0.05 * max(0.0, v.y) * (1 - abs(v.z))))
    p.append(nh.uv_ellipsoid((0, 0.13, 0.112), (0.055, 0.07, 0.045), 20, 12))             # sacral hump (long ilia)
    # broad, flattish head with a rounded snout, a little narrower than the trunk
    p.append(nh.uv_ellipsoid((0, -0.15, 0.098), (0.1, 0.11, 0.05), 28, 16,
                             deform=lambda v: 1.0 - 0.18 * max(0.0, -v.y) * abs(v.x)))
    p.append(nh.uv_ellipsoid((0, -0.12, 0.07), (0.09, 0.10, 0.04), 20, 12))               # throat
    for sx in (1, -1):
        # skin lid over each eye: the eye sits in the head, not on top of it
        p.append(nh.ellipsoid((sx * 0.064, -0.17, 0.132), (0.03, 0.034, 0.02), subdivisions=3))
        # slender arm: upper arm at the side, forearm down, hand turned in
        p.append(nh.tube([(sx * 0.08, -0.08, 0.07), (sx * 0.115, -0.11, 0.045), (sx * 0.11, -0.16, 0.014),
                          (sx * 0.105, -0.17, 0.006)], [0.02, 0.016, 0.012, 0.01], sides=12))
        p.append(nh.uv_ellipsoid((sx * 0.105, -0.183, 0.005), (0.017, 0.015, 0.005), 12, 8))
        # long hind leg folded Z-wise: thigh forward and out, shin back, long foot forward
        hip = Vector((sx * 0.06, 0.18, 0.08))
        knee = Vector((sx * 0.155, -0.01, 0.055))
        heel = Vector((sx * 0.115, 0.215, 0.03))
        p.append(nh.tube([hip, hip.lerp(knee, 0.5) + Vector((sx * 0.015, 0, 0.008)), knee],
                         [0.04, 0.034, 0.02], sides=14))
        p.append(nh.tube([knee, knee.lerp(heel, 0.5) + Vector((sx * 0.012, 0, 0)), heel], [0.02, 0.018, 0.012], sides=12))
        # elongated ankle (fused tibiale-fibulare) then the foot, lying flat and pointing forward
        ankle = Vector((sx * 0.165, 0.12, 0.012))
        p.append(nh.tube([heel, ankle], [0.012, 0.01], sides=10))
        p.append(nh.tube([ankle, Vector((sx * 0.20, 0.03, 0.006))], [0.011, 0.008], sides=10, scale_xy=(1.0, 0.6)))
    return p


def build():
    body = cc.fuse(parts(), voxel=0.005, smooth=5, max_tris=10000, disp=cc.scales_disp(0.0006, 30.0))
    mb = nh.MeshBuilder()
    mb.add(body, paint)
    for sx in (1, -1):
        # four fingers
        for a in (-0.5, 0.0, 0.45, 0.85):
            d = Matrix.Rotation(a * sx, 3, "Z") @ Vector((0, -1, 0))
            base = Vector((sx * 0.105, -0.188, 0.005))
            mb.add(nh.tube([base, base + d * 0.026], [0.005, 0.003], sides=6), OLIVE)
        # five long toes fanning forward from the foot
        for i, a in enumerate((-0.55, -0.28, 0.0, 0.22, 0.42)):
            d = Matrix.Rotation(a * sx, 3, "Z") @ Vector((sx * 0.3, -0.95, 0)).normalized()
            base = Vector((sx * 0.20, 0.03, 0.005))
            mb.add(nh.tube([base, base + d * (0.03 + 0.012 * min(i, 3))], [0.0055, 0.003], sides=6), OLIVE)
        # golden eye set under the lid, looking out and a little forward; vertical pupil
        e = Vector((sx * 0.07, -0.178, 0.128))
        mb.add(nh.ellipsoid(tuple(e), (0.022, 0.025, 0.019), subdivisions=3), IRIS)
        po = e + Vector((sx * 0.019, -0.011, 0.002))
        mb.add(nh.ellipsoid(tuple(po), (0.0035, 0.0035, 0.012),
                            rotation=Matrix.Rotation(-0.5 * sx, 3, "Z"), subdivisions=2), PUPIL)
    obj = mb.to_object("Prosalirus", roughness=0.4)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Prosalirus", ground=(0.40, 0.36, 0.24), views=((35, 25), (-90, 8), (160, 55)), size=640)
