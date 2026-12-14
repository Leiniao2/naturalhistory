"""
Procedural Electrotettix attenboroughi (Early Miocene Dominican amber, about 18-20 million years
old; a pygmy grasshopper, Tetrigidae) for map colonies (Ground style, mapLegs 3, Hop gait).

Proportions from the holotype description (Heads & Thomas 2014, ZooKeys 429: 87-100): 8.0 mm from
the fastigium to the pronotal tip; pronotum 6.55 mm (82 %), a long keeled roof from just over the
vertex to a blunt, slightly upturned point well past the abdomen; hind femur 5.5 mm and hind tibia
5.0 mm (the femur broad, laterally flattened, herringbone-sculptured, lying along the flank);
fore femur 1.75 mm; antennae filiform, about 1.25 mm; head hypognathous, tall and narrow, with
large globose eyes set high; small scale-like tegmina showing below the pronotum in the humeral
sinus (with vestigial hind wings, lost in its living relatives). Low, squat ground stance like a
living Tetrix. Mottled dark earthy brown. Faces -Y, pivot on the ground.

Output: Assets/Resources/Models/Species/Electrotettix.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402

BODY = (0.36, 0.26, 0.16)
PRON = (0.40, 0.30, 0.19)
DARK = (0.14, 0.10, 0.06)
PALE = (0.58, 0.49, 0.36)
LEG = (0.42, 0.32, 0.20)
TEG = (0.30, 0.21, 0.12)
EYE = (0.26, 0.15, 0.08)


def mottle(base, amt=0.65, pale=0.45, f=22.0):
    def fn(co, n):
        m = 0.5 + 0.5 * noise.noise(Vector((co.x * f, co.y * f, co.z * f)))
        p = 0.5 + 0.5 * noise.noise(Vector((co.x * 7 + 3.1, co.y * 7, co.z * 7)))
        c = nh.lerp(base, DARK, amt * nh.smoothstep(0.42, 0.68, m))
        c = nh.lerp(c, PALE, pale * nh.smoothstep(0.55, 0.75, p))
        return nh.lerp(c, (0.9, 0.85, 0.75), max(0.0, n.dot(k.LIGHT)) ** 10 * 0.3)
    return fn


def interp(keys, y):
    """Smooth piecewise interpolation of (y, value) keys."""
    if y <= keys[0][0]:
        return keys[0][1]
    for (y0, v0), (y1, v1) in zip(keys, keys[1:]):
        if y <= y1:
            t = (y - y0) / (y1 - y0)
            t = t * t * (3 - 2 * t)
            return v0 + (v1 - v0) * t
    return keys[-1][1]


def loft(rings, cap=True, strip_caps=None):
    """Join equal-length closed rings of Vectors into a shell. cap: fan-close both ends.
    strip_caps=n: close the ends as a strip (for crescent rings: outer 0..n-1, inner back)."""
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in r] for r in rings]
    m = len(rings[0])
    for a, b in zip(vr, vr[1:]):
        for i in range(m):
            j = (i + 1) % m
            bm.faces.new([a[i], a[j], b[j], b[i]])
    for r, rev in ((vr[0], True), (vr[-1], False)):
        if strip_caps:
            n = strip_caps
            for i in range(n - 1):
                f = [r[i], r[i + 1], r[m - 2 - i], r[m - 1 - i]]
                bm.faces.new(list(reversed(f)) if rev else f)
        elif cap:
            c = bm.verts.new(sum((v.co for v in r), Vector()) / m)
            for i in range(m):
                f = [r[i], r[(i + 1) % m], c]
                bm.faces.new(list(reversed(f)) if rev else f)
    return nh.outward(bm)


def pronotum():
    """The long keeled roof: arched cross-section with lateral lobes hanging over the thorax in
    front, a humeral sinus over the tegmen, then a narrowing process past the abdomen."""
    yf, yt = -0.430, 0.515
    top = [(-0.430, 0.258), (-0.37, 0.280), (-0.20, 0.292), (0.0, 0.284), (0.25, 0.262), (0.44, 0.232),
           (0.515, 0.238)]
    hw = [(-0.430, 0.050), (-0.375, 0.076), (-0.28, 0.097), (-0.13, 0.106), (0.0, 0.098), (0.15, 0.078),
          (0.30, 0.052), (0.42, 0.026), (0.515, 0.004)]
    dep = [(-0.430, 0.085), (-0.375, 0.110), (-0.22, 0.125), (-0.14, 0.112), (-0.08, 0.078), (0.05, 0.060),
           (0.25, 0.034), (0.45, 0.016), (0.515, 0.006)]
    nu, ny = 15, 44
    rings = []
    for iy in range(ny + 1):
        t = iy / ny
        y = yf + (yt - yf) * (t ** 0.9)
        h, w, d = interp(top, y), interp(hw, y), interp(dep, y)
        th = min(0.011, 0.45 * w, 0.45 * d)
        keel = 0.012 * (1.0 - max(0.0, (y - 0.2) / 0.32))
        outer, inner = [], []
        for i in range(nu):
            u = -1 + 2 * i / (nu - 1)
            a = u * math.pi / 2
            ridge = keel * max(0.0, 1 - abs(u) * 3.5) ** 2
            outer.append(Vector((w * math.sin(a), y, h - d * (1 - math.cos(a)) + ridge)))
            inner.append(Vector(((w - th) * math.sin(a), y, h - th - (d - th * 0.6) * (1 - math.cos(a)))))
        rings.append(outer + list(reversed(inner)))
    return loft(rings, strip_caps=nu)


def femur(s):
    """Hind femur: broad, flattened, tapering to the pulley-like knee; along the flank."""
    y0, y1 = -0.27, 0.40
    rings, n = [], 14
    pts = []
    for iy in range(21):
        t = iy / 20
        y = y0 + (y1 - y0) * t
        cx = s * (0.103 + 0.030 * t)
        cz = 0.100 + 0.035 * t
        rz = interp([(0.0, 0.012), (0.05, 0.040), (0.25, 0.060), (0.55, 0.045), (0.88, 0.022), (0.96, 0.021),
                     (1.0, 0.008)], t)
        rx = max(0.006, rz * 0.42) if t < 0.88 else rz * 0.8
        rings.append([Vector((cx + rx * math.cos(a), y, cz + rz * math.sin(a)))
                      for a in (i / n * math.tau for i in range(n))])
        pts.append((y, cz))
    return loft(rings), Vector((s * 0.133, y1 - 0.01, 0.135))


def herring(co, n):
    """Femur colour: the herringbone sculpture as faint chevrons, mottled."""
    c = mottle(LEG, 0.45)(co, n)
    zc = 0.100 + 0.035 * (co.y + 0.27) / 0.67
    ch = math.sin((co.y + abs(co.z - zc) * 1.6) * 90)
    return nh.lerp(c, DARK, 0.28 * max(0.0, ch) ** 3)


def build():
    mb = nh.MeshBuilder()
    # fused body: tall hypognathous head, thorax, ringed abdomen with ovipositor
    hz = 0.165
    parts = [
        (nh.ellipsoid((0, -0.475, hz), (0.060, 0.052, 0.088), 3), mottle(BODY)),          # head (tall)
        (nh.ellipsoid((0, -0.488, 0.088), (0.030, 0.026, 0.020), 2), mottle(BODY, 0.7)),              # mouthparts
        (nh.uv_ellipsoid((0, -0.33, 0.140), (0.068, 0.11, 0.068), 12, 8), BODY),           # thorax
    ] + k.abdomen(-0.24, 0.30, 0.070, 0.028, z=0.135, n=7, flat=0.9, cols=(BODY, DARK))
    for s in (-1, 1):   # frontal costa split into two ridge-like lobes
        parts.append((nh.tube([Vector((s * 0.004, -0.522, 0.215)), Vector((s * 0.013, -0.527, 0.16)),
                               Vector((s * 0.015, -0.518, 0.11))], [0.006, 0.008, 0.006], sides=6), BODY))
    k.segs(mb, parts, voxel=0.006, max_tris=3600)
    k.eyes(mb, 0.045, -0.482, 0.225, 0.028, col=EYE)
    for s in (-1, 1):
        k.antenna(mb, (s * 0.016, -0.527, 0.185), (s * 0.45, -1.0, 0.25), 0.165, 0.0062, DARK, curl=0.3, n=12)
        # ovipositor valves
        k.tube_col(mb, [(s * 0.008, 0.295, 0.145), (s * 0.008, 0.36, 0.175)], [0.010, 0.002], DARK, sides=5)
        k.tube_col(mb, [(s * 0.008, 0.295, 0.125), (s * 0.008, 0.355, 0.105)], [0.009, 0.002], DARK, sides=5)
        # scale-like tegmen in the humeral sinus, vestigial hind wing behind it
        mb.add(nh.ellipsoid((s * 0.082, -0.075, 0.188), (0.010, 0.058, 0.030), 2), mottle(TEG, 0.6, 0.1, 60))
        mb.add(nh.ellipsoid((s * 0.074, 0.005, 0.192), (0.006, 0.045, 0.012), 1), (0.45, 0.38, 0.28))
    mb.add(pronotum(), mottle(PRON, 0.6, 0.6))
    # fore and mid legs: short, the body sits low
    for s in (-1, 1):
        for cox, knee, foot, toe in (
                ((0.045, -0.40, 0.090), (0.085, -0.535, 0.105), (0.108, -0.575, 0.008), (0.112, -0.62, 0.0)),
                ((0.060, -0.30, 0.085), (0.135, -0.335, 0.125), (0.170, -0.22, 0.008), (0.180, -0.17, 0.0))):
            c, kn, f, to = (Vector((s * p[0], p[1], p[2])) for p in (cox, knee, foot, toe))
            k.tube_col(mb, [c, c.lerp(kn, 0.5) + Vector((0, 0, 0.008)), kn], [0.012, 0.014, 0.009], mottle(LEG), sides=7)
            mb.add(nh.ellipsoid(tuple(kn), (0.009,) * 3, 1), DARK)
            k.tube_col(mb, [kn, f], [0.008, 0.006], mottle(LEG), sides=6)
            k.tube_col(mb, [f, f.lerp(to, 0.5), to], [0.005, 0.005, 0.003], DARK, sides=4)
    # jumping hind legs: broad femur along the flank, tibia folded under it, tarsus back on the ground
    for s in (-1, 1):
        fem, knee = femur(s)
        mb.add(fem, herring)
        mb.add(nh.ellipsoid(tuple(knee - Vector((0, 0.006, 0))), (0.013, 0.018, 0.019), 2), k.shade(DARK, 0.4))
        mid = Vector((s * 0.150, 0.16, 0.050))
        tip = Vector((s * 0.150, -0.07, 0.016))
        mb.add(nh.tube([knee, mid, tip], [0.012, 0.010, 0.008], sides=6), mottle(LEG))
        for j in range(5):
            p = mid.lerp(tip, 0.1 + 0.18 * j) if j < 3 else knee.lerp(mid, 0.4 + 0.25 * (j - 3))
            k.tube_col(mb, [p, p + Vector((s * 0.010, 0.008, -0.006))], [0.004, 0.0], DARK, sides=3)
        toe = Vector((s * 0.158, 0.035, 0.0))
        k.tube_col(mb, [tip, tip.lerp(toe, 0.5) + Vector((0, 0, 0.002)), toe], [0.007, 0.006, 0.003], DARK, sides=4)
    obj = mb.to_object("Electrotettix", roughness=0.45)
    nh.ground_to_zero(obj)
    vs = obj.data.vertices
    print(f"Electrotettix: y {min(v.co.y for v in vs):.3f}..{max(v.co.y for v in vs):.3f}, "
          f"height {max(v.co.z for v in vs):.3f}, tris {sum(len(p.vertices) - 2 for p in obj.data.polygons)}")
    return obj


if __name__ == "__main__":
    nh.run(build, "Electrotettix", background=(0.36, 0.26, 0.10), views=((35, 30), (0, 80), (-90, 8)))
