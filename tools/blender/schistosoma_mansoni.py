"""
Procedural blood fluke (Schistosoma mansoni) for map colonies (Drift style): a mated pair.

Schistosomes are the only flukes with separate sexes. The male, about 1 cm long and 1 mm thick,
is a whitish worm whose body behind the ventral sucker is rolled lengthwise into a near-closed
tube, the gynecophoral canal, its outside studded with little tubercles. In the canal he holds,
for life, the longer and much slimmer female (about 1/6 of his width), dark grey-black from the
digested blood (haemozoin) in her gut; her front end leaves the slit just behind his ventral
sucker and her rear end trails out behind. In front of the canal the male has a narrow, round
'neck' with a funnel-shaped oral sucker at the tip and a stalked cup, the ventral sucker, below.
The pair lies on its side, the male gently coiled towards his ventral slit, as in the SEM
pictures (CDC / Wikimedia "Schistosoma mansoni2.jpg").

Custom geometry (no shared builder): the male's canal section is a C-shaped rolled sheet
(outer arc, rounded lips, inner canal arc) swept along a curved centreline; the female is a tube.

Usage:
  blender --background --python tools/blender/schistosoma_mansoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BloodFluke.fbx
Pivot at the body centre, faces -Y.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

MALE = (0.88, 0.84, 0.77)
TUBERCLE = (0.98, 0.96, 0.92)
INSIDE = (0.74, 0.60, 0.55)
SUCKER_PIT = (0.45, 0.36, 0.32)
FEMALE = (0.17, 0.15, 0.15)
FEMALE_HEAD = (0.58, 0.48, 0.44)

LENGTH = 1.9            # male arc length, model units (head at -Y)
ARC = math.radians(80)  # total bend of the male's coil (lies on his side, coiled towards the slit)
RB = 0.098              # male body radius (width ~ 1/10 of length)
WALL = 0.42             # wall thickness as a fraction of the radius (canal radius = 0.58 R)
GAP = 0.50              # half-angle of the canal slit (radians)
T0 = 0.17               # where the rolled body starts (just behind the ventral sucker)


def smooth(a, b, x):
    return nh.smoothstep(a, b, x)


# ------------------------------------------------------------------ centreline and frame
def centre(t):
    """Male centreline: an arc of ARC radians in the ground plane (concave towards +X, where
    the slit faces), the head end lifted a little and hooked back up as in the SEM pictures."""
    rad = LENGTH / ARC
    a = (t - 0.5) * ARC
    x = rad * (1 - math.cos(a))             # centre of curvature on +X: the concave side
    y = rad * math.sin(a)
    z = 0.06 * (1 - smooth(0.0, 0.30, t)) ** 2
    return Vector((x - rad * (1 - math.cos(ARC / 2)) * 0.5, y, z))


def frame(t):
    e = 1e-3
    f = (centre(min(1.0, t + e)) - centre(max(0.0, t - e))).normalized()
    side = f.cross(Vector((0, 0, 1))).normalized()   # in-plane normal of the curve
    up = side.cross(f).normalized()
    # make `side` point to the concave (+X-ish) side, where the slit is
    if side.x < 0:
        side = -side
        up = side.cross(f).normalized()
    return f, side, up


# ------------------------------------------------------------------ male body (rolled sheet)
def radius(t):
    r = RB * (0.62 + 0.38 * smooth(T0, 0.34, t))
    r *= 1 - 0.30 * smooth(0.70, 0.94, t)
    if t > 0.90:
        u = (t - 0.90) / 0.10
        r *= math.sqrt(max(0.0, 1 - u * u))
    return r


def gap(t):
    return GAP * smooth(T0 + 0.01, 0.28, t) * (1 - smooth(0.90, 0.985, t))


def slit_dir(side, up):
    """Unit vectors (e0, e1) of the section plane: e0 points at the slit (towards the concave side,
    tipped up so the female shows in it from above), e1 is perpendicular."""
    tilt = math.radians(35)
    e0 = side * math.cos(tilt) + up * math.sin(tilt)
    e1 = up * math.cos(tilt) - side * math.sin(tilt)
    return e0, e1


N_OUT, N_LIP, N_IN = 26, 4, 10


def section(t):
    """Points of the C-shaped section at t, plus their kind ('out', 'lip', 'in')."""
    c = centre(t)
    _f, side, up = frame(t)
    e0, e1 = slit_dir(side, up)
    R = radius(t)
    Ri = R * (1 - WALL)
    g = gap(t)
    w = (R - Ri) * 0.5
    m = (R + Ri) * 0.5
    bulge = min(1.0, g * m / (1.3 * w + 1e-6))

    def at(phi, r):
        return c + (e0 * math.cos(phi) + e1 * math.sin(phi)) * r

    def lip(phi, sign):
        er = e0 * math.cos(phi) + e1 * math.sin(phi)
        et = -e0 * math.sin(phi) + e1 * math.cos(phi)
        pts = []
        for k in range(1, N_LIP + 1):
            a = math.pi * k / (N_LIP + 1)
            pts.append(c + er * (m + w * math.cos(a)) + et * (sign * bulge * w * math.sin(a)))
        return pts

    pts, kind = [], []
    for k in range(N_OUT):
        phi = g + (math.tau - 2 * g) * k / (N_OUT - 1)
        tub = noise.noise(Vector((t * 60, math.cos(phi) * 3.5, math.sin(phi) * 3.5)))
        bump = 1 + 0.035 * smooth(0.15, 0.5, tub) * smooth(T0 + 0.05, 0.3, t)
        pts.append(at(phi, R * bump))
        kind.append(("out", phi))
    for p in lip(math.tau - g, +1):
        pts.append(p)
        kind.append(("lip", 0))
    for k in range(N_IN):
        phi = (math.tau - g) - (math.tau - 2 * g) * k / (N_IN - 1)
        pts.append(at(phi, Ri))
        kind.append(("in", phi))
    for p in lip(g, -1):
        pts.append(p)
        kind.append(("lip", 0))
    return pts, kind


def male_body():
    bm = bmesh.new()
    col = bm.loops.layers.color.new("Col")
    rings = 92
    ts = [T0 + (1 - T0) * (i / rings) for i in range(rings)]
    vinfo = {}
    rows = []
    for t in ts:
        pts, kind = section(t)
        row = []
        for p, kd in zip(pts, kind):
            v = bm.verts.new(p)
            vinfo[v] = (t, kd)
            row.append(v)
        rows.append(row)
    tip = bm.verts.new(centre(1.0))
    vinfo[tip] = (1.0, ("out", math.pi))
    start = bm.verts.new(centre(T0))
    vinfo[start] = (T0, ("out", math.pi))
    n = len(rows[0])
    for a, b in zip(rows, rows[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([a[k], a[j], b[j], b[k]])
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new([rows[-1][k], rows[-1][j], tip])
        bm.faces.new([rows[0][j], rows[0][k], start])
    nh.outward(bm)
    for f in bm.faces:
        f.smooth = True
        for l in f.loops:
            t, (kd, phi) = vinfo[l.vert]
            if kd == "in":
                c = INSIDE
            elif kd == "lip":
                c = nh.lerp(MALE, INSIDE, 0.4)
            else:
                co = l.vert.co
                tub = noise.noise(co * 38.0 + Vector((3, 1, 7)))
                c = nh.lerp(MALE, TUBERCLE, smooth(0.20, 0.45, tub) * smooth(T0, 0.3, t))
                m = noise.noise(co * 6.0) * 0.05
                c = tuple(min(1.0, x * (1 + m)) for x in c)
            l[col] = (c[0], c[1], c[2], 1.0)
    return bm


# ------------------------------------------------------------------ male front: neck, suckers
def neck():
    table = [(0.0, 0.040), (0.012, 0.050), (0.035, 0.046), (0.06, 0.039), (0.10, 0.041),
             (0.14, 0.048), (0.17, 0.054), (0.20, 0.060)]
    pts, rad = [], []
    for i in range(21):
        t = 0.20 * i / 20
        r = table[-1][1]
        for (t0, r0), (t1, r1) in zip(table, table[1:]):
            if t <= t1:
                u = (t - t0) / (t1 - t0)
                r = r0 + (r1 - r0) * u * u * (3 - 2 * u)
                break
        pts.append(centre(t))
        rad.append(r)
    return nh.tube(pts, rad, sides=14, cap_start=True, cap_end=True)


def ring_cup(c, normal, r, depth):
    """A cup-shaped sucker opening along `normal`: a torus-like rim round a darker pit."""
    nrm = normal.normalized()
    a1 = nrm.orthogonal().normalized()
    a2 = nrm.cross(a1)
    pts = [c + (a1 * math.cos(k / 16 * math.tau) + a2 * math.sin(k / 16 * math.tau)) * r for k in range(17)]
    rim = nh.tube(pts, [r * 0.38] * len(pts), sides=7, cap_start=False, cap_end=False)
    pit = nh.uv_ellipsoid((0, 0, 0), (r * 0.82, r * 0.82, depth), segments=12, rings=6)
    # orient the pit's z along the normal
    from mathutils import Matrix
    rot = Matrix((a1, a2, nrm)).transposed().to_4x4()
    nh.transform(pit, rot)
    nh.transform(pit, Matrix.Translation(c - nrm * depth * 0.4))
    return rim, pit


def suckers(mb):
    # oral sucker: a funnel at the tip, opening forward and a little ventrally
    f, side, up = frame(0.0)
    e0, e1 = slit_dir(side, up)
    mouth = centre(0.0) - f * 0.004
    rim, pit = ring_cup(mouth, -f + e0 * 0.35, 0.036, 0.024)
    mb.add(rim, MALE)
    mb.add(pit, SUCKER_PIT)
    # ventral sucker: a stalked cup on the ventral (slit) side at t ~ 0.13
    t = 0.125
    f, side, up = frame(t)
    e0, e1 = slit_dir(side, up)
    base = centre(t)
    tip = base + e0 * 0.082 - f * 0.012
    stalk = nh.tube([base, base + e0 * 0.05, tip + e0 * 0.01], [0.030, 0.024, 0.030], sides=10)
    mb.add(stalk, MALE)
    rim, pit = ring_cup(tip + e0 * 0.006, e0 - f * 0.25, 0.040, 0.026)
    mb.add(rim, MALE)
    mb.add(pit, SUCKER_PIT)


# ------------------------------------------------------------------ the female
def catmull(ctrl, per=8):
    out = []
    P = [ctrl[0]] + ctrl + [ctrl[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            u = k / per
            u2, u3 = u * u, u * u * u
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * u3))
    out.append(ctrl[-1])
    return out


def female(mb):
    def canal(t, d):
        """A point in the male's canal at t, d = distance from the axis towards the slit."""
        _f, side, up = frame(t)
        e0, _e1 = slit_dir(side, up)
        return centre(t) + e0 * d

    ctrl = []
    # her front end: lies beside the male's neck, head lifted, reaching past his oral sucker
    f0, side0, up0 = frame(0.02)
    ctrl.append(centre(0.0) - f0 * 0.08 + side0 * 0.06 + up0 * 0.10)
    ctrl.append(centre(0.05) + side0 * 0.075 + up0 * 0.07)
    ctrl.append(centre(0.13) + side0 * 0.10 + up0 * 0.06)
    ctrl.append(canal(0.22, radius(0.22) * 1.05))       # entering the slit behind the sucker
    for t in (0.30, 0.42, 0.55, 0.68, 0.79):
        ctrl.append(canal(t, radius(t) * 0.40))
    ctrl.append(canal(0.88, radius(0.88) * 1.0))         # leaving the slit
    # her rear end trails out behind the male in a loose S
    fe, se, ue = frame(1.0)
    tail = centre(1.0)
    ctrl.append(tail + se * 0.13 + fe * 0.05)
    ctrl.append(tail + se * 0.10 + fe * 0.22 - ue * 0.02)
    ctrl.append(tail + se * 0.18 + fe * 0.38 - ue * 0.03)
    ctrl.append(tail + se * 0.30 + fe * 0.48 - ue * 0.03)
    pts = catmull(ctrl, per=7)
    n = len(pts)
    rad = []
    for i in range(n):
        u = i / (n - 1)
        r = 0.026 * (0.5 + 0.5 * smooth(0.0, 0.22, u)) * (1 - 0.55 * smooth(0.80, 1.0, u))
        rad.append(r)
    rad[0] = 0.008
    rad[-1] = 0.0
    head_end = pts[int(n * 0.12)]

    def paint(co, _n):
        # pale front (no blood-filled gut yet), dark grey-black behind
        d = (co - pts[0]).length
        return nh.lerp(FEMALE_HEAD, FEMALE, smooth(0.08, 0.30, d))
    mb.add(nh.tube(pts, rad, sides=10, cap_start=True, cap_end=True), paint)
    # her tiny oral and ventral suckers
    mb.add(nh.uv_ellipsoid(tuple(pts[0]), (0.011, 0.011, 0.011), segments=8, rings=5), FEMALE_HEAD)
    del head_end


def build():
    mb = nh.MeshBuilder()
    mb.add(male_body(), None)
    mb.add(neck(), lambda co, n: MALE)
    suckers(mb)
    female(mb)
    obj = mb.to_object("BloodFluke", roughness=0.45)
    # pivot at the body centre
    import bpy  # noqa: F401
    zs = [v.co.z for v in obj.data.vertices]
    mid = (min(zs) + max(zs)) * 0.5
    for v in obj.data.vertices:
        v.co.z -= mid
    return obj


if __name__ == "__main__":
    nh.run(build, "BloodFluke", background=(0.30, 0.08, 0.08),
           views=((35, 35), (0, 90), (180, 30)))
