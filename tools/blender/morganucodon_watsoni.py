"""
Procedural Morganucodon watsoni (Late Triassic-Early Jurassic mammaliaform, ~10 cm) for map
colonies.

One of the earliest mammal relatives, a shrew-like insect-eater, scurrying low to the
ground: one seamless fused body (long, low torso, slightly arched over the loins, a short
neck and a long, narrow head tapering to a pointed, mobile snout). The legs are short and
held a little out to the sides (more sprawling than in most living mammals), the elbows
and knees bent outward, on small five-toed hands and feet.
Dense fur is displaced into the surface and the body is repainted procedurally: warm
grey-brown back with darker guard-hair flecks, paler buff-grey flanks and a pale belly,
pinkish snout tip and feet.
Crisp details on top: the long, thin, furred tail curving along the ground, small rounded
ears, small black bead eyes, a pink nose, whiskers, and fingers and toes with tiny claws.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/morganucodon_watsoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Morganucodon.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

NAME = "Morganucodon"

FUR = (0.28, 0.20, 0.14)         # dark warm brown back (restorations)
FUR_DARK = (0.19, 0.14, 0.10)    # dark guard-hair tips
FUR_FLANK = (0.44, 0.35, 0.26)   # browner flanks
BELLY = (0.80, 0.76, 0.68)       # pale cream belly and throat
SKIN = (0.82, 0.60, 0.54)        # pink feet, snout tip
TAIL = (0.36, 0.28, 0.20)
TAIL_UNDER = (0.56, 0.48, 0.38)
EAR = (0.44, 0.34, 0.27)
EAR_INNER = (0.68, 0.52, 0.47)
EYE = (0.02, 0.02, 0.02)
NOSE = (0.72, 0.46, 0.44)
WHISKER = (0.16, 0.14, 0.12)
CLAW = (0.86, 0.82, 0.76)

LIP = (0.20, 0.13, 0.11)
NOSTRIL = (0.30, 0.15, 0.15)
IRIS = (0.05, 0.035, 0.03)       # shrew eyes read black

TOES = []        # (base, direction, length) of every finger and toe
LIFT = 0.012     # torso raised on longer legs (round 1)
HIP_Z = 0.075 + LIFT
# face rework: the head is fused on its own at a finer voxel and overlaps the body at the neck
HEAD_VOXEL = 0.0060
HEAD_CUT = -0.212      # body faces wholly ahead of this y are dropped (the fine head covers them)
NOSE_TIP = -0.343      # y of the front of the nose pad
MOUTH = ((-0.240, 0.0730 + LIFT), (-0.330, 0.0655 + LIFT))   # (y, z) rictus -> front of the lip line


# ---------------------------------------------------------------- surface paint / fur

def snout(co):
    """1 on the short-haired, pointed tip of the snout (shrews: furred almost to the nose pad)."""
    return nh.smoothstep(-0.322, -0.338, co.y)


def mouth_z(y):
    """Height of the lip line along the side of the snout (face round 1): from the rictus under
    the eye forward and slightly down to just behind the overhanging nose pad."""
    t = min(1.0, max(0.0, (y - MOUTH[0][0]) / (MOUTH[1][0] - MOUTH[0][0])))
    return MOUTH[0][1] + (MOUTH[1][1] - MOUTH[0][1]) * t


def lip(co, n):
    """1 on the dark lip line (side of the snout only)."""
    if not (MOUTH[1][0] - 0.004 < co.y < MOUTH[0][0] + 0.006) or abs(n.x) < 0.15:
        return 0.0
    d = (co.z - mouth_z(co.y)) / 0.0026
    return math.exp(-d * d) * nh.smoothstep(MOUTH[0][0] + 0.006, MOUTH[0][0] - 0.006, co.y)


def fur(co, n, ragged=1.0):
    c = nh.lerp(FUR_FLANK, FUR, nh.smoothstep(-0.2, 0.6, n.z))
    c = nh.lerp(c, FUR_DARK, 0.5 * nh.smoothstep(0.1, 0.5, noise.noise(co * 80.0)))   # guard hairs
    c = nh.lerp(c, FUR_FLANK, 0.2 * max(0.0, noise.noise(co * 20.0)))
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.05, -0.45, n.z + 0.1 * ragged * noise.noise(co * 25.0)))
    c = nh.lerp(c, SKIN, 0.8 * snout(co))
    c = nh.lerp(c, LIP, 0.95 * lip(co, n))
    if co.z < 0.014:                                         # pink feet
        c = nh.lerp(c, SKIN, nh.smoothstep(0.014, 0.007, co.z))
    return c


def head_fur(co, n):
    """The head's paint: as the body, with a cleaner pale throat edge (no ragged blotches)."""
    return fur(co, n, ragged=0.3)


