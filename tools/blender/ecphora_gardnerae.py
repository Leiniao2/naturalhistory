"""
Procedural Ecphora gardnerae (Miocene-Pliocene of the US Atlantic coastal plain; Maryland's
state fossil shell) for map colonies: a predatory muricid sea snail.

A fist-sized shell (up to ~10 cm wide) that keeps its original russet colour: a short stepped
spire and a big ventricose body whorl girdled by four tall, thin, T-topped spiral ribs
(costae) that run round every whorl and flare into a frilled rim at the aperture; a wide
umbilicus and a short, open, twisted siphonal canal. Built here as a real logarithmic coil
(dextral) whose whorl section carries the four flanges, so the spire shows stepped shelves
from the side and a spiral from above. Shown crawling on its foot, shell tilted back over
the body, siphon raised forward. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/ecphora_gardnerae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EcphoraGardnerae.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

SHELL = (0.62, 0.30, 0.15)       # russet ground
SHELL_LIGHT = (0.78, 0.48, 0.28)
RIB = (0.58, 0.27, 0.13)
RIB_EDGE = (0.80, 0.56, 0.38)    # worn pale crest of the T-tops
INSIDE = (0.86, 0.70, 0.55)
FOOT = (0.72, 0.62, 0.50)
FOOT_DARK = (0.42, 0.34, 0.27)
SIPHON = (0.66, 0.52, 0.40)
EYE = (0.03, 0.03, 0.03)

TURNS = 3.3        # visible whorls
SPT = 30           # rings per turn
W = 2.1            # whorl expansion per turn (apical view: radii ~x2 per turn)
SPIRE = 1.60       # axial drop of the whorl centre per unit radius
R_END = 0.26       # coil radius at the aperture
KX, KZ = 0.80, 0.90  # section half-width / half-height as fractions of the coil radius
# four spiral flanges: (section angle in degrees from horizontal-out, height, cap)
FLANGES = ((74, 0.22, 0.05), (32, 0.23, 0.05), (-10, 0.22, 0.048), (-52, 0.19, 0.044))
BASE_ANGLES = (-170, -140, -112, -90, -78, 0, 50, 98, 118, 140, 160)


def section():
    """Section samples, counter-clockwise from the inner side: list of
    (out, up, kind) in units of the coil radius; kind 0 = whorl wall, 1 = flange, 2 = T-crest."""
    pts = []
    angs = sorted([(a, None) for a in BASE_ANGLES] + [(f[0], f) for f in FLANGES], key=lambda t: t[0])
    for a, fl in angs:
        if fl is None:
            r = math.radians(a)
            pts.append((KX * math.cos(r), KZ * math.sin(r), 0, 0.0))
            continue
        ac, h, cap = fl
        d = 7.0
        r0, r1 = math.radians(ac - d), math.radians(ac + d)
        c = math.radians(ac)
        cx, cz = KX * math.cos(c), KZ * math.sin(c)
        t = 0.024
        pts.append((KX * math.cos(r0), KZ * math.sin(r0), 0, 0.0))
        # stem, then the T-cap: crest overhangs both faces; flange stands out horizontally
        for o, u, k in ((0.55, -t, 1), (0.86, -t, 1), (0.93, -t - cap, 2), (1.0, -t - cap * 0.6, 2),
                        (1.0, t + cap * 0.6, 2), (0.93, t + cap, 2), (0.86, t, 1), (0.55, t, 1)):
            pts.append((cx, cz + u, k, o * h))
        pts.append((KX * math.cos(r1), KZ * math.sin(r1), 0, 0.0))
    return pts


def coil_frame(th):
    """Dextral coil round +Z (apex up): centre, outward radial unit at angle th (turns grow
    clockwise seen from the apex, and downward)."""
    R = R_END * W ** (th / math.tau - TURNS)
    out = Vector((math.cos(th), -math.sin(th), 0.0))
    return Vector((0, 0, -SPIRE * R)) + out * R, out, R


def shell(mb, M):
    sec = section()
    n = int(TURNS * SPT)
    bm = bmesh.new()
    cl = bm.loops.layers.color.new("Col")
    rings, cols = [], []
    apex = bm.verts.new(M @ coil_frame(0.0)[0])
    for i in range(1, n + 1):
        th = i / SPT * math.tau
        c, out, R = coil_frame(th)
        end = i / n
        flare = 1.0 + 0.8 * nh.smoothstep(0.90, 1.0, end)            # flanges widen at the lip
        frill = 1.0 + 0.10 * math.sin(th * 9.0) * nh.smoothstep(0.85, 1.0, end)
        grow = nh.smoothstep(0.0, 0.25, end)                          # protoconch is smooth
        ring, rc = [], []
        for x, z, kind, fo in sec:
            h = fo * flare * frill * grow
            p = c + out * (x * R + h * R) + Vector((0, 0, z * R))
            ring.append(bm.verts.new(M @ p))
            gl = 0.5 + 0.5 * math.sin(th * 26.0)
            nz = noise.noise(Vector((th * 3.0, z * 6.0, x * 6.0)))
            if kind == 2:
                col = nh.lerp(RIB, RIB_EDGE, 0.55)
            elif kind == 1:
                col = nh.lerp(SHELL, SHELL_LIGHT, 0.35)
            else:
                col = nh.lerp(SHELL, SHELL_LIGHT, 0.25 + 0.2 * nz)
                col = nh.lerp(col, RIB, 0.25 * gl)
            if x < 0 and z < -0.3:                 # umbilical wall, paler
                col = nh.lerp(col, SHELL_LIGHT, 0.4)
            rc.append(col)
        rings.append(ring)
        cols.append(rc)
    ns = len(sec)

    def face(vs, cs):
        try:
            f = bm.faces.new(vs)
        except ValueError:
            return
        for lp, c3 in zip(f.loops, cs):
            lp[cl] = (c3[0], c3[1], c3[2], 1.0)

    for k in range(ns):
        j = (k + 1) % ns
        face([apex, rings[0][k], rings[0][j]], [cols[0][k], cols[0][k], cols[0][j]])
    for i in range(n - 1):
        for k in range(ns):
            j = (k + 1) % ns
            face([rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]],
                 [cols[i][k], cols[i][j], cols[i + 1][j], cols[i + 1][k]])
    # thin lip: a second, slightly smaller ring inside the aperture, pale interior
    c, out, R = coil_frame(n / SPT * math.tau)
    tan = Vector((-math.sin(n / SPT * math.tau), -math.cos(n / SPT * math.tau), 0))
    inner = []
    for (x, z, kind, fo) in sec:
        p = c + out * (x * R * 0.86) + Vector((0, 0, z * R * 0.86)) - tan * 0.03
        inner.append(bm.verts.new(M @ p))
    for k in range(ns):
        j = (k + 1) % ns
        face([rings[-1][k], rings[-1][j], inner[j], inner[k]], [INSIDE] * 4)
    mb.add(bm, None)
    return M @ c, M.to_3x3() @ tan, M.to_3x3() @ out, R


def canal(mb, M):
    """Short open siphonal canal: a twisted, tapering trough down the coil axis below the
    aperture, its outer face carrying the ends of the lower ribs."""
    pts, radii = [], []
    c_end, out_end, R = coil_frame(TURNS * math.tau)
    th = TURNS * math.tau
    t_end = Vector((-math.sin(th), -math.cos(th), 0))
    top = Vector((0.0, 0.0, -SPIRE * R - KZ * R * 0.55)) + out_end * R * 0.30
    for i in range(6):
        t = i / 5
        # canal curves dorsally (away from the aperture face) toward its tip
        p = top + Vector((0, 0, -0.30 * t)) + out_end * (0.05 * t) - t_end * (0.10 * t * t)
        pts.append(M @ p)
        radii.append(0.085 * (1 - t) + 0.032 * t)
    mb.add(nh.tube(pts, radii, sides=12, cap_end=True), lambda co, n: nh.lerp(SHELL, SHELL_LIGHT, 0.3))
    return pts[-1]


def foot_col(co, n):
    return nh.lerp(FOOT, FOOT_DARK, 0.6 * max(0.0, noise.noise(co * 25.0)))


def build():
    mb = nh.MeshBuilder()
    tilt = math.radians(50)                       # apex leans back and up over the body
    A = Vector((0, math.sin(tilt), math.cos(tilt)))
    D = Vector((0, math.cos(tilt), -math.sin(tilt)))   # aperture faces the ground
    Rw = Vector((-1, 0, 0))
    th_end = TURNS * math.tau
    # local aperture frame: radial out (cos, -sin, 0), opening along the growth tangent
    r_loc = Vector((math.cos(th_end), -math.sin(th_end), 0))
    t_loc = Vector((-math.sin(th_end), -math.cos(th_end), 0))
    L = Matrix((r_loc, t_loc, (0, 0, 1))).transposed()       # columns: local frame
    Wm = Matrix((Rw, D, A)).transposed()
    rot = (Wm @ L.inverted()).to_4x4()
    ap, tan, out, R = shell(mb, rot)
    tip = canal(mb, rot)
    # sit the shell on the foot: lowest shell point just above the sole, aperture over the foot
    zmin = min(v.co.z for v in mb.bm.verts)
    shift = Vector((-ap.x, 0.05 - ap.y, 0.085 - zmin))
    for v in mb.bm.verts:
        v.co += shift
    ap, tip = ap + shift, tip + shift
    fx = 0.0
    foot = foot_col
    # dark soft body filling the aperture, foot below, head and tentacles in front
    mb.add(nh.ellipsoid(tuple(ap - tan * 0.05), (0.14, 0.14, 0.10), subdivisions=3), FOOT_DARK)
    # head-foot mass rising from the sole into the aperture (no daylight under the shell)
    zm = (ap.z + 0.06) * 0.5
    mb.add(nh.ellipsoid((ap.x * 0.5, ap.y - 0.04, zm), (0.15, 0.22, zm - 0.01), subdivisions=3), foot_col)
    mb.add(nh.ellipsoid((fx, -0.10, 0.05), (0.19, 0.38, 0.07), subdivisions=3), foot)
    hy = -0.44
    mb.add(nh.ellipsoid((fx, hy, 0.08), (0.09, 0.08, 0.055), subdivisions=2), foot)
    for sx in (-1, 1):
        b = Vector((fx + sx * 0.05, hy - 0.04, 0.10))
        t2 = b + Vector((sx * 0.07, -0.11, 0.03))
        mb.add(nh.tube([tuple(b), tuple(t2)], [0.013, 0.004], sides=6), FOOT)
        mb.add(nh.ellipsoid(tuple(b + Vector((sx * 0.016, -0.025, 0.012))), (0.010,) * 3, subdivisions=1), EYE)
    # siphon: a soft tube out of the canal, raised forward
    s0 = tip + Vector((0, 0.03, 0.0))
    sp = [s0, s0 + Vector((0, -0.08, 0.04)), s0 + Vector((0, -0.13, 0.11))]
    mb.add(nh.tube([tuple(p) for p in sp], [0.024, 0.022, 0.026], sides=10, cap_end=False), SIPHON)
    obj = mb.to_object("EcphoraGardnerae", roughness=0.5)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "EcphoraGardnerae", ground=(0.74, 0.70, 0.56), views=((35, 30), (-90, 8), (160, 30), (0, 85)))
