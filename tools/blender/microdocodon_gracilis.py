"""
Procedural Microdocodon gracilis (Middle-Late Jurassic, ~165 Ma, Daohugou beds,
Inner Mongolia) for map colonies.

One of the smallest mammaliaforms known from a complete skeleton: a tiny docodont
weighing only about 9 g, body and tail each roughly the length of a human thumb.
One seamless fused body (a slender, slightly arched torso, a short neck and a
small, pointed head), short slim limbs on tiny grasping hands and feet. Soft fur
displaced into the surface and repainted procedurally: dull grey-brown back
flecked darker, paler buff flanks and a pale belly, pink naked snout tip and feet.
Crisp details: tiny dark eyes, small rounded ears, short whiskers, a pink nose,
small curved claws, and a thin furred tail about as long as the body (preserving
the fossil's "equally sized tail").
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/microdocodon_gracilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MicrodocodonGracilis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_face_post as fp  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

FUR = (0.32, 0.26, 0.20)
FUR_DARK = (0.19, 0.15, 0.11)
FLANK = (0.48, 0.41, 0.32)
BELLY = (0.76, 0.70, 0.60)
SKIN = (0.80, 0.58, 0.53)
TAIL = (0.30, 0.25, 0.19)
TAIL_UNDER = (0.48, 0.41, 0.32)
EAR = (0.36, 0.29, 0.23)
EAR_INNER = (0.64, 0.49, 0.44)
EYE = (0.02, 0.02, 0.02)
NOSE = (0.56, 0.33, 0.30)
WHISKER = (0.16, 0.13, 0.11)
CLAW = (0.24, 0.19, 0.15)

HEAD = Vector((0.0, -0.135, 0.058))
TOES = []


def fur(co, n):
    c = nh.lerp(FLANK, FUR, nh.smoothstep(-0.2, 0.6, n.z))
    c = nh.lerp(c, FUR_DARK, 0.4 * nh.smoothstep(0.1, 0.5, noise.noise(co * 140.0)))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.1, -0.5, n.z + 0.1 * noise.noise(co * 50.0)))
    if co.y < HEAD.y - 0.050:
        c = nh.lerp(c, SKIN, nh.smoothstep(HEAD.y - 0.050, HEAD.y - 0.065, co.y))
    if co.z < 0.010:
        c = nh.lerp(c, SKIN, nh.smoothstep(0.010, 0.004, co.z))
    return c


def fur_displace(co, n):
    if co.z < 0.012 or co.y < HEAD.y - 0.045:
        return 0.0
    streak = noise.noise(Vector((co.x * 260.0, co.y * 70.0, co.z * 260.0)))
    return 0.0006 * noise.noise(co * 170.0) + 0.0005 * streak


def body_parts():
    h = HEAD
    parts = [
        nh.uv_ellipsoid((0, -0.06, 0.054), (0.030, 0.052, 0.032), 20, 14),
        nh.uv_ellipsoid((0, 0.016, 0.060), (0.036, 0.066, 0.036), 22, 14),
        nh.uv_ellipsoid((0, 0.075, 0.054), (0.032, 0.038, 0.030), 18, 12),
        nh.tube([(0, -0.078, 0.057), (0, -0.102, 0.062), h + Vector((0, 0.018, 0))], [0.026, 0.022, 0.020], sides=14),
        nh.uv_ellipsoid(h, (0.023, 0.028, 0.019), 18, 12),
        nh.tube([h + Vector((0, -0.013, -0.002)), h + Vector((0, -0.029, -0.006)), h + Vector((0, -0.043, -0.009)),
                 h + Vector((0, -0.052, -0.011))], [0.0165, 0.0122, 0.0084, 0.0052], sides=14, scale_xy=(1.0, 0.85)),
    ]
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid(h + Vector((sx * 0.0135, -0.012, -0.007)), (0.0135, 0.021, 0.0125), 10, 7))
        parts.append(nh.tube([(sx * 0.024, -0.062, 0.044), (sx * 0.037, -0.065, 0.026), (sx * 0.035, -0.080, 0.009),
                              (sx * 0.034, -0.086, 0.005)], [0.0135, 0.0088, 0.0064, 0.0050], sides=8))
        parts.append(nh.uv_ellipsoid((sx * 0.035, -0.090, 0.0038), (0.0072, 0.0084, 0.0038), 8, 5))
        parts.append(nh.uv_ellipsoid((sx * 0.030, 0.073, 0.046), (0.020, 0.033, 0.029), 12, 8))
        parts.append(nh.tube([(sx * 0.034, 0.063, 0.037), (sx * 0.045, 0.054, 0.021), (sx * 0.041, 0.090, 0.006)],
                             [0.0135, 0.0085, 0.0056], sides=8))
        parts.append(nh.tube([(sx * 0.041, 0.093, 0.004), (sx * 0.041, 0.075, 0.0038), (sx * 0.041, 0.060, 0.0038)],
                             [0.0056, 0.0064, 0.0059], sides=6, scale_xy=(1.0, 0.75)))
        for a in (-0.7, -0.35, 0.0, 0.35, 0.7):
            d = Vector((math.sin(a) + sx * 0.25, -math.cos(a), 0)).normalized()
            for base, Ln in ((Vector((sx * 0.035, -0.095, 0.0024)), 0.0075), (Vector((sx * 0.041, 0.057, 0.0024)), 0.0082)):
                TOES.append((base, d, Ln * (0.78 if abs(a) > 0.6 else 1.0)))
    return parts


# relaxed: sags from the rump in a soft curve, the end resting on the ground and curving aside
# (the first point is buried in the rump so the open tube end does not show as a seam)
TAIL_PTS = [Vector(p) for p in ((0, 0.092, 0.060), (0, 0.115, 0.057), (0.002, 0.15, 0.051), (0.008, 0.184, 0.037), (0.018, 0.213, 0.023),
                                (0.031, 0.237, 0.014), (0.046, 0.254, 0.011))]
TAIL_R = [0.0135, 0.0135, 0.0105, 0.0082, 0.0062, 0.0042, 0.0022]


def tail():
    pts, rs = [], []
    for (a, b), (ra, rb) in zip(zip(TAIL_PTS, TAIL_PTS[1:]), zip(TAIL_R, TAIL_R[1:])):
        for k in range(6):
            t = k / 6
            pts.append(a.lerp(b, t))
            rs.append(ra + (rb - ra) * t)
    pts.append(TAIL_PTS[-1] + (TAIL_PTS[-1] - TAIL_PTS[-2]).normalized() * 0.005)
    rs.append(0.0)
    bm = nh.tube(pts, rs, sides=7, cap_start=False)

    def col(co, n):
        c = nh.lerp(TAIL_UNDER, TAIL, nh.smoothstep(-0.3, 0.5, n.z))
        return nh.lerp(c, FUR_DARK, 0.3 * nh.smoothstep(0.0, 0.6, noise.noise(co * 150.0)))
    return bm, col


class Surface:
    def __init__(self, bm):
        self.tree = BVHTree.FromBMesh(bm)

    def snap(self, p):
        hit, normal, _i, _d = self.tree.find_nearest(Vector(p))
        return hit, normal


def details(surf):
    out = []
    for base, d, L in TOES:
        tip = base + d * L
        out.append((nh.tube([base - d * 0.002, base + d * L * 0.5 + Vector((0, 0, 0.0007)), tip],
                            [0.0017, 0.0014, 0.0011], sides=5), SKIN))
        out.append((nh.tube([tip, tip + d * 0.0035 + Vector((0, 0, -0.001))], [0.0009, 0.0], sides=5), CLAW))
    return out


def build():
    TOES.clear()
    body = nh.MeshBuilder()
    for p in body_parts():
        body.add(p, FUR)
    fused = body.fuse(voxel=0.0058, smooth=5, smooth_factor=0.5, max_tris=2600)
    fused.normal_update()
    for v in fused.verts:
        v.co += v.normal * fur_displace(v.co, v.normal)
    fused.normal_update()
    surf = Surface(fused)

    mb = nh.MeshBuilder()
    extra = details(surf)
    mb.add(fused, color=fur)
    tail_bm, tail_col = tail()
    mb.add(tail_bm, tail_col)
    for bm, col in extra:
        mb.add(bm, col)
    obj = mb.to_object("MicrodocodonGracilis", roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


# Face (nh_face_post): the tiniest mammaliaform here - a pointed, mobile snout, small dark eyes,
# small rounded ears, fine whiskers.
FACE = dict(
    eye=dict(at=(0.0195, -0.148, 0.064), out=(1, -0.3, 0.5), r=0.0046, sink=0.4, lid=0.2, brow=0.3,
             iris=(0.03, 0.025, 0.02), skin=FUR),
    nostrils=dict(at=(0.0018, -0.180, 0.046), out=(0.6, -1, 0.25), r=0.0014, depth=0.75),
    lip=dict(path=[(-0.1795, 0.0425), (-0.170, 0.0425), (-0.158, 0.0435), (-0.145, 0.0450)], width=0.0010,
             depth=0.0008, x_min=0.0013, col=(0.22, 0.15, 0.13)),
    paint=[((0.0, -0.181, 0.045), (0.0052, 0.0038, 0.0043), (0.58, 0.35, 0.33)),
           ((0.0, -0.158, 0.041), (0.012, 0.021, 0.004), BELLY, 0.6)],
    whiskers=[dict(at=(0.008, -0.166, 0.044), n=4, length=0.026, r=0.0004, col=WHISKER, fan=0.8, droop=0.15)],
    ears=[dict(base=(0.0165, -0.115, 0.068), up=(0.45, 0.35, 1), open=(1, -0.6, 0.15), length=0.014, width=0.010,
               cup=0.55, shape="round", coat=EAR, inner=EAR_INNER)],
)
fp.hook(FACE)

if __name__ == "__main__":
    nh.run(build, "MicrodocodonGracilis", ground=(0.33, 0.30, 0.22), views=((35, 25), (-90, 8), (160, 60)))
