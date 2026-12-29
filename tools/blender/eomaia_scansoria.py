"""
Procedural Eomaia scansoria (Early Cretaceous, ~125 Ma, Yixian Formation,
Liaoning, China) for map colonies.

A shrew-sized stem placental mammal, about 10 cm long and 20-25 g, scurrying and
climbing through the undergrowth: one seamless fused body (a slender, slightly
arched torso, a narrow neck and a long, tapering head drawn to a pointed, mobile
snout), limbs held a little out to the sides on small grasping hands and feet.
Soft dense fur is displaced into the surface and repainted procedurally: dark
rufous-brown back flecked darker, buff flanks and a pale cream belly, pink naked
snout tip and feet.
Crisp details on top: big dark eyes, small rounded ears, a fan of whiskers, a
pink nose, and especially long, strongly curved claws on every finger and toe -
the clearest sign in the fossil that it was a skilled climber - plus a long
slender furred tail held up off the ground in a balancing curve.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/eomaia_scansoria.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EomaiaScansoria.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_face_post as fp  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

FUR = (0.33, 0.19, 0.13)         # dark rufous-brown back
FUR_DARK = (0.17, 0.10, 0.07)    # darker guard-hair flecks
FLANK = (0.52, 0.36, 0.25)       # buff-rufous flanks
BELLY = (0.80, 0.72, 0.58)       # pale cream belly
SKIN = (0.84, 0.58, 0.53)        # pink snout tip and feet
TAIL = (0.28, 0.19, 0.14)
TAIL_UNDER = (0.48, 0.38, 0.28)
EAR = (0.38, 0.26, 0.20)
EAR_INNER = (0.70, 0.52, 0.46)
EYE = (0.02, 0.02, 0.025)
NOSE = (0.55, 0.30, 0.28)
WHISKER = (0.15, 0.12, 0.10)
CLAW = (0.22, 0.17, 0.12)

HEAD = Vector((0.0, -0.205, 0.100))
TOES = []        # (base, direction, length) of every finger and toe


# ---------------------------------------------------------------- surface paint / fur

def fur(co, n):
    c = nh.lerp(FLANK, FUR, nh.smoothstep(-0.2, 0.6, n.z))
    c = nh.lerp(c, FUR_DARK, 0.5 * nh.smoothstep(0.1, 0.5, noise.noise(co * 80.0)))     # guard hairs
    c = nh.lerp(c, FUR_DARK, 0.25 * nh.smoothstep(0.55, 1.0, n.z))                      # darker back line
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.15, -0.55, n.z + 0.1 * noise.noise(co * 30.0)))
    if co.y < HEAD.y - 0.060:                                # naked pink snout tip
        c = nh.lerp(c, SKIN, nh.smoothstep(HEAD.y - 0.060, HEAD.y - 0.082, co.y))
    if co.z < 0.013:                                         # pink feet
        c = nh.lerp(c, SKIN, nh.smoothstep(0.013, 0.006, co.z))
    return c


def fur_displace(co, n):
    if co.z < 0.017 or co.y < HEAD.y - 0.055:
        return 0.0
    streak = noise.noise(Vector((co.x * 180.0, co.y * 45.0, co.z * 180.0)))
    return 0.0008 * noise.noise(co * 110.0) + 0.0006 * streak


# ---------------------------------------------------------------- fused body parts

def body_parts():
    h = HEAD
    parts = [
        nh.uv_ellipsoid((0, -0.085, 0.074), (0.049, 0.074, 0.051), 22, 14),       # chest
        nh.uv_ellipsoid((0, 0.025, 0.083), (0.060, 0.094, 0.060), 24, 16),        # arched body, plump in dense fur (fossil halo)
        nh.uv_ellipsoid((0, 0.11, 0.074), (0.054, 0.058, 0.052), 20, 12),         # hips
        nh.tube([(0, -0.11, 0.078), (0, -0.155, 0.088), h + Vector((0, 0.028, 0))], [0.037, 0.032, 0.030], sides=16),
        nh.uv_ellipsoid(h, (0.035, 0.043, 0.030), 20, 12),                        # small, broad-backed skull
        nh.tube([h + Vector((0, -0.020, -0.004)), h + Vector((0, -0.048, -0.011)), h + Vector((0, -0.072, -0.017)),
                 h + Vector((0, -0.088, -0.022))], [0.025, 0.0185, 0.0125, 0.0078], sides=16, scale_xy=(1.0, 0.85)),
    ]
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid(h + Vector((sx * 0.020, -0.018, -0.011)), (0.020, 0.031, 0.018), 12, 8))  # cheeks
        parts.append(nh.tube([(sx * 0.028, -0.082, 0.065), (sx * 0.046, -0.087, 0.037), (sx * 0.051, -0.106, 0.013),
                              (sx * 0.052, -0.116, 0.007)], [0.0195, 0.0125, 0.0092, 0.0082], sides=10))
        parts.append(nh.uv_ellipsoid((sx * 0.053, -0.120, 0.0055), (0.0105, 0.0125, 0.006), 10, 6))   # hand
        parts.append(nh.uv_ellipsoid((sx * 0.037, 0.10, 0.069), (0.026, 0.042, 0.037), 14, 10))
        parts.append(nh.tube([(sx * 0.044, 0.083, 0.055), (sx * 0.057, 0.11, 0.030), (sx * 0.061, 0.133, 0.0075)],
                             [0.0175, 0.0112, 0.0083], sides=10))
        parts.append(nh.tube([(sx * 0.061, 0.138, 0.0065), (sx * 0.063, 0.11, 0.006), (sx * 0.065, 0.088, 0.006)],
                             [0.0083, 0.0097, 0.0102], sides=8, scale_xy=(1.0, 0.65)))
        # especially long, strongly curved claws on every finger and toe
        for a in (-0.78, -0.33, 0.05, 0.42, 0.78):
            d = Vector((math.sin(a) + sx * 0.25, -math.cos(a), 0)).normalized()
            TOES.append((Vector((sx * 0.053, -0.128, 0.0028)), d, 0.019))
        for k, a in enumerate((-0.95, -0.35, 0.0, 0.3, 0.65)):
            a = a * -sx
            d = Vector((math.sin(a) + sx * 0.15, -math.cos(a), 0)).normalized()
            TOES.append((Vector((sx * 0.065, 0.081, 0.0028)), d, (0.017, 0.021, 0.024, 0.022, 0.018)[k]))
    return parts


# ---------------------------------------------------------------- tail

# relaxed: leaves the rump nearly level, sags in a soft curve and the outer half lies along the
# ground, curving off to one side with the very tip turned up a little
TAIL_PTS = [Vector(p) for p in ((0, 0.145, 0.074), (0.0, 0.20, 0.068), (0.009, 0.264, 0.054), (0.027, 0.328, 0.038),
                                (0.054, 0.391, 0.024), (0.081, 0.453, 0.015), (0.098, 0.513, 0.011), (0.100, 0.570, 0.014))]
TAIL_R = [0.020, 0.0113, 0.0095, 0.0082, 0.0071, 0.006, 0.0047, 0.0027]


def tail():
    pts, rs = [], []
    for (a, b), (ra, rb) in zip(zip(TAIL_PTS, TAIL_PTS[1:]), zip(TAIL_R, TAIL_R[1:])):
        for k in range(5):
            t = k / 5
            pts.append(a.lerp(b, t))
            rs.append(ra + (rb - ra) * t)
    pts.append(TAIL_PTS[-1] + (TAIL_PTS[-1] - TAIL_PTS[-2]).normalized() * 0.006)
    rs.append(0.0)
    bm = nh.tube(pts, rs, sides=8, cap_start=False)

    def col(co, n):
        c = nh.lerp(TAIL_UNDER, TAIL, nh.smoothstep(-0.4, 0.4, n.z))
        return nh.lerp(c, FUR_DARK, 0.3 * nh.smoothstep(0.2, 0.6, noise.noise(co * 120.0)))
    return bm, col


# ---------------------------------------------------------------- crisp details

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
        out.append((nh.tube([base - d * 0.003, base + d * L * 0.5 + Vector((0, 0, 0.0012)), tip],
                            [0.0024, 0.0020, 0.0016], sides=5), SKIN))
        # long, strongly curved climbing claws (Eomaia's clearest climbing adaptation)
        out.append((nh.tube([tip + Vector((0, 0, 0.001)), tip + d * 0.007 + Vector((0, 0, 0.0017)),
                             tip + d * 0.012 + Vector((0, 0, -0.0035))], [0.0015, 0.0010, 0.0], sides=5), CLAW))
    return out


def build():
    TOES.clear()
    body = nh.MeshBuilder()
    for p in body_parts():
        body.add(p, FUR)
    fused = body.fuse(voxel=0.0078, smooth=5, smooth_factor=0.5, max_tris=3000)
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
    obj = mb.to_object("EomaiaScansoria", roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


def closeup(path, target, dist, az, el, lens=60):
    scene = bpy.context.scene
    cam = scene.camera
    cam.data.lens = lens
    a, e = math.radians(az), math.radians(el)
    target = Vector(target)
    cam.location = target + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


# Face (nh_face_post), model units after the build (snout tip y ~ -0.287, skull centre y -0.205).
# A pointed, mobile snout with a small pink rhinarium and side nostrils, a fine mouth line, whisker
# pads with long whiskers, dark eyes set in the side of the head under a soft brow, small rounded
# cupped ears - the closest living look-alikes are treeshrews and small opossums.
FACE = dict(
    eye=dict(at=(0.029, -0.223, 0.107), out=(1, -0.35, 0.45), r=0.0073, sink=0.45, lid=0.2, brow=0.3,
             iris=(0.03, 0.025, 0.02), skin=FUR),
    sculpt=[((0.012, -0.267, 0.081), (0.010, 0.019, 0.009), 0.0020, (1, 0, 0)),
            ((0.019, -0.244, 0.084), (0.013, 0.013, 0.011), 0.0017, (1, 0, 0)),
            ((0.0, -0.186, 0.129), (0.020, 0.028, 0.009), 0.0014)],
    nostrils=dict(at=(0.003, -0.291, 0.079), out=(0.6, -1, 0.25), r=0.0021, depth=0.8),
    lip=dict(path=[(-0.290, 0.0750), (-0.276, 0.0750), (-0.258, 0.0765), (-0.240, 0.0785)], width=0.0015,
             depth=0.0011, x_min=0.002, col=(0.23, 0.15, 0.13)),
    paint=[((0.0, -0.292, 0.078), (0.0075, 0.0055, 0.0065), (0.60, 0.36, 0.34)),
           ((0.0, -0.260, 0.073), (0.017, 0.032, 0.0055), BELLY, 0.6)],
    whiskers=[dict(at=(0.011, -0.270, 0.080), n=5, length=0.046, r=0.0006, col=WHISKER, fan=0.8, droop=0.15)],
    ears=[dict(base=(0.022, -0.188, 0.118), up=(0.45, 0.35, 1), open=(1, -0.6, 0.15), length=0.020, width=0.0140,
               cup=0.55, shape="round", coat=EAR, inner=EAR_INNER)],
)
fp.hook(FACE)

if __name__ == "__main__":
    nh.run(build, "EomaiaScansoria", ground=(0.28, 0.32, 0.19), views=((35, 25), (-90, 8), (160, 60)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        out = Path(argv[argv.index("--render") + 1])
        closeup(out.with_name(out.stem + "_head.png"), HEAD + Vector((0, -0.045, -0.045)), 0.27, 30, 20)
