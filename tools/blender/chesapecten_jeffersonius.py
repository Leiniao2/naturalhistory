"""
Procedural Chesapecten jeffersonius (early Pliocene, Yorktown Formation of Virginia and North
Carolina) for map colonies: a large extinct scallop, Virginia's state fossil and the first fossil
from North America ever illustrated (Lister, 1687).

Shape follows the dossier (tools/dossiers/animals/chesapecten_jeffersonius.md): a nearly round
disc a little broader than high (Say 1824: 134 mm high, 146 mm broad -> W/H 1.09), the umbo at the
top centre with straight dorsal margins (apical angle ~115 deg), two large, nearly equal
rectangular ears making a straight hinge about 0.6 of the width, 13 broad rounded radial ribs with
deep grooves that crenulate the margin, and two convex valves: the upper (left) valve more convex
than the lower (right) one it rests on. Valves slightly agape with the mantle fringe and its row
of small dark eyes showing. Colour is inferred (fossils are bleached): warm tan-brown upper valve
with paler ribs and concentric growth bands, paler lower valve. Faces -Y (the gape), pivot on the
ground.

Usage:
  blender --background --python tools/blender/chesapecten_jeffersonius.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ChesapectenJeffersonius.fbx
"""

import math
import sys
from pathlib import Path

import bmesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

UP_SHELL = (0.66, 0.44, 0.27)
UP_RIB = (0.86, 0.72, 0.54)
LO_SHELL = (0.84, 0.76, 0.64)
LO_RIB = (0.93, 0.88, 0.79)
INNER = (0.93, 0.90, 0.84)
MANTLE = (0.62, 0.47, 0.36)
TENT = (0.80, 0.70, 0.58)
EYE = (0.06, 0.08, 0.16)

HY = 0.50                 # umbo / hinge at +Y, ventral margin (the gape) toward -Y
H = 1.00                  # umbo to ventral margin
W = 1.09                  # anterior-posterior breadth
A, B = W / 2, H / 2       # the disc outline is an ellipse through the umbo
CY = HY - B
TH_M = math.radians(57.5)  # half the apical angle: straight dorsal margins up to the ears
NRIB = 13
SEG = 5                   # segments per rib
NR = 20                   # radial rows
THICK = 0.018
DOME_UP, DOME_LO = 0.135, 0.085
GAPE = math.radians(5.5)
EAR_X = 0.33              # half hinge length (hinge ~0.6 W)


def ray_len(th):
    """Distance from the umbo to the elliptical outline along angle th (0 = straight down)."""
    s, c = math.sin(th), math.cos(th)
    return (2 * c / B) / (s * s / (A * A) + c * c / (B * B))


def rib_phase(th, upper):
    p = (th + TH_M) / (2 * TH_M) * NRIB + (0.0 if upper else 0.5)
    return p - math.floor(p)


def rib_shape(ph):
    # broad, flat-topped rounded rib (~70% of the period) and a narrow deep groove
    d = abs(ph - 0.5) * 2.0          # 0 at the rib crest, 1 in the groove
    return 1.0 - nh.smoothstep(0.45, 1.0, d) ** 0.8


def dome(u, th, d):
    lat = math.cos(min(1.0, abs(th) / TH_M) * math.pi / 2) ** 0.6
    f = (u ** 0.6) * ((1.0 - u) + 0.04) ** 0.7 / 0.52   # peak a little before mid-disc
    return d * f * (0.12 + 0.88 * lat)


