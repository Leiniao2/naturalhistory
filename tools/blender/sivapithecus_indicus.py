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
EYE = (0.36, 0.20, 0.07)          # brown iris
EYE_WHITE = (0.06, 0.042, 0.032)    # dark sclera, as in orangutans
MOUTH = (0.09, 0.07, 0.065)
PUPIL = (0.02, 0.015, 0.01)
NOSTRIL = (0.06, 0.05, 0.05)
NAIL = (0.30, 0.26, 0.22)

TAG_FUR = (0.0, 0.0, 0.0)
TAG_SKIN = (1.0, 0.0, 0.0)

VOXEL = 0.0065
MAX_TRIS = 11500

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
    """Orangutan-type face (dished, tall, close-set orbits, flaring cheekbones, a broad
    projecting lip/muzzle mass with a wide straight mouth; deep mandible, receding chin).
    Head-local units (h/hr), -y forward. Orbits, nose and lip crease are carved after the fuse."""
    p = []
    # rounded cranium, highest behind the orbits, hair-covered
    p.append((nh.ellipsoid(h(0, 0.035, 0.04), hr(0.074, 0.088, 0.072), subdivisions=4), TAG_FUR))
    # bare upper face: forehead to cheeks, flat-fronted (orbits are carved into it)
    p.append((nh.ellipsoid(h(0, -0.035, 0.018), hr(0.056, 0.050, 0.074), subdivisions=4), TAG_SKIN))
    # bare forehead patch below the hairline
    p.append((nh.ellipsoid(h(0, -0.04, 0.05), hr(0.046, 0.04, 0.03), subdivisions=3), TAG_SKIN))
    # low, thin supraorbital rims (no torus) arching over each orbit
    for sx in (-1, 1):
        p.append((nh.tube([h(sx * 0.006, -0.084, 0.044), h(sx * 0.022, -0.087, 0.050), h(sx * 0.040, -0.079, 0.045),
                           h(sx * 0.050, -0.068, 0.036)],
                          [0.006, 0.0075, 0.0065, 0.004], sides=10, scale_xy=(1.0, 0.8)), TAG_SKIN))
    # big flaring zygomatics below and beside the orbits
    for sx in (-1, 1):
        p.append((nh.ellipsoid(h(sx * 0.046, -0.058, -0.004), hr(0.022, 0.026, 0.017), subdivisions=3,
                               rotation=Matrix.Rotation(math.radians(sx * 25), 4, "Z")), TAG_SKIN))
    # maxillae: fill from the cheekbones down into the sides of the muzzle (no pinch)
    for sx in (-1, 1):
        p.append((nh.ellipsoid(h(sx * 0.032, -0.074, -0.036), hr(0.022, 0.030, 0.030), subdivisions=3,
                               rotation=Matrix.Rotation(math.radians(sx * -15), 4, "Y")), TAG_SKIN))
    # flat nasal strip down the dished midface
    p.append((nh.ellipsoid(h(0, -0.078, -0.008), hr(0.016, 0.014, 0.034), subdivisions=3), TAG_SKIN))
    # nasal bridge running smoothly down into the muzzle (no saddle between face and snout)
    p.append((nh.ellipsoid(h(0, -0.098, -0.024), hr(0.020, 0.026, 0.020), subdivisions=3,
                           rotation=Matrix.Rotation(math.radians(30), 4, "X")), TAG_SKIN))
    # broad, low nose pad at the top of the muzzle
    p.append((nh.ellipsoid(h(0, -0.114, -0.025), hr(0.019, 0.016, 0.012), subdivisions=3), TAG_SKIN))
    # muzzle: broad prognathic upper-lip mass, narrower than the cheeks, flat-ish front
    p.append((nh.ellipsoid(h(0, -0.098, -0.062), hr(0.040, 0.058, 0.038), subdivisions=4,
                           rotation=Matrix.Rotation(math.radians(-10), 4, "X")), TAG_SKIN))
    p.append((nh.ellipsoid(h(0, -0.128, -0.062), hr(0.036, 0.030, 0.025), subdivisions=3), TAG_SKIN))  # upper lip
    # lower lip and receding chin
    p.append((nh.ellipsoid(h(0, -0.118, -0.088), hr(0.040, 0.030, 0.018), subdivisions=3), TAG_SKIN))
    p.append((nh.ellipsoid(h(0, -0.090, -0.094), hr(0.036, 0.030, 0.017), subdivisions=3), TAG_SKIN))
    # deep mandible back to the throat
    p.append((nh.ellipsoid(h(0, -0.062, -0.080), hr(0.048, 0.048, 0.028), subdivisions=3), TAG_SKIN))
    # furred throat and jaw angles running back from the chin into the neck
    p.append((nh.ellipsoid(h(0, 0.005, -0.052), hr(0.054, 0.075, 0.040), subdivisions=3,
                           rotation=Matrix.Rotation(math.radians(-18), 4, "X")), TAG_FUR))
    for sx in (-1, 1):
        # small ears flat against the side of the head, a little above eye level
        ear = nh.ellipsoid((0, 0, 0), hr(0.007, 0.017, 0.021), subdivisions=3)
        nh.transform(ear, Matrix.Rotation(math.radians(sx * -12), 4, "Z"))
        nh.transform(ear, Matrix.Translation(h(sx * 0.073, 0.035, 0.022)))
        p.append((ear, TAG_SKIN))
    return p


