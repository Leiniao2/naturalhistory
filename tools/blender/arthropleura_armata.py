"""
Procedural Arthropleura armata (giant Carboniferous myriapod, ~2 m) for map colonies.

The largest known land arthropod: a long, broad, flat millipede-like body of a
half-moon collum shield plus 30 shingled tergites, each with a raised axial
part (syntergite) and wide flat paranota (paratergites) whose rounded corners
sweep backwards, giving a scalloped outline; rows of tubercles run along every
tergite. Two pairs of jointed, beaded legs (8 podomeres) per ring arch out under
the paranota, their feet just reaching the paranota edge. The head, known only
since Lhéritier et al. 2024 (Sci. Adv. 10: eadp6362, juveniles from
Montceau-les-Mines), is a small, flattened, rounded capsule partly exposed in
front of the collum, with slender 7-article antennae and stalked eyes at its sides.
Chestnut brown with paler lobe edges; the body curves gently as if walking.

Uses the tergite pieces of nh_arthropleura.py, but has its own build() (head, legs
and antennae after the 2024 head paper) so arthropleura_cristata.py is unaffected.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/arthropleura_armata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArthropleuraArmata.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_arthropleura as ap  # noqa: E402
from mathutils import Vector  # noqa: E402
import bmesh  # noqa: E402

SPEC = ap.Spec(
    name="ArthropleuraArmata",
    segments=30,
    length=1.9,
    half_width=0.22,
    dome=0.06,
    axial=0.40,
    lobe_sweep=0.95,
    clearance=0.05,
    cols=14,
    rows=4,
    nodes=3,
    node_size=0.015,
    leg_sides=4,
    paranota_droop=0.022,
    bend=0.06,
    axis_col=(0.30, 0.16, 0.08),
    para_col=(0.50, 0.31, 0.15),
    edge_col=(0.60, 0.42, 0.23),
    groove_col=(0.26, 0.15, 0.08),
    leg_col=(0.58, 0.42, 0.24),
    leg_tip_col=(0.36, 0.23, 0.12),
)

ANT_COL = (0.55, 0.30, 0.20)
HEAD_COL = (0.34, 0.18, 0.11)


def beaded(points, r0, r1, beads, sides):
    """A jointed limb: a tube through `points` whose radius pinches at `beads` joints."""
    pts, radii = [], []
    path = [Vector(p) for p in points]
    seg = [(a - b).length for a, b in zip(path[1:], path)]
    total = sum(seg)
    n = beads * 2
    for k in range(n + 1):
        d = total * k / n
        i, acc = 0, 0.0
        while i < len(seg) - 1 and acc + seg[i] < d:
            acc += seg[i]
            i += 1
        t = (d - acc) / max(seg[i], 1e-6)
        p = path[i].lerp(path[i + 1], min(max(t, 0.0), 1.0))
        r = r0 + (r1 - r0) * k / n
        pinch = 0.72 if k % 2 == 0 and 0 < k < n else 1.0
        pts.append(p)
        radii.append(r * pinch)
    radii[-1] = r1 * 0.4
    return nh.tube(pts, radii, sides=sides)


def leg(s, hip_x, y, W, out, L, phase):
    """8-podomere walking leg: from the sternite it arches out and up under the paranota, then
    bends down so the claw reaches the ground just inside the paranota edge (Lhéritier fig. 8C/D)."""
    sw = 0.025 * math.sin(phase)  # fore-aft stagger of the stride
    hip = Vector((hip_x * out, y, s.clearance + 0.006))
    knee = Vector(((W * 0.70) * out, y + sw * 0.5, s.clearance + 0.030))
    ank = Vector(((W * 0.90) * out, y + sw, s.clearance * 0.55))
    foot = Vector(((W * 0.97) * out, y + sw * 1.3, 0.0))
    r = 0.013 * (s.half_width / 0.21)
    return [(beaded([hip, knee], r * 1.15, r * 0.95, 1, s.leg_sides), s.leg_col),
            (beaded([knee, ank, foot], r * 0.95, r * 0.5, 3, s.leg_sides), s.leg_tip_col)]


def tergite(s, y0, L, W, H, front_low=0.82, collum=False):
    """Species-local variant of nh_arthropleura.tergite: chevron plates of constant length
    (~1.08 L, so the paranota close up into one shield as in Lhéritier et al. 2024 fig. 8A
    without deep overlaps that spoil the normal-map bake), fronts tucked under the
    plate in front, and paranota with rounded, backswept tips instead of square slats."""
    if collum:
        return ap.tergite(s, y0, L, W, H, front_low, collum)
    cols, rows = s.cols, 5
    base = s.clearance + s.thickness
    sw = s.lobe_sweep

    def front(u):
        a = abs(u)
        return y0 + L * (0.0 + sw * 0.70 * nh.smoothstep(0.3, 1.0, a) ** 1.5)

    def back(u):
        a = abs(u)
        return y0 + L * (1.08 + sw * 0.70 * nh.smoothstep(0.3, 1.0, a) ** 1.5)

    def height(u, v):
        a = abs(u)
        ax = s.axial
        h = H * (1.0 - min(1.0, a / ax) ** 2) ** 0.7 if a < ax else 0.0
        h += H * 0.30 * (1.0 - a) - s.paranota_droop * nh.smoothstep(ax, 1.0, a)
        h += 0.10 * H * (1.0 - a * a)
        h *= front_low + (1.0 - front_low) * nh.smoothstep(0.0, 0.45, v)
        h -= 0.20 * H * nh.smoothstep(0.85, 1.0, v) * (1.0 - a)
        h -= 0.010 * (1.0 - nh.smoothstep(0.0, 0.25, v))  # tuck under the plate in front
        return base + h

    def xw(u, v):
        a = abs(u)
        # round the hind corner of each paranotum
        return u * W * (1.0 - 0.16 * nh.smoothstep(0.55, 1.0, v) ** 2 * nh.smoothstep(0.6, 1.0, a))

    def u_at(j):
        uu = -1.0 + 2.0 * j / cols
        return math.copysign(abs(uu) ** 0.9, uu)

    bm = bmesh.new()
    top, bl, br = [], [], []
    for i in range(rows + 1):
        v = i / rows
        row = []
        for j in range(cols + 1):
            u = u_at(j)
            y = front(u) + (back(u) - front(u)) * v
            row.append(bm.verts.new((xw(u, v), y, height(u, v))))
        top.append(row)
        yl = front(-1) + (back(-1) - front(-1)) * v
        x_edge = abs(xw(1.0, v))
        bl.append(bm.verts.new((-x_edge * 0.94, yl, s.clearance)))
        br.append(bm.verts.new((x_edge * 0.94, yl, s.clearance)))
    for i in range(rows):
        for j in range(cols):
            bm.faces.new([top[i][j], top[i][j + 1], top[i + 1][j + 1], top[i + 1][j]])
        bm.faces.new([bl[i], bl[i + 1], br[i + 1], br[i]])
        bm.faces.new([bl[i], top[i][0], top[i + 1][0], bl[i + 1]])
        bm.faces.new([br[i], br[i + 1], top[i + 1][cols], top[i][cols]])
    bm.faces.new([bl[0]] + top[0] + [br[0]])
    bm.faces.new([br[-1]] + list(reversed(top[-1])) + [bl[-1]])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def color(co, n):
        if n.z < -0.4:
            return s.under_col
        a = min(1.0, abs(co.x) / W)
        c = nh.lerp(s.axis_col, s.para_col, nh.smoothstep(s.axial * 0.7, s.axial * 1.15, a))
        c = nh.lerp(c, s.edge_col, nh.smoothstep(0.80, 0.98, a))
        c = nh.lerp(c, s.groove_col, 0.5 * math.exp(-((a - s.axial) / 0.05) ** 2))
        fy, by = front(co.x / W), back(co.x / W)
        v = (co.y - fy) / max(by - fy, 1e-4)
        c = nh.lerp(c, s.edge_col, 0.35 * nh.smoothstep(0.88, 1.0, v))  # pale hind margin
        return c

    return bm, color, height, front, back


def build(s):
    mb = nh.MeshBuilder()
    n = s.segments
    L = s.length / (n + 1.6)
    y_front = -s.length / 2
    shells = []
    W0 = ap.width_profile(s, 0.0) * 0.92
    bm, col, *_ = tergite(s, y_front, L * 1.25, W0, s.dome * 0.95, front_low=0.92, collum=True)
    shells.append((bm, col))
    y = y_front + L * 1.6
    for i in range(n):
        t = (i + 0.5) / n
        W = ap.width_profile(s, t)
        H = s.dome * (0.55 + 0.45 * (W / s.half_width))
        bm, col, height, front, back = tergite(s, y, L, W, H)
        shells.append((bm, col))
        # A. armata: tubercle rows on the syntergite and one row on each paratergite base
        for u in [0.14, 0.30, 0.58][:s.nodes]:
            for sx in (-1, 1):
                v = 0.6
                py = front(u) + (back(u) - front(u)) * v
                z = height(u, v)
                r = s.node_size * (W / s.half_width) * (1.0 if u < 0.5 else 0.8)
                shells.append((ap.node((sx * u * W, py, z - r * 0.25), r, r * 0.75), s.node_col))
        if i < n - 1:
            for k in (0.25, 0.75):
                for out in (-1, 1):
                    shells += leg(s, W * 0.22, y + L * k, W, out, L, i * 1.1 + k * 3.0 + (out > 0) * math.pi)
        y += L
    # telson: small rounded anal plate
    Wt = ap.width_profile(s, 1.0) * 0.5
    shells.append((nh.uv_ellipsoid((0, y + L * 0.45, s.clearance + 0.02), (Wt, L * 0.95, 0.024), 14, 8),
                   s.axis_col))

    # head: flattened, rounded capsule, its front half exposed ahead of the collum
    sc = s.half_width / 0.21
    hc = Vector((0.0, y_front - L * 0.35, s.clearance + 0.012))
    hw = W0 * 0.36
    shells.append((nh.uv_ellipsoid(hc, (hw, L * 1.25, 0.021 * sc), 20, 10), HEAD_COL))
    # labrum / mandible bulge under the front of the head
    shells.append((nh.uv_ellipsoid(hc + Vector((0, -L * 0.9, -0.012 * sc)), (hw * 0.55, L * 0.45, 0.016 * sc),
                                   14, 8), (0.28, 0.15, 0.09)))
    for sx in (-1, 1):
        # slender 7-article antennae, curving out and forward (fig. 8A)
        a0 = hc + Vector((sx * hw * 0.50, -L * 1.05, 0.010 * sc))
        ant = [a0, a0 + Vector((sx * 0.035, -0.035, 0.012)) * sc, a0 + Vector((sx * 0.085, -0.060, 0.020)) * sc,
               a0 + Vector((sx * 0.130, -0.065, 0.016)) * sc, a0 + Vector((sx * 0.160, -0.050, 0.008)) * sc]
        shells.append((beaded(ant, 0.0065 * sc, 0.0042 * sc, 7, 6), ANT_COL))
        # stalked eyes on the sides of the head
        e0 = hc + Vector((sx * hw * 0.80, -L * 0.45, 0.010 * sc))
        e1 = e0 + Vector((sx * 0.030 * sc, -0.012 * sc, 0.008 * sc))
        shells.append((nh.tube([e0, e1], [0.008 * sc, 0.0065 * sc], sides=6), HEAD_COL))
        shells.append((nh.ellipsoid(e1 + Vector((sx * 0.004, 0, 0)), (0.010 * sc,) * 3, subdivisions=2),
                       (0.06, 0.05, 0.04)))
    for out in (-1, 1):
        shells += leg(s, W0 * 0.2, y_front + L * 0.9, W0 * 0.95, out, L, 0.7 + (out > 0) * math.pi)

    for bm, col in shells:
        mb.add(bm, col, smooth=True)
    if s.bend:
        for v in mb.bm.verts:
            t = (v.co.y - y_front) / s.length
            v.co.x += s.bend * math.sin(t * math.pi * 1.6 + 0.4)
    obj = mb.to_object(s.name, roughness=0.55)
    nh.ground_to_zero(obj)
    zs = [v.co.z for v in obj.data.vertices]
    print(f"{s.name}: height {max(zs):.3f}, hip (underside) {s.clearance:.3f} -> mapHip "
          f"{s.clearance / max(zs):.2f}")
    return obj


if __name__ == "__main__":
    nh.run(lambda: build(SPEC), "ArthropleuraArmata", ground=(0.24, 0.22, 0.14),
           views=((35, 30), (0, 75), (-90, 10)))
