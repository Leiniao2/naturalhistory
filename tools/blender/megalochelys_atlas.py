"""
Procedural Megalochelys atlas (Late Miocene to Pleistocene of India, Pakistan and
south-east Asia) for map colonies: the largest land tortoise known, with a shell
about 2-2.7 m long and a weight of perhaps a tonne or more.

A tall, domed tortoise carapace made of horny scutes (five vertebrals down the
middle, four costals each side and a ring of marginals over a slightly flared,
notched rim), each scute with concentric growth rings round a paler centre; a
flat plastron; massive elephantine pillar legs covered in heavy, overlapping
scales, the forelimbs held in front; a short thick tail; and a smallish head on a
thick, wrinkled neck that could be pulled back under the front of the shell.
Dark grey-brown shell, grey skin. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/megalochelys_atlas.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MegalochelysAtlas.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SHELL = (0.27, 0.24, 0.19)
SHELL_PALE = (0.44, 0.39, 0.29)
SEAM = (0.10, 0.09, 0.07)
SKIN = (0.40, 0.38, 0.34)
SKIN_DARK = (0.26, 0.25, 0.22)
PLASTRON = (0.55, 0.49, 0.36)
EYE = (0.06, 0.05, 0.03)
NAIL = (0.18, 0.16, 0.13)

SC = Vector((0, 0, 0.40))          # carapace centre (at the rim height)
RX, RY, RZ = 0.46, 0.62, 0.50

# scute centres as directions from SC (x, y, z on the unit dome)
def _dir(x, y, z):
    return Vector((x, y, z)).normalized()


CENTRES = [_dir(0, y, 1.0) for y in (-0.95, -0.45, 0.0, 0.45, 0.95)]                # vertebrals
CENTRES += [_dir(sx * 0.85, y, 0.75) for sx in (-1, 1) for y in (-0.75, -0.25, 0.25, 0.75)]   # costals
for k in range(24):
    a = k / 24 * math.tau
    CENTRES.append(_dir(math.cos(a), math.sin(a) * 1.0, 0.12))                         # marginals


def shell_dir(co):
    q = co - SC
    return Vector((q.x / RX, q.y / RY, max(q.z, 0.0) / RZ)).normalized()


def scute(co):
    d = shell_dir(co)
    ds = sorted((1 - d.dot(c), i) for i, c in enumerate(CENTRES))
    (d0, _i0), (d1, _i1) = ds[0], ds[1]
    edge = d1 - d0            # ~0 on a seam
    return d0, edge


def build():
    b = nh.MeshBuilder()

    def dome(v):
        k = 1.0
        if v.z < 0:
            k = 1.0 + 0.04 * (-v.z)
        return k

    shell = nh.ellipsoid(tuple(SC), (RX, RY, RZ), subdivisions=5, deform=dome)
    # keep only the upper dome (+ a little skirt): flatten the bottom into the plastron
    for v in shell.verts:
        if v.co.z < SC.z - 0.06:
            v.co.z = SC.z - 0.06 - (SC.z - 0.06 - v.co.z) * 0.25
    b.add(shell, SHELL)
    b.add(nh.ellipsoid((0, 0, SC.z - 0.08), (RX * 0.88, RY * 0.9, 0.09)), PLASTRON)
    # neck and head, stretched forward and slightly down
    n0 = Vector((0, -RY * 0.85, SC.z - 0.02))
    n1 = Vector((0, -RY - 0.18, SC.z + 0.02))
    b.add(nh.tube([tuple(n0), tuple(n0.lerp(n1, 0.5) + Vector((0, 0, 0.02))), tuple(n1)], [0.12, 0.10, 0.075], sides=14),
          SKIN)
    hc = n1 + Vector((0, -0.07, -0.01))
    b.add(nh.ellipsoid(tuple(hc), (0.075, 0.10, 0.07)), SKIN)
    b.add(nh.ellipsoid(tuple(hc + Vector((0, -0.07, -0.015))), (0.055, 0.06, 0.05)), SKIN)
    # legs: thick pillars, front legs in front, hind under the rear
    feet = []
    for (x, y, st) in ((-0.30, -0.36, -0.06), (0.30, -0.36, 0.05), (-0.30, 0.38, 0.04), (0.30, 0.38, -0.05)):
        top = Vector((x * 0.85, y, SC.z - 0.02))
        foot = Vector((x * 1.08, y + st, 0.0))
        b.add(nh.tube([tuple(top), tuple(top.lerp(foot, 0.5) + Vector((x * 0.08, 0, 0))), tuple(foot + Vector((0, 0, 0.06)))],
                      [0.11, 0.10, 0.095], sides=14), SKIN)
        b.add(nh.ellipsoid(tuple(foot + Vector((0, 0, 0.04))), (0.10, 0.11, 0.045)), SKIN)
        feet.append(foot)
    b.add(nh.tube([(0, RY * 0.85, SC.z - 0.05), (0, RY + 0.08, SC.z - 0.12), (0, RY + 0.13, SC.z - 0.20)],
                  [0.06, 0.04, 0.0], sides=10), SKIN)
    fused = b.fuse(voxel=0.014, smooth=3, smooth_factor=0.5, max_tris=14000)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    info = {}
    for v in fused.verts:
        q = v.co - SC
        on = (q.x / RX) ** 2 + (q.y / RY) ** 2 + (max(q.z, 0) / RZ) ** 2 > 0.82 and v.co.z > SC.z - 0.075
        if on:
            d0, edge = scute(v.co)
            v.co -= v.normal * 0.012 * (1 - nh.smoothstep(0.0, 0.02, edge))       # sunken seams
            info[v] = (d0, edge)
        elif v.co.z < SC.z - 0.06:
            # heavy scales on the legs, neck and head
            dist, _p = noise.voronoi(v.co * 30.0, distance_metric="DISTANCE")
            v.co += v.normal * 0.006 * nh.smoothstep(0.0, 0.3, dist[1] - dist[0])
            info[v] = (None, dist[1] - dist[0])
    fused.normal_update()
    for f in fused.faces:
        for l in f.loops:
            c = l[col]
            c = (c[0], c[1], c[2])
            v = l.vert
            if v in info:
                d0, e = info[v]
                if d0 is not None:
                    ring = 0.5 + 0.5 * math.cos(d0 * 140.0)
                    base = nh.lerp(SHELL_PALE, SHELL, nh.smoothstep(0.0, 0.025, d0))
                    base = nh.lerp(base, SEAM, 0.25 * nh.smoothstep(0.6, 0.95, ring) * nh.smoothstep(0.004, 0.02, d0))
                    c = nh.lerp(base, SEAM, 1 - nh.smoothstep(0.0, 0.015, e))
                else:
                    c = nh.lerp(SKIN_DARK, SKIN, nh.smoothstep(0.02, 0.25, e))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for sx in (-1, 1):
        nh.eye(mb, tuple(hc + Vector((sx * 0.06, -0.035, 0.022))), (sx, -0.3, 0.2), 0.014, SKIN)
    for foot in feet:
        for a in (-0.6, -0.2, 0.2, 0.6):
            p = foot + Vector((math.sin(a) * 0.085, -math.cos(a) * 0.09, 0.02))
            mb.add(nh.tube([tuple(p + Vector((0, 0.02, 0.005))), tuple(p + Vector((0, -0.025, -0.01)))], [0.016, 0.004],
                           sides=6), NAIL)
    obj = mb.to_object("MegalochelysAtlas")
    nh.ground_to_zero(obj)
    return obj


# ---------------------------------------------------------------------------------------------
# Megalochelys atlas proper (model-iterate 2026-12): the build() above is kept unchanged because
# chelonoidis_niger.py reuses it. build_atlas() makes a real tortoise shell instead of a fused
# ellipsoid: a thin domed carapace whose rim is cut high over the neck (nuchal arch), dips low at
# the bridge, flares over the limbs, with sunken scute seams, raised areolae and growth rings;
# short splayed forelegs with elbows out, elephantine hind columns, a long thick neck and a deep,
# short-snouted head (cf. Aldabra tortoise, Naish 2024). Shell length 1.30 units.

A_X, A_Y, A_H = 0.53, 0.65, 0.62      # carapace half-width, half-length, dome height above the equator
Z_EQ = 0.36                            # equator height (widest level, above the bridge rim)
Y_C = 0.02                             # carapace centre (slightly behind the middle)
N_TH, N_ROW = 96, 38                   # carapace grid: around x apex-to-rim
MARG = 0.80                            # marginal band starts at this fraction of the apex-to-rim rows

VERT_C = [(0.0, y) for y in (-0.72, -0.36, 0.0, 0.36, 0.70)]                  # vertebral centres (u, v)
COST_C = [(sx * 0.62, y) for sx in (-1, 1) for y in (-0.52, -0.17, 0.18, 0.52)]  # costal centres


def _rim_z(th):
    """Height of the carapace's free edge at azimuth th (th=-pi/2 is the front, -Y)."""
    c, s = math.cos(th), math.sin(th)
    z = Z_EQ - 0.085 * abs(c) ** 1.2                       # the bridge dips below the equator
    if s < 0:
        z += 0.25 * (-s) ** 2.2                            # high nuchal arch over the neck and forelimbs
    else:
        z += 0.05 * s ** 4.0                               # rear: a lower arch over the tail and hind limbs
    return z


