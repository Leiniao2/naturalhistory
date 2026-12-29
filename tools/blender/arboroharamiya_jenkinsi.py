"""
Procedural Arboroharamiya jenkinsi (Middle-Late Jurassic, ~160 Ma, Tiaojishan
Formation, Hebei, China) for map colonies.

The largest known haramiyid, an early mammal relative, about squirrel-sized
(~350 g): one seamless fused body (a deep, squirrel-like torso, a short neck
and a broad, blunt-snouted head), long limbs ending in especially long, spread
fingers and toes for gripping branches, and a long, thick, furred tail (perhaps
prehensile) carried in a loose curve rather than held stiffly up. Dense fur
displaced into the surface and repainted procedurally: warm chestnut-brown
back with darker flecks, paler buff flanks and belly, dark snout and feet.
Crisp details: dark eyes, rounded ears, whiskers, a dark nose, and long curved
claws on every very long finger and toe.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/arboroharamiya_jenkinsi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArboroharamiyaJenkinsi.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_face_post as fp  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

FUR = (0.38, 0.24, 0.14)
FUR_DARK = (0.20, 0.13, 0.08)
FLANK = (0.56, 0.42, 0.28)
BELLY = (0.74, 0.63, 0.46)
SKIN = (0.22, 0.17, 0.15)
TAIL = (0.34, 0.22, 0.13)
TAIL_UNDER = (0.52, 0.40, 0.27)
EAR = (0.34, 0.22, 0.15)
EAR_INNER = (0.58, 0.42, 0.33)
EYE = (0.02, 0.02, 0.02)
NOSE = (0.18, 0.13, 0.11)
WHISKER = (0.16, 0.13, 0.11)
CLAW = (0.24, 0.20, 0.16)

HEAD = Vector((0.0, -0.275, 0.148))
TOES = []


def fur(co, n):
    c = nh.lerp(FLANK, FUR, nh.smoothstep(-0.2, 0.6, n.z))
    c = nh.lerp(c, FUR_DARK, 0.5 * nh.smoothstep(0.1, 0.5, noise.noise(co * 55.0)))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.15, -0.55, n.z + 0.1 * noise.noise(co * 22.0)))
    if co.y < HEAD.y - 0.085:
        c = nh.lerp(c, SKIN, nh.smoothstep(HEAD.y - 0.085, HEAD.y - 0.11, co.y))
    if co.z < 0.020:
        c = nh.lerp(c, SKIN, nh.smoothstep(0.020, 0.009, co.z))
    return c


def fur_displace(co, n):
    if co.z < 0.024 or co.y < HEAD.y - 0.08:
        return 0.0
    streak = noise.noise(Vector((co.x * 130.0, co.y * 35.0, co.z * 130.0)))
    return 0.0014 * noise.noise(co * 70.0) + 0.0011 * streak


def body_parts():
    h = HEAD
    parts = [
        nh.uv_ellipsoid((0, -0.12, 0.118), (0.070, 0.115, 0.072), 24, 16),
        nh.uv_ellipsoid((0, 0.045, 0.132), (0.082, 0.150, 0.080), 26, 18),
        nh.uv_ellipsoid((0, 0.165, 0.118), (0.072, 0.086, 0.068), 22, 14),
        nh.tube([(0, -0.155, 0.122), (0, -0.21, 0.135), h + Vector((0, 0.038, 0))], [0.058, 0.050, 0.046], sides=18),
        nh.uv_ellipsoid(h, (0.050, 0.060, 0.044), 22, 14),
        nh.tube([h + Vector((0, -0.028, -0.005)), h + Vector((0, -0.060, -0.013)), h + Vector((0, -0.090, -0.020)),
                 h + Vector((0, -0.110, -0.026))], [0.034, 0.026, 0.019, 0.013], sides=18, scale_xy=(1.0, 0.85)),
    ]
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid(h + Vector((sx * 0.028, -0.025, -0.016)), (0.028, 0.042, 0.026), 14, 9))
        # long limbs ending in long, spread, gripping fingers
        parts.append(nh.tube([(sx * 0.054, -0.135, 0.095), (sx * 0.084, -0.138, 0.058), (sx * 0.080, -0.168, 0.022),
                              (sx * 0.077, -0.183, 0.011)], [0.030, 0.021, 0.016, 0.013], sides=12))
        parts.append(nh.uv_ellipsoid((sx * 0.078, -0.192, 0.010), (0.016, 0.020, 0.0095), 12, 8))
        parts.append(nh.uv_ellipsoid((sx * 0.068, 0.155, 0.100), (0.046, 0.075, 0.066), 16, 11))
        parts.append(nh.tube([(sx * 0.075, 0.135, 0.080), (sx * 0.098, 0.115, 0.044), (sx * 0.090, 0.195, 0.012)],
                             [0.030, 0.019, 0.013], sides=12))
        parts.append(nh.tube([(sx * 0.090, 0.202, 0.009), (sx * 0.090, 0.160, 0.0085), (sx * 0.089, 0.125, 0.0085)],
                             [0.013, 0.0145, 0.013], sides=10, scale_xy=(1.0, 0.75)))
        for a in (-0.85, -0.42, 0.0, 0.42, 0.85):
            d = Vector((math.sin(a) + sx * 0.3, -math.cos(a), 0)).normalized()
            for base, Ln in ((Vector((sx * 0.078, -0.202, 0.006)), 0.028), (Vector((sx * 0.089, 0.117, 0.006)), 0.032)):
                TOES.append((base, d, Ln * (0.72 if abs(a) > 0.7 else 1.0)))
    return parts


# relaxed: arches down off the rump, sags onto the ground and the last third curls off to one side
TAIL_PTS = [Vector(p) for p in ((0, 0.245, 0.118), (0.004, 0.318, 0.100), (0.012, 0.392, 0.070), (0.026, 0.462, 0.042),
                                (0.050, 0.522, 0.026), (0.084, 0.568, 0.020), (0.122, 0.596, 0.021))]
TAIL_R = [0.040, 0.032, 0.025, 0.019, 0.014, 0.0095, 0.005]


def tail():
    """Long, thick, furred tail carried in a loose curve - bushier than a rodent's balancing
    tail, hinting at the (debated) prehensile grip of arboreal haramiyidans."""
    pts, rs = [], []
    for (a, b), (ra, rb) in zip(zip(TAIL_PTS, TAIL_PTS[1:]), zip(TAIL_R, TAIL_R[1:])):
        for k in range(6):
            t = k / 6
            pts.append(a.lerp(b, t))
            rs.append(ra + (rb - ra) * t)
    pts.append(TAIL_PTS[-1] + (TAIL_PTS[-1] - TAIL_PTS[-2]).normalized() * 0.01)
    rs.append(0.0)
    bm = nh.tube(pts, rs, sides=10, cap_start=False)

    def col(co, n):
        c = nh.lerp(TAIL_UNDER, TAIL, nh.smoothstep(-0.3, 0.5, n.z))
        return nh.lerp(c, FUR_DARK, 0.35 * nh.smoothstep(0.0, 0.6, noise.noise(co * 80.0)))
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
        out.append((nh.tube([base - d * 0.004, base + d * L * 0.5 + Vector((0, 0, 0.0014)), tip],
                            [0.0040, 0.0034, 0.0027], sides=6), SKIN))
        out.append((nh.tube([tip + Vector((0, 0, 0.001)), tip + d * 0.009 + Vector((0, 0, 0.002)),
                             tip + d * 0.015 + Vector((0, 0, -0.004))], [0.0022, 0.0015, 0.0], sides=5), CLAW))
    return out


def build():
    TOES.clear()
    body = nh.MeshBuilder()
    for p in body_parts():
        body.add(p, FUR)
    fused = body.fuse(voxel=0.0135, smooth=5, smooth_factor=0.5, max_tris=3800)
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
    obj = mb.to_object("ArboroharamiyaJenkinsi", roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


# Face (nh_face_post): squirrel-like proportions (a deep, blunt, omnivorous jaw rather than a
# shrew's narrow one), dark alert eyes, rounded ears, whiskers.
FACE = dict(
    eye=dict(at=(0.040, -0.287, 0.157), out=(1, -0.3, 0.5), r=0.0115, sink=0.4, lid=0.2, brow=0.3,
             iris=(0.035, 0.028, 0.02), skin=FUR),
    sculpt=[((0.0, -0.263, 0.218), (0.034, 0.045, 0.014), 0.0022)],
    nostrils=dict(at=(0.005, -0.383, 0.120), out=(0.6, -1, 0.25), r=0.0035, depth=0.75),
    lip=dict(path=[(-0.381, 0.1125), (-0.360, 0.1130), (-0.330, 0.1160), (-0.300, 0.1200)], width=0.0024,
             depth=0.0018, x_min=0.003, col=(0.14, 0.10, 0.08)),
    paint=[((0.0, -0.385, 0.118), (0.012, 0.0085, 0.0095), (0.16, 0.12, 0.10)),
           ((0.0, -0.335, 0.108), (0.026, 0.047, 0.008), BELLY, 0.5)],
    whiskers=[dict(at=(0.018, -0.355, 0.117), n=5, length=0.062, r=0.0008, col=WHISKER, fan=0.8, droop=0.15)],
    ears=[dict(base=(0.036, -0.248, 0.185), up=(0.45, 0.35, 1), open=(1, -0.6, 0.15), length=0.034, width=0.023,
               cup=0.55, shape="round", coat=EAR, inner=EAR_INNER)],
)
fp.hook(FACE)

if __name__ == "__main__":
    nh.run(build, "ArboroharamiyaJenkinsi", ground=(0.33, 0.30, 0.20), views=((35, 25), (-90, 8), (160, 60)))
