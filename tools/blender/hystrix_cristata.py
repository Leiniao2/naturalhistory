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

FUR = (0.075, 0.060, 0.050)       # near-black coarse hair
FUR_BROWN = (0.17, 0.12, 0.085)   # dark brown flecks
FACE = (0.11, 0.09, 0.08)
COLLAR = (0.78, 0.76, 0.70)       # pale half-collar on the throat
SKIN = (0.10, 0.08, 0.075)        # bare feet, nose
CLAW = (0.16, 0.14, 0.12)
EAR = (0.16, 0.12, 0.11)
Q_BLACK = (0.035, 0.03, 0.03)
Q_WHITE = (0.80, 0.76, 0.66)   # creamy, not paper-white (linear)
Q_ROOT = (0.32, 0.27, 0.22)       # pale brownish root of each quill
CREST_BASE = (0.30, 0.27, 0.24)

HEAD = Vector((0.0, -0.385, 0.20))
HIP_Z = 0.13       # everything below this swings as legs in game; quills stay above it
QUILL_MIN_Z = HIP_Z + 0.03
TOES = []


# ---------------------------------------------------------------- body

def collar_mask(co):
    """A pale band across the throat that rises up the sides of the neck (not over the top)."""
    d = co.y - (-0.29)
    band = nh.smoothstep(0.045, 0.02, abs(d + 0.012 * noise.noise(co * 40.0)))
    return band * nh.smoothstep(0.24, 0.17, co.z) * nh.smoothstep(0.04, 0.08, co.z)


def fur(co, n):
    c = nh.lerp(FUR, FUR_BROWN, 0.55 * nh.smoothstep(0.05, 0.55, noise.noise(co * 60.0)))
    if (co - HEAD).y < 0.02:
        c = nh.lerp(c, FACE, 0.6)
    if co.z < 0.04:
        c = nh.lerp(c, SKIN, nh.smoothstep(0.04, 0.015, co.z))
    m = collar_mask(co)
    return nh.lerp(c, COLLAR, m) if m > 0 else c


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
        nh.tube([(0, -0.24, 0.19), (0, -0.31, 0.195), h + Vector((0, 0.03, 0))], [0.11, 0.10, 0.085], sides=18),
        nh.uv_ellipsoid(h, (0.082, 0.095, 0.08), 22, 14),                    # rounded skull
        # blunt, deep, square muzzle
        nh.tube([h + Vector((0, -0.04, -0.01)), h + Vector((0, -0.09, -0.025)), h + Vector((0, -0.125, -0.035))],
                [0.062, 0.052, 0.04], sides=16, scale_xy=(1.05, 1.1)),
        nh.uv_ellipsoid(h + Vector((0, -0.06, -0.06)), (0.04, 0.05, 0.025), 12, 8),   # chin
    ]
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid(h + Vector((sx * 0.045, -0.01, -0.02)), (0.05, 0.06, 0.05), 14, 10))  # cheeks
        # front legs: short, thick, plantigrade
        parts.append(nh.tube([(sx * 0.085, -0.20, 0.15), (sx * 0.095, -0.215, 0.08), (sx * 0.095, -0.225, 0.025),
                              (sx * 0.095, -0.235, 0.012)], [0.055, 0.04, 0.028, 0.022], sides=12))
        parts.append(nh.uv_ellipsoid((sx * 0.095, -0.25, 0.012), (0.026, 0.035, 0.013), 10, 6))   # fore paw
        # hind legs: heavy haunch, short shank, broad flat foot
        parts.append(nh.uv_ellipsoid((sx * 0.11, 0.17, 0.16), (0.07, 0.10, 0.09), 18, 12))
        parts.append(nh.tube([(sx * 0.12, 0.17, 0.12), (sx * 0.125, 0.18, 0.06), (sx * 0.125, 0.19, 0.015)],
                             [0.048, 0.034, 0.024], sides=12))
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
        return Q_BLACK if u % 1.0 < 0.62 else Q_WHITE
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
    """Long banded quills over back, flanks and rump, raised into a fan."""
    out = []
    ny, na = 26, 18
    for iy in range(ny):
        for ia in range(na):
            y = -0.16 + (0.37 + 0.16) * (iy + rng.random()) / ny
            th = math.radians(-105 + 210 * (ia + rng.random()) / na)   # 0 = straight up
            o = Vector((0, y, 0.20))
            ray = Vector((math.sin(th), 0, math.cos(th)))
            hit, n, _i, _d = tree.ray_cast(o, ray)
            if hit is None or hit.z < QUILL_MIN_Z + 0.02:
                continue
            # rear/back position 0..1, dorsal-ness 0..1
            fy = (y + 0.16) / 0.53
            dors = math.cos(th)
            # length: longest mid back, shorter at shoulders, flanks and far rump
            L = 0.10 + 0.24 * nh.smoothstep(0.0, 0.35, fy) * (1.0 - 0.55 * nh.smoothstep(0.7, 1.0, fy))
            L *= 0.45 + 0.55 * max(0.0, dors) ** 0.7
            L *= 0.8 + 0.4 * rng.random()
            back = 0.55 + 0.25 * (1.0 - fy)
            d = (n * 1.0 + Vector((0, back, 0.35)) + Vector((rng.uniform(-0.12, 0.12), 0, rng.uniform(-0.1, 0.1)))).normalized()
            # keep flank quills above the hip line
            tip_z = hit.z + d.z * L
            if tip_z < QUILL_MIN_Z:
                d = (d + Vector((0, 0, (QUILL_MIN_Z - tip_z) / L + 0.1))).normalized()
            r = 0.0045 + 0.004 * nh.smoothstep(0.6, 1.0, fy) * (1.0 - L / 0.4)   # rump spines thicker
            bm, tip = spike(hit - n * 0.01, d, L + 0.01, r, droop=0.08 + 0.06 * rng.random())
            bands = rng.choice((2, 3, 3, 4))
            out.append((bm, banded(hit, tip, bands, white_tip=0.10 + 0.08 * rng.random())))
    return out