def _flare(th):
    s = math.sin(th)
    return 0.018 + 0.040 * abs(s) ** 2                    # marginals flare most at the front and rear


def _carapace_point(th, t):
    """t: 0 apex .. 1 free edge. Returns (co, s) with s the elliptical 'latitude' (0 apex, 1 equator+)."""
    zr = _rim_z(th)
    ax = A_X * (1.0 + 0.05 * math.sin(th))               # a little wider behind
    ay = A_Y
    if zr >= Z_EQ:
        a_end = math.acos(min(1.0, (zr - Z_EQ) / A_H))
        a = a_end * t
        rho, z = math.sin(a), Z_EQ + A_H * math.cos(a)
    else:
        k = 0.86                                          # part of the rows above the equator
        if t <= k:
            a = (math.pi / 2) * t / k
            rho, z = math.sin(a), Z_EQ + A_H * math.cos(a)
        else:
            u = (t - k) / (1 - k)
            rho, z = 1.0 + 0.012 * u, Z_EQ - (Z_EQ - zr) * u
    # the marginal band turns outward (flared rim)
    if t > MARG:
        f = (t - MARG) / (1 - MARG)
        rho += _flare(th) / A_X * f * f
    # apex slightly behind the middle; front slope steeper
    yshift = 0.05 * max(0.0, (z - Z_EQ) / A_H)
    co = Vector((ax * rho * math.cos(th), ay * rho * math.sin(th) + Y_C + yshift, z))
    return co


