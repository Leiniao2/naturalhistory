"""
Procedural Haramiyavia clemmenseni (latest Triassic, ~205 Ma, Fleming Fjord
Formation, East Greenland) for map colonies.

One of the earliest known mammal relatives with complex, multi-cusped grinding
teeth, known mainly from its jaws: reconstructed here as a low, robust, shrew-
like insect-hunter about 16 cm long, close to the ground on short, sprawled legs
(more like Morganucodon than a climber). One seamless fused body (a deep, low
torso, a short neck and a broad-jawed head tapering to a blunt, mobile snout).
Dense fur displaced into the surface and repainted procedurally: dull grey-brown
back with darker flecks, paler buff-grey flanks and belly, pinkish snout and feet.
Crisp details: small rounded ears, small black eyes, a pink nose, whiskers, and
short, only gently curved claws (a ground forager, not a climber), plus a short,
thick, furred tail.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/haramiyavia_clemmenseni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HaramiyaviaClemmenseni.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_face_post as fp  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

FUR = (0.30, 0.24, 0.18)
FUR_DARK = (0.18, 0.14, 0.10)
FLANK = (0.46, 0.39, 0.30)
BELLY = (0.72, 0.66, 0.55)
SKIN = (0.78, 0.58, 0.52)
TAIL = (0.32, 0.26, 0.19)
TAIL_UNDER = (0.50, 0.43, 0.34)
EAR = (0.36, 0.28, 0.22)
EAR_INNER = (0.62, 0.47, 0.42)
EYE = (0.02, 0.02, 0.02)
NOSE = (0.58, 0.34, 0.32)
WHISKER = (0.16, 0.13, 0.11)
CLAW = (0.26, 0.21, 0.16)

HEAD = Vector((0.0, -0.195, 0.082))
TOES = []


def fur(co, n):
    c = nh.lerp(FLANK, FUR, nh.smoothstep(-0.2, 0.6, n.z))
    c = nh.lerp(c, FUR_DARK, 0.45 * nh.smoothstep(0.1, 0.5, noise.noise(co * 75.0)))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.1, -0.5, n.z + 0.1 * noise.noise(co * 28.0)))
    if co.y < HEAD.y - 0.075:
        c = nh.lerp(c, SKIN, nh.smoothstep(HEAD.y - 0.075, HEAD.y - 0.096, co.y))
    if co.z < 0.015:
        c = nh.lerp(c, SKIN, nh.smoothstep(0.015, 0.007, co.z))
    return c


def fur_displace(co, n):
    if co.z < 0.018 or co.y < HEAD.y - 0.07:
        return 0.0
    streak = noise.noise(Vector((co.x * 160.0, co.y * 42.0, co.z * 160.0)))
    return 0.0011 * noise.noise(co * 95.0) + 0.0008 * streak


def body_parts():
    h = HEAD
    parts = [
        nh.uv_ellipsoid((0, -0.095, 0.080), (0.058, 0.098, 0.058), 22, 14),
        nh.uv_ellipsoid((0, 0.02, 0.090), (0.068, 0.12, 0.066), 24, 16),
        nh.uv_ellipsoid((0, 0.12, 0.082), (0.058, 0.066, 0.055), 20, 12),
        nh.tube([(0, -0.125, 0.082), (0, -0.16, 0.088), h + Vector((0, 0.030, 0))], [0.047, 0.040, 0.037], sides=16),
        nh.uv_ellipsoid(h, (0.040, 0.047, 0.036), 20, 12),
        # broad, robust snout (Haramiyavia's jaws were deep and heavily built for grinding teeth)
        nh.tube([h + Vector((0, -0.021, -0.003)), h + Vector((0, -0.047, -0.008)), h + Vector((0, -0.068, -0.012)),
                 h + Vector((0, -0.082, -0.015))], [0.030, 0.0235, 0.017, 0.0115], sides=16, scale_xy=(1.0, 0.88)),
    ]
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid(h + Vector((sx * 0.024, -0.019, -0.009)), (0.024, 0.036, 0.021), 12, 8))
        parts.append(nh.tube([(sx * 0.044, -0.098, 0.064), (sx * 0.064, -0.100, 0.038), (sx * 0.060, -0.125, 0.015),
                              (sx * 0.058, -0.135, 0.007)], [0.024, 0.0165, 0.0115, 0.0085], sides=10))
        parts.append(nh.uv_ellipsoid((sx * 0.059, -0.141, 0.0065), (0.0125, 0.0145, 0.0065), 10, 6))
        parts.append(nh.uv_ellipsoid((sx * 0.052, 0.116, 0.066), (0.035, 0.057, 0.050), 14, 10))
        parts.append(nh.tube([(sx * 0.057, 0.10, 0.058), (sx * 0.075, 0.085, 0.034), (sx * 0.069, 0.145, 0.009)],
                             [0.023, 0.0145, 0.0095], sides=10))
        parts.append(nh.tube([(sx * 0.069, 0.150, 0.0065), (sx * 0.069, 0.120, 0.006), (sx * 0.068, 0.095, 0.006)],
                             [0.0095, 0.0108, 0.0098], sides=8, scale_xy=(1.0, 0.75)))
        for a in (-0.7, -0.35, 0.0, 0.35, 0.7):
            d = Vector((math.sin(a) + sx * 0.25, -math.cos(a), 0)).normalized()
            for base, Ln in ((Vector((sx * 0.059, -0.150, 0.004)), 0.0115), (Vector((sx * 0.068, 0.090, 0.004)), 0.013)):
                TOES.append((base, d, Ln * (0.78 if abs(a) > 0.6 else 1.0)))
    return parts


# the tail sags in a relaxed arc and its tip rests on the ground, swung a little to one side
TAIL_PTS = [Vector(p) for p in ((0, 0.185, 0.082), (0.005, 0.235, 0.074), (0.015, 0.283, 0.056), (0.030, 0.322, 0.035),
                                (0.048, 0.352, 0.017), (0.064, 0.372, 0.009))]
TAIL_R = [0.023, 0.019, 0.015, 0.0115, 0.008, 0.004]


def tail():
    pts, rs = [], []
    for (a, b), (ra, rb) in zip(zip(TAIL_PTS, TAIL_PTS[1:]), zip(TAIL_R, TAIL_R[1:])):
        for k in range(6):
            t = k / 6
            pts.append(a.lerp(b, t))
            rs.append(ra + (rb - ra) * t)
    pts.append(TAIL_PTS[-1] + (TAIL_PTS[-1] - TAIL_PTS[-2]).normalized() * 0.008)
    rs.append(0.0)
    bm = nh.tube(pts, rs, sides=8, cap_start=False)

    def col(co, n):
        c = nh.lerp(TAIL_UNDER, TAIL, nh.smoothstep(-0.3, 0.5, n.z))
        return nh.lerp(c, FUR_DARK, 0.3 * nh.smoothstep(0.0, 0.6, noise.noise(co * 110.0)))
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
        out.append((nh.tube([base - d * 0.003, base + d * L * 0.5 + Vector((0, 0, 0.001)), tip],
                            [0.0028, 0.0024, 0.0019], sides=5), SKIN))
        # short, only gently curved claws: a ground forager, not a climber
        out.append((nh.tube([tip, tip + d * 0.005 + Vector((0, 0, -0.0015))], [0.0015, 0.0], sides=5), CLAW))
    return out


def build():
    TOES.clear()
    body = nh.MeshBuilder()
    for p in body_parts():
        body.add(p, FUR)
    fused = body.fuse(voxel=0.0095, smooth=5, smooth_factor=0.5, max_tris=3200)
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
    obj = mb.to_object("HaramiyaviaClemmenseni", roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


# Face (nh_face_post): a short-eared, blunt-snouted insectivore (Morganucodon-like proportions),
# with a broad, robust jaw-line reflecting the fossil's deep, multi-cusped molars.
FACE = dict(
    eye=dict(at=(0.033, -0.213, 0.090), out=(1, -0.3, 0.5), r=0.0070, sink=0.4, lid=0.2, brow=0.35,
             iris=(0.03, 0.025, 0.02), skin=FUR),
    sculpt=[((0.0, -0.195, 0.120), (0.022, 0.03, 0.009), 0.0015)],
    nostrils=dict(at=(0.003, -0.279, 0.069), out=(0.6, -1, 0.25), r=0.0024, depth=0.75),
    lip=dict(path=[(-0.278, 0.0640), (-0.262, 0.0645), (-0.240, 0.0665), (-0.218, 0.0690)], width=0.0017,
             depth=0.0013, x_min=0.002, col=(0.22, 0.15, 0.13)),
    paint=[((0.0, -0.280, 0.068), (0.0085, 0.0062, 0.0070), (0.62, 0.38, 0.36)),
           ((0.0, -0.245, 0.062), (0.019, 0.034, 0.006), BELLY, 0.6)],
    whiskers=[dict(at=(0.013, -0.258, 0.067), n=5, length=0.042, r=0.0006, col=WHISKER, fan=0.8, droop=0.15)],
    ears=[dict(base=(0.027, -0.178, 0.105), up=(0.45, 0.35, 1), open=(1, -0.6, 0.15), length=0.023, width=0.016,
               cup=0.55, shape="round", coat=EAR, inner=EAR_INNER)],
)
fp.hook(FACE)

if __name__ == "__main__":
    nh.run(build, "HaramiyaviaClemmenseni", ground=(0.33, 0.30, 0.22), views=((35, 25), (-90, 8), (160, 60)))
