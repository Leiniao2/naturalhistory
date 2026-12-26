"""
Procedural golden poison frog (Phyllobates terribilis) for map colonies.

The most poisonous frog, a 5 cm dendrobatid of the Pacific rainforests of Colombia, sitting
upright and alert the way poison frogs do: one seamless fused body (a compact, round-backed
torso tilted nose-up, a short head with a blunt rounded snout, straight front legs propping it
up, and the hind legs folded tight beside the flanks). Painted the warning colour of its type
form: an even, saturated golden yellow all over, a touch deeper on the flanks and limbs and
paler on the throat and belly, with a few tiny black specks round the mouth and nostrils.
Crisp details: big, glossy, all-black eyes set high on the sides of the head, black nostrils,
and slender fingers and toes ending in small rounded discs. Built with nh_co_land_quad.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/phyllobates_terribilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PhyllobatesTerribilis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_co_land_quad as q  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

NAME = "PhyllobatesTerribilis"

C = q.srgb
GOLD = C(0.96, 0.74, 0.06)       # golden yellow back (photos: 230-245, 175-190, 10-30)
GOLD_LIGHT = C(0.99, 0.82, 0.16)
GOLD_DEEP = C(0.90, 0.62, 0.04)  # flanks, limbs
BELLY = C(0.98, 0.84, 0.30)
SPECK = C(0.08, 0.06, 0.03)
EYE = (0.006, 0.005, 0.005)
SHINE = C(0.85, 0.85, 0.82)

EYE_R = 0.025
EYES = [Vector((sx * 0.056, -0.112, 0.186)) for sx in (1, -1)]


def rot_x(deg):
    return Matrix.Rotation(math.radians(deg), 4, "X")


def body_parts():
    parts = []
    # compact round-backed torso, tilted nose-up (poison frogs sit high on straight arms)
    torso = nh.uv_ellipsoid((0, 0, 0), (0.088, 0.15, 0.072), 28, 18,
                            deform=lambda v: 1.0 - 0.08 * max(0.0, v.y) * (1.0 - abs(v.z)))
    nh.transform(torso, rot_x(-20))
    nh.transform(torso, Matrix.Translation((0, 0.02, 0.105)))
    parts.append(torso)
    parts.append(nh.uv_ellipsoid((0, 0.12, 0.072), (0.068, 0.06, 0.055), 18, 12))           # rump
    # short head with a blunt, rounded snout
    parts.append(nh.uv_ellipsoid((0, -0.105, 0.162), (0.078, 0.072, 0.05), 24, 14))
    parts.append(nh.uv_ellipsoid((0, -0.158, 0.150), (0.054, 0.042, 0.036), 18, 10))
    parts.append(nh.uv_ellipsoid((0, -0.10, 0.122), (0.070, 0.07, 0.04), 18, 10))           # throat
    for sx in (1, -1):
        e = EYES[0] * Vector((sx, 1, 1))
        parts.append(nh.ellipsoid(e + Vector((-sx * 0.008, 0.006, -0.012)), (EYE_R * 1.0, EYE_R, EYE_R * 0.9), 3))
        # straight front legs: shoulder -> elbow (slightly out) -> wrist on the ground ahead
        parts.append(nh.tube([(sx * 0.055, -0.07, 0.105), (sx * 0.088, -0.08, 0.062), (sx * 0.09, -0.125, 0.022),
                              (sx * 0.088, -0.145, 0.010)], [0.024, 0.019, 0.015, 0.012], sides=12))
        # folded hind legs: thigh forward to the knee, shin back to the heel, foot forward again
        parts.append(nh.tube([(sx * 0.05, 0.14, 0.07), (sx * 0.105, 0.08, 0.062), (sx * 0.128, 0.0, 0.05)],
                             [0.038, 0.031, 0.020], sides=14))
        parts.append(nh.tube([(sx * 0.125, 0.0, 0.05), (sx * 0.13, 0.08, 0.032), (sx * 0.115, 0.15, 0.018)],
                             [0.019, 0.016, 0.012], sides=12))
        parts.append(nh.tube([(sx * 0.115, 0.15, 0.012), (sx * 0.14, 0.10, 0.008), (sx * 0.155, 0.05, 0.006)],
                             [0.012, 0.011, 0.008], sides=10, scale_xy=(1.0, 0.6)))
    return parts


def paint(co, n):
    up = n.z
    c = nh.lerp(GOLD, GOLD_LIGHT, 0.5 + 0.5 * noise.noise(co * 14.0))
    c = nh.lerp(c, GOLD_DEEP, 0.55 * nh.smoothstep(0.35, -0.1, up))              # deeper on the sides
    if abs(co.x) > 0.09 or co.z < 0.03:
        c = nh.lerp(c, GOLD_DEEP, 0.35)                                          # limbs
    belly = nh.smoothstep(-0.3, -0.65, up) * nh.smoothstep(0.17, 0.10, co.z)
    c = nh.lerp(c, BELLY, belly)
    # a few tiny black specks round the mouth corners and the snout
    if co.y < -0.08 and 0.11 < co.z < 0.175 and abs(n.x) > 0.4 and noise.noise(co * 160.0) > 0.55:
        return SPECK
    return c


def details(surf):
    out = []
    for i, sx in enumerate((1, -1)):
        c = EYES[i]
        look = Vector((sx * 0.8, -0.5, 0.3)).normalized()
        out.append((nh.uv_ellipsoid(c, (EYE_R, EYE_R, EYE_R * 0.95), 18, 12),
                    lambda co, n, cc=c, lk=look: SHINE if (co - cc).normalized().dot(
                        (lk + Vector((0, -0.4, 0.9))).normalized()) > 0.985 else EYE))
        out.append((nh.ellipsoid((sx * 0.018, -0.198, 0.162), (0.004, 0.003, 0.0025), 1), SPECK))
        # slender fingers and toes with small rounded discs
        out += q.toes((sx * 0.088, -0.155, 0.0), (sx * 0.2, -1, 0), [0.022, 0.03, 0.033, 0.026], 1.6,
                      0.0045, GOLD_DEEP, pad=0.0065, pad_col=GOLD)
        out += q.toes((sx * 0.155, 0.055, 0.0), (sx * 0.45, -0.9, 0), [0.02, 0.028, 0.038, 0.046, 0.032], 1.5,
                      0.0042, GOLD_DEEP, pad=0.006, pad_col=GOLD)
    return out


def build():
    return q.build(NAME, body_parts(), paint, details, voxel=0.0085, smooth=4, max_tris=None,
                   contrast=0.3, passes=1, roughness=0.3)


# ---------------------------------------------------------------- the tadpole (species.json form)
#
# The male carries the hatchlings on his back to water; the tadpoles are dark grey-brown, a robust
# oval body with eyes on top-sides and a muscular tail with low fins, ~3 cm before metamorphosis
# (dendrobatid tadpoles; AmphibiaWeb). At the adult's scale (5 cm snout-vent ~ 0.35 units, so
# 1 cm ~ 0.07) the tadpole is ~0.21 units long.

TAD = (0.20, 0.17, 0.13)
TAD_BELLY = (0.36, 0.32, 0.26)
TAD_FIN = (0.30, 0.27, 0.22)


def build_tadpole():
    k = 0.78
    mb = nh.MeshBuilder()
    mb.add(nh.ellipsoid((0, -0.06 * k, 0.026 * k), (0.032 * k, 0.044 * k, 0.026 * k), subdivisions=3),
           lambda co, n: nh.lerp(TAD, TAD_BELLY, nh.smoothstep(-0.3, -0.8, n.z)))
    spine = [(0, -0.03 * k, 0.026 * k), (0, 0.02 * k, 0.027 * k), (0, 0.08 * k, 0.027 * k), (0, 0.13 * k, 0.026 * k),
             (0, 0.155 * k, 0.025 * k)]
    mb.add(nh.tube(spine, [0.017 * k, 0.012 * k, 0.007 * k, 0.003 * k, 0.0], sides=10, scale_xy=(0.6, 1.0)), TAD)
    mb.add(nh.tube(spine, [0.016 * k, 0.019 * k, 0.016 * k, 0.009 * k, 0.0], sides=10, scale_xy=(0.08, 1.0)), TAD_FIN)
    for sx in (1, -1):
        mb.add(nh.ellipsoid((sx * 0.022 * k, -0.08 * k, 0.036 * k), (0.006 * k,) * 3, subdivisions=2), (0.02, 0.02, 0.02))
    obj = mb.to_object(NAME + "Tadpole", roughness=0.3)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__" and "--tadpole" in sys.argv:
    nh.run(build_tadpole, NAME + "Tadpole", background=(0.55, 0.60, 0.55), ground=(0.28, 0.22, 0.15),
           views=((35, 25), (-90, 8), (0, 80)))
elif __name__ == "__main__":
    nh.run(build, NAME, background=(0.55, 0.60, 0.55), ground=(0.28, 0.22, 0.15),
           views=((35, 25), (-90, 8), (0, 80)))