def crest(tree, rng):
    """Long white-tipped bristles standing up and back from the crown to the shoulders."""
    out = []
    for k in range(170):
        y = -0.44 + 0.32 * rng.random() ** 0.9
        x = rng.uniform(-0.06, 0.06)
        hit, n, _i, _d = tree.ray_cast(Vector((x, y, 0.18)), Vector((x * 2.0, 0, 1)).normalized())
        if hit is None:
            continue
        fy = (y + 0.44) / 0.32
        L = (0.16 + 0.14 * math.sin(math.pi * min(1.0, 0.25 + fy * 0.85))) * (0.8 + 0.4 * rng.random())
        d = (Vector((x * 3.0, 0.45 + 0.3 * fy, 1.0)) + n * 0.3).normalized()
        bm, tip = spike(hit - n * 0.006, d, L, 0.0042, droop=0.15, sides=3, segs=3, taper=0.5)
        root, axis = hit, tip - hit
        ll = axis.length_squared

        def col(co, _n, root=root, axis=axis, ll=ll):
            t = max(0.0, min(1.0, (Vector(co) - root).dot(axis) / ll))
            return nh.lerp(CREST_BASE, Q_WHITE, nh.smoothstep(0.2, 0.5, t))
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
    p, n = snap(h + Vector((0, -0.14, -0.03)))
    out.append((nh.uv_ellipsoid(p - n * 0.004, (0.032, 0.014, 0.024), 12, 8), SKIN))
    for sx in (1, -1):
        out.append((nh.uv_ellipsoid(p + Vector((sx * 0.012, -0.008, 0.002)), (0.007, 0.004, 0.006), 8, 4),
                    (0.0, 0.0, 0.0)))
    for sx in (1, -1):
        # small eyes
        p, n = snap(h + Vector((sx * 0.06, -0.05, 0.02)))
        nh.eye(mb, p, n, 0.011, FACE, iris=(0.08, 0.05, 0.03))
        # small round ears, low and far back
        p, n = snap(h + Vector((sx * 0.07, 0.04, 0.03)))
        ear = nh.uv_ellipsoid((0, 0, 0), (0.02, 0.018, 0.006), 12, 6)
        out.append((oriented(ear, Vector((sx * 0.7, -0.4, 0.4)).normalized(), p + n * 0.004), EAR))
        # a few coarse whiskers
        for k in range(5):
            u = k / 4.0
            p, n = snap(h + Vector((sx * 0.05, -0.11 + 0.02 * u, -0.03 - 0.015 * u)))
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
    spines = quills(tree, rng) + crest(tree, rng)
    rattle = tail_rattle(rng)
    mb.add(fused, color=fur)
    for bm, col in extra:
        mb.add(bm, col)
    for bm, col in spines:
        mb.add(bm, col, alpha=nh.HORN_ALPHA)
    for i, (bm, col) in enumerate(rattle):
        mb.add(bm, col, alpha=1.0 if i == 0 else nh.HORN_ALPHA)
    obj = mb.to_object("HystrixCristata", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "HystrixCristata", ground=(0.45, 0.40, 0.30), views=((35, 20), (-90, 5), (150, 35)))