EYE_L = (0.024, -0.076, 0.024)   # eye centre, head-local (x mirrored)


def carve(bm):
    """Sculpts the face on the fused surface: deep tall orbits, the dished nasal area,
    slit nostrils, the lip crease and a philtrum groove."""
    def local(co):
        return (co - HEAD_C) / HEAD_S

    for v in bm.verts:
        q = local(v.co)
        if q.y > -0.02 or abs(q.x) > 0.09:
            continue
        d = 0.0
        # orbits: tall ovals sunk into the face under the rims
        for sx in (-1, 1):
            ex, ey, ez = sx * EYE_L[0], EYE_L[1], EYE_L[2]
            r2 = ((q.x - ex) / 0.017) ** 2 + ((q.z - ez) / 0.021) ** 2
            if r2 < 1.0 and q.y < -0.055:
                d = max(d, 0.010 * (1.0 - r2) ** 1.5)
        # nostrils: two small slanted pits on top of the muzzle
        for sx in (-1, 1):
            r2 = ((q.x - sx * 0.008) / 0.0055) ** 2 + ((q.z + 0.027) / 0.0045) ** 2
            if r2 < 1.0 and q.y < -0.09:
                d = max(d, 0.004 * (1.0 - r2))
        # lip crease: a wide, nearly straight mouth line low on the muzzle
        if q.y < -0.08 and abs(q.x) < 0.050:
            zc = -0.078 - 0.007 * (q.x / 0.050) ** 2
            t = abs(q.z - zc) / 0.0045
            if t < 1.0:
                d = max(d, 0.0045 * (1.0 - t * t) * (1.0 - (abs(q.x) / 0.050) ** 4))
        # shallow philtrum
        if q.y < -0.11 and abs(q.x) < 0.007 and -0.072 < q.z < -0.045:
            d = max(d, 0.0015 * (1.0 - (q.x / 0.007) ** 2))
        if d > 0:
            v.co -= v.normal * d * HEAD_S
    bm.normal_update()