def valve(upper):
    """One closed valve: ribbed outer surface, inner surface, stitched along the margin."""
    bm = bmesh.new()
    d = DOME_UP if upper else DOME_LO
    sg = 1 if upper else -1
    na = NRIB * SEG
    outer, inner = [], []
    for i in range(NR + 1):
        u = i / NR
        ro, ri = [], []
        for j in range(na + 1):
            th = -TH_M + 2 * TH_M * j / na
            r = ray_len(th) * u
            x, y = math.sin(th) * r, HY - math.cos(th) * r
            rib = rib_shape(rib_phase(th, upper))
            amp = 0.048 * (u ** 0.85) * (1.0 if upper else 0.8) * (0.4 + 0.6 * math.cos(th / TH_M * 1.2))
            z = dome(u, th, d) + amp * (rib - 0.5) + 0.5 * amp
            zi = max(0.0, z - THICK * min(1.0, u * 6))
            # margin closes the valve: outer and inner meet
            if i == NR:
                zi = z = 0.5 * amp * rib
            ro.append(bm.verts.new((x, y, sg * z)))
            ri.append(bm.verts.new((x, y, sg * zi)))
        outer.append(ro)
        inner.append(ri)
    for i in range(NR):
        for j in range(na):
            fo = [outer[i][j], outer[i][j + 1], outer[i + 1][j + 1], outer[i + 1][j]]
            fi = [inner[i][j], inner[i + 1][j], inner[i + 1][j + 1], inner[i][j + 1]]
            for f in (fo, fi):
                f = f if upper else list(reversed(f))
                if len({v.co.to_tuple(6) for v in f}) >= 3:
                    try:
                        bm.faces.new(f)
                    except ValueError:
                        pass
    # dorsal margins (j = 0 and j = na): close the gap between outer and inner
    for j, flip in ((0, False), (na, True)):
        for i in range(NR):
            f = [outer[i][j], outer[i + 1][j], inner[i + 1][j], inner[i][j]]
            if flip != (not upper):
                f.reverse()
            try:
                bm.faces.new(f)
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def ear(side, upper):
    """A thin, slightly arched ear between the dorsal margin and the straight hinge."""
    bm = bmesh.new()
    sg = 1 if upper else -1
    n_s, n_t = 8, 4
    top, bot = [], []
    for i in range(n_s + 1):
        s = i / n_s
        rt, rb = [], []
        for k in range(n_t + 1):
            t = k / n_t
            # bottom edge = dorsal margin line from umbo, top edge = hinge line
            x = side * EAR_X * s * (1.0 if s > 0 else 0.0)
            y_m = HY - abs(x) / math.tan(TH_M)
            y_h = HY + 0.012 - 0.01 * s * s
            # rounded outer corner: pull the far ventral corner in
            if s > 0.85 and t < 0.5:
                x *= 1.0 - 0.12 * (s - 0.85) / 0.15 * (1 - 2 * t)
            y = y_m + (y_h - y_m) * t
            dist = math.hypot(x, y - HY)
            z = (0.012 + 0.020 * s * (1 - t) * (1 - 0.5 * s) + 0.0035 * math.sin(dist * 95) * s
                 + 0.010 * math.sin(t * math.pi) * s) * (1.0 if upper else 0.8)
            rt.append(bm.verts.new((x, y, sg * (z + 0.006))))
            rb.append(bm.verts.new((x, y, sg * max(0.0, z - 0.006))))
        top.append(rt)
        bot.append(rb)
    for i in range(n_s):
        for k in range(n_t):
            for g, rev in ((top, False), (bot, True)):
                f = [g[i][k], g[i + 1][k], g[i + 1][k + 1], g[i][k + 1]]
                if rev:
                    f.reverse()
                try:
                    bm.faces.new(f)
                except ValueError:
                    pass
    # rims: hinge (k = n_t), outer edge (i = n_s), margin side (k = 0)
    for i in range(n_s):
        for k in (0, n_t):
            f = [top[i][k], top[i + 1][k], bot[i + 1][k], bot[i][k]]
            try:
                bm.faces.new(f)
            except ValueError:
                pass
    for k in range(n_t):
        f = [top[n_s][k], top[n_s][k + 1], bot[n_s][k + 1], bot[n_s][k]]
        try:
            bm.faces.new(f)
        except ValueError:
            pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def shell_col(upper):
    base, rib_c = (UP_SHELL, UP_RIB) if upper else (LO_SHELL, LO_RIB)

    def fn(co, n):
        rel = Vector((co.x, co.y - HY))
        th = math.atan2(co.x, HY - co.y)
        rib = rib_shape(rib_phase(max(-TH_M, min(TH_M, th)), upper))
        c = nh.lerp(base, rib_c, 0.25 + 0.6 * nh.smoothstep(0.3, 0.9, rib))
        c = nh.lerp(c, (0.40, 0.25, 0.15) if upper else (0.66, 0.56, 0.46), 0.6 * (1.0 - nh.smoothstep(0.0, 0.3, rib)))
        dist = rel.length
        c = nh.lerp(c, base, 0.35 * nh.smoothstep(0.55, 1.0, 0.5 + 0.5 * math.sin(dist * 38)))   # growth bands
        c = nh.lerp(c, (0.45, 0.28, 0.17) if upper else (0.70, 0.60, 0.50),
                    0.25 * max(0.0, noise.noise(co * 5)))
        # inside of the valve (faces pointing into the gape) is porcelain white
        if (n.z < -0.3 and upper) or (n.z > 0.3 and not upper):
            c = INNER
        return c
    return fn