def fur_displace(co, n):
    if co.z < 0.018:
        return 0.0
    streak = noise.noise(Vector((co.x * 180.0, co.y * 45.0, co.z * 180.0)))
    return (1.0 - snout(co)) * (0.0012 * noise.noise(co * 100.0) + 0.0009 * streak)


# ---------------------------------------------------------------- fused body parts

def body_parts():
    # Restorations (Wikipedia life restoration, Silhouette.png): a deeper, compact shrew body with
    # the back arched highest over the loins, legs visible under the body (belly ~1/4 of the
    # height off the ground), head ~1/4 of presacral length.
    L = LIFT
    parts = [
        nh.uv_ellipsoid((0, -0.09, 0.075 + L), (0.054, 0.10, 0.054), 24, 16),        # chest
        nh.uv_ellipsoid((0, 0.03, 0.088 + L), (0.066, 0.13, 0.064), 26, 18),         # deep, arched body
        nh.uv_ellipsoid((0, 0.125, 0.088 + L), (0.060, 0.075, 0.060), 24, 16),       # loins/hips: highest point
        nh.tube([(0, -0.13, 0.080 + L), (0, -0.175, 0.085 + L), (0, -0.205, 0.088 + L)], [0.046, 0.040, 0.035], sides=18),  # neck
        nh.uv_ellipsoid((0, -0.215, 0.090 + L), (0.035, 0.050, 0.033), 20, 12),      # braincase
        nh.tube([(0, -0.24, 0.087 + L), (0, -0.27, 0.079 + L), (0, -0.297, 0.071 + L), (0, -0.318, 0.065 + L)],
                [0.029, 0.021, 0.0145, 0.0095], sides=16, scale_xy=(1.0, 0.85)),   # long pointed snout
    ]
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid((sx * 0.022, -0.225, 0.080 + L), (0.022, 0.034, 0.022), 12, 8))   # cheeks
        # front legs: elbows bent out a little, forearm down to the hand
        parts.append(nh.uv_ellipsoid((sx * 0.040, -0.10, 0.066 + L), (0.026, 0.036, 0.032), 12, 8))     # shoulder
        parts.append(nh.tube([(sx * 0.042, -0.10, 0.064 + L), (sx * 0.062, -0.098, 0.040), (sx * 0.060, -0.122, 0.016),
                              (sx * 0.058, -0.133, 0.006)], [0.022, 0.015, 0.010, 0.0075], sides=12))
        parts.append(nh.uv_ellipsoid((sx * 0.060, -0.140, 0.006), (0.011, 0.013, 0.006), 10, 6))    # hand
        # hind legs: haunch, knee forward and out, shin back to the heel, foot flat on the ground
        parts.append(nh.uv_ellipsoid((sx * 0.050, 0.115, 0.066 + L), (0.034, 0.058, 0.050), 16, 10))   # thigh
        parts.append(nh.tube([(sx * 0.054, 0.10, 0.060 + L), (sx * 0.074, 0.085, 0.036), (sx * 0.068, 0.145, 0.011)],
                             [0.023, 0.015, 0.009], sides=12))
        parts.append(nh.tube([(sx * 0.068, 0.150, 0.006), (sx * 0.068, 0.120, 0.005), (sx * 0.067, 0.095, 0.005)],
                             [0.009, 0.010, 0.009], sides=10, scale_xy=(1.0, 0.75)))
        for a in (-0.7, -0.35, 0.0, 0.35, 0.7):
            d = Vector((math.sin(a) + sx * 0.25, -math.cos(a), 0)).normalized()
            for base, Ln in ((Vector((sx * 0.061, -0.148, 0.004)), 0.012), (Vector((sx * 0.067, 0.088, 0.004)), 0.014)):
                TOES.append((base, d, Ln * (0.75 if abs(a) > 0.6 else 1.0)))
    return parts


