"""
Procedural Sivapithecus indicus (Middle-Late Miocene of the Siwaliks, India and
Pakistan, ~12.5-10.5 Ma) for map colonies: a great ape close to the ancestry of
the orangutan.

The skull is orangutan-like (concave, dished face, tall narrow orbits set close
together, big cheekbones, projecting muzzle with big central incisors), but the
humerus and finger bones show a pronograde, palmigrade quadruped, nearer a big
monkey than a knuckle-walking ape. So it is shown walking on all fours with a
nearly level back, the arms only a little longer than the legs, palms flat on
the ground and flat grasping feet with a splayed big toe; a short neck, small
ears and no tail. Males ~30-45 kg, females ~20-25 kg (strongly dimorphic): the
adult male is modelled. Long reddish-brown hair and a bare dark-grey face are
an orangutan-based reconstruction choice (inferred).

One seamless fused body (custom geometry, after pan_troglodytes.py) with
shaggy hair displaced into the surface, repainted by region tags; crisp eyes,
nostrils, mouth line and nails on top. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/sivapithecus_indicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SivapithecusIndicus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

NAME = "SivapithecusIndicus"

FUR = (0.40, 0.19, 0.08)          # reddish-brown hair (orangutan-based, inferred)
FUR_DARK = (0.26, 0.12, 0.05)
FUR_SHEEN = (0.58, 0.31, 0.13)
SKIN = (0.30, 0.26, 0.24)         # bare dark grey face, palms and soles
SKIN_DARK = (0.19, 0.16, 0.15)
LIP = (0.36, 0.30, 0.28)
EYE = (0.20, 0.11, 0.05)
PUPIL = (0.02, 0.015, 0.01)
NOSTRIL = (0.06, 0.05, 0.05)
NAIL = (0.30, 0.26, 0.22)

TAG_FUR = (0.0, 0.0, 0.0)
TAG_SKIN = (1.0, 0.0, 0.0)

VOXEL = 0.0105
MAX_TRIS = 11000

HEAD_C = Vector((0.0, -0.60, 0.69))
HEAD_S = 1.12
SH_Z = 0.62    # shoulder height of the trunk axis
HIP_Z = 0.60


def h(x, y, z):
    return HEAD_C + Vector((x, y, z)) * HEAD_S


def hr(*r):
    return tuple(v * HEAD_S for v in r)


# ---------------------------------------------------------------- fused body parts

def body_parts():
    parts = []
    # long, nearly level, monkey-like trunk: deep chest, slimmer loins, rounded rump
    torso = [(0, -0.40, SH_Z + 0.02), (0, -0.30, SH_Z + 0.03), (0, -0.12, SH_Z + 0.0),
             (0, 0.06, HIP_Z + 0.03), (0, 0.22, HIP_Z + 0.03), (0, 0.32, HIP_Z - 0.0)]
    parts.append((nh.tube(torso, [0.11, 0.14, 0.13, 0.105, 0.118, 0.085], sides=20,
                          scale_xy=(0.84, 1.1)), TAG_FUR))
    parts.append((nh.ellipsoid((0, -0.27, SH_Z - 0.01), (0.125, 0.15, 0.145), subdivisions=3), TAG_FUR))  # chest
    parts.append((nh.ellipsoid((0, 0.24, HIP_Z + 0.0), (0.125, 0.12, 0.13), subdivisions=3), TAG_FUR))  # rump
    parts.append((nh.ellipsoid((0, 0.05, HIP_Z - 0.035), (0.095, 0.15, 0.10), subdivisions=3), TAG_FUR))  # belly
    for sx in (-1, 1):
        parts.append((nh.ellipsoid((sx * 0.10, -0.31, SH_Z + 0.03), (0.075, 0.10, 0.09), subdivisions=3), TAG_FUR))
    # short neck, head carried forward and a little raised
    parts.append((nh.tube([(0, -0.36, SH_Z + 0.05), (0, -0.47, SH_Z + 0.08), h(0, 0.05, -0.02)],
                          [0.10, 0.085, 0.075], sides=14), TAG_FUR))
    parts += head_parts()
    for sx in (-1, 1):
        parts += arm(sx)
        parts += leg(sx)
    return parts


def head_parts():
    p = []
    # rounded cranium, highest behind the orbits (no brow torus, as in orangutans)
    p.append((nh.ellipsoid(h(0, 0.04, 0.035), hr(0.085, 0.10, 0.085), subdivisions=3), TAG_FUR))
    # tall, narrow, slightly dished bare face
    p.append((nh.ellipsoid(h(0, -0.055, 0.0), hr(0.068, 0.05, 0.085), subdivisions=3), TAG_SKIN))
    # low supraorbital rims (thin, not a shelf)
    p.append((nh.tube([h(-0.055, -0.07, 0.048), h(-0.026, -0.093, 0.056), h(0, -0.088, 0.05),
                       h(0.026, -0.093, 0.056), h(0.055, -0.07, 0.048)],
                      [0.013, 0.016, 0.012, 0.016, 0.013], sides=8, scale_xy=(1.0, 0.8)), TAG_SKIN))
    # big flaring cheekbones
    for sx in (-1, 1):
        p.append((nh.ellipsoid(h(sx * 0.058, -0.055, -0.03), hr(0.032, 0.04, 0.035), subdivisions=2), TAG_SKIN))
    # projecting, slightly down-tilted muzzle (prognathic, concave above)
    p.append((nh.ellipsoid(h(0, -0.14, -0.068), hr(0.068, 0.085, 0.064), subdivisions=3,
                           rotation=Matrix.Rotation(math.radians(-12), 4, "X")), TAG_SKIN))
    p.append((nh.ellipsoid(h(0, -0.192, -0.082), hr(0.058, 0.042, 0.05), subdivisions=3), TAG_SKIN))
    # deep mandible / chin
    p.append((nh.ellipsoid(h(0, -0.15, -0.118), hr(0.052, 0.07, 0.034), subdivisions=3), TAG_SKIN))
    # hair fringe on the cheeks and jaw
    for sx in (-1, 1):
        p.append((nh.ellipsoid(h(sx * 0.07, -0.01, -0.06), hr(0.035, 0.05, 0.05), subdivisions=2), TAG_FUR))
        ear = nh.ellipsoid((0, 0, 0), hr(0.010, 0.022, 0.026), subdivisions=2)
        nh.transform(ear, Matrix.Rotation(math.radians(sx * -20), 4, "Z"))
        nh.transform(ear, Matrix.Translation(h(sx * 0.083, 0.035, 0.015)))
        p.append((ear, TAG_SKIN))
    return p


def arm(sx):
    """Arm nearly straight under the shoulder; palmigrade hand flat, fingers forward."""
    x = sx * 0.135
    pts = [(x * 0.95, -0.32, SH_Z), (x * 1.08, -0.35, 0.38), (x * 1.1, -0.36, 0.22), (x * 1.08, -0.38, 0.06)]
    p = [(nh.tube(pts, [0.06, 0.05, 0.045, 0.035], sides=12), TAG_FUR),
         (nh.ellipsoid((x * 1.0, -0.33, 0.49), (0.058, 0.062, 0.11), subdivisions=2), TAG_FUR),   # upper arm
         (nh.ellipsoid((x * 1.1, -0.36, 0.26), (0.047, 0.05, 0.10), subdivisions=2), TAG_FUR)]   # forearm
    hx, hy = x * 1.08, -0.40
    # palm flat on the ground
    p.append((nh.ellipsoid((hx, hy, 0.025), (0.042, 0.055, 0.022), subdivisions=3), TAG_SKIN))
    for i in range(4):
        t = (i - 1.5) / 1.5
        p.append((nh.tube([(hx + t * 0.026, hy - 0.04, 0.02), (hx + t * 0.03, hy - 0.085, 0.012)],
                          [0.011, 0.009], sides=6), TAG_SKIN))
    p.append((nh.tube([(hx - sx * 0.035, hy - 0.01, 0.02), (hx - sx * 0.06, hy - 0.045, 0.012)],
                      [0.012, 0.009], sides=6), TAG_SKIN))
    return p


def leg(sx):
    """Bent hind leg: thigh forward-down, shin back, flat grasping foot."""
    x = sx * 0.11
    pts = [(x, 0.24, HIP_Z - 0.02), (x * 1.25, 0.13, 0.33), (x * 1.3, 0.22, 0.14), (x * 1.3, 0.21, 0.05)]
    p = [(nh.ellipsoid((x * 1.05, 0.19, 0.46), (0.072, 0.10, 0.13), subdivisions=3), TAG_FUR),
         (nh.tube(pts, [0.07, 0.055, 0.045, 0.038], sides=12), TAG_FUR)]
    fx, fy = x * 1.32, 0.15
    p.append((nh.ellipsoid((fx, fy, 0.025), (0.042, 0.095, 0.026), subdivisions=3), TAG_SKIN))
    for i in range(4):
        t = i / 3.0
        p.append((nh.ellipsoid((fx + sx * (0.005 + t * 0.026), fy - 0.095 + t * 0.012, 0.015),
                               (0.011, 0.024, 0.013), subdivisions=2), TAG_SKIN))
    p.append((nh.tube([(fx - sx * 0.03, fy - 0.03, 0.02), (fx - sx * 0.065, fy - 0.075, 0.014)], [0.015, 0.011],
                      sides=6), TAG_SKIN))
    return p


# ---------------------------------------------------------------- sculpt + paint

def skin_weight(bm):
    col = bm.loops.layers.color["Col"]
    w = {}
    for f in bm.faces:
        for l in f.loops:
            w[l.vert] = l[col][0]
    return w


def shaggy(bm, w):
    """Long coarse hair: streaky displacement, longest on the shoulders, flanks and forearms."""
    bm.normal_update()
    moves = []
    for v in bm.verts:
        fur = 1.0 - nh.smoothstep(0.2, 0.6, w[v])
        if fur <= 0 or v.co.z < 0.04:
            moves.append(0.0)
            continue
        co, n = v.co, v.normal
        long = 1.0 + 0.8 * nh.smoothstep(0.45, 0.6, co.z) * nh.smoothstep(0.0, -0.3, co.y)
        long += 0.6 * max(0.0, -n.z)  # hair hangs from the flanks and belly
        streak = noise.noise(Vector((co.x * 55.0, co.y * 30.0, co.z * 14.0)))
        moves.append(fur * long * (0.003 + 0.004 * streak + 0.002 * noise.noise(co * 90.0)))
    for v, d in zip(bm.verts, moves):
        v.co += v.normal * d
    bm.normal_update()


def paint(bm, w):
    col = bm.loops.layers.color["Col"]
    for f in bm.faces:
        for l in f.loops:
            co, n = l.vert.co, l.vert.normal
            s = nh.smoothstep(0.35, 0.65, w[l.vert])
            hair = nh.lerp(FUR, FUR_SHEEN, max(0.0, noise.noise(Vector((co.x * 60, co.y * 60, co.z * 18)))) * 0.7)
            hair = nh.lerp(hair, FUR_SHEEN, 0.2 * max(0.0, n.z))
            hair = nh.lerp(hair, FUR_DARK, 0.5 * max(0.0, -n.z) + 0.4 * nh.smoothstep(0.30, 0.08, co.z))
            skin = nh.lerp(SKIN, SKIN_DARK, 0.25 + 0.25 * noise.noise(co * 40.0))
            rel = co - HEAD_C
            if rel.length < 0.2 and rel.z < -0.04 and rel.y < -0.08:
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
        # eyes close together, in tall orbits under the thin rim
        hit, n = snap(h(sx * 0.024, -0.12, 0.022))
        e = hit - n * 0.003
        out.append((nh.ellipsoid(e, hr(0.012, 0.009, 0.014), subdivisions=2), EYE))
        out.append((nh.ellipsoid(e + n * 0.008, (0.006, 0.004, 0.006), subdivisions=1), PUPIL))
        hit, n = snap(h(sx * 0.012, -0.245, -0.045))
        out.append((nh.ellipsoid(hit + n * 0.002, (0.006, 0.004, 0.005), subdivisions=1), NOSTRIL))
    line = []
    for t in (-1, -0.5, 0, 0.5, 1):
        hit, n = snap(h(t * 0.042, -0.25, -0.098 + 0.01 * t * t))
        line.append(hit + n * 0.002)
    out.append((nh.tube(line, [0.003, 0.0045, 0.005, 0.0045, 0.003], sides=5), (0.10, 0.08, 0.07)))
    for sx in (-1, 1):
        hit, n = snap((sx * 0.11 * 1.32 - sx * 0.068, 0.072, 0.02))
        out.append((nh.ellipsoid(hit + n * 0.002, (0.008, 0.008, 0.004), subdivisions=1), NAIL))
    return out


def build():
    body = nh.MeshBuilder()
    for bm, tag in body_parts():
        body.add(bm, tag)
    fused = body.fuse(voxel=VOXEL, smooth=5, smooth_factor=0.5, max_tris=MAX_TRIS)
    fused.normal_update()
    w = skin_weight(fused)
    shaggy(fused, w)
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
