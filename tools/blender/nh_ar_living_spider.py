"""
Shared builder for the living spiders of the arachnids batch, set "living"
(theraphosa_blondi.py, latrodectus_mactans.py, portia_fimbriata.py, argyroneta_aquatica.py),
plus small helpers used by the other living arachnids (galeodes_arabs.py,
mastigoproctus_giganteus.py, leiurus_quinquestriatus.py).

A spider: cephalothorax (shape and eye pattern per family), chelicerae with fangs, pedipalps,
a pedicel, an abdomen (size, shape, height and pattern per species), and eight jointed legs
(hip on the cephalothorax rim -> raised knee -> ankle -> foot on the ground), with optional
hair fringes (thickened rings) and pale joint rings. Colour lives in the vertex colours.

Map walking: everything below the hip line swings as legs (mapLegs 4); build prints mapHip.
Faces -Y; pivot on the ground (Ground style) or at the body centre (ground=False, swimmers).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_dev_arthro as ar  # noqa: E402
from mathutils import Vector  # noqa: E402

LIGHT_DIR = Vector((-0.45, -0.55, 0.70)).normalized()

DEFAULTS = dict(
    base=0.10,                     # underside of the cephalothorax above the ground
    ceph=(0.11, 0.13, 0.06),       # cephalothorax half-sizes
    ceph_box=0.0,                  # 0 = oval, >0 squarer (jumping spiders)
    ceph_front_h=0.0,              # extra height at the front (eye region raised)
    abd=(0.14, 0.18, 0.12),        # abdomen half-sizes
    abd_lift=0.02,                 # abdomen centre above the cephalothorax centre
    abd_tilt=0.0,                  # >0: rear end raised (a round abdomen tipped up)
    leg_r=0.022, leg_taper=0.35,   # leg radius at the hip, tip radius fraction
    # per pair I..IV: hip position along the ceph (-1 front .. 1 back), foot reach (y),
    # foot splay (x), knee height above base
    legs=((-0.75, -0.55, 0.50, 0.22), (-0.25, -0.22, 0.62, 0.24),
          (0.25, 0.12, 0.60, 0.22), (0.75, 0.48, 0.52, 0.25)),
    palp_len=0.14, palp_r=0.016, palp_bulb=0.0,   # pedipalps (bulb: male palpal organ radius)
    palp_walk=False,               # tarantula-like: palps reach the ground like short legs
    cheli=(0.035, 0.05, 0.04),     # chelicera half-sizes
    cheli_forward=0.0,             # tarantula chelicerae project forward
    # colours (rgb or fn(co, n, u) where u = position in the abdomen, -1..1 per axis)
    ceph_col=(0.2, 0.15, 0.1), ceph_dark=None,
    abd_col=(0.2, 0.15, 0.1), abd_fn=None,
    leg_col=(0.2, 0.15, 0.1), leg_ring=None, leg_ring_w=0.12,   # pale ring at each joint
    leg_bands=None,                # (light, dark, bands per segment) for banded legs
    fringe=None,                   # (colour, radius factor) hair tufts on tibiae
    gloss=0.35, hairy=0.0,         # hairy > 0 adds a fuzzy brightness noise
    eye_col=(0.02, 0.02, 0.02), eye_shine=(0.55, 0.55, 0.6),
    eyes="eight",                  # "eight" (two rows), "jumping" (huge front pair), "tarantula" (tight tubercle)
    fang_col=(0.05, 0.04, 0.03),
)


def glossy(base, dark=None, gloss=0.35, hairy=0.0, seed=0.0):
    dark = dark or tuple(c * 0.4 for c in base)

    def color(co, n):
        c = nh.lerp(dark, base, nh.smoothstep(-0.5, 0.6, n.z))
        if hairy > 0:
            from mathutils import noise
            k = 1.0 + hairy * noise.noise(co * 90.0 + Vector((seed, 0, 0)))
            c = tuple(min(1.0, x * k) for x in c)
        h = max(0.0, n.dot(LIGHT_DIR)) ** 16
        return nh.lerp(c, (0.62, 0.60, 0.56), h * gloss)
    return color


def segment_leg(mb, pts, radii, color, knob_col=None, sides=6):
    """Tapering tubes through pts, with joint knobs."""
    pts = [Vector(p) for p in pts]
    for i in range(len(pts) - 1):
        mb.add(nh.tube([pts[i], pts[i + 1]], [radii[i], radii[i + 1]], sides=sides),
               color)
        if 0 < i and knob_col is not None:
            mb.add(nh.ellipsoid(pts[i], (radii[i] * 1.15,) * 3, 2), knob_col)


def spider_eye(mb, at, r, p, look=(0, -1, 0.4)):
    look = Vector(look).normalized()
    c = Vector(at)
    ec, es = p["eye_col"], p["eye_shine"]

    def col(co, n):
        k = (co - c).normalized().dot(LIGHT_DIR)
        return es if k > 0.93 else ec
    mb.add(nh.ellipsoid(c, (r, r, r), 2), col)


def build_spider(p, mb=None):
    mb = mb or nh.MeshBuilder()
    base = p["base"]
    cx, cy, cz = p["ceph"]
    ax, ay, az = p["abd"]
    cdark = p["ceph_dark"] or tuple(x * 0.4 for x in p["ceph_col"])
    ceph_c = Vector((0.0, -ay * 0.6 - cy * 0.25, base + cz))
    abd_c = Vector((0.0, ceph_c.y + cy * 0.95 + ay * 0.95, base + cz + p["abd_lift"]))
    gl = lambda c, d=None: glossy(c, d, p["gloss"], p["hairy"])  # noqa: E731

    # ---- cephalothorax
    box, fh = p["ceph_box"], p["ceph_front_h"]

    def ceph_def(n):
        k = 1.0 + box * (abs(n.x) ** 4 + abs(n.y) ** 4)
        if n.z < 0:
            k *= 0.7
        else:
            k *= 1.0 + fh * max(0.0, -n.y) * n.z
        return k
    mb.add(nh.uv_ellipsoid(ceph_c, (cx, cy, cz), 18, 10, deform=ceph_def), gl(p["ceph_col"], cdark))
    front = ceph_c + Vector((0, -cy * 0.92, 0))
    top = cz * (1.0 + fh * 0.6)

    # ---- eyes
    e = p["eyes"]
    if e == "jumping":
        # the box deform pushes the front face out: put the eyes on it
        front = ceph_c + Vector((0, -cy * (1.0 + box) * 0.97, 0))
        for s in (-1, 1):   # huge anterior median pair facing forward, small laterals
            spider_eye(mb, front + Vector((s * cx * 0.24, -cy * 0.02, cz * 0.30)), cx * 0.30, p, (0, -1, 0.1))
            spider_eye(mb, front + Vector((s * cx * 0.62, cy * 0.05, cz * 0.42)), cx * 0.13, p, (s, -1, 0.2))
            spider_eye(mb, ceph_c + Vector((s * cx * 0.78, -cy * 0.05, top * 0.85)), cx * 0.12, p, (s, 0, 0.6))
    elif e == "tarantula":
        t = ceph_c + Vector((0, -cy * 0.55, top * 0.98))
        mb.add(nh.uv_ellipsoid(t, (cx * 0.22, cy * 0.16, cz * 0.18), 8, 5), gl(p["ceph_col"], cdark))
        for s in (-1, 1):
            for dx, dy in ((0.06, -0.06), (0.14, -0.02), (0.06, 0.05), (0.15, 0.07)):
                spider_eye(mb, t + Vector((s * cx * dx, cy * dy, cz * 0.14)), cx * 0.045, p, (s * 0.3, -1, 1))
    else:
        for s in (-1, 1):
            for k, (dx, dz, r) in enumerate(((0.12, 0.55, 0.075), (0.30, 0.50, 0.065))):
                spider_eye(mb, front + Vector((s * cx * dx, cy * 0.06, cz * dz)), cx * r, p, (0, -1, 0.6))
                spider_eye(mb, front + Vector((s * cx * (dx + 0.06), cy * 0.20, cz * (dz + 0.25))), cx * r * 0.9, p,
                           (0, -0.5, 1))

    # ---- chelicerae and fangs
    hx, hy, hz = p["cheli"]
    for s in (-1, 1):
        ch = front + Vector((s * hx * 1.05, -hy * 0.35 - p["cheli_forward"], -cz * 0.25))
        mb.add(nh.uv_ellipsoid(ch, (hx, hy, hz), 10, 6), gl(p["ceph_col"], cdark))
        tip = ch + Vector((0, -hy * 0.6, -hz * 0.9))
        mb.add(nh.tube([tip, tip + Vector((-s * hx * 0.5, -hy * 0.2, -hz * 0.5))], [hx * 0.25, 0.0], sides=5),
               p["fang_col"])

    # ---- pedipalps
    pr, pl = p["palp_r"], p["palp_len"]
    for s in (-1, 1):
        root = front + Vector((s * cx * 0.45, cy * 0.05, -cz * 0.35))
        if p["palp_walk"]:
            pts = [root, root + Vector((s * pl * 0.35, -pl * 0.35, pl * 0.45)),
                   root + Vector((s * pl * 0.55, -pl * 0.85, pl * 0.15)), Vector((s * (cx * 0.45 + pl * 0.6), root.y - pl * 1.05, 0.0))]
        else:
            pts = [root, root + Vector((s * pl * 0.3, -pl * 0.35, pl * 0.35)),
                   root + Vector((s * pl * 0.3, -pl * 0.85, pl * 0.20)), root + Vector((s * pl * 0.2, -pl * 1.05, -pl * 0.05))]
        segment_leg(mb, pts, [pr, pr * 0.95, pr * 0.85, pr * 0.65], leg_color(p, pts[0], pts[-1]), None, 6)
        if p["palp_bulb"] > 0:
            mb.add(nh.ellipsoid(pts[-1], (p["palp_bulb"],) * 3, 2), gl(p["ceph_col"], cdark))

    # ---- pedicel and abdomen
    mb.add(nh.tube([ceph_c + Vector((0, cy * 0.8, 0)), abd_c - Vector((0, ay * 0.85, 0))], [cx * 0.22, cx * 0.22], sides=6),
           cdark)
    tilt = p["abd_tilt"]

    def abd_def(n):
        return 0.85 if n.z < 0 else 1.0
    abd = nh.uv_ellipsoid((0, 0, 0), (ax, ay, az), 18, 14, deform=abd_def)
    if tilt:
        from mathutils import Matrix
        nh.transform(abd, Matrix.Rotation(-tilt, 4, "X"))
    nh.transform(abd, __import__("mathutils").Matrix.Translation(abd_c))
    fn = p["abd_fn"]
    base_col = gl(p["abd_col"])

    def abd_color(co, n):
        u = Vector(((co.x - abd_c.x) / ax, (co.y - abd_c.y) / ay, (co.z - abd_c.z) / az))
        c = base_col(co, n)
        if fn is not None:
            c = fn(co, n, u, c)
        return c
    mb.add(abd, abd_color)

    # ---- legs
    r = p["leg_r"]
    tp = p["leg_taper"]
    for s in (-1, 1):
        for i, (hy_f, reach, splay, knee_h) in enumerate(p["legs"]):
            hip = Vector((s * cx * 0.85, ceph_c.y + hy_f * cy * 0.8, base + cz * 0.5))
            foot = Vector((s * splay, hip.y + reach, 0.0))
            knee = Vector((s * (cx + (splay - cx) * 0.40), hip.y + reach * 0.38, base + knee_h))
            ankle = Vector((s * (cx + (splay - cx) * 0.80), hip.y + reach * 0.80, base + knee_h * 0.35))
            pts = [hip, knee, ankle, foot]
            radii = [r, r * (0.92 + tp * 0.1), r * (0.55 + tp * 0.35), r * tp * 0.8]
            segment_leg(mb, pts, radii, leg_color(p, hip, foot),
                        p["leg_ring"] or tuple(x * 0.75 for x in p["leg_col"]), 6)
            if p["fringe"] is not None:
                fc, fk = p["fringe"]
                mid = knee.lerp(ankle, 0.45)
                d = (ankle - knee).normalized()
                L = (ankle - knee).length
                mb.add(nh.tube([mid - d * L * 0.25, mid, mid + d * L * 0.25], [r * 0.9, r * fk, r * 0.8], sides=7), fc)
    return mb, ceph_c, abd_c


def leg_color(p, a, b):
    bands = p["leg_bands"]
    lc = glossy(p["leg_col"], None, p["gloss"], p["hairy"], seed=3.0)
    if bands is None:
        return lc
    light, dark, nb = bands
    a, b = Vector(a), Vector(b)
    d = b - a
    L2 = max(d.length_squared, 1e-9)

    def color(co, n):
        t = max(0.0, min(1.0, (co - a).dot(d) / L2))
        f = (t * nb) % 1.0
        return light if f > 0.55 else dark
    return color


def finish(mb, name, hip_z, ground=True, roughness=0.5):
    obj = mb.to_object(name, roughness=roughness)
    vs = obj.data.vertices
    xs, ys, zs = [v.co.x for v in vs], [v.co.y for v in vs], [v.co.z for v in vs]
    zmin = min(zs)
    off = Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -zmin if ground else -(zmin + max(zs)) / 2))
    for v in vs:
        v.co += off
    top = max(zs) - zmin
    print(f"{name}: length {max(ys) - min(ys):.3f} height {top:.3f}, mapHip ~ {(hip_z - zmin) / top:.2f}")
    return obj


def run(params, name, grounded=True, **views):
    p = dict(DEFAULTS)
    p.update(params)

    def build():
        mb, ceph_c, _ = build_spider(p)
        return finish(mb, name, p["base"] + p["ceph"][2] * 0.5, grounded)
    nh.run(build, name, **(views or ar.GROUND_VIEWS))