def head_parts():
    """The head, fused on its own at HEAD_VOXEL (face round 1; shrew/Morganucodon skull refs):
    a domed braincase, a long rostrum tapering in a gently sloping line to a narrow tip that
    overhangs the chin, a slimmer lower jaw set back from the nose with a lip line between,
    whisker pads either side of the snout, and the front of the neck (buried in the body)."""
    L = LIFT
    parts = [
        nh.tube([(0, -0.160, 0.0825 + L), (0, -0.175, 0.085 + L), (0, -0.205, 0.088 + L)], [0.042, 0.040, 0.035], sides=24),
        nh.uv_ellipsoid((0, -0.215, 0.090 + L), (0.035, 0.050, 0.033), 28, 18),      # braincase
        nh.tube([(0, -0.235, 0.0885 + L), (0, -0.262, 0.0835 + L), (0, -0.290, 0.0775 + L), (0, -0.315, 0.0725 + L),
                 (0, -0.333, 0.0695 + L), (0, NOSE_TIP + 0.004, 0.069 + L)],
                [0.027, 0.0205, 0.0148, 0.0102, 0.0072, 0.0045], sides=24, scale_xy=(0.92, 0.88)),   # rostrum
        nh.tube([(0, -0.232, 0.0665 + L), (0, -0.262, 0.0610 + L), (0, -0.295, 0.0585 + L), (0, -0.322, 0.0585 + L),
                 (0, -0.329, 0.0590 + L)], [0.019, 0.0135, 0.0085, 0.0050, 0.0025], sides=20, scale_xy=(0.85, 0.80)),  # lower jaw
    ]
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid((sx * 0.021, -0.228, 0.080 + L), (0.021, 0.030, 0.020), 16, 10))      # cheeks
        parts.append(nh.uv_ellipsoid((sx * 0.0085, -0.305, 0.0700 + L), (0.0075, 0.017, 0.0075), 12, 8))  # whisker pads
    return parts


def head_offset(co, n):
    """Push along the normal: the head sits just outside the body where the body's head was cut
    off and sinks into the neck behind; a shallow groove along the lip line."""
    off = nh.lerp((0.0010,), (-0.0040,), nh.smoothstep(-0.205, -0.172, co.y))[0]
    if MOUTH[1][0] - 0.004 < co.y < MOUTH[0][0] + 0.006 and abs(n.x) > 0.15:
        d = (co.z - mouth_z(co.y)) / 0.0016
        off -= 0.0015 * math.exp(-d * d) * nh.smoothstep(MOUTH[0][0] + 0.006, MOUTH[0][0] - 0.004, co.y)
    return off


# ---------------------------------------------------------------- tail

TAIL_PTS = [Vector(p) for p in ((0, 0.18, 0.085), (0.004, 0.22, 0.062), (0.012, 0.26, 0.040), (0.025, 0.30, 0.026),
                                (0.042, 0.34, 0.020), (0.058, 0.375, 0.022), (0.066, 0.40, 0.032))]
TAIL_R = [0.019, 0.0135, 0.0105, 0.0085, 0.0068, 0.0050, 0.003]


def tail():
    """Long, thin furred tail resting on the ground in a lazy curve, darker above."""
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
        return nh.lerp(c, FUR_DARK, 0.35 * nh.smoothstep(0.0, 0.6, noise.noise(co * 120.0)))
    return bm, col


# ---------------------------------------------------------------- crisp details

class Surface:
    def __init__(self, bm):
        self.tree = BVHTree.FromBMesh(bm)

    def snap(self, p):
        hit, normal, _i, _d = self.tree.find_nearest(Vector(p))
        return hit, normal


def oriented(bm, normal, pos, spin=0.0):
    if spin:
        nh.transform(bm, Matrix.Rotation(spin, 4, "Z"))
    nh.transform(bm, Vector((0, 0, 1)).rotation_difference(normal).to_matrix().to_4x4())
    nh.transform(bm, Matrix.Translation(pos))
    return bm


class _Collect(list):
    def add(self, bm, color):
        self.append((bm, color))