def ear_col(upper):
    base, rib_c = (UP_SHELL, UP_RIB) if upper else (LO_SHELL, LO_RIB)

    def fn(co, n):
        dist = math.hypot(co.x, co.y - HY)
        c = nh.lerp(base, rib_c, 0.25 + 0.35 * (0.5 + 0.5 * math.sin(dist * 95)))
        return nh.lerp(c, base, 0.3 * max(0.0, noise.noise(co * 7)))
    return fn


def tilt(bm, ang):
    nh.transform(bm, Matrix.Translation(Vector((0, HY, 0))) @ Matrix.Rotation(ang, 4, "X") @
                 Matrix.Translation(Vector((0, -HY, 0))))
    return bm


def mantle(mb):
    """Mantle fringe in the gape: a ribbon set just inside the margin, short tentacles and a row
    of small dark eyes along the ventral and lateral edge."""
    bm = bmesh.new()
    n = 70
    lo, hi = [], []
    for j in range(n + 1):
        th = -TH_M * 0.97 + 2 * TH_M * 0.97 * j / n
        r = ray_len(th) * 0.955
        x, y = math.sin(th) * r, HY - math.cos(th) * r
        gap = (HY - y) * math.tan(GAPE)
        lo.append(bm.verts.new((x, y, 0.004)))
        hi.append(bm.verts.new((x, y, max(0.006, gap * 0.82))))
    for j in range(n):
        bm.faces.new([lo[j], lo[j + 1], hi[j + 1], hi[j]])
    mb.add(bm, MANTLE)
    for j in range(31):
        th = -TH_M * 0.9 + 2 * TH_M * 0.9 * j / 30
        r = ray_len(th) * 0.975
        x, y = math.sin(th) * r, HY - math.cos(th) * r
        gap = (HY - y) * math.tan(GAPE)
        if gap < 0.02:
            continue
        if j % 2 == 0:
            mb.add(nh.ellipsoid((x, y, gap * 0.55), (0.0065, 0.0065, 0.0065), subdivisions=1), EYE)
        # tentacle tufts between eyes
        th2 = th + TH_M / 30
        r2 = ray_len(th2) * 0.985
        x2, y2 = math.sin(th2) * r2, HY - math.cos(th2) * r2
        mb.add(nh.ellipsoid((x2, y2, gap * 0.3), (0.006, 0.010, 0.006), subdivisions=1), TENT)


def build():
    mb = nh.MeshBuilder()
    mb.add(valve(False), shell_col(False))
    for side in (-1, 1):
        mb.add(ear(side, False), ear_col(False))
    up = valve(True)
    tilt(up, -GAPE)
    mb.add(up, shell_col(True))
    for side in (-1, 1):
        e = ear(side, True)
        tilt(e, -GAPE * 0.3)
        mb.add(e, ear_col(True))
    mantle(mb)
    obj = mb.to_object("ChesapectenJeffersonius", roughness=0.55)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "ChesapectenJeffersonius", ground=(0.74, 0.70, 0.56), views=((35, 35), (-90, 8), (0, 70)))
