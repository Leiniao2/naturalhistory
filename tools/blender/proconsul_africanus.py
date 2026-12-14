"""
Procedural Proconsul africanus (Early Miocene of East Africa, ~20-17 Ma) for map
colonies: an early ape, close to the split between apes and Old World monkeys.

A baboon-sized (~10-18 kg), tailless primate. The skeleton (KNM-RU 2036, P.
heseloni; Walker & Pickford, Ward 1993) shows a monkey-like, pronograde
above-branch quadruped: a long flexible back, a narrow chest, arms a little
shorter than the legs (intermembral index ~87-89), palms flat on the branch
(palmigrade), grasping feet with a big toe set apart, and no tail. The skull
is ape-like: a rounded vault without a brow ridge, a moderately projecting
muzzle and big canines in males. So it is shown walking on all fours with a
nearly level back rising a little to the hips, slender limbs, a small round
head carried forward at shoulder level, small ears and no tail.
Dark grey-brown fur and a bare dark-grey face are inferred (as in most
restorations, after chimpanzees and large monkeys).

One seamless fused body (custom geometry, after sivapithecus_indicus.py) with
fur displaced into the surface, repainted by region tags; crisp eyes,
nostrils, mouth line and nails on top. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/proconsul_africanus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProconsulAfricanus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

NAME = "ProconsulAfricanus"

FUR = (0.25, 0.18, 0.12)          # dark grey-brown fur (inferred)
FUR_DARK = (0.14, 0.10, 0.07)
FUR_SHEEN = (0.38, 0.29, 0.20)
SKIN = (0.25, 0.22, 0.21)         # bare dark grey face, palms and soles
SKIN_DARK = (0.15, 0.13, 0.12)
LIP = (0.32, 0.27, 0.25)
EYE = (0.22, 0.13, 0.06)
PUPIL = (0.02, 0.015, 0.01)
NOSTRIL = (0.05, 0.04, 0.04)
NAIL = (0.28, 0.24, 0.20)

TAG_FUR = (0.0, 0.0, 0.0)
TAG_SKIN = (1.0, 0.0, 0.0)

VOXEL = 0.0095
MAX_TRIS = 11000

HEAD_C = Vector((0.0, -0.51, 0.565))
HEAD_S = 1.05
SH_Z = 0.49    # shoulder height of the trunk axis
HIP_Z = 0.51   # hips a touch higher: legs longer than arms


def h(x, y, z):
    return HEAD_C + Vector((x, y, z)) * HEAD_S


def hr(*r):
    return tuple(v * HEAD_S for v in r)


# ---------------------------------------------------------------- fused body parts

def body_parts():
    parts = []
    # long, slim, flexible monkey-like trunk: narrow chest, long loins, rounded rump
    torso = [(0, -0.37, SH_Z + 0.01), (0, -0.28, SH_Z + 0.02), (0, -0.10, SH_Z + 0.01),
             (0, 0.06, HIP_Z + 0.0), (0, 0.20, HIP_Z + 0.02), (0, 0.29, HIP_Z - 0.01)]
    parts.append((nh.tube(torso, [0.10, 0.13, 0.12, 0.112, 0.118, 0.08], sides=22,
                          scale_xy=(0.86, 1.15)), TAG_FUR))
    parts.append((nh.ellipsoid((0, -0.25, SH_Z - 0.02), (0.12, 0.14, 0.16), subdivisions=3), TAG_FUR))  # deep chest
    parts.append((nh.ellipsoid((0, 0.21, HIP_Z + 0.0), (0.095, 0.10, 0.12), subdivisions=3), TAG_FUR))  # rump
    parts.append((nh.ellipsoid((0, 0.02, HIP_Z - 0.04), (0.09, 0.17, 0.115), subdivisions=3), TAG_FUR))  # belly
    for sx in (-1, 1):
        parts.append((nh.ellipsoid((sx * 0.085, -0.29, SH_Z + 0.02), (0.065, 0.09, 0.09), subdivisions=3), TAG_FUR))
    # short neck, head carried forward at shoulder level
    parts.append((nh.tube([(0, -0.32, SH_Z + 0.05), (0, -0.40, SH_Z + 0.08), h(0, 0.05, -0.01)],
                          [0.092, 0.08, 0.068], sides=14), TAG_FUR))
    parts += head_parts()
    for sx in (-1, 1):
        parts += arm(sx)
        parts += leg(sx)
    return parts


def head_parts():
    p = []
    # rounded, fairly large cranial vault, no brow torus
    p.append((nh.ellipsoid(h(0, 0.03, 0.04), hr(0.074, 0.088, 0.088), subdivisions=3), TAG_FUR))
    # bare face, a little narrower than the vault
    p.append((nh.ellipsoid(h(0, -0.05, 0.0), hr(0.052, 0.05, 0.068), subdivisions=3), TAG_SKIN))
    # thin supraorbital rims over round orbits
    p.append((nh.tube([h(-0.055, -0.065, 0.042), h(-0.026, -0.088, 0.05), h(0, -0.083, 0.045),
                       h(0.026, -0.088, 0.05), h(0.055, -0.065, 0.042)],
                      [0.011, 0.014, 0.010, 0.014, 0.011], sides=8, scale_xy=(1.0, 0.8)), TAG_SKIN))
    for sx in (-1, 1):
        p.append((nh.ellipsoid(h(sx * 0.043, -0.05, -0.028), hr(0.022, 0.032, 0.026), subdivisions=2), TAG_SKIN))
    # moderately projecting muzzle (monkey/chimp-like, shorter than a baboon's)
    p.append((nh.ellipsoid(h(0, -0.105, -0.055), hr(0.047, 0.065, 0.05), subdivisions=3,
                           rotation=Matrix.Rotation(math.radians(-8), 4, "X")), TAG_SKIN))
    p.append((nh.ellipsoid(h(0, -0.148, -0.064), hr(0.038, 0.032, 0.036), subdivisions=3), TAG_SKIN))
    # jaw / chin
    p.append((nh.ellipsoid(h(0, -0.105, -0.092), hr(0.04, 0.058, 0.028), subdivisions=3), TAG_SKIN))
    for sx in (-1, 1):
        # small rounded ears
        ear = nh.ellipsoid((0, 0, 0), hr(0.009, 0.017, 0.02), subdivisions=2)
        nh.transform(ear, Matrix.Rotation(math.radians(sx * -20), 4, "Z"))
        nh.transform(ear, Matrix.Translation(h(sx * 0.078, 0.035, 0.015)))
        p.append((ear, TAG_SKIN))
    return p


def arm(sx):
    """Slender arm under the shoulder; palmigrade hand flat, fingers forward."""
    x = sx * 0.11
    pts = [(x * 0.95, -0.30, SH_Z), (x * 1.06, -0.27, 0.30), (x * 1.08, -0.31, 0.17), (x * 1.06, -0.36, 0.045)]
    p = [(nh.tube(pts, [0.052, 0.042, 0.034, 0.027], sides=12), TAG_FUR),
         (nh.ellipsoid((x * 1.0, -0.285, 0.40), (0.05, 0.055, 0.10), subdivisions=2,
                       rotation=Matrix.Rotation(math.radians(8), 4, "X")), TAG_FUR),
         (nh.ellipsoid((x * 1.07, -0.30, 0.20), (0.036, 0.04, 0.085), subdivisions=2,
                       rotation=Matrix.Rotation(math.radians(-18), 4, "X")), TAG_FUR)]
    hx, hy = x * 1.06, -0.38
    p.append((nh.ellipsoid((hx, hy, 0.02), (0.034, 0.048, 0.018), subdivisions=3), TAG_SKIN))
    for i in range(4):
        t = (i - 1.5) / 1.5
        p.append((nh.tube([(hx + t * 0.021, hy - 0.035, 0.016), (hx + t * 0.025, hy - 0.078, 0.01)],
                          [0.009, 0.0075], sides=6), TAG_SKIN))
    p.append((nh.tube([(hx - sx * 0.028, hy - 0.008, 0.016), (hx - sx * 0.05, hy - 0.04, 0.01)],
                      [0.010, 0.0075], sides=6), TAG_SKIN))
    return p


def leg(sx):
    """Bent hind leg, a little longer than the arm; flat grasping foot."""
    x = sx * 0.088
    pts = [(x, 0.21, HIP_Z - 0.02), (x * 1.25, 0.10, 0.27), (x * 1.3, 0.22, 0.11), (x * 1.3, 0.21, 0.04)]
    p = [(nh.ellipsoid((x * 0.95, 0.16, 0.39), (0.058, 0.095, 0.13), subdivisions=3,
                       rotation=Matrix.Rotation(math.radians(-25), 4, "X")), TAG_FUR),
         (nh.tube(pts, [0.058, 0.045, 0.035, 0.03], sides=12), TAG_FUR)]
    fx, fy = x * 1.32, 0.15
    p.append((nh.ellipsoid((fx, fy, 0.02), (0.035, 0.085, 0.021), subdivisions=3), TAG_SKIN))
    for i in range(4):
        t = i / 3.0
        p.append((nh.ellipsoid((fx + sx * (0.004 + t * 0.022), fy - 0.085 + t * 0.01, 0.012),
                               (0.009, 0.021, 0.011), subdivisions=2), TAG_SKIN))
    # opposable big toe, set apart
    p.append((nh.tube([(fx - sx * 0.026, fy - 0.025, 0.016), (fx - sx * 0.058, fy - 0.068, 0.011)],
                      [0.013, 0.009], sides=6), TAG_SKIN))
    return p


# ---------------------------------------------------------------- sculpt + paint

def skin_weight(bm):
    col = bm.loops.layers.color["Col"]
    w = {}
    for f in bm.faces:
        for l in f.loops:
            w[l.vert] = l[col][0]
    return w


def furry(bm, w):
    """Medium-length fur: streaky displacement, a little longer on the shoulders and flanks."""
    bm.normal_update()
    moves = []
    for v in bm.verts:
        fur = 1.0 - nh.smoothstep(0.2, 0.6, w[v])
        if fur <= 0 or v.co.z < 0.035:
            moves.append(0.0)
            continue
        co, n = v.co, v.normal
        long = 1.0 + 0.5 * nh.smoothstep(0.42, 0.56, co.z) * nh.smoothstep(0.0, -0.3, co.y)
        long += 0.4 * max(0.0, -n.z)
        streak = noise.noise(Vector((co.x * 60.0, co.y * 32.0, co.z * 15.0)))
        moves.append(fur * long * (0.0025 + 0.003 * streak + 0.0015 * noise.noise(co * 95.0)))
    for v, d in zip(bm.verts, moves):
        v.co += v.normal * d
    bm.normal_update()


def paint(bm, w):
    col = bm.loops.layers.color["Col"]
    for f in bm.faces:
        for l in f.loops:
            co, n = l.vert.co, l.vert.normal
            s = nh.smoothstep(0.35, 0.65, w[l.vert])
            hair = nh.lerp(FUR, FUR_SHEEN, max(0.0, noise.noise(Vector((co.x * 60, co.y * 60, co.z * 18)))) * 0.6)
            hair = nh.lerp(hair, FUR_SHEEN, 0.25 * max(0.0, n.z))
            hair = nh.lerp(hair, FUR_DARK, 0.5 * max(0.0, -n.z) + 0.4 * nh.smoothstep(0.28, 0.06, co.z))
            skin = nh.lerp(SKIN, SKIN_DARK, 0.25 + 0.25 * noise.noise(co * 40.0))
            rel = co - HEAD_C
            if rel.length < 0.18 and rel.z < -0.035 and rel.y < -0.07:
                skin = nh.lerp(skin, LIP, 0.4)  # paler muzzle
            c = nh.lerp(hair, skin, s)
            l[col] = (c[0], c[1], c[2], 1.0)


# ---------------------------------------------------------------- crisp details

def details(tree):
    out = []

    def snap(p):
        hit, normal, _i, _d = tree.find_nearest(Vector(p))
        return hit, normal

    for sx in (-1, 1):
        hit, n = snap(h(sx * 0.024, -0.11, 0.02))
        e = hit - n * 0.003
        out.append((nh.ellipsoid(e, hr(0.012, 0.009, 0.012), subdivisions=2), EYE))
        out.append((nh.ellipsoid(e + n * 0.007, (0.0055, 0.004, 0.0055), subdivisions=1), PUPIL))
        hit, n = snap(h(sx * 0.010, -0.19, -0.045))
        out.append((nh.ellipsoid(hit + n * 0.002, (0.0055, 0.004, 0.0045), subdivisions=1), NOSTRIL))
    line = []
    for t in (-1, -0.5, 0, 0.5, 1):
        hit, n = snap(h(t * 0.03, -0.18, -0.083 + 0.01 * t * t))
        line.append(hit + n * 0.002)
    out.append((nh.tube(line, [0.0028, 0.004, 0.0045, 0.004, 0.0028], sides=5), (0.09, 0.07, 0.06)))
    return out


def build():
    body = nh.MeshBuilder()
    for bm, tag in body_parts():
        body.add(bm, tag)
    fused = body.fuse(voxel=VOXEL, smooth=5, smooth_factor=0.5, max_tris=MAX_TRIS)
    fused.normal_update()
    w = skin_weight(fused)
    furry(fused, w)
    paint(fused, w)
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for bm, c in details(tree):
        mb.add(bm, c)
    obj = mb.to_object(NAME, roughness=0.8)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.40, 0.48, 0.28), views=((35, 20), (-90, 8), (10, 10), (20, 60)))
