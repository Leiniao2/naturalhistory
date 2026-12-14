"""
Procedural Goliath birdeater (Theraphosa blondi), the largest tarantula, for map colonies.

A heavy, hairy, brown mygalomorph (adult female, the form usually seen): a low, almost round
cephalothorax (as wide as long) with a dark central fovea and the eyes bunched on a small
tubercle, big chelicerae pushed forward, leg-like pedipalps reaching the ground like a fifth
pair of legs, an egg-shaped abdomen ~1.35x the carapace length, and eight thick, hairy legs
(IV > I > II > III, ~2.5-3.1x the carapace length) built as smooth seven-segment limbs:
coxa and trochanter, a femur rising steeply to a high knee (patella) above the carapace,
tibia, a steeply descending metatarsus and a tarsus resting flat on the ground. Narrow pale
rings at the far end of each segment, long tan setae sticking out of legs and abdomen.

Body parts come from nh_ar_living_spider's helpers; the legs and palps are built here
(continuous tapered tubes through a Catmull-Rom curve, no joint balls).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/theraphosa_blondi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GoliathBirdeater.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_dev_arthro as ar  # noqa: E402
import nh_ar_living_spider as sp  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

BROWN = (0.40, 0.26, 0.16)
LEGBROWN = (0.42, 0.27, 0.16)
DARK = (0.17, 0.10, 0.06)
PALE = (0.74, 0.58, 0.42)
HAIR = (0.66, 0.50, 0.34)
CEPH = (0.46, 0.31, 0.19)

P = dict(sp.DEFAULTS)
P.update(
    base=0.095,
    ceph=(0.15, 0.16, 0.050),
    abd=(0.19, 0.225, 0.155), abd_lift=0.05,
    cheli=(0.048, 0.068, 0.046), cheli_forward=0.035,
    ceph_col=CEPH, ceph_dark=DARK,
    gloss=0.06, hairy=0.35,
    eyes="tarantula",
)

# leg segment fractions: coxa, trochanter, femur, patella, tibia, metatarsus, tarsus
SEG = (0.10, 0.06, 0.26, 0.13, 0.18, 0.16, 0.11)
# segment elevations (deg) up from horizontal; the femur angle (None) is solved so the tarsus
# lands on the ground
ELEV = (-12.0, 10.0, None, 4.0, -40.0, -78.0, -10.0)
# per pair I..IV: hip angle on the carapace rim (deg, 0 = side, - = front), leg azimuth
# (deg from straight forward), total length, radius
LEGS = ((-52, 28, 1.08, 0.037), (-20, 62, 0.99, 0.036),
        (12, 112, 0.93, 0.035), (42, 150, 1.12, 0.037))
# radius multipliers per segment (start, end)
RAD = ((1.15, 1.0), (0.95, 0.92), (1.05, 0.95), (0.98, 0.95), (0.98, 0.90), (0.85, 0.78), (0.80, 0.72))


def polyline(pts, fr=(0.0, 0.12, 0.5, 0.88)):
    """Straight segments between the joints, with rings near each joint (crisp, angular knees
    softened only by a short bevel); returns points and the segment parameter of each."""
    out, idx = [], []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        for t in fr:
            if i == 0 and t == 0.0:
                out.append(a.copy())
            elif t == 0.0:
                # bevel the joint: pull the joint ring slightly toward the bend's inside
                out.append(a.lerp((pts[i - 1].lerp(a, 0.9) + a.lerp(b, 0.1)) * 0.5, 0.6))
            else:
                out.append(a.lerp(b, t))
            idx.append(i + t)
    out.append(pts[-1])
    idx.append(len(pts) - 1)
    return out, idx


def limb_points(hip, az, length, seg, elev, ground=0.0):
    """Joint positions of a leg from hip outward along azimuth az, the tip on the ground: the
    segment whose elevation is None (the femur) is solved so the tarsus lands on the ground."""
    d = Vector((math.sin(math.radians(az)) * (1 if hip.x >= 0 else -1), -math.cos(math.radians(az)), 0.0))
    lens = [f * length for f in seg]
    mi = elev.index(None)
    rest = sum(lens[i] * math.sin(math.radians(elev[i])) for i in range(len(seg)) if i != mi)
    s = (ground - hip.z - rest) / lens[mi]
    ang = math.degrees(math.asin(max(-0.99, min(0.99, s))))
    pts = [hip.copy()]
    p = hip.copy()
    for i, L in enumerate(lens):
        a = math.radians(ang if i == mi else elev[i])
        p = p + d * (L * math.cos(a)) + Vector((0, 0, L * math.sin(a)))
        pts.append(p.copy())
    return pts


def limb(mb, pts, r, rad, rng, hairs=100, hair_len=0.05):
    """A smooth tube through the joints, segment colours with pale distal rings, plus setae."""
    J = [Vector(p) for p in pts]
    curve, idx = polyline(J)
    radii = []
    for t in idx:
        i = min(int(t), len(rad) - 1)
        f = t - i if int(t) < len(rad) else 1.0
        a, b = rad[i]
        k = a + (b - a) * f
        # slight constriction right at each joint
        jd = min(f, 1 - f)
        k *= 0.90 + 0.10 * min(1.0, jd * 6)
        radii.append(r * k)
    radii[-1] = r * 0.55
    curve.append(curve[-1] + (curve[-1] - curve[-2]).normalized() * r * 0.35)
    radii.append(r * 0.3)
    idx.append(idx[-1])

    def col(co, n):
        best, seg, f = 1e9, 0, 0.0
        for i in range(len(J) - 1):   # exact projection onto each segment
            a, b = J[i], J[i + 1]
            d = b - a
            t = max(0.0, min(1.0, (co - a).dot(d) / max(d.length_squared, 1e-9)))
            dd = (co - a.lerp(b, t)).length_squared
            if dd < best:
                best, seg, f = dd, i, t
        c = LEGBROWN
        if 2 <= seg <= 5 and f > 0.93:
            c = nh.lerp(LEGBROWN, PALE, 0.75)
        elif seg >= 6:
            c = tuple(x * 0.7 for x in LEGBROWN)   # dark tarsal pad
        elif seg in (2, 3) and n.z > 0.5 and 0.2 < f < 0.8:
            c = nh.lerp(LEGBROWN, (0.48, 0.30, 0.24), 0.6)   # pinkish dorsal femur/patella stripe
        sh = nh.smoothstep(-0.6, 0.6, n.z)
        c = nh.lerp(tuple(x * 0.55 for x in c), c, sh)
        from mathutils import noise
        k = 1.0 + 0.3 * noise.noise(co * 90.0)
        return tuple(min(1.0, x * k) for x in c)
    mb.add(nh.tube(curve, radii, sides=8), col)
    # setae: thin spikes leaning toward the tip
    n_c = len(curve)
    for _ in range(hairs):
        j = rng.randint(4, n_c - 3)
        c = curve[j]
        fwd = (curve[j + 1] - curve[j - 1]).normalized()
        side = fwd.cross(Vector((0, 0, 1)))
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        side.normalize()
        up = side.cross(fwd).normalized()
        a = rng.uniform(0, math.tau)
        out = side * math.cos(a) + up * math.sin(a)
        if out.z < -0.3:
            out.z = -out.z * 0.5
            out.normalize()
        base = c + out * radii[j] * 0.85
        tip = base + (out * 0.8 + fwd * 0.6).normalized() * hair_len * rng.uniform(0.6, 1.2)
        mb.add(nh.tube([base, tip], [radii[j] * 0.08, 0.0], sides=3, cap_start=False), HAIR)


def build():
    p = P
    rng = random.Random(7)
    mb = nh.MeshBuilder()
    base = p["base"]
    cx, cy, cz = p["ceph"]
    ax, ay, az = p["abd"]
    gl = lambda c, d=None: sp.glossy(c, d, p["gloss"], p["hairy"])  # noqa: E731
    ceph_c = Vector((0.0, -ay * 0.6 - cy * 0.25, base + cz))
    abd_c = Vector((0.0, ceph_c.y + cy * 0.95 + ay * 0.95, base + cz + p["abd_lift"]))

    # ---- cephalothorax: low dome, raised head region, dark fovea and radial grooves
    def ceph_def(n):
        k = 0.7 if n.z < 0 else 1.0 + 0.35 * max(0.0, -n.y) * n.z
        return k
    cbase = gl(CEPH, DARK)

    def ceph_col(co, n):
        c = cbase(co, n)
        d = Vector(((co.x - ceph_c.x) / cx, (co.y - ceph_c.y - cy * 0.12) / cy))
        if n.z > 0.5:
            if abs(d.y) < 0.07 and abs(d.x) < 0.22:
                return DARK   # transverse fovea
            ang = math.atan2(d.y, d.x)
            if 0.25 < d.length < 0.85 and abs(math.sin(ang * 4)) < 0.22:
                return tuple(x * 0.72 for x in c)   # radial grooves
        if n.z > 0 and (abs(d.x) > 0.9 or d.length > 0.93):
            return nh.lerp(c, PALE, 0.35)   # pale fringe of hairs round the rim
        return c
    mb.add(nh.uv_ellipsoid(ceph_c, (cx, cy, cz), 32, 16, deform=ceph_def), ceph_col)
    top = cz * 1.2
    t = ceph_c + Vector((0, -cy * 0.62, top * 0.92))
    mb.add(nh.uv_ellipsoid(t, (cx * 0.20, cy * 0.15, cz * 0.22), 10, 6), gl(CEPH, DARK))
    for s in (-1, 1):
        for dx, dy in ((0.05, -0.06), (0.12, -0.02), (0.05, 0.05), (0.13, 0.07)):
            sp.spider_eye(mb, t + Vector((s * cx * dx, cy * dy, cz * 0.16)), cx * 0.04, p, (s * 0.3, -1, 1))

    # ---- chelicerae (forward, hairy, with black fangs folded under)
    front = ceph_c + Vector((0, -cy * 0.92, 0))
    hx, hy, hz = p["cheli"]
    for s in (-1, 1):
        ch = front + Vector((s * hx * 1.05, -hy * 0.35 - p["cheli_forward"], -cz * 0.15))
        mb.add(nh.uv_ellipsoid(ch, (hx, hy, hz), 12, 8), gl(LEGBROWN, DARK))
        tip = ch + Vector((0, -hy * 0.75, -hz * 0.7))
        mb.add(nh.tube([tip, tip + Vector((-s * hx * 0.45, hy * 0.05, -hz * 0.55))], [hx * 0.22, 0.0], sides=6),
               p["fang_col"])
        for _ in range(8):   # setae on the chelicerae
            a = rng.uniform(-1.2, 1.2)
            o = Vector((s * math.sin(a), -0.4, math.cos(a))).normalized()
            b0 = ch + Vector((o.x * hx, o.y * hy, o.z * hz)) * 0.9
            mb.add(nh.tube([b0, b0 + (o + Vector((0, -0.6, 0))).normalized() * 0.03], [0.004, 0.0], sides=3,
                           cap_start=False), HAIR)

    # ---- pedipalps: short walking legs
    for s in (-1, 1):
        hip = front + Vector((s * cx * 0.42, cy * 0.12, -cz * 0.45))
        pts = limb_points(hip, 22, 0.56, (0.12, 0.08, 0.32, 0.16, 0.20, 0.12),
                          (-10.0, 12.0, None, 0.0, -55.0, -15.0))
        limb(mb, pts, 0.029, RAD[:6], rng, hairs=20, hair_len=0.035)

    # ---- pedicel and abdomen (egg-shaped, hairy, slightly paler rear-dorsal patch)
    mb.add(nh.tube([ceph_c + Vector((0, cy * 0.8, 0)), abd_c - Vector((0, ay * 0.85, 0))],
                   [cx * 0.22, cx * 0.22], sides=8), DARK)

    def abd_def(n):
        k = 0.85 if n.z < 0 else 1.0
        return k * (1.0 + 0.06 * max(0.0, n.y))   # a fuller rear
    abd = nh.uv_ellipsoid((0, 0, 0), (ax, ay, az), 22, 14, deform=abd_def)
    nh.transform(abd, Matrix.Translation(abd_c))
    abase = gl(BROWN, DARK)

    def abd_col(co, n):
        c = abase(co, n)
        u = Vector(((co.x - abd_c.x) / ax, (co.y - abd_c.y) / ay, (co.z - abd_c.z) / az))
        if n.z > 0.5 and u.y > -0.05 and abs(u.x) < 0.35:
            return nh.lerp(c, (0.42, 0.30, 0.20), 0.45)   # thin-haired urticating patch
        return c
    mb.add(abd, abd_col)
    for s in (-1, 1):   # spinnerets
        sb = abd_c + Vector((s * ax * 0.12, ay * 0.97, -az * 0.25))
        mb.add(nh.tube([sb, sb + Vector((s * 0.01, 0.05, 0.01))], [0.014, 0.008], sides=6), DARK)
    for _ in range(120):   # long setae on the abdomen
        th, ph = rng.uniform(0, math.tau), rng.uniform(-0.3, 1.4)
        o = Vector((math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph), math.sin(ph)))
        b0 = abd_c + Vector((o.x * ax, o.y * ay, o.z * az)) * 0.95
        tip = b0 + (o + Vector((0, 0.5, 0))).normalized() * rng.uniform(0.025, 0.05)
        mb.add(nh.tube([b0, tip], [0.0045, 0.0], sides=3, cap_start=False), HAIR)

    # ---- legs
    for s in (-1, 1):
        for hip_a, az_, L, r in LEGS:
            a = math.radians(hip_a)
            hip = ceph_c + Vector((s * cx * 0.82 * math.cos(a), cy * 0.82 * math.sin(a), -cz * 0.45))
            limb(mb, limb_points(hip, az_, L, SEG, ELEV), r, RAD, rng)

    return sp.finish(mb, "GoliathBirdeater", base + cz * 0.5, True)


if __name__ == "__main__":
    nh.run(build, "GoliathBirdeater", **ar.GROUND_VIEWS)
