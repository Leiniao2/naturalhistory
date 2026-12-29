"""
Procedural giant beaver (Castoroides ohioensis, Pleistocene of North America)
for map colonies.

A beaver the size of a black bear, about 1.9-2.2 m long and 90-125 kg, one of the
largest rodents ever. It lived in lakes and swamps but probably did not fell
trees: its huge, ridged incisors (up to 15 cm) cropped tough water plants.
Built like a scaled-up modern beaver: a low, pear-shaped body highest over the
hips, no visible neck, a short, deep, blunt head with small eyes set high,
small round ears and big orange incisors showing in front of the split lip;
short legs mostly hidden in the fur, small clawed hands and very large,
webbed hind feet; a long tail, narrower than a modern beaver's paddle.
Dense dark-brown fur, a black nose pad, a dark scaly tail.

Custom geometry (not the shared quadruped's head/trunk, which gave a tapir
snout and a bear's stance): the body and head are one loft of egg-shaped
cross-sections from nose to rump, with the limbs, cheeks and chin fused onto
it; eyes, ears, incisors, claws and the tail are crisp parts. Helpers from
nh_neo_quad (shade, Surface, set_eye, bent_tube) are reused unchanged.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/castoroides_ohioensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CastoroidesOhioensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

NAME = "CastoroidesOhioensis"

COAT = (0.36, 0.22, 0.12)
DARK = (0.20, 0.12, 0.07)
PALE = (0.48, 0.34, 0.22)
NOSE = (0.09, 0.07, 0.06)
TAIL = (0.17, 0.15, 0.14)
INCISOR = (0.80, 0.40, 0.10)
INCISOR_TIP = (0.92, 0.62, 0.30)

# colour spec for q.shade (countershading: darker back, paler belly)
PAINT = q.Spec(name=NAME, coat=COAT, dark=DARK, pale=PALE, countershade=0.55)

# Body + head loft, nose (-Y) to rump: (y, centre z, half-width, half-height above, half-height below).
# Head+body 1.45 m; the back is highest (0.58 m) over the hips, the belly 0.10 m off the ground.
BODY = [
    (-0.735, 0.235, 0.020, 0.018, 0.018),
    (-0.725, 0.236, 0.048, 0.045, 0.048),
    (-0.700, 0.240, 0.068, 0.062, 0.066),
    (-0.650, 0.248, 0.085, 0.078, 0.080),
    (-0.580, 0.262, 0.105, 0.092, 0.092),
    (-0.500, 0.280, 0.128, 0.104, 0.100),
    (-0.440, 0.290, 0.142, 0.110, 0.110),
    (-0.380, 0.292, 0.140, 0.100, 0.120),
    (-0.310, 0.306, 0.172, 0.155, 0.150),
    (-0.240, 0.310, 0.205, 0.200, 0.172),
    (-0.120, 0.312, 0.242, 0.238, 0.198),
    (0.020, 0.314, 0.265, 0.248, 0.210),
    (0.180, 0.314, 0.275, 0.266, 0.212),
    (0.330, 0.304, 0.262, 0.262, 0.204),
    (0.460, 0.284, 0.225, 0.228, 0.186),
    (0.560, 0.258, 0.168, 0.178, 0.156),
    (0.640, 0.228, 0.100, 0.108, 0.100),
    (0.690, 0.212, 0.040, 0.044, 0.042),
    (0.700, 0.210, 0.010, 0.010, 0.010),
]

# Tail: (y, centre z, half-width, half-thickness); long, flattened, a narrow paddle.
TAIL_ST = [
    (0.58, 0.190, 0.060, 0.040),
    (0.70, 0.150, 0.072, 0.030),
    (0.84, 0.105, 0.090, 0.024),
    (0.98, 0.070, 0.092, 0.020),
    (1.10, 0.048, 0.070, 0.017),
    (1.20, 0.036, 0.048, 0.014),
    (1.255, 0.032, 0.020, 0.010),
    (1.265, 0.032, 0.004, 0.004),
]


def loft(stations, sides=28, lens=0.0):
    """Closed surface through egg-shaped rings: x = w cos a, z = zc + (ht if up else hb) sin a.
    lens > 0 sharpens the side edges a little (a tail's rounded but thin rim)."""
    bm = bmesh.new()
    rings = []
    for st in stations:
        y, zc, w, ht = st[:4]
        hb = st[4] if len(st) > 4 else ht
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            c, s = math.cos(a), math.sin(a)
            h = ht if s > 0 else hb
            if lens > 0:
                s = math.copysign(abs(s) ** (1.0 + lens), s)
            ring.append(bm.verts.new((w * c, y, zc + h * s)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def body_at(y):
    """Interpolated (zc, w, ht, hb) of the body loft at y."""
    for a, b in zip(BODY, BODY[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * t for i in range(1, 5))
    return BODY[-1][1:]


CLAWS = []


def front_leg(b, x, step):
    """Short forearm sloping down from under the chest to a small five-fingered hand."""
    top = Vector((x * 0.8, -0.22 + step, 0.20))
    wrist = Vector((x * 0.95, -0.29 + step, 0.045))
    b.add(nh.ellipsoid(tuple(top.lerp(wrist, 0.3)), (0.062, 0.07, 0.09)), COAT)
    b.add(nh.tube([tuple(top), tuple(wrist)], [0.06, 0.042], sides=12), COAT)
    hand = wrist + Vector((x * 0.04, -0.04, -0.02))
    b.add(nh.ellipsoid(tuple(hand), (0.045, 0.055, 0.022)), DARK)
    for a in (-0.8, -0.4, 0.0, 0.4, 0.8):
        d = Vector((math.sin(a) * 0.7 + x * 0.5, -math.cos(a), 0)).normalized()
        tip = hand + d * 0.055 + Vector((0, 0, -0.005))
        b.add(nh.tube([tuple(hand + d * 0.02), tuple(tip)], [0.012, 0.009], sides=6), DARK)
        CLAWS.append((tip, (d + Vector((0, 0, -0.6))).normalized(), 0.022))


def hind_leg(b, x, step):
    """Thigh inside the flank, a short shank and a huge plantigrade, webbed hind foot."""
    knee = Vector((x * 0.95, 0.20 + step, 0.20))
    ankle = Vector((x * 1.05, 0.33 + step, 0.05))
    b.add(nh.ellipsoid((x * 0.82, 0.28 + step, 0.24), (0.095, 0.15, 0.14)), COAT)   # haunch
    b.add(nh.tube([tuple(knee), tuple(ankle)], [0.07, 0.05], sides=12), COAT)
    heel = ankle + Vector((0, 0.02, -0.03))
    toes = heel + Vector((x * 0.12, -0.24, 0)).normalized() * 0.24
    mid = heel.lerp(toes, 0.5)
    d = (toes - heel).normalized()
    side = Vector((d.y, -d.x, 0))
    rot = Matrix((side, -d, Vector((0, 0, 1)))).transposed()
    b.add(nh.ellipsoid(tuple(mid + Vector((0, 0, 0.012))), (0.065, 0.125, 0.022), rotation=rot), DARK)   # webbed sole
    for k in range(5):
        a = (k - 2) * 0.22
        dd = (d * math.cos(a) + side * math.sin(a)).normalized()
        root = heel.lerp(toes, 0.55) + side * ((k - 2) * 0.018)
        tip = toes + side * ((k - 2) * 0.04) + dd * 0.02
        b.add(nh.tube([tuple(root + Vector((0, 0, 0.012))), tuple(tip + Vector((0, 0, 0.008)))], [0.016, 0.011], sides=6),
              DARK)
        CLAWS.append((tip, (dd + Vector((0, 0, -0.4))).normalized(), 0.022))


def build():
    CLAWS.clear()
    b = nh.MeshBuilder()
    b.add(loft(BODY, sides=32), COAT)
    # chin and lower jaw under the muzzle, puffy cheeks below and behind the eyes
    b.add(nh.ellipsoid((0, -0.60, 0.185), (0.06, 0.08, 0.042)), COAT)
    b.add(nh.ellipsoid((0, -0.47, 0.335), (0.125, 0.12, 0.08)), COAT)   # rounded crown above and behind the eyes (beaver: a domed, broad head)
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * 0.105, -0.50, 0.255), (0.075, 0.11, 0.08)), COAT)   # puffy cheeks: broad face from the front
        b.add(nh.ellipsoid((sx * 0.040, -0.690, 0.232), (0.040, 0.038, 0.036)), COAT)   # whisker pads
    # walking: left front and right hind forward
    front_leg(b, -0.17, -0.04)
    front_leg(b, 0.17, 0.04)
    hind_leg(b, -0.19, 0.03)
    hind_leg(b, 0.19, -0.04)
    fused = b.fuse(voxel=0.009, smooth=14, smooth_factor=0.6, max_tris=9000)
    fused.normal_update()
    for v in fused.verts:   # short, dense fur: a light uneven displacement
        if v.co.z < 0.03 or v.co.y < -0.70:
            continue
        a = 0.0025 * (0.6 + 0.4 * noise.noise(v.co * 9.0)) * max(0.0, noise.noise(Vector((v.co.x * 30, v.co.y * 30,
                                                                                         v.co.z * 8))))
        v.co += v.normal * a
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for lp in f.loops:
            c = lp[col]
            base = (c[0], c[1], c[2])
            nc = q.shade(PAINT, lp.vert.co, lp.vert.normal, base) if nh.luminance(base) > nh.luminance(DARK) + 0.01 \
                else base
            lp[col] = (nc[0], nc[1], nc[2], 1.0)
    surf = q.Surface(fused)
    belly, _n = surf.hit((0, 0.1, 0.25), (0, 0, -1))
    mb = nh.MeshBuilder()
    mb.add(fused)

    # eyes: small, high on the side of the head, about a third of the way back from the nose
    for sx in (-1, 1):
        p, n = surf.hit((0, -0.525, 0.315), (sx, -0.1, 0.3))
        q.set_eye(mb, p, n, 0.021, COAT, (0, -1, 0))
    # nose pad: broad, black, on the front-top of the blunt muzzle
    p, n = surf.hit((0, -0.66, 0.252), (0, -1, 0.45))
    rot = Matrix((Vector((1, 0, 0)), n.cross(Vector((1, 0, 0))).normalized(), n)).transposed()
    mb.add(nh.ellipsoid(tuple(p - n * 0.004), (0.028, 0.017, 0.005), subdivisions=3, rotation=rot), NOSE)
    # ears: small, round, dark, close to the head behind and above the eyes
    for sx in (-1, 1):
        p, n = surf.hit((0, -0.415, 0.31), (sx, 0.15, 0.45))
        side = Vector((sx, 0, 0))
        rot = Matrix((Vector((0, 1, 0)), Vector((0, 0, 1)), side)).transposed()
        mb.add(nh.ellipsoid(tuple(p + n * 0.006), (0.026, 0.028, 0.010), subdivisions=3, rotation=rot),
               tuple(c * 0.8 for c in DARK))
    # incisors: the two great upper ones curve down from under the nose, the lower pair behind them
    for sx in (-1, 1):
        root = Vector((sx * 0.0155, -0.705, 0.222))
        # (skulls, FLMNH C. leiseyorum jaw: the exposed incisors are long, broad, ridged chisels, ~1/4 skull
        # length showing, curving down and back; Castor's are short)
        tip = q.tube_tip(root, (0, -0.45, -1), 0.085, (0, 0.75, 0))
        mb.add(q.bent_tube(root, (0, -0.45, -1), 0.085, 0.0115, (0, 0.75, 0), tip_r=0.009, flat=1.5),
               nh.horn_gradient(root, tip, INCISOR, INCISOR_TIP), alpha=nh.IVORY_ALPHA)
        root = Vector((sx * 0.012, -0.672, 0.140))
        tip = q.tube_tip(root, (0, -0.65, 0.75), 0.06, (0, 0.5, 0))
        mb.add(q.bent_tube(root, (0, -0.65, 0.75), 0.06, 0.010, (0, 0.5, 0), tip_r=0.008, flat=1.4),
               nh.horn_gradient(root, tip, INCISOR, INCISOR_TIP), alpha=nh.IVORY_ALPHA)
    # whiskers: long, stiff, dark, fanning back and out from the puffy whisker pads (beaver photos)
    for sx in (-1, 1):
        for k in range(7):
            u = k / 6.0
            p, n = surf.hit((sx * 0.02, -0.69 + 0.02 * u, 0.245 - 0.03 * u), (sx, -0.3, 0.1 - 0.4 * u))
            d = (n * 0.35 + Vector((sx * 0.85, 0.35 + 0.15 * u, 0.15 - 0.35 * u))).normalized()
            mb.add(nh.tube([tuple(p - n * 0.003), tuple(p + d * 0.06), tuple(p + d * 0.115 + Vector((0, 0.01, -0.012)))],
                           [0.0022, 0.0014, 0.0], sides=4), (0.07, 0.06, 0.05))
    for tip, d, r in CLAWS:
        mb.add(nh.tube([tuple(tip - d * r * 0.2), tuple(tip + d * r * 0.7)], [r * 0.3, 0.0], sides=6), q.CLAW,
               alpha=nh.HORN_ALPHA)

    # tail: dark, scaly, long and flattened, resting on the ground behind
    def tail_col(co, n):
        k = nh.smoothstep(0.60, 0.72, co.y)
        c = nh.lerp(COAT, TAIL, k)
        dist = noise.voronoi(Vector((co.x * 70, co.y * 70, 0)), distance_metric="DISTANCE")[0]
        return nh.lerp(c, tuple(x * 0.7 for x in c), k * 0.35 * nh.smoothstep(0.0, 0.25, dist[0]))
    mb.add(loft(TAIL_ST, sides=24, lens=0.25), tail_col)

    obj = mb.to_object(NAME)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    print(f"{NAME}: belly at {belly.z:.3f}, height {top:.3f}, mapHip ~ {belly.z / top:.2f}")
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))