def arm(sx):
    """Arm under the shoulder with a real elbow (a little behind the shoulder-wrist line), a full
    deltoid and biceps, a forearm that tapers to a slim wrist, and a palmigrade hand: palm flat,
    four long curved fingers forward and a short thumb turned in (Pilbeam et al. 1990 phalanges)."""
    x = sx * 0.135
    sh = (x * 0.95, -0.31, SH_Z - 0.02)
    el = (x * 1.10, -0.29, 0.34)
    wr = (x * 1.10, -0.385, 0.075)
    # one continuous tube from inside the chest to the wrist (no caps showing at the shoulder or elbow)
    p = [(nh.tube([(x * 0.5, -0.31, SH_Z + 0.03), sh, (x * 1.05, -0.30, 0.47), el, (x * 1.11, -0.33, 0.24),
                   (x * 1.11, -0.365, 0.14), wr], [0.05, 0.070, 0.060, 0.047, 0.050, 0.040, 0.030], sides=16), TAG_FUR),
         (nh.ellipsoid((x * 1.0, -0.31, 0.52), (0.064, 0.072, 0.10), subdivisions=3), TAG_FUR),   # deltoid/biceps
         (nh.ellipsoid((x * 1.1, -0.325, 0.25), (0.047, 0.050, 0.085), subdivisions=3), TAG_FUR)]  # forearm belly
    hx, hy = x * 1.10, -0.405
    # palm flat on the ground, heel of the hand under the wrist
    p.append((nh.ellipsoid((hx, hy, 0.024), (0.040, 0.052, 0.021), subdivisions=3), TAG_SKIN))
    p.append((nh.tube([wr, (hx, hy + 0.01, 0.035)], [0.030, 0.034], sides=10), TAG_SKIN))
    for i in range(4):
        t = (i - 1.5) / 1.5
        L = 1.0 - 0.18 * abs(t) - (0.1 if t * sx > 0.5 else 0.0)
        p.append((nh.tube([(hx + t * 0.025, hy - 0.035, 0.024), (hx + t * 0.028, hy - 0.035 - 0.040 * L, 0.022),
                           (hx + t * 0.030, hy - 0.035 - 0.070 * L, 0.010)],
                          [0.0105, 0.0095, 0.0075], sides=8), TAG_SKIN))
    p.append((nh.tube([(hx - sx * 0.032, hy - 0.005, 0.022), (hx - sx * 0.052, hy - 0.030, 0.016),
                       (hx - sx * 0.058, hy - 0.050, 0.010)], [0.012, 0.010, 0.008], sides=8), TAG_SKIN))
    return p


def leg(sx):
    """Bent hind leg: a heavy thigh forward-down to the knee, the shin back to a raised heel,
    and a long flat grasping foot with a splayed, opposable big toe."""
    x = sx * 0.11
    hip = (x, 0.23, HIP_Z - 0.03)
    kn = (x * 1.25, 0.12, 0.32)
    an = (x * 1.30, 0.21, 0.075)
    p = [(nh.ellipsoid((x * 1.08, 0.19, 0.45), (0.074, 0.11, 0.135), subdivisions=3,
                       rotation=Matrix.Rotation(math.radians(-25), 4, "X")), TAG_FUR),     # thigh
         (nh.ellipsoid((x * 1.1, 0.25, 0.44), (0.062, 0.07, 0.11), subdivisions=3), TAG_FUR),  # hamstrings
         (nh.tube([(x * 0.5, 0.23, HIP_Z), hip, (x * 1.15, 0.17, 0.44), kn, (x * 1.28, 0.165, 0.20), an],
                  [0.05, 0.075, 0.068, 0.050, 0.046, 0.032], sides=16), TAG_FUR),
         (nh.ellipsoid((x * 1.28, 0.175, 0.22), (0.045, 0.05, 0.075), subdivisions=2,
                       rotation=Matrix.Rotation(math.radians(20), 4, "X")), TAG_FUR)]      # calf
    fx, fy = x * 1.32, 0.15
    p.append((nh.tube([an, (fx, fy + 0.06, 0.03)], [0.032, 0.034], sides=10), TAG_SKIN))   # heel
    p.append((nh.ellipsoid((fx, fy, 0.024), (0.040, 0.085, 0.022), subdivisions=3), TAG_SKIN))
    for i in range(4):
        t = i / 3.0
        p.append((nh.tube([(fx + sx * (0.004 + t * 0.026), fy - 0.07, 0.022),
                           (fx + sx * (0.006 + t * 0.030), fy - 0.10 + t * 0.012, 0.018),
                           (fx + sx * (0.008 + t * 0.032), fy - 0.125 + t * 0.022, 0.008)],
                          [0.011, 0.010, 0.008], sides=8), TAG_SKIN))
    p.append((nh.tube([(fx - sx * 0.026, fy - 0.025, 0.02), (fx - sx * 0.055, fy - 0.06, 0.016),
                       (fx - sx * 0.07, fy - 0.085, 0.010)], [0.015, 0.012, 0.009], sides=8), TAG_SKIN))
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
            q = (co - HEAD_C) / HEAD_S
            if q.length < 0.2 and q.y < -0.03:
                # paler, warmer lip/muzzle and eyelid skin; darker deep orbits (orangutan-like)
                skin = nh.lerp(skin, LIP, 0.55 * nh.smoothstep(-0.03, -0.06, q.z) * nh.smoothstep(-0.07, -0.10, q.y))
                for sx in (-1, 1):
                    r = math.hypot((q.x - sx * EYE_L[0]) / 0.02, (q.z - EYE_L[2]) / 0.024)
                    skin = nh.lerp(skin, SKIN_DARK, 0.6 * (1.0 - nh.smoothstep(0.6, 1.0, r)))
            c = nh.lerp(hair, skin, s)
            l[col] = (c[0], c[1], c[2], 1.0)