def details(surf):
    out = _Collect()
    L = LIFT
    # nose pad (rhinarium): small, flush on the overhanging tip, with two nostrils
    p, n = surf.snap((0, NOSE_TIP - 0.01, 0.069 + L))
    out.add(nh.uv_ellipsoid(p - n * 0.0014, (0.0042, 0.0028, 0.0038), 12, 8), NOSE)
    for sx in (1, -1):    # comma-shaped nostrils opening to the sides
        nos = nh.uv_ellipsoid((0, 0, 0), (0.0005, 0.0006, 0.0012), 6, 4)
        nh.transform(nos, Matrix.Rotation(sx * 0.5, 4, "Y"))
        out.add(oriented(nos, Vector((0, 0, 1)), p + Vector((sx * 0.0024, -0.0006, 0.0003))), NOSTRIL)
    for sx in (1, -1):
        # small dark eyes set into the fur at the base of the snout
        p, n = surf.snap((sx * 0.03, -0.248, 0.097 + L))
        nh.eye(out, p, n, 0.0034, FUR, iris=IRIS, forward=(0, -1, 0), lid=False, socket=FUR_DARK)
        # small rounded ears, low behind the eye and half hidden in the fur, cupped forward
        p, n = surf.snap((sx * 0.030, -0.198, 0.114 + L))
        ear = nh.uv_ellipsoid((0, 0, 0), (0.0095, 0.0105, 0.0028), 14, 7)
        for v in ear.verts:                      # cup it: rim bends forward
            v.co.z += 0.003 * (v.co.x / 0.0095) ** 2
        ear = oriented(ear, Vector((sx * 0.75, -0.35, 0.45)).normalized(), p - n * 0.0012)
        out.add(ear, lambda co, nn: EAR_INNER if nn.y < -0.3 else EAR)
        # long whiskers fanning back from the whisker pads, in three rows
        for k in range(8):
            u, row = k / 7.0, (k % 3) - 1
            p, n = surf.snap((sx * 0.014, -0.316 + 0.020 * u, 0.0705 + L + 0.004 * row))
            d = (n * 0.35 + Vector((sx * 0.85, 0.35 + 0.25 * u, -0.10 * row - 0.05))).normalized()
            ln = 0.045 + 0.025 * u
            out.add(nh.tube([p - n * 0.0015, p + d * ln * 0.55, p + d * ln + Vector((0, 0, -0.006))],
                            [0.00045, 0.0003, 0.0], sides=3), WHISKER)
    for base, d, L in TOES:
        tip = base + d * L
        out.append((nh.tube([base - d * 0.003, base + d * L * 0.5 + Vector((0, 0, 0.001)), tip],
                            [0.0030, 0.0026, 0.0021], sides=6), SKIN))
        out.append((nh.tube([tip, tip + d * 0.004 + Vector((0, 0, -0.002))], [0.0016, 0.0], sides=5), CLAW))
    return out


def build():
    TOES.clear()
    body = nh.MeshBuilder()
    for p in body_parts():
        body.add(p, FUR)
    fused = body.fuse(voxel=0.0105, smooth=5, smooth_factor=0.5, max_tris=None)
    bmesh.ops.delete(fused, geom=[f for f in fused.faces if all(v.co.y < HEAD_CUT for v in f.verts)], context="FACES")
    fused.normal_update()
    for v in fused.verts:
        v.co += v.normal * fur_displace(v.co, v.normal)
    fused.normal_update()

    hb = nh.MeshBuilder()
    for p in head_parts():
        hb.add(p, FUR)
    head = hb.fuse(voxel=HEAD_VOXEL, smooth=6, smooth_factor=0.5, max_tris=None)
    head.normal_update()
    for v in head.verts:
        short = 0.35 * nh.smoothstep(-0.25, -0.22, v.co.y)    # short, smooth fur on the face, none on the snout
        v.co += v.normal * (head_offset(v.co, v.normal) + short * fur_displace(v.co, v.normal))
    bmesh.ops.delete(head, geom=[f for f in head.faces if all(v.co.y > -0.172 for v in f.verts)], context="FACES")
    head.normal_update()
    surf = Surface(head)

    mb = nh.MeshBuilder()
    extra = details(surf)
    mb.add(fused, color=fur)
    mb.add(head, color=head_fur)
    tail_bm, tail_col = tail()
    mb.add(tail_bm, tail_col)
    for bm, col in extra:
        mb.add(bm, col)
    obj = mb.to_object(NAME, roughness=0.6)
    nh.ground_to_zero(obj)
    zs = [v.co.z for v in obj.data.vertices]
    print(f"  height {max(zs):.3f}, hip {HIP_Z:.3f} -> hip fraction {HIP_Z / max(zs):.2f}")
    return obj


def closeup(path, target, dist, az, el, lens=60):
    """Extra render aimed at `target` (after nh.run set up the scene and camera)."""
    scene = bpy.context.scene
    cam = scene.camera
    cam.data.lens = lens
    a, e = math.radians(az), math.radians(el)
    target = Vector(target)
    cam.location = target + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.36, 0.33, 0.27), views=((35, 25), (-90, 8), (160, 60)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        out = Path(argv[argv.index("--render") + 1])
        closeup(out.with_name(out.stem + "_head.png"), (0, -0.26, 0.09), 0.26, 35, 15)
