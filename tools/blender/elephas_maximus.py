"""
Procedural Elephas maximus (Asian elephant) for map colonies.

A bull mid-stride. Smaller than the African bush elephant (shoulder 2.5-3 m), with the back
highest in the middle (convex, not saddled) and the rump sloping off; the head held high
and carried as the highest point, with two domes on the forehead split by a groove and a
deep dent over the trunk root; small, deep-set eyes; the ears small (top edge level with the
neck, not above it), roughly squared, the upper edge folded forward over; a ringed trunk
ending in a single finger; moderate tusks; thick pillar legs with 5 front and 4 hind
toenails. Grey-brown skin, pink, freckled depigmentation round the face, trunk root and the
ear edges.

This file also holds the proboscidean kit (build_proboscid) used by the other proboscideans of
the same audit batch (barytherium_grave.py, daouitherium_rebouli.py, eritherium_azzouzorum.py,
loxodonta_cyclotis.py, mammut_americanum.py). In units of shoulder height (H = 1): a trunk
lofted through measured cross-sections, two-bone legs with knee / ankle rings and round
pads, a head built from per-species shells, a ringed trunk, all fused into one surface;
then the eyes and temporal hollows are carved, big creases sculpted (trunk and leg rings,
flank and neck folds) or shaggy hair displaced, the skin painted with darker creases; ears
(lens-shaped shells from an outline), eyes with lids, tusks, toenails and the tail tuft are
added crisp. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/elephas_maximus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ElephasMaximus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

IVORY = (0.95, 0.92, 0.84)
IVORY_BASE = (0.78, 0.68, 0.48)
NAIL = (0.70, 0.66, 0.58)
EYE = (0.10, 0.06, 0.04)
EYE_RIM = (0.13, 0.10, 0.08)
HAIR = (0.06, 0.05, 0.05)


# ================================================================ proboscidean kit: helpers

def oriented(center, radii, pitch=0.0, yaw=0.0, roll=0.0, segments=20, rings=14):
    """UV ellipsoid rotated about X (pitch), Y (roll) then Z (yaw), degrees, moved to center."""
    bm = nh.uv_ellipsoid((0, 0, 0), radii, segments=segments, rings=rings)
    rot = (Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(roll), 4, "Y")
           @ Matrix.Rotation(math.radians(pitch), 4, "X"))
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Translation(Vector(center)))
    return bm


def decimate(bm, max_tris, keep=None):
    """Collapse-decimate to about max_tris; keep(co) -> 0..1 spares those vertices (the face)."""
    mesh = bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    n = sum(len(p.vertices) - 2 for p in mesh.polygons)
    mod = obj.modifiers.new("dec", "DECIMATE")
    mod.ratio = min(1.0, max_tris / max(n, 1))
    if keep is not None:
        g = obj.vertex_groups.new(name="keep")
        for v in mesh.vertices:
            g.add([v.index], 1.0 - 0.9 * keep(v.co), "REPLACE")
        mod.vertex_group = "keep"
        mod.vertex_group_factor = 1.0
    dg = bpy.context.evaluated_depsgraph_get()
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return out


def catmull(points, steps):
    pts = [Vector(p) for p in points]
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(steps):
            t = k / steps
            out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    out.append(pts[-1])
    return out


def smooth_tube(points, radii, steps=4, sides=14, **kw):
    pts = catmull([(*p, r) for p, r in zip(points, radii)], steps)
    return nh.tube([p.xyz for p in pts], [max(0.0, p.w) for p in pts], sides=sides, **kw)


def loft(stations, sides=36, steps=4, spine=0.42):
    """Closed body through elliptical cross-sections (y, half width, top z, bottom z, widest)."""
    rows = catmull(stations, steps)
    bm = bmesh.new()
    rings = []
    for y, w, zt, zb, wide in rows:
        zw = zb + (zt - zb) * wide
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            c, s = math.cos(a), math.sin(a)
            x = math.copysign(abs(c) ** 0.92, c) * w
            x *= 1.0 - spine * max(0.0, s) ** 1.4
            z = zw + (zt - zw) * s if s >= 0 else zw + (zw - zb) * s
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def groove(x, sharp=0.8):
    return nh.smoothstep(sharp, 0.99, 0.5 + 0.5 * math.sin(x))


def cracks(p, scale, width):
    d = noise.voronoi(p * scale)[0]
    return 1.0 - nh.smoothstep(0.0, width, d[1] - d[0])


def path_param(p, path):
    """(distance to the polyline, position 0..1 along it)."""
    best = (1e9, 0.0)
    total = len(path) - 1
    for i in range(total):
        a, c = Vector(path[i]), Vector(path[i + 1])
        ab = c - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
        d = (a + ab * t - p).length
        if d < best[0]:
            best = (d, (i + t) / total)
    return best


def ear_shell(outline, scale, rings=7, thickness=0.05, cup=0.035, curl=0.02):
    """A lens-shaped ear in local (u back, v up, w out): thick middle, thin rim, cupped."""
    closed = outline + outline[:3]
    pts = catmull([(u, v, 0.0) for u, v in closed], 4)
    pts = pts[4:4 + 4 * len(outline)]
    out_l = [Vector((p.x * scale, p.y * scale)) for p in pts]
    c = sum(out_l, Vector((0, 0))) / len(out_l)
    c = Vector((c.x * 0.6, c.y))
    umax = max(p.x for p in out_l) or 1.0
    bm = bmesh.new()
    m = len(out_l)

    def point(rho, k, side):
        q = c + (out_l[k] - c) * rho
        u, v = q.x, q.y
        w = side * 0.5 * thickness * math.sqrt(max(0.0, 1.0 - rho * rho)) + 0.002 * side
        w += cup * math.sin(math.pi * min(1.0, max(0.0, u) / umax)) - curl * (max(0.0, u) / umax) ** 2
        return (u, v, w)

    sides = {}
    for side in (1, -1):
        centre = bm.verts.new(point(0.0, 0, side))
        grid = [[bm.verts.new(point(i / rings, k, side)) for k in range(m)] for i in range(1, rings + 1)]
        sides[side] = (centre, grid)
    rim_f, rim_b = sides[1][1][-1], sides[-1][1][-1]
    for side in (1, -1):
        centre, grid = sides[side]
        flip = side < 0
        for k in range(m):
            j = (k + 1) % m
            f = [centre, grid[0][k], grid[0][j]]
            bm.faces.new(f[::-1] if flip else f)
            for i in range(rings - 1):
                q = [grid[i][k], grid[i + 1][k], grid[i + 1][j], grid[i][j]]
                bm.faces.new(q[::-1] if flip else q)
    for k in range(m):
        j = (k + 1) % m
        bm.faces.new([rim_f[k], rim_b[k], rim_b[j], rim_f[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# ================================================================ proboscidean kit: build

KIT_DEFAULT = dict(
    name="Proboscid",
    body=[],                       # loft stations (y, half width, top z, bottom z, widest)
    blades=((0.14, -0.26, 0.71), (0.10, 0.14, 0.19)),   # shoulder blade centre (x, y, z), radii
    haunch=((0.135, 0.34, 0.65), (0.09, 0.14, 0.21)),
    legs={},                       # name: (x, y, stride), left fore / right hind forward
    leg_top=(0.66, 0.65), knee=(0.32, 0.34), leg_r=((0.105, 0.085, 0.095), (0.11, 0.08, 0.088)),
    knee_back=(0.0, -0.02),        # knee shift along y (front, hind); + = back
    pad=1.12, toes=(5, 4), nail=0.022, nail_col=NAIL,
    head=None,                     # head(b, P): species shells
    trunk=None, trunk_r=None, trunk_rings=26.0,
    eye=(0.13, -0.58, 0.79), eye_size=1.0, eye_wrinkle=1.0, hollow=None, mouth=None,
    ears=None,                     # dict(outline, scale, at, yaw, pitch, roll, thick, cup, curl, inner, outer, root)
    tusks=[],                      # [(points (x>0 side), radii)] mirrored
    tail=None, tail_r=(0.026, 0.016, 0.012, 0.009), tuft=7, tuft_len=0.07,
    skin=(0.48, 0.43, 0.38), dark=(0.25, 0.22, 0.20), dust=(0.58, 0.50, 0.42),
    hair=None,                     # dict(len, col, tip) shaggy coat (mastodon)
    folds=True, leg_rings=17.0, crack=0.22, wrinkle_depth=0.0065,
    paint=None,                    # paint(p, n, c) -> rgb species touches
    voxel=0.0068, tris=13000,
)


class Kit:
    def __init__(self, P):
        self.P = P
        self.cavity = {}
        self.eye_spots = []

    # ------------------------------------------------------------ anatomy
    def torso(self, b):
        P = self.P
        b.add(loft(P["body"]))
        (bx, by, bz), br = P["blades"]
        (hx, hy, hz), hr = P["haunch"]
        for s in (-1, 1):
            b.add(oriented((s * bx, by, bz), br, pitch=-8))
            b.add(oriented((s * hx, hy, hz), hr, pitch=8))

    def leg(self, b, name):
        P = self.P
        x, y, stride = P["legs"][name]
        front = y < 0
        i = 0 if front else 1
        top = P["leg_top"][i]
        knee_z = P["knee"][i]
        r_top, r_knee, r_foot = P["leg_r"][i]
        knee_y = y + stride * 0.5 + P["knee_back"][i]
        pts = [(x * 0.95, y, top), (x, y + stride * 0.15, (top + knee_z) * 0.5), (x, knee_y, knee_z),
               (x, y + stride * 0.85, knee_z * 0.48), (x, y + stride, 0.045), (x, y + stride, 0.0)]
        radii = [r_top, r_top * 0.9, r_knee, r_knee * 0.95, r_foot, r_foot * 1.05]
        b.add(smooth_tube(pts, radii, steps=3, sides=18))
        b.add(oriented((x, knee_y - (0.013 if front else -0.013), knee_z), (r_knee * 1.05, r_knee, knee_z * 0.18)))
        b.add(oriented((x, y + stride - 0.006, 0.032), (r_foot * P["pad"], r_foot * P["pad"] * 1.02, 0.035)))

    def tail(self, b):
        P = self.P
        if P["tail"]:
            b.add(smooth_tube(P["tail"], list(P["tail_r"]), steps=3, sides=8))

    # ------------------------------------------------------------ face carving
    def snap(self, tree, s, at, inward=0.35):
        x, y, z = at
        hit, n, _i, _d = tree.ray_cast(Vector((s * (x + inward), y, z)), Vector((-s, 0, 0)))
        return hit, n

    def carve(self, bm):
        P = self.P
        bm.normal_update()
        tree = BVHTree.FromBMesh(bm)
        spots, dents = [], []
        es = P["eye_size"]
        for s in (-1, 1):
            e, en = self.snap(tree, s, P["eye"])
            if e is None:
                continue
            spots.append((e, en))
            dents.append((e, 0.025 * es, 0.007 * es))
            if P["hollow"]:
                h, _hn = self.snap(tree, s, P["hollow"][0])
                if h is not None:
                    dents.append((h, P["hollow"][1], P["hollow"][2]))
            if P["mouth"]:
                for k in range(5):
                    a, bb = Vector(P["mouth"][0]), Vector(P["mouth"][1])
                    m = self.snap(tree, s, tuple(a + (bb - a) * (k / 4)), 0.25)[0]
                    if m is not None:
                        dents.append((m, 0.014, 0.0065))
        ey = P["eye"][1]
        offs = []
        for v in bm.verts:
            if v.co.y > ey + 0.45:
                continue
            d = 0.0
            for c, r, depth in dents:
                q = (v.co - c).length
                if q < 2.2 * r:
                    d += depth * math.exp(-(q / r) ** 2)
            for e, _n in spots:
                rel = v.co - e
                q = math.sqrt(rel.y ** 2 + (rel.z * 1.6) ** 2 + rel.x ** 2) / es
                if q < 0.07:
                    upper = nh.smoothstep(-0.003, 0.01, rel.z / es)
                    d -= es * (0.004 + 0.005 * upper) * math.exp(-((q - 0.018 + 0.004 * upper) / 0.0065) ** 2)
                    d += P["eye_wrinkle"] * es * 0.0026 * groove(q * math.tau * 70.0, 0.6) * nh.smoothstep(0.065, 0.032, q)
            if d:
                offs.append((v, -v.normal * d))
        for v, o in offs:
            v.co += o
        bm.normal_update()
        self.eye_spots = spots
        return spots

    # ------------------------------------------------------------ skin
    def wrinkles(self, p, n):
        P = self.P
        w = 0.0
        if P["trunk"]:
            d, s = path_param(p, P["trunk"])
            r0 = max(P["trunk_r"])
            if d < r0 * 1.5:
                ring = groove(s * math.tau * P["trunk_rings"] + noise.noise(p * 12.0) * 1.2, 0.72)
                w = max(w, ring * nh.smoothstep(0.08, 0.16, s) * (0.6 + 0.4 * noise.noise(p * 16.0 + Vector((2, 0, 0)))))
        kz = max(P["knee"])
        if p.z < kz * 1.6 and P["leg_rings"]:
            for x, y, stride in P["legs"].values():
                if math.hypot(p.x - x, p.y - (y + stride * 0.5)) < 0.15:
                    ring = groove(p.z * math.tau * P["leg_rings"] / 0.65 + noise.noise(p * 10.0) * 3.0, 0.8)
                    joint = max(math.exp(-((p.z - kz) / 0.06) ** 2), math.exp(-((p.z - 0.1) / 0.04) ** 2))
                    vary = nh.smoothstep(-0.4, 0.5, noise.noise(p * 13.0 + Vector((0, 0, 4))))
                    w = max(w, ring * (0.15 + 0.85 * joint) * (0.4 + 0.6 * vary) * nh.smoothstep(0.04, 0.09, p.z))
        if P["folds"]:
            y0, y1 = P["body"][1][0], P["body"][-3][0]
            if y0 < p.y < y1 and 0.45 < p.z < 0.88 and abs(n.x) > 0.5:
                fold = groove(p.y * math.tau * 5.4 + p.z * 3.0 + noise.noise(p * 3.8) * 4.0, 0.93)
                w = max(w, 0.35 * fold * nh.smoothstep(-0.2, 0.4, noise.noise(p * 6.0 + Vector((9, 0, 0)))))
        return w

    def hair_len(self, p, n):
        H = self.P["hair"]
        if not H:
            return 0.0
        L = H["len"]
        lowside = nh.smoothstep(0.85, 0.35, p.z) * nh.smoothstep(0.1, 0.35, p.z) * (abs(n.x) > 0.2)
        k = 0.5 + 0.9 * lowside
        k *= nh.smoothstep(0.06, 0.2, p.z)
        if self.P["trunk"]:
            d, s = path_param(p, self.P["trunk"])
            r = max(self.P["trunk_r"])
            k *= 0.25 + 0.75 * nh.smoothstep(r * 1.0, r * 2.2, d)
        return L * k

    def sculpt(self, bm):
        P = self.P
        bm.normal_update()
        offs = []
        for v in bm.verts:
            p, n = v.co, v.normal
            d = -P["wrinkle_depth"] * self.wrinkles(p, n) + 0.002 * noise.noise(p * 6.0)
            hl = self.hair_len(p, n)
            if hl > 0:
                lock = 0.5 + 0.5 * noise.noise(Vector((p.x * 18, p.y * 18, p.z * 5)))
                d += hl * (0.4 + 0.6 * lock)
                # hair hangs: pull the low flanks down a little
                if n.z < 0.3:
                    v.co.z -= hl * 0.5 * (1 - max(0.0, n.z))
            offs.append((v, n * d))
        for v, o in offs:
            v.co += o
        bm.normal_update()

    def measure_cavities(self, bm):
        bm.normal_update()
        raw = {}
        for v in bm.verts:
            if not v.link_edges:
                continue
            raw[v] = sum((e.other_vert(v).co - v.co).dot(v.normal) for e in v.link_edges) / len(v.link_edges)
        for v, d in raw.items():
            nb = [raw.get(e.other_vert(v), d) for e in v.link_edges]
            self.cavity[self.key(v.co)] = nh.smoothstep(0.0002, 0.0018, 0.5 * d + 0.5 * sum(nb) / len(nb))

    @staticmethod
    def key(co):
        return (round(co.x, 4), round(co.y, 4), round(co.z, 4))

    def skin_color(self, p, n):
        P = self.P
        SK, DK, DU = P["skin"], P["dark"], P["dust"]
        c = nh.lerp(SK, DU, 0.40 * nh.smoothstep(0.5, 0.95, n.z) * nh.smoothstep(0.7, 0.9, p.z))
        c = nh.lerp(c, DK, 0.40 * nh.smoothstep(-0.3, -0.85, n.z))
        c = nh.lerp(c, DK, max(0.45 * self.wrinkles(p, n), 0.85 * self.cavity.get(self.key(p), 0.0)))
        q = Vector((p.x, p.y, p.z * 0.5))
        c = nh.lerp(c, DK, P["crack"] * cracks(q, 12.0, 0.05))
        for e, _n in self.eye_spots:
            rel = p - e
            c = nh.lerp(c, DK, 0.6 * math.exp(-(rel.length / 0.022) ** 2)
                        + 0.35 * math.exp(-(rel.y / 0.013) ** 2 - (rel.x / 0.03) ** 2)
                        * nh.smoothstep(0.0, -0.02, rel.z) * nh.smoothstep(-0.08, -0.03, rel.z))
        if P["hair"]:
            H = P["hair"]
            hl = self.hair_len(p, n)
            lock = noise.noise(Vector((p.x * 18, p.y * 18, p.z * 5)))
            hc = nh.lerp(H["col"], H.get("tip", H["col"]), 0.5 + 0.5 * lock)
            c = nh.lerp(c, hc, nh.smoothstep(0.0, H["len"] * 0.4, hl))
        c = nh.lerp(c, DU, 0.30 * nh.smoothstep(0.22, 0.03, p.z))
        if P["paint"]:
            c = P["paint"](p, n, c)
        m = noise.noise(p * 5.0)
        return tuple(max(0.0, v * (1.0 + 0.07 * m)) for v in c)

    # ------------------------------------------------------------ details
    def eyes(self, mb):
        es = self.P["eye_size"]
        for (e, n), s in zip(self.eye_spots, (-1, 1)):
            n = Vector((n.x, n.y * 0.6, 0.0)).normalized()
            yaw = math.degrees(math.atan2(-n.y, abs(n.x))) * s
            c = e - n * 0.006 * es
            mb.add(oriented(c, (0.008 * es, 0.0145 * es, 0.0068 * es), yaw=yaw, segments=14, rings=10), EYE_RIM)
            mb.add(oriented(c + n * 0.0025 * es - Vector((0, 0, 0.0012 * es)), (0.0068 * es, 0.0088 * es, 0.006 * es),
                            yaw=yaw, segments=12, rings=8), EYE)

    def ears(self, mb):
        E = self.P["ears"]
        if not E:
            return
        for s in (-1, 1):
            bm = ear_shell(E["outline"], E["scale"], thickness=E.get("thick", 0.03), cup=E.get("cup", 0.022),
                           curl=E.get("curl", 0.012))
            rot = Matrix(((0, 0, s), (1, 0, 0), (0, 1, 0))).to_4x4()
            nh.transform(bm, rot)
            nh.transform(bm, Matrix.Rotation(math.radians(E.get("pitch", 0.0)), 4, "X"))
            nh.transform(bm, Matrix.Rotation(math.radians(-s * E.get("yaw", 36)), 4, "Z"))
            nh.transform(bm, Matrix.Rotation(math.radians(s * E.get("roll", 6)), 4, "Y"))
            ax, ay, az = E["at"]
            nh.transform(bm, Matrix.Translation(Vector((s * ax, ay, az))))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            P = self.P
            inner_c, outer_c = E.get("inner", (0.46, 0.39, 0.37)), E.get("outer", P["skin"])
            edge = E.get("edge")

            def color(co, n, s=s):
                inner = nh.smoothstep(0.1, -0.4, n.x * s)
                c = nh.lerp(outer_c, inner_c, inner)
                vein = 1.0 - nh.smoothstep(0.0, 0.07, abs(noise.noise(co * 11.0)))
                c = nh.lerp(c, P["dark"], (0.35 if inner > 0.5 else 0.15) * vein)
                if edge:  # depigmented rim (Asian elephants)
                    d = (co - Vector((s * ax, ay, az))).length / max(E["scale"] * 0.6, 1e-3)
                    c = nh.lerp(c, edge, 0.75 * nh.smoothstep(0.65, 0.95, d) * (0.6 + 0.4 * noise.noise(co * 40.0)))
                return nh.lerp(c, P["dark"], nh.smoothstep(0.05, 0.0, abs(n.x)) * 0.3)
            mb.add(bm, color)
            if E.get("root"):
                rc, rr = E["root"]
                mb.add(oriented((s * rc[0], rc[1], rc[2]), rr, yaw=-s * 15, segments=14, rings=10), self.skin_color)

    def tusks(self, mb):
        P = self.P
        for pts, rad in P["tusks"]:
            for s in (-1, 1):
                pp = [(s * x, y, z) for x, y, z in pts]
                color = nh.horn_gradient(pp[0], pp[-1], nh.contrast(IVORY_BASE, P["skin"], 0.3), IVORY, start=0.05)
                mb.add(smooth_tube(pp, rad, steps=4, sides=12), color, alpha=nh.IVORY_ALPHA)

    def nails(self, mb):
        P = self.P
        for name, (x, y, stride) in P["legs"].items():
            front = y < 0
            r = P["leg_r"][0 if front else 1][2] * P["pad"]
            n = P["toes"][0 if front else 1]
            if n <= 0:
                continue
            span = 95 if front else 80
            for k in range(n):
                a = math.radians(-span / 2 + k * span / max(1, n - 1)) if n > 1 else 0.0
                cx, cy = x + math.sin(a) * r * 0.97, y + stride - 0.006 - math.cos(a) * r * 1.0
                mb.add(oriented((cx, cy, 0.022), (P["nail"], P["nail"] * 0.6, P["nail"] * 0.8), yaw=math.degrees(a),
                                segments=10, rings=6), P["nail_col"])

    def tuft(self, mb):
        P = self.P
        if not P["tail"] or P["tuft"] <= 0:
            return
        base = Vector(P["tail"][-1])
        for k in range(P["tuft"]):
            a = k / P["tuft"] * math.tau
            mb.add(nh.tube([base, base + Vector((math.cos(a) * 0.016, 0.03 + math.sin(a) * 0.012, -P["tuft_len"]))],
                           [0.0055, 0.0], sides=4), HAIR)

    def face_zone(self, co):
        P = self.P
        ey, ez = P["eye"][1], P["eye"][2]
        face = nh.smoothstep(ey + 0.12, ey + 0.02, co.y) * nh.smoothstep(ez - 0.35, ez - 0.25, co.z)
        if P["trunk"] and path_param(co, P["trunk"])[0] < max(P["trunk_r"]) * 1.4:
            face = max(face, 0.55)
        return face


class Parts(nh.MeshBuilder):
    def add(self, src, color=(0.5, 0.45, 0.4), smooth=True):
        super().add(src, color, smooth)


def build_proboscid(P, extra=None, more=None):
    """P: dict over KIT_DEFAULT. extra(b, K) adds fused shells, more(mb, K) crisp parts."""
    P = dict(KIT_DEFAULT, **P)
    K = Kit(P)
    b = Parts()
    K.torso(b)
    for name in P["legs"]:
        K.leg(b, name)
    P["head"](b, P)
    if P["trunk"]:
        b.add(smooth_tube(P["trunk"], P["trunk_r"], steps=4, sides=16))
    K.tail(b)
    if extra:
        extra(b, K)
    fused = b.fuse(voxel=P["voxel"], smooth=6, smooth_factor=0.5)
    K.carve(fused)
    K.sculpt(fused)
    fused = decimate(fused, P["tris"], keep=K.face_zone)
    K.measure_cavities(fused)
    mb = nh.MeshBuilder()
    mb.add(fused, K.skin_color)
    K.ears(mb)
    K.eyes(mb)
    K.tusks(mb)
    K.nails(mb)
    K.tuft(mb)
    if more:
        more(mb, K)
    obj = mb.to_object(P["name"], roughness=0.85)
    nh.ground_to_zero(obj)
    print(f"{P['name']}: tris {sum(len(p.vertices) - 2 for p in obj.data.polygons)}, dims {tuple(round(d, 3) for d in obj.dimensions)}")
    return obj


# ================================================================ Asian elephant
# Units: shoulder height = 1 (bull ~2.75 m). Measured on side photos of Asian bulls: body length
# (chest to rump) ~1.15 H; the back rises from the withers to its highest point over the middle
# (~1.03 H) and slopes down to the tail; the head is carried high, its twin domes the highest
# point (~1.08 H); belly ~0.45 H off the ground; legs relatively shorter and the body deeper than
# in Loxodonta.

SKIN = (0.40, 0.37, 0.34)
PINK = (0.72, 0.56, 0.50)

BODY = [
    (-0.55, 0.10, 0.86, 0.70, 0.50),
    (-0.47, 0.19, 0.97, 0.56, 0.50),
    (-0.35, 0.23, 1.00, 0.50, 0.48),
    (-0.19, 0.25, 1.02, 0.47, 0.45),
    (-0.02, 0.265, 1.035, 0.45, 0.40),
    (0.16, 0.27, 1.035, 0.45, 0.40),
    (0.32, 0.255, 1.01, 0.47, 0.42),
    (0.45, 0.225, 0.96, 0.50, 0.46),
    (0.55, 0.18, 0.88, 0.53, 0.50),
    (0.62, 0.12, 0.77, 0.56, 0.50),
    (0.66, 0.04, 0.66, 0.59, 0.50),
]

LEGS = {"lf": (-0.155, -0.31, -0.07), "rf": (0.155, -0.31, 0.045),
        "lh": (-0.15, 0.43, 0.04), "rh": (0.15, 0.43, -0.07)}

TRUNK = [(0, -0.585, 0.93), (0, -0.645, 0.82), (0, -0.70, 0.67), (0, -0.73, 0.52), (0, -0.745, 0.38),
         (0, -0.755, 0.25), (0, -0.77, 0.14), (0, -0.80, 0.07), (0, -0.845, 0.05)]
TRUNK_R = [0.075, 0.085, 0.075, 0.064, 0.056, 0.05, 0.045, 0.04, 0.034]


def asian_head(b, P):
    # cranium: tall, the twin domes highest, a dent between them; forehead falls almost
    # vertically into the trunk root
    b.add(oriented((0, -0.52, 0.92), (0.19, 0.17, 0.14), pitch=-10, segments=28, rings=20))
    for s in (-1, 1):
        b.add(oriented((s * 0.078, -0.55, 1.005), (0.074, 0.08, 0.068), pitch=-20, segments=22, rings=16))  # domes
        b.add(oriented((s * 0.105, -0.59, 0.85), (0.07, 0.07, 0.10), pitch=-12))      # face sides into the trunk root
        b.add(smooth_tube([(s * 0.075, -0.60, 0.80), (s * 0.085, -0.63, 0.72), (s * 0.09, -0.645, 0.685)],
                          [0.036, 0.035, 0.03], steps=2, sides=14))                   # tusk sheaths
    b.add(oriented((0, -0.6, 0.91), (0.12, 0.06, 0.12), pitch=-20, segments=22, rings=14))  # flat forehead
    b.add(oriented((0, -0.635, 0.695), (0.035, 0.045, 0.028), pitch=25))               # pointed lower lip
    b.add(oriented((0, -0.56, 0.73), (0.095, 0.085, 0.06), pitch=10))                 # lower jaw
    b.add(smooth_tube([(0, -0.36, 0.84), (0, -0.48, 0.88)], [0.19, 0.17], steps=1, sides=18, scale_xy=(0.85, 1.0)))  # neck


def asian_paint(p, n, c):
    # pink, freckled depigmentation on the face below the eyes and the trunk root
    if p.y < -0.55 and 0.6 < p.z < 0.9:
        k = nh.smoothstep(0.9, 0.78, p.z) * nh.smoothstep(0.62, 0.7, p.z)
        fr = 0.5 + 0.5 * noise.noise(p * 90.0)
        c = nh.lerp(c, PINK, 0.4 * k * nh.smoothstep(0.45, 0.7, fr))
    return c


SPEC = dict(
    name="ElephasMaximus",
    body=BODY, legs=LEGS,
    blades=((0.145, -0.31, 0.71), (0.09, 0.14, 0.19)), haunch=((0.145, 0.42, 0.67), (0.085, 0.14, 0.2)),
    leg_top=(0.68, 0.67), knee=(0.33, 0.35), leg_r=((0.098, 0.08, 0.09), (0.102, 0.076, 0.084)),
    toes=(5, 4),
    head=asian_head, trunk=TRUNK, trunk_r=TRUNK_R,
    eye=(0.13, -0.595, 0.865), hollow=((0.13, -0.52, 0.93), 0.05, 0.018),
    mouth=((0.09, -0.60, 0.72), (0.10, -0.56, 0.73)),
    ears=dict(outline=[(0.0, 0.10), (0.10, 0.17), (0.28, 0.19), (0.42, 0.14), (0.47, 0.0), (0.44, -0.16),
                       (0.34, -0.26), (0.22, -0.34), (0.12, -0.42), (0.05, -0.38), (0.02, -0.22), (-0.02, -0.05)],
              scale=0.68, at=(0.18, -0.50, 0.92), yaw=24, roll=4, thick=0.026, cup=0.02, curl=0.012,
              inner=(0.45, 0.38, 0.36), outer=(0.47, 0.43, 0.39), edge=PINK,
              root=((0.145, -0.49, 0.92), (0.035, 0.045, 0.10))),
    tusks=[([(0.085, -0.645, 0.69), (0.095, -0.69, 0.61), (0.11, -0.76, 0.55), (0.12, -0.84, 0.53),
             (0.12, -0.90, 0.56)], [0.03, 0.028, 0.024, 0.017, 0.0])],
    tail=[(0, 0.65, 0.74), (0, 0.69, 0.64), (0, 0.72, 0.51), (0.01, 0.74, 0.41)],
    skin=SKIN, dark=(0.24, 0.21, 0.19), dust=(0.55, 0.48, 0.40),
    paint=asian_paint, tris=11500,
)


def build():
    return build_proboscid(SPEC)


if __name__ == "__main__":
    nh.run(build, "ElephasMaximus", ground=(0.55, 0.48, 0.32), views=((35, 22), (-90, 6), (20, 60), (0, 8)))