# ---------------------------------------------------------------- crisp details

def details(tree):
    out = []

    def snap(p):
        hit, normal, _i, _d = tree.find_nearest(Vector(p))
        return hit, normal

    for sx in (-1, 1):
        # dark eyeball sitting deep in the orbit; brown iris and black pupil facing forward
        c = h(sx * EYE_L[0], EYE_L[1] + 0.004, EYE_L[2])
        # almond eye: wider than tall, dark-brown sclera, amber iris, black pupil
        out.append((nh.ellipsoid(c, hr(0.0118, 0.008, 0.0078), subdivisions=3), EYE_WHITE))
        out.append((nh.ellipsoid(c + Vector((0, -0.0068 * HEAD_S, 0)), hr(0.0058, 0.0022, 0.0058), subdivisions=2), EYE))
        out.append((nh.ellipsoid(c + Vector((0, -0.0083 * HEAD_S, 0)), hr(0.0026, 0.0012, 0.0026), subdivisions=2), PUPIL))
        # heavy upper lid fold over the eye
        lid = [h(sx * (EYE_L[0] - 0.0105), EYE_L[1] + 0.001, EYE_L[2] + 0.001),
               h(sx * EYE_L[0], EYE_L[1] - 0.004, EYE_L[2] + 0.0065),
               h(sx * (EYE_L[0] + 0.0105), EYE_L[1] + 0.001, EYE_L[2] + 0.001)]
        out.append((nh.tube(lid, [0.0015, 0.0022, 0.0015], sides=6), SKIN_DARK))
        hit, n = snap(h(sx * 0.008, -0.15, -0.027))
        nos = nh.ellipsoid((0, 0, 0), (0.0055, 0.003, 0.0034), subdivisions=2)
        nh.transform(nos, Matrix.Rotation(math.radians(sx * 30), 4, "Y"))
        nh.transform(nos, Matrix.Translation(hit - n * 0.0005))
        out.append((nos, NOSTRIL))
    # mouth line: a long, nearly straight crease that runs from the front of the muzzle back
    # along its sides to corners under the cheekbones (long prognathic jaws, GSP 15000)
    line, radii = [], []
    path = [(-0.042, -0.098, -0.072), (-0.038, -0.125, -0.076), (-0.026, -0.150, -0.078), (0.0, -0.162, -0.079)]
    path = path + [(-px, py, pz) for px, py, pz in reversed(path[:-1])]
    for i, (px, py, pz) in enumerate(path):
        hit, n = snap(h(px, py, pz))
        line.append(hit - n * 0.001)
        radii.append(0.0018 if i in (0, len(path) - 1) else 0.0028)
    out.append((nh.tube(line, radii, sides=6), MOUTH))
    for sx in (-1, 1):
        hit, n = snap((sx * (0.11 * 1.32 - 0.07), 0.065, 0.02))
        out.append((nh.ellipsoid(hit + n * 0.002, (0.008, 0.008, 0.004), subdivisions=1), NAIL))
    return out


def build():
    body = nh.MeshBuilder()
    for bm, tag in body_parts():
        body.add(bm, tag)
    fused = body.fuse(voxel=VOXEL, smooth=5, smooth_factor=0.5, max_tris=MAX_TRIS)
    fused.normal_update()
    carve(fused)
    w = skin_weight(fused)
    for v in fused.verts:  # hair on the sides and back of the head: the bare skin is the face only
        q = (v.co - HEAD_C) / HEAD_S
        if q.length < 0.2 and w[v] > 0:
            w[v] *= nh.smoothstep(-0.015, -0.045, q.y + 0.25 * max(0.0, abs(q.x) - 0.03))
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
    if "--headshot" in sys.argv:  # face close-ups (front, side, quarter) for checking against photos
        import bpy
        nh.render_preview(bpy.data.objects[NAME], sys.argv[sys.argv.index("--headshot") + 1],
                          focus=(h(0, -0.04, -0.01), 0.19), views=((0, 4), (-90, 4), (-35, 8)))