def _scute_field(th, t, co):
    """(distance-to-seam in metres, distance-to-centre normalised, is_marginal)."""
    if t > MARG:
        seg = math.tau / 24
        a = (th + math.pi / 2 + seg / 2) % seg               # nuchal centred on the front
        d_side = min(a, seg - a) * A_X * 1.05
        d_top = (t - MARG) * 0.55                           # seam to the costals/vertebrals above
        d0 = abs(a - seg / 2) / seg + abs((t - (1 + MARG) / 2) / (1 - MARG))
        return min(d_side, d_top), d0, True
    u = co.x / A_X
    v = (co.y - Y_C) / A_Y
    pts = VERT_C + COST_C
    ds = sorted(((u - p[0]) ** 2 * 1.3 + (v - p[1]) ** 2) ** 0.5 for p in pts)
    d0, d1 = ds[0], ds[1]
    seam = (d1 - d0) * 0.30                                 # ~metres
    seam = min(seam, (MARG - t) * 0.55)
    return seam, d0, False


def carapace():
    import bmesh
    bm = bmesh.new()
    colL = bm.loops.layers.color.new("Col")
    grid, info = [], {}
    apex = bm.verts.new(_carapace_point(0.0, 0.0))
    info[apex] = (0.0, 0.05, False)
    for i in range(1, N_ROW + 1):
        t = i / N_ROW
        row = []
        for j in range(N_TH):
            th = -math.pi / 2 + j / N_TH * math.tau
            co = _carapace_point(th, t)
            v = bm.verts.new(co)
            info[v] = _scute_field(th, t, co)
            row.append(v)
        grid.append(row)
    for j in range(N_TH):
        bm.faces.new([apex, grid[0][j], grid[0][(j + 1) % N_TH]][::-1])
    for a, b in zip(grid, grid[1:]):
        for j in range(N_TH):
            k = (j + 1) % N_TH
            bm.faces.new([a[j], b[j], b[k], a[k]][::-1])
    # make the outer surface face outward before offsetting the inner one
    bm.normal_update()
    ctr = Vector((0, Y_C, Z_EQ - 0.2))
    if sum(f.normal.dot(f.calc_center_median() - ctr) for f in bm.faces) < 0:
        for f in bm.faces:
            f.normal_flip()
        bm.normal_update()
    # inner surface: a coarse offset of every 6th row, joined to the rim
    THK = 0.035
    inner_rows = [r for i, r in enumerate(grid) if i % 6 == 5 or i == len(grid) - 1]
    inner = []
    for r in inner_rows:
        inner.append([bm.verts.new(v.co - v.normal * THK) for v in r])
    in_apex = bm.verts.new(apex.co - Vector((0, 0, THK)))
    for j in range(N_TH):
        bm.faces.new([in_apex, inner[0][j], inner[0][(j + 1) % N_TH]])
    for a, b in zip(inner, inner[1:]):
        for j in range(N_TH):
            k = (j + 1) % N_TH
            bm.faces.new([a[j], b[j], b[k], a[k]])
    rim_o, rim_i = grid[-1], inner[-1]
    for j in range(N_TH):
        k = (j + 1) % N_TH
        bm.faces.new([rim_o[j], rim_o[k], rim_i[k], rim_i[j]][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    # sunken seams, slightly domed scutes
    for v, (seam, d0, marg) in info.items():
        sink = 1 - nh.smoothstep(0.0, 0.03, seam)
        v.co -= v.normal * (0.014 * sink - 0.004 * nh.smoothstep(0.02, 0.08, seam))
    bm.normal_update()
    for f in bm.faces:
        for l in f.loops:
            v = l.vert
            if v in info:
                seam, d0, marg = info[v]
                ring = 0.5 + 0.5 * math.cos(d0 * (70.0 if not marg else 30.0))
                base = nh.lerp(SHELL_PALE, SHELL, nh.smoothstep(0.02, 0.16 if not marg else 0.35, d0))
                base = nh.lerp(base, SEAM, 0.30 * nh.smoothstep(0.55, 0.95, ring) * nh.smoothstep(0.0, 0.05, seam))
                c = nh.lerp(base, SEAM, 1 - nh.smoothstep(0.004, 0.024, seam))
            else:
                c = nh.lerp(SHELL, SEAM, 0.4)
            l[colL] = (c[0], c[1], c[2], 1.0)
    return bm


def build_atlas():
    b = nh.MeshBuilder()
    # soft body inside the shell, showing in the limb openings, and the flat plastron below
    b.add(nh.ellipsoid((0, Y_C, Z_EQ - 0.02), (A_X * 0.86, A_Y * 0.88, 0.22), subdivisions=4), SKIN)
    b.add(nh.ellipsoid((0, Y_C, 0.235), (A_X * 0.80, A_Y * 0.86, 0.06), subdivisions=4), PLASTRON)
    # neck: long, thick, wrinkled, carried forward and a little up out of the nuchal arch
    neck = [(0, -0.42, 0.42), (0, -0.62, 0.46), (0, -0.76, 0.55), (0, -0.85, 0.64), (0, -0.90, 0.665)]
    b.add(nh.tube(neck, [0.15, 0.12, 0.095, 0.085, 0.07], sides=16, scale_xy=(1.0, 0.92)), SKIN)
    # head: deep, short-snouted, blunt (skull ~0.15 x shell length)
    hc = Vector((0, -0.915, 0.67))
    b.add(nh.ellipsoid(tuple(hc), (0.080, 0.105, 0.072), subdivisions=4), SKIN)
    b.add(nh.ellipsoid(tuple(hc + Vector((0, -0.065, -0.012))), (0.060, 0.080, 0.066), subdivisions=4), SKIN)  # deep snout
    b.add(nh.ellipsoid(tuple(hc + Vector((0, -0.020, -0.045))), (0.066, 0.090, 0.040), subdivisions=3), SKIN)  # jaw/throat
    # forelegs: out of the front openings, elbows out, broad scaly forearms, round stumpy feet
    feet = []
    for sx in (-1, 1):
        sh = Vector((sx * 0.24, -0.42, 0.36))
        el = Vector((sx * 0.45, -0.50, 0.22))
        wr = Vector((sx * 0.44, -0.55, 0.07))
        ft = Vector((sx * 0.44, -0.57, 0.0))
        b.add(nh.tube([tuple(sh), tuple(sh.lerp(el, 0.55) + Vector((sx * 0.015, 0, 0.01))), tuple(el),
                       tuple(el.lerp(wr, 0.5)), tuple(wr)], [0.12, 0.12, 0.115, 0.11, 0.10], sides=16), SKIN)
        b.add(nh.ellipsoid(tuple(ft + Vector((0, -0.01, 0.045))), (0.105, 0.105, 0.05), subdivisions=3), SKIN)
        feet.append((ft, 5, Vector((0, -1, 0))))
    # hind legs: elephantine columns under the rear, a little splayed
    for sx in (-1, 1):
        hp = Vector((sx * 0.28, 0.40, 0.36))
        kn = Vector((sx * 0.41, 0.46, 0.22))
        ft = Vector((sx * 0.42, 0.44, 0.0))
        b.add(nh.tube([tuple(hp), tuple(kn), tuple(ft + Vector((0, 0, 0.05)))], [0.13, 0.125, 0.12], sides=14), SKIN)
        b.add(nh.ellipsoid(tuple(ft + Vector((0, 0, 0.045))), (0.12, 0.12, 0.05), subdivisions=3), SKIN)
        feet.append((ft, 4, Vector((0, -1, 0))))
    # short thick tail, mostly under the rear rim
    b.add(nh.tube([(0, 0.52, 0.28), (0, 0.68, 0.22), (0, 0.77, 0.15)], [0.07, 0.045, 0.0], sides=10), SKIN)
    fused = b.fuse(voxel=0.012, smooth=3, smooth_factor=0.5, max_tris=9000)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    # heavy scales on the limbs (largest on the forearms), fine wrinkles on the neck
    disp = {}
    for v in fused.verts:
        fore = v.co.y < -0.35 and abs(v.co.x) > 0.30 and v.co.z < 0.32
        dist, _p = noise.voronoi(v.co * (20.0 if fore else 34.0), distance_metric="DISTANCE")
        e = dist[1] - dist[0]
        disp[v] = e
        v.co += v.normal * (0.009 if fore else 0.005) * nh.smoothstep(0.0, 0.3, e)
    fused.normal_update()
    for f in fused.faces:
        for l in f.loops:
            c = l[col]
            c = (c[0], c[1], c[2])
            e = disp[l.vert]
            if abs(c[0] - SKIN[0]) < 0.02:
                c = nh.lerp(SKIN_DARK, SKIN, nh.smoothstep(0.02, 0.25, e))
            q = l.vert.co - hc
            if q.y < 0.01 and abs(q.x) < 0.09:
                # the mouth line and the dark horny beak
                zl = -0.045 - 0.12 * max(0.0, q.y + 0.02)
                line = (1 - nh.smoothstep(0.005, 0.014, abs(q.z - zl))) * nh.smoothstep(0.0, -0.04, q.y)
                c = nh.lerp(c, (0.08, 0.07, 0.06), 0.85 * line)
                c = nh.lerp(c, NAIL, 0.7 * nh.smoothstep(-0.09, -0.13, q.y))
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    mb.add(carapace())
    for sx in (-1, 1):
        nh.eye(mb, tuple(hc + Vector((sx * 0.066, -0.045, 0.022))), (sx, -0.35, 0.25), 0.015, SKIN)
    for ft, n, fwd in feet:
        r = 0.10 if n == 5 else 0.11
        for k in range(n):
            a = (k / (n - 1) - 0.5) * (1.5 if n == 5 else 1.3)
            p = ft + Vector((math.sin(a) * r, -math.cos(a) * r, 0.025))
            d = Vector((math.sin(a), -math.cos(a), -0.35)).normalized()
            mb.add(nh.tube([tuple(p - d * 0.02), tuple(p + d * 0.03)], [0.018, 0.006], sides=6), NAIL)
    obj = mb.to_object("MegalochelysAtlas")
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build_atlas, "MegalochelysAtlas", ground=(0.45, 0.42, 0.30), views=((35, 25), (-90, 5), (0, 10)))
