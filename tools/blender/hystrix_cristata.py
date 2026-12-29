"""
Procedural crested porcupine (Hystrix cristata) for map colonies.

A large, heavy Old World porcupine standing low on short legs: one seamless fused
body (a deep, rounded barrel rising to a high rump, a short thick neck, a blunt,
rounded dark head with a deep square muzzle, small eyes and small round ears),
coated in coarse, near-black bristly hair with a pale half-collar across the throat
and the sides of the neck. The silhouette is carried by real geometry on top:
  * the QUILLS: a few hundred long, thin, tapered spines over the back, flanks and
    rump, raised into the big fan of a porcupine on guard, the longest (about 30 cm)
    along the middle of the back, shorter and thicker toward the rump and flanks;
    each banded black and white along its length with a white tip;
  * the CREST: long, thin, white-tipped bristles standing up and back from the
    crown of the head down the neck to the shoulders;
  * the short tail hidden in the quills, ending in a bunch of open, hollow white
    rattle quills.
Quills, crest and rattle are vertex-colour-marked as horn (nh.HORN_ALPHA): keratin,
so the shader's fur coat skips them and gives them a glossy highlight. They all sit
above the hip line (HIP_Z), so the walk shader swings only the legs.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hystrix_cristata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HystrixCristata.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

FUR = (0.085, 0.068, 0.056)       # near-black coarse hair
FUR_BROWN = (0.20, 0.15, 0.11)   # dark brown flecks
FACE = (0.14, 0.105, 0.085)   # dark brown, bristly face
COLLAR = (0.78, 0.76, 0.70)       # pale half-collar on the throat
SKIN = (0.10, 0.08, 0.075)        # bare feet, nose
CLAW = (0.16, 0.14, 0.12)
NOSE = (0.15, 0.105, 0.095)       # brownish, slightly pink rhinarium
EAR = (0.16, 0.12, 0.11)
Q_BLACK = (0.035, 0.03, 0.03)
Q_WHITE = (0.80, 0.76, 0.66)   # creamy, not paper-white (linear)
Q_ROOT = (0.32, 0.27, 0.22)       # pale brownish root of each quill
CREST_BASE = (0.30, 0.27, 0.24)

HEAD = Vector((0.0, -0.385, 0.175))   # carried low, below the line of the back
HIP_Z = 0.13       # everything below this swings as legs in game; quills stay above it
QUILL_MIN_Z = HIP_Z + 0.03
TOES = []


# ---------------------------------------------------------------- body

def collar_mask(co):
    """A pale band across the throat that rises up the sides of the neck (not over the top)."""
    d = co.y - (-0.29)
    band = nh.smoothstep(0.024, 0.012, abs(d + 0.008 * noise.noise(co * 40.0)))
    return band * nh.smoothstep(0.24, 0.17, co.z) * nh.smoothstep(0.04, 0.08, co.z)


def fur(co, n):
    c = nh.lerp(FUR, FUR_BROWN, 0.55 * nh.smoothstep(0.05, 0.55, noise.noise(co * 60.0)))
    if (co - HEAD).y < 0.02:
        c = nh.lerp(c, FACE, 0.6)
    if co.z < 0.04:
        c = nh.lerp(c, SKIN, nh.smoothstep(0.04, 0.015, co.z))
    q = quill_coat_mask(co)
    if q > 0:   # the quill coat: black with white dashes streaked back along the quills
        s = noise.noise(Vector((co.x * 150.0, co.y * 12.0, co.z * 150.0)))
        s2 = noise.noise(Vector((co.x * 260.0 + 3.1, co.y * 22.0, co.z * 260.0)))
        w = nh.smoothstep(0.15, 0.35, 0.6 * s + 0.4 * s2 + 0.25 * nh.smoothstep(0.0, 0.35, co.y))
        c = nh.lerp(c, nh.lerp(Q_BLACK, Q_WHITE, w * 0.45), q)
    m = collar_mask(co)
    return nh.lerp(c, COLLAR, m) if m > 0 else c


def quill_coat_mask(co):
    return nh.smoothstep(-0.27, -0.17, co.y) * nh.smoothstep(0.15, 0.23, co.z)


def fur_displace(co, n):
    if co.z < 0.03 or (co - HEAD).y < -0.06:
        return 0.0
    streak = noise.noise(Vector((co.x * 110.0, co.y * 25.0, co.z * 110.0)))
    return 0.003 * noise.noise(co * 60.0) + 0.002 * streak


def body_parts():
    h = HEAD
    parts = [
        nh.uv_ellipsoid((0, -0.20, 0.19), (0.135, 0.15, 0.13), 24, 16),       # chest / shoulders
        nh.uv_ellipsoid((0, -0.02, 0.215), (0.17, 0.22, 0.16), 28, 18),       # deep barrel
        nh.uv_ellipsoid((0, 0.17, 0.215), (0.175, 0.17, 0.165), 26, 18),      # high, rounded rump
        # the quill coat: the mass of laid-back quills makes a high, rounded mound
        nh.uv_ellipsoid((0, -0.17, 0.235), (0.15, 0.13, 0.13), 22, 14),
        nh.uv_ellipsoid((0, 0.0, 0.265), (0.19, 0.25, 0.165), 28, 18),
        nh.uv_ellipsoid((0, 0.19, 0.275), (0.195, 0.19, 0.17), 28, 18),
        nh.tube([(0, -0.24, 0.19), (0, -0.31, 0.195), h + Vector((0, 0.03, 0))], [0.11, 0.10, 0.085], sides=18),
        nh.uv_ellipsoid(h, (0.079, 0.095, 0.078), 24, 16),                    # rounded skull
        # blunt, deep muzzle with a domed (Roman) nose bridge
        nh.tube([h + Vector((0, -0.04, -0.008)), h + Vector((0, -0.09, -0.026)), h + Vector((0, -0.126, -0.045)),
                 h + Vector((0, -0.14, -0.054))],
                [0.062, 0.052, 0.039, 0.026], sides=18, scale_xy=(0.86, 1.15)),
        nh.uv_ellipsoid(h + Vector((0, -0.08, 0.0)), (0.045, 0.062, 0.044), 16, 10),   # Roman-nose dome
        nh.uv_ellipsoid(h + Vector((0, -0.06, -0.06)), (0.04, 0.05, 0.025), 12, 8),   # chin
    ]
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid(h + Vector((sx * 0.04, -0.02, -0.025)), (0.042, 0.06, 0.045), 14, 10))  # cheeks
        # front legs: short, thick, plantigrade
        parts.append(nh.tube([(sx * 0.085, -0.20, 0.15), (sx * 0.095, -0.215, 0.08), (sx * 0.095, -0.225, 0.025),
                              (sx * 0.095, -0.235, 0.012)], [0.062, 0.048, 0.034, 0.026], sides=12))
        parts.append(nh.uv_ellipsoid((sx * 0.095, -0.25, 0.012), (0.026, 0.035, 0.013), 10, 6))   # fore paw
        # hind legs: heavy haunch, short shank, broad flat foot
        parts.append(nh.uv_ellipsoid((sx * 0.11, 0.17, 0.16), (0.07, 0.10, 0.09), 18, 12))
        parts.append(nh.tube([(sx * 0.12, 0.17, 0.12), (sx * 0.125, 0.18, 0.06), (sx * 0.125, 0.19, 0.015)],
                             [0.055, 0.042, 0.028], sides=12))
        parts.append(nh.tube([(sx * 0.125, 0.21, 0.011), (sx * 0.126, 0.16, 0.011), (sx * 0.127, 0.12, 0.011)],
                             [0.022, 0.028, 0.03], sides=10, scale_xy=(1.0, 0.55)))
        for a in (-0.55, -0.18, 0.18, 0.55):
            d = Vector((math.sin(a) + sx * 0.1, -math.cos(a), 0)).normalized()
            TOES.append((Vector((sx * 0.095, -0.275, 0.007)), d, 0.018))
        for a in (-0.5, -0.25, 0.0, 0.25, 0.5):
            d = Vector((math.sin(a), -math.cos(a), 0)).normalized()
            TOES.append((Vector((sx * 0.127, 0.115, 0.007)), d, 0.022))
    return parts


# ---------------------------------------------------------------- quills

def banded(root, tip, bands, white_tip=0.22, root_len=0.12):
    """Colour fn along a quill: pale root, alternating black/white bands, long white tip."""
    root, axis = Vector(root), Vector(tip) - Vector(root)
    ll = max(axis.length_squared, 1e-9)

    def fn(co, _n):
        t = max(0.0, min(1.0, (Vector(co) - root).dot(axis) / ll))
        if t < root_len:
            return Q_ROOT
        if t > 1.0 - white_tip:
            return Q_WHITE
        u = (t - root_len) / (1.0 - white_tip - root_len) * bands
        return Q_BLACK if u % 1.0 < 0.56 else Q_WHITE
    return fn


def spike(root, d, length, r, droop=0.0, sides=4, segs=3, taper=0.85):
    """A thin, tapered, slightly drooping spike from root along d."""
    root, d = Vector(root), Vector(d).normalized()
    pts, rs = [], []
    for k in range(segs + 1):
        t = k / segs
        p = root + d * (length * t) + Vector((0, 0, -droop * length * t * t))
        pts.append(p)
        rs.append(r * (1.0 - taper * t) if k < segs else 0.0)
    return nh.tube(pts, rs, sides=sides, cap_start=False), pts[-1]


def quills(tree, rng):
    """Banded quills over shoulders, back, flanks and rump, lying swept back over the body
    as on a relaxed animal (photos: Commons qtl1, by_Line1): the dorsal profile rises from the
    neck to its highest point over the hips, the flanks are clothed in shorter, flatter black
    spines nearly down to the belly, and the longest white-banded quills fan out behind."""
    out = []
    y0, y1 = -0.27, 0.37
    ny, na = 28, 17
    for iy in range(ny):
        for ia in range(na):
            y = y0 + (y1 - y0) * (iy + rng.random()) / ny
            fy = (y - y0) / (y1 - y0)
            span = 95 + 25 * nh.smoothstep(0.1, 0.5, fy)            # flanks covered lower behind the shoulder
            th = math.radians(-span + 2 * span * (ia + rng.random()) / na)   # 0 = straight up
            o = Vector((0, y, 0.20))
            ray = Vector((math.sin(th), 0, math.cos(th)))
            hit, n, _i, _d = tree.ray_cast(o, ray)
            if hit is None or hit.z < QUILL_MIN_Z - 0.01:
                continue
            dors = max(0.0, math.cos(th))
            # length: short on shoulders and low flanks, longest over the hips and rump
            L = 0.07 + 0.25 * nh.smoothstep(0.05, 0.6, fy) * (1.0 - 0.3 * nh.smoothstep(0.8, 1.0, fy))
            L *= 0.35 + 0.65 * dors ** 0.8
            L *= 0.8 + 0.4 * rng.random()
            # direction: mostly backward along the body; more erect (fanned) over the rump
            lift = 0.30 + 0.2 * dors + 0.55 * nh.smoothstep(0.55, 1.0, fy) * dors
            d = (n * lift + Vector((0, 1.0, 0.05)) +
                 Vector((rng.uniform(-0.12, 0.12), 0, rng.uniform(-0.08, 0.08)))).normalized()
            tip_z = hit.z + d.z * L
            if tip_z < QUILL_MIN_Z:
                d = (d + Vector((0, 0, (QUILL_MIN_Z - tip_z) / L + 0.05))).normalized()
            thin = dors < 0.35   # low flank spines: thin, all dark
            r = 0.0042 + 0.004 * nh.smoothstep(0.6, 1.0, fy) * (1.0 - L / 0.4)
            bm, tip = spike(hit - n * 0.008, d, L + 0.008, r * (0.8 if thin else 1.0),
                            droop=0.06 + 0.06 * rng.random(), sides=3 if thin else 4, segs=2)
            if thin:
                col = banded(hit, tip, 1, white_tip=0.06, root_len=0.1)
            else:
                col = banded(hit, tip, rng.choice((2, 3, 3, 4)), white_tip=0.08 + 0.10 * fy * rng.random())
            out.append((bm, col))
    return out


def flat_quills(tree, rng):
    """An under-layer of short quills pressed flat along the coat, so the whole mound reads
    as black-and-white streaked quills rather than smooth hide (3 triangles each)."""
    out = []
    for k in range(700):
        y = -0.25 + 0.60 * rng.random()
        th = math.radians(rng.uniform(-112, 112))
        hit, n, _i, _d = tree.ray_cast(Vector((0, y, 0.20)), Vector((math.sin(th), 0, math.cos(th))))
        if hit is None or hit.z < QUILL_MIN_Z:
            continue
        back = Vector((0, 1.0, -0.15))
        d = (back - n * back.dot(n)).normalized() + n * 0.18
        d.normalize()
        L = rng.uniform(0.06, 0.12) * (1.0 + 0.5 * nh.smoothstep(-0.1, 0.3, y))
        tip = hit + d * L
        bm = nh.tube([hit - n * 0.004, tip], [0.0055, 0.0], sides=3, cap_start=False)
        root, axis, ll = hit, tip - hit, (tip - hit).length_squared
        wt = rng.random() < 0.75

        def col(co, _n, root=root, axis=axis, ll=ll, wt=wt):
            t = max(0.0, min(1.0, (Vector(co) - root).dot(axis) / ll))
            return nh.lerp(Q_BLACK, Q_WHITE, t) if wt else Q_BLACK
        out.append((bm, col))
    return out


def crest(tree, rng):
    """The mane: long, thin, flexible grey-white bristles from the crown down the nape to the
    shoulders, swept back and drooping over the front quills."""
    out = []
    for k in range(150):
        y = -0.44 + 0.30 * rng.random() ** 0.8
        x = rng.uniform(-0.065, 0.065)
        hit, n, _i, _d = tree.ray_cast(Vector((x, y, 0.18)), Vector((x * 2.0, 0, 1)).normalized())
        if hit is None:
            continue
        fy = (y + 0.44) / 0.30
        L = (0.12 + 0.20 * nh.smoothstep(0.0, 0.7, fy)) * (0.8 + 0.4 * rng.random())
        d = (Vector((x * 3.0, 1.0, 0.55 + 0.2 * rng.random())) + n * 0.25).normalized()
        bm, tip = spike(hit - n * 0.006, d, L, 0.0034, droop=0.30 + 0.15 * rng.random(), sides=3, segs=3, taper=0.6)
        root, axis = hit, tip - hit
        ll = axis.length_squared

        def col(co, _n, root=root, axis=axis, ll=ll):
            t = max(0.0, min(1.0, (Vector(co) - root).dot(axis) / ll))
            return nh.lerp(CREST_BASE, Q_WHITE, nh.smoothstep(0.15, 0.45, t))
        out.append((bm, col))
    return out


def tail_rattle(rng):
    """Short tail inside the quills ending in open, hollow white rattle quills."""
    out = []
    base = Vector((0, 0.36, 0.24))
    tail = nh.tube([Vector((0, 0.30, 0.25)), base, base + Vector((0, 0.04, -0.01))], [0.035, 0.03, 0.02], sides=10)
    out.append((tail, FUR))
    for k in range(26):
        a = rng.uniform(0, math.tau)
        sp = rng.uniform(0.25, 0.8)
        d = Vector((math.cos(a) * sp, 1.0, 0.3 + math.sin(a) * sp * 0.8)).normalized()
        L = rng.uniform(0.05, 0.08)
        root = base + Vector((0, 0.02, 0)) + d * 0.005
        stalk = nh.tube([root - d * 0.01, root + d * L * 0.35], [0.0018, 0.0018], sides=3)
        out.append((stalk, Q_BLACK))
        cup = nh.tube([root + d * L * 0.3, root + d * L * 0.6, root + d * L],
                      [0.006, 0.009, 0.0085], sides=7, cap_end=False)   # open, hollow end
        out.append((cup, Q_WHITE))
    return out


# ---------------------------------------------------------------- crisp details

def oriented(bm, normal, pos):
    nh.transform(bm, Vector((0, 0, 1)).rotation_difference(normal).to_matrix().to_4x4())
    nh.transform(bm, Matrix.Translation(pos))
    return bm


def details(tree, mb):
    out = []
    h = HEAD

    def snap(p):
        hit, n, _i, _d = tree.find_nearest(Vector(p))
        return hit, n

    # big, blunt dark nose pad
    p, n = snap(h + Vector((0, -0.16, -0.055)))
    out.append((nh.uv_ellipsoid(p - n * 0.007, (0.026, 0.010, 0.02), 14, 8), NOSE))
    for sx in (1, -1):   # comma-shaped nostrils on the front of the rhinarium
        out.append((nh.uv_ellipsoid(p + Vector((sx * 0.011, -0.003, 0.001)), (0.0045, 0.003, 0.007), 8, 4),
                    (0.02, 0.015, 0.015)))
    # split upper lip under the nose
    p2, n2 = snap(h + Vector((0, -0.145, -0.085)))
    out.append((nh.tube([p2 + Vector((0, 0.002, 0.018)), p2 + Vector((0, -0.002, 0.0))], [0.0025, 0.002], sides=4),
                (0.03, 0.025, 0.022)))
    for sx in (1, -1):
        # small eyes
        p, n = snap(h + Vector((sx * 0.06, -0.035, 0.035)))
        nh.eye(mb, p, n, 0.012, FACE, iris=(0.08, 0.05, 0.03))
        # small round ears, low and far back
        p, n = snap(h + Vector((sx * 0.07, 0.045, 0.04)))
        ear = nh.uv_ellipsoid((0, 0, 0), (0.017, 0.015, 0.006), 14, 8)   # small, rounded, half in the fur
        out.append((oriented(ear, Vector((sx * 0.6, -0.55, 0.35)).normalized(), p - n * 0.002), EAR))
        # a few coarse whiskers
        for k in range(5):
            u = k / 4.0
            p, n = snap(h + Vector((sx * 0.045, -0.125 + 0.02 * u, -0.05 - 0.015 * u)))
            d = (n * 0.4 + Vector((sx * 0.9, 0.35, 0.1 - 0.25 * u))).normalized()
            out.append((nh.tube([p - n * 0.002, p + d * 0.06, p + d * 0.11 + Vector((0, 0, -0.012))],
                                [0.0015, 0.001, 0.0], sides=3), (0.55, 0.52, 0.48)))
    for base, d, L in TOES:
        tip = base + d * L
        out.append((nh.tube([base - d * 0.004, tip], [0.0065, 0.0055], sides=6), SKIN))
        out.append((nh.tube([tip, tip + d * 0.01 + Vector((0, 0, -0.004))], [0.004, 0.0], sides=5), CLAW))
    return out


def build():
    TOES.clear()
    rng = random.Random(7)
    body = nh.MeshBuilder()
    for p in body_parts():
        body.add(p, FUR)
    fused = body.fuse(voxel=0.014, smooth=5, smooth_factor=0.5, max_tris=7000)
    fused.normal_update()
    for v in fused.verts:
        v.co += v.normal * fur_displace(v.co, v.normal)
    fused.normal_update()
    tree = BVHTree.FromBMesh(fused)

    mb = nh.MeshBuilder()
    extra = details(tree, mb)
    spines = flat_quills(tree, rng) + quills(tree, rng) + crest(tree, rng)
    rattle = tail_rattle(rng)
    mb.add(fused, color=fur)
    for bm, col in extra:
        mb.add(bm, col)
    for bm, col in spines:
        mb.add(bm, col, alpha=nh.HORN_ALPHA)
    for i, (bm, col) in enumerate(rattle):
        mb.add(bm, col, alpha=1.0 if i == 0 else nh.HORN_ALPHA)
    obj = mb.to_object("HystrixCristata", roughness=0.8)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "HystrixCristata", ground=(0.45, 0.40, 0.30), views=((35, 20), (-90, 5), (150, 35)))
