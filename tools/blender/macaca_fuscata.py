"""
Procedural Macaca fuscata (Japanese macaque) (Japan, living) for map colonies.

A stocky Old World monkey walking on all four limbs (digitigrade hands, heels a little off the
ground), with a short stub tail, a thick, shaggy grey-brown winter coat that frames the face
(a fur cap over the crown, full cheek whiskers), and a bare, red face: deep-set brown eyes
under a heavy brow ridge, a short, flat-topped muzzle with a narrow catarrhine nose and a
rounded chin; small bare ears half hidden in the fur.

This file also holds the primate kit (build_primate) used by the other primate scripts of the
same audit batch (cebuella_pygmaea.py, eosimias_sinensis.py, hylobates_lar.py):
a lofted, egg-sectioned trunk, two-bone limbs posed by IK onto the ground, hands and feet with
real fingers and toes, a head assembled from braincase, orbits, brow, muzzle, lips, chin, cheeks
and fur ruffs, fused into one surface; then the orbits are carved and real eyeballs set in
them, lids, cupped ears and nails added crisp, and the coat painted by region.
Everything is in head-and-body lengths (HB = 1). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/macaca_fuscata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MacacaFuscata.fbx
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


# ================================================================ primate kit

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


def stube(points, radii, steps=3, sides=14, scale_xy=None):
    pts = catmull([(*p, r) for p, r in zip(points, radii)], steps)
    return nh.tube([p.xyz for p in pts], [max(0.0, p.w) for p in pts], sides=sides, scale_xy=scale_xy)


def oriented(center, radii, pitch=0.0, yaw=0.0, roll=0.0, seg=18, rings=12):
    bm = nh.uv_ellipsoid((0, 0, 0), radii, segments=seg, rings=rings)
    rot = (Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(roll), 4, "Y")
           @ Matrix.Rotation(math.radians(pitch), 4, "X"))
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Translation(Vector(center)))
    return bm


def along(a, b, radii, seg=16, rings=10):
    """Ellipsoid between a and b (radii = (half width, half thickness)), its long axis a->b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bm = nh.uv_ellipsoid((0, 0, 0), (radii[0], d.length * 0.5, radii[1]), segments=seg, rings=rings)
    q = Vector((0, 1, 0)).rotation_difference(d.normalized())
    nh.transform(bm, q.to_matrix().to_4x4())
    nh.transform(bm, Matrix.Translation((a + b) * 0.5))
    return bm


def loft(rows, sides=32, steps=4, square=0.9, spine=0.25):
    """Closed trunk through cross-sections along a spine. rows: (y, z, half width, dorsal
    extent, ventral extent, widest 0..1). The section plane is perpendicular to the spine;
    'dorsal' is the spine tangent turned up (a horizontal body) or back (an upright one)."""
    rr = catmull(rows, steps)
    bm = bmesh.new()
    rings = []
    for i, r in enumerate(rr):
        y, z, w, dt, db, wide = r
        a0 = rr[max(0, i - 1)]
        a1 = rr[min(len(rr) - 1, i + 1)]
        t = Vector((0, a1[0] - a0[0], a1[1] - a0[1])).normalized()
        dors = Vector((0, -t.z, t.y))
        if dors.z < -0.2:
            dors = -dors
        c = Vector((0, y, z))
        mid = -db + (dt + db) * wide
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            ca, sa = math.cos(a), math.sin(a)
            x = math.copysign(abs(ca) ** square, ca) * w
            x *= 1.0 - spine * max(0.0, sa) ** 2
            u = mid + (dt - mid) * sa if sa >= 0 else mid + (mid + db) * sa
            ring.append(bm.verts.new(c + Vector((x, 0, 0)) + dors * u))
        rings.append(ring)
    for ra, rb in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([ra[k], ra[j], rb[j], rb[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def ik(top, end, a, b, bend):
    """Middle joint of a two-bone limb top->end with segment lengths a, b, bending toward
    'bend' (a direction)."""
    top, end, bend = Vector(top), Vector(end), Vector(bend).normalized()
    d = end - top
    L = d.length
    if L >= a + b - 1e-6:
        return top + d * (a / (a + b))
    u = d.normalized()
    x = (a * a - b * b + L * L) / (2 * L)
    h = math.sqrt(max(0.0, a * a - x * x))
    side = (bend - u * bend.dot(u)).normalized()
    return top + u * x + side * h


def decimate(bm, max_tris, keep=None):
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


class Head:
    """Head-local frame: unit = head length (glabella to occiput), origin at the braincase
    centre, -y forward, z up, pitched by `pitch` degrees (+ = nose up)."""

    def __init__(self, c, size, pitch=0.0):
        self.c, self.k = Vector(c), size
        self.R = Matrix.Rotation(math.radians(pitch), 3, "X")

    def p(self, x, y, z):
        return self.c + self.R @ Vector((x, y, z)) * self.k

    def v(self, x, y, z):
        return (self.R @ Vector((x, y, z))).normalized()

    def local(self, w):
        return (self.R.transposed() @ (Vector(w) - self.c)) / self.k


def ear_shell(outline, thick, cup, rings=6):
    """Lens-shaped cupped ear in local (u back, v up, w out): outline [(u, v)], thick middle,
    the bowl dished in by `cup`, a rolled rim."""
    pts = catmull([(u, v, 0.0) for u, v in outline + outline[:3]], 3)
    m = 3 * len(outline)
    pts = [Vector((p.x, p.y)) for p in pts[3:3 + m]]
    c = sum(pts, Vector((0, 0))) / len(pts)
    span = max((q - c).length for q in pts)
    bm = bmesh.new()

    def pt(rho, k, side):
        q = c + (pts[k] - c) * rho
        bowl = -cup * span * (1.0 - rho * rho) * (1 if side > 0 else 1)
        w = side * 0.5 * thick * (0.35 + 0.65 * math.sqrt(max(0.0, 1 - rho * rho)))
        rim = 0.25 * thick * math.exp(-((rho - 0.9) / 0.08) ** 2)
        return (q.x, q.y, w + bowl + rim * side)

    grids = {}
    for side in (1, -1):
        cen = bm.verts.new(pt(0.0, 0, side))
        grid = [[bm.verts.new(pt(i / rings, k, side)) for k in range(m)] for i in range(1, rings + 1)]
        grids[side] = (cen, grid)
    for side in (1, -1):
        cen, grid = grids[side]
        for k in range(m):
            j = (k + 1) % m
            f = [cen, grid[0][k], grid[0][j]]
            bm.faces.new(f[::-1] if side < 0 else f)
            for i in range(rings - 1):
                q = [grid[i][k], grid[i + 1][k], grid[i + 1][j], grid[i][j]]
                bm.faces.new(q[::-1] if side < 0 else q)
    ra, rb = grids[1][1][-1], grids[-1][1][-1]
    for k in range(m):
        j = (k + 1) % m
        bm.faces.new([ra[k], rb[k], rb[j], ra[j]])
    nh.outward(bm)
    return bm


def eyeball(center, r, gaze, iris, iris_r=0.62, pupil_r=0.3, sclera=(0.10, 0.07, 0.05)):
    """A sphere painted pupil / iris / sclera round the gaze direction."""
    g = Vector(gaze).normalized()
    bm = nh.uv_ellipsoid((0, 0, 0), (r, r, r), segments=24, rings=18)
    # pole along the gaze, so the pupil and iris edges follow the rings (clean circles)
    nh.transform(bm, Vector((0, 0, 1)).rotation_difference(g).to_matrix().to_4x4())
    nh.transform(bm, Matrix.Translation(Vector(center)))
    cp, ci = math.cos(pupil_r), math.cos(iris_r)

    def col(co, n):
        d = (Vector(co) - Vector(center)).normalized().dot(g)
        if d > cp:
            return (0.01, 0.01, 0.01)
        if d > ci:
            t = (d - ci) / (cp - ci)
            return nh.lerp(tuple(c * 0.7 for c in iris), iris, t)
        return sclera
    return bm, col


DEFAULT = dict(
    name="Primate",
    # trunk sections (y, z, half width, dorsal, ventral, widest)
    body=[(-0.40, 0.62, 0.08, 0.06, 0.08, 0.5), (-0.30, 0.60, 0.14, 0.10, 0.13, 0.5),
          (-0.12, 0.60, 0.15, 0.10, 0.12, 0.5), (0.08, 0.60, 0.14, 0.09, 0.10, 0.5),
          (0.25, 0.60, 0.14, 0.09, 0.10, 0.5), (0.36, 0.58, 0.10, 0.07, 0.08, 0.5)],
    shoulder=(0.10, -0.28, 0.60), hip=(0.10, 0.26, 0.58),
    arm=(0.26, 0.26), hand=(0.16, 0.05), leg=(0.30, 0.28), foot=(0.24, 0.055),
    arm_r=(0.05, 0.04, 0.03), leg_r=(0.07, 0.05, 0.03),
    stride=0.07, fore_x=1.0, hind_x=1.0, wrist_up=0.08, heel_up=0.07,
    biped=False, arm_pose=None,
    fingers=4, digit_r=0.011, thumb=True, claws=False, nail=(0.20, 0.16, 0.13),
    neck=[(0, -0.36, 0.66), (0, -0.46, 0.72)], neck_r=(0.08, 0.07),
    head_c=(0, -0.56, 0.76), head=0.22, pitch=0.0,
    cran=(0.45, 0.52, 0.45), cran_c=(0, 0.06, 0.07),
    face_w=0.36, orbit=(0.17, -0.40, 0.05), eye_r=0.075, eye_sink=0.6, eye_fwd=0.9,
    brow=0.05, brow_z=0.13, iris=(0.42, 0.24, 0.08), sclera=(0.12, 0.08, 0.05), lid_col=None,
    iris_r=0.75, pupil_r=0.36, lid=0.09, eye_cast="back",
    muzzle=(0.22, 0.20, 0.16), muzzle_c=(0, -0.56, -0.18), muzzle_tilt=0.0,
    nose=(0.06, 0.05), nose_z=-0.02, nostril="cat",
    chin=(0.15, 0.12, 0.09), chin_c=(0, -0.55, -0.34),
    cheek=(0.16, 0.14, 0.13), cheek_c=(0.2, -0.32, -0.16),
    jaw_c=(0, -0.2, -0.28), jaw=(0.26, 0.3, 0.14),
    ear=None,          # dict(c=(x, y, z) head-local, size, outline, cup, yaw, pitch, col)
    ruff=[],           # extra fur shells: (head-local centre, radii, pitch)
    tail=None,         # dict(pts=[...], r=[...]) body-space
    fur=0.012, fur_freq=9.0, face_fur=0.0, head_fur=1.0,
    coat=(0.5, 0.45, 0.4), back=None, belly=(0.6, 0.55, 0.5), belly_amt=0.6,
    limb=None, hand_col=None, face_col=(0.7, 0.45, 0.4),
    face_mask=(0.30, 0.36, -0.22, 0.95),   # bare face: half width, half height, centre z, front y limit
    ring=None,         # (colour, width): a pale fur ring round the bare face
    paint=None,        # paint(p, n, K, c) -> rgb (species touches over the default)
    voxel=0.006, smooth=6, max_tris=9500, roughness=0.8,
)


class Kit:
    def __init__(self, S):
        self.S = S
        self.H = Head(S["head_c"], S["head"], S["pitch"])
        self.eyes = []
        self.tail_pts = []
        self.feet = []

    # ---------------------------------------------------------- parts
    def trunk(self, b):
        S = self.S
        b.add(loft(S["body"]), S["coat"])
        b.add(stube(S["neck"], list(S["neck_r"]), steps=3, sides=16), S["coat"])

    def limb(self, b, top, end, seg, radii, bend, hand, front, x):
        S = self.S
        mid = ik(top, end, seg[0], seg[1], bend)
        r0, r1, r2 = radii
        b.add(stube([top, (top + mid) * 0.5, mid], [r0, r0 * 0.92, r1], steps=2, sides=14), S["coat"])
        b.add(stube([mid, (mid + end) * 0.5, end], [r1, r1 * 0.9, r2], steps=2, sides=14), S["coat"])
        b.add(along(top + (mid - top) * 0.15, top + (mid - top) * 0.75, (r0 * 1.15, r0 * 1.15)), S["coat"])
        b.add(along(mid + (end - mid) * 0.05, mid + (end - mid) * 0.55, (r1 * 1.1, r1 * 1.05)), S["coat"])
        return mid

    def hand_on_ground(self, b, wrist, length, width, front, sx):
        """Palm / sole from the wrist (ankle) forward and down to the ground; digits fan out
        in front. Returns the fingertip points (for nails)."""
        S = self.S
        tipy = wrist.y - length
        palm_end = Vector((wrist.x, wrist.y - length * 0.55, width * 0.35))
        b.add(stube([wrist, (wrist + palm_end) * 0.5, palm_end], [width * 0.55, width * 0.6, width * 0.55],
                    steps=2, sides=12, scale_xy=(1.0, 0.6)), S["coat"])
        tips = []
        n = S["fingers"]
        dr = S["digit_r"]
        for i in range(n):
            f = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
            base = palm_end + Vector((f * width * 0.45, 0.0, -width * 0.05))
            ln = length * 0.45 * (1.0 - 0.18 * abs(f) - (0.08 if (f * sx) > 0.6 else 0.0))
            tip = Vector((base.x + f * width * 0.25, base.y - ln, dr * 0.9))
            midp = (base + tip) * 0.5 + Vector((0, 0, dr * 0.6))
            b.add(stube([base, midp, tip], [dr * 1.15, dr, dr * 0.85], steps=2, sides=8), S["coat"])
            tips.append((tip, (tip - midp).normalized()))
        if S["thumb"]:
            base = wrist + Vector((-sx * width * 0.45, -length * 0.3, -width * 0.1))
            tip = Vector((base.x - sx * width * 0.35, base.y - length * 0.28, dr * 0.9))
            b.add(stube([base, tip], [dr * 1.25, dr * 0.9], steps=1, sides=8), S["coat"])
            tips.append((tip, (tip - base).normalized()))
        return tips

    def quad_limbs(self, b):
        S = self.S
        for sx in (-1, 1):
            # left fore and right hind forward
            st = S["stride"] * (1 if sx < 0 else -1)
            sh = Vector((sx * S["shoulder"][0], S["shoulder"][1], S["shoulder"][2]))
            hp = Vector((sx * S["hip"][0], S["hip"][1], S["hip"][2]))
            hl, hw = S["hand"]
            fl, fw = S["foot"]
            # fore: hand flat in front of the wrist
            wrist = Vector((sx * S["shoulder"][0] * S["fore_x"], sh.y + st, S["wrist_up"] * hl + hw * 0.3))
            wrist.y += hl * 0.15
            self.limb(b, sh, wrist, S["arm"], S["arm_r"], (0, 1, 0.1), None, True, sx)
            tips = self.hand_on_ground(b, wrist, hl, hw, True, sx)
            self.feet.append(tips)
            ank = Vector((sx * S["hip"][0] * S["hind_x"], hp.y - st + fl * 0.35, S["heel_up"] * fl + fw * 0.3))
            self.limb(b, hp, ank, S["leg"], S["leg_r"], (0, -1, 0.05), None, False, sx)
            tips = self.hand_on_ground(b, ank, fl, fw, False, sx)
            self.feet.append(tips)

    def head(self, b):
        S, H = self.S, self.H
        c = S["coat"]
        b.add(oriented(H.p(*S["cran_c"]), tuple(v * H.k for v in S["cran"]), pitch=S["pitch"], seg=28, rings=20), c)
        fw = S["face_w"]
        ox, oy, oz = S["orbit"]
        # face plate carrying the orbits
        b.add(oriented(H.p(0, oy + 0.06, oz - 0.03), (fw * H.k, 0.16 * H.k, (S["brow_z"] + 0.14) * H.k),
                       pitch=S["pitch"], seg=24, rings=16), c)
        # brow ridge: one bar over both orbits
        if S["brow"] > 0:
            bz = oz + S["brow_z"]
            pts = [H.p(-ox * 1.75, oy + 0.08, bz - 0.04), H.p(-ox * 0.9, oy - 0.02, bz + 0.01),
                   H.p(0, oy - 0.01, bz - 0.01), H.p(ox * 0.9, oy - 0.02, bz + 0.01), H.p(ox * 1.75, oy + 0.08, bz - 0.04)]
            r = S["brow"] * H.k
            b.add(stube(pts, [r * 0.6, r, r * 0.8, r, r * 0.6], steps=3, sides=10), c)
        # muzzle, nose, chin, cheeks, jaw
        mw, ml, mh = S["muzzle"]
        b.add(oriented(H.p(*S["muzzle_c"]), (mw * H.k, ml * H.k, mh * H.k), pitch=S["pitch"] + S["muzzle_tilt"],
                       seg=22, rings=14), c)
        b.add(oriented(H.p(*S["chin_c"]), tuple(v * H.k for v in S["chin"]), pitch=S["pitch"], seg=18, rings=12), c)
        b.add(oriented(H.p(*S["jaw_c"]), tuple(v * H.k for v in S["jaw"]), pitch=S["pitch"], seg=18, rings=12), c)
        for sx in (-1, 1):
            cc = S["cheek_c"]
            b.add(oriented(H.p(sx * cc[0], cc[1], cc[2]), tuple(v * H.k for v in S["cheek"]), pitch=S["pitch"],
                           seg=16, rings=12), c)
        nw, nl = S["nose"]
        if nw > 0:
            mc = Vector(S["muzzle_c"])
            tip = Vector((0, mc.y - ml * 0.92, mc.z + mh * 0.35 + S["nose_z"]))
            b.add(oriented(H.p(*tip), (nw * H.k, nl * H.k, nw * 0.8 * H.k), pitch=S["pitch"], seg=14, rings=10), c)
            # the nose bridge from the brow down to the nose
            b.add(stube([H.p(0, oy + 0.02, oz + 0.02), H.p(*(tip + Vector((0, 0.04, 0.03))))],
                        [nw * 0.75 * H.k, nw * 0.8 * H.k], steps=1, sides=10), c)
        for rc, rr, rp in S["ruff"]:
            b.add(oriented(H.p(*rc), tuple(v * H.k for v in rr), pitch=S["pitch"] + rp, seg=18, rings=12), c)
            if rc[0] != 0:
                b.add(oriented(H.p(-rc[0], rc[1], rc[2]), tuple(v * H.k for v in rr), pitch=S["pitch"] + rp,
                               seg=18, rings=12), c)

    def tail(self, b):
        T = self.S["tail"]
        if not T:
            return
        pts = [Vector(p) for p in T["pts"]]
        b.add(stube(pts, T["r"], steps=4, sides=12), self.S["coat"])
        self.tail_pts = catmull(pts, 4)

    # ---------------------------------------------------------- face carving
    def carve(self, bm):
        """Sinks the orbits: skin in front of each eyeball is pushed back so the eye sits in a
        socket under the brow; a mouth line is grooved; nostrils pitted."""
        S, H = self.S, self.H
        bm.normal_update()
        tree = BVHTree.FromBMesh(bm)
        ox, oy, oz = S["orbit"]
        r = S["eye_r"] * H.k
        fwd = H.v(0, -1, 0)
        self.eyes = []
        for sx in (-1, 1):
            # eye axis: forward, turned out a little (eye_fwd 1 = straight ahead)
            out = math.acos(max(-1, min(1, S["eye_fwd"])))
            gaze = H.v(sx * math.sin(out), -math.cos(out), 0.0)
            if S["eye_cast"] == "orbit":   # aim the ray so the eye lands on the orbit point itself
                base = H.p(sx * ox, oy, oz) - gaze * 0.3 * H.k
            else:                          # older: cast from behind the orbit (drifts outward)
                base = H.p(sx * ox, oy + 0.25, oz)
            hit, n, _i, _d = tree.ray_cast(base - gaze * 0.0 + Vector((0, 0, 0)), gaze)
            if hit is None:
                hit = H.p(sx * ox, oy, oz)
            centre = hit - gaze * r * S["eye_sink"]
            self.eyes.append((centre, gaze, sx))
        mz = S["chin_c"][2] + S["chin"][2] * 0.8
        for v in bm.verts:
            q = H.local(v.co)
            if q.y > 0.1:
                continue
            for centre, gaze, sx in self.eyes:
                rel = v.co - centre
                ahead = rel.dot(gaze)
                lat = (rel - gaze * ahead).length
                if ahead < -r * 0.3 or lat > r * 1.9:
                    continue
                # the opening: skin no further forward than half the ball; a soft socket round it
                limit = r * 0.45 + r * 1.2 * nh.smoothstep(r * 0.8, r * 1.9, lat)
                if ahead > limit:
                    v.co -= gaze * (ahead - limit)
            # mouth line: a groove along the lip seam
            if S["nostril"] is not None and q.y < S["muzzle_c"][1] - S["muzzle"][1] * 0.2:
                t = math.exp(-((q.z - mz) / 0.014) ** 2) * nh.smoothstep(S["muzzle"][0] * 1.05, S["muzzle"][0] * 0.4, abs(q.x))
                v.co -= v.normal * 0.014 * H.k * t
        bm.normal_update()

    # ---------------------------------------------------------- paint
    def face_amt(self, p):
        S, H = self.S, self.H
        q = H.local(p)
        hw, hh, cz, fy = S["face_mask"]
        if q.y > fy * 0 + 0.0 and q.y > -0.18:
            return 0.0
        e = (q.x / hw) ** 2 + ((q.z - cz) / hh) ** 2
        return nh.smoothstep(1.0, 0.7, e) * nh.smoothstep(-0.12, -0.3, q.y)

    def colour(self, p, n):
        S = self.S
        c = S["coat"]
        back = S["back"] or tuple(v * 0.8 for v in c)
        up = n.z
        top = nh.smoothstep(0.2, 0.9, up) * nh.smoothstep(S["body"][0][1] * 0.7, S["body"][0][1], p.z)
        c = nh.lerp(c, back, 0.7 * top)
        c = nh.lerp(c, S["belly"], S["belly_amt"] * nh.smoothstep(-0.2, -0.75, up)
                    * nh.smoothstep(S["body"][0][1] * 0.25, S["body"][0][1] * 0.6, p.z))
        if S["limb"]:
            c = nh.lerp(c, S["limb"], nh.smoothstep(S["shoulder"][2] * 0.6, S["shoulder"][2] * 0.25, p.z))
        if S["hand_col"]:
            c = nh.lerp(c, S["hand_col"], nh.smoothstep(0.10, 0.03, p.z))
        f = self.face_amt(p)
        if S["ring"] and f < 1.0:
            q = self.H.local(p)
            hw, hh, cz, fy = S["face_mask"]
            e = math.sqrt((q.x / hw) ** 2 + ((q.z - cz) / hh) ** 2)
            rc, rw = S["ring"]
            ring = nh.smoothstep(1.0 + rw * 1.6, 1.0 + rw * 0.6, e) * nh.smoothstep(0.1, -0.2, q.y)
            c = nh.lerp(c, rc, ring)
        if S["paint"]:
            c = S["paint"](p, n, self, c)
        c = nh.lerp(c, S["face_col"], f)
        # fur streaks
        m = noise.noise(Vector((p.x * 30, p.y * 30, p.z * 8)))
        k = 1.0 + 0.10 * m * (1.0 - f)
        return tuple(max(0.0, v * k) for v in c)

    def fur(self, bm):
        S = self.S
        if S["fur"] <= 0:
            return
        bm.normal_update()
        offs = []
        for v in bm.verts:
            f = self.face_amt(v.co)
            if v.co.z < 0.03:
                continue
            q = v.co * S["fur_freq"]
            clump = 0.5 + 0.5 * noise.noise(q)
            fine = 0.5 + 0.5 * noise.noise(q * 3.1 + Vector((3, 1, 2)))
            # bare face and eyes: no fur bulge over them; the head's fur is shorter (head_fur)
            q = self.H.local(v.co)
            bare = f
            r = S["eye_r"] * self.H.k
            for centre, _g, _sx in self.eyes:
                bare = max(bare, nh.smoothstep(r * 3.2, r * 1.6, (v.co - centre).length))
            head = nh.smoothstep(0.75, 0.5, q.length)
            amt = S["fur"] * (0.55 * clump + 0.45 * fine) * (1.0 - bare) * (1.0 - head * (1.0 - S["head_fur"]))
            amt *= nh.smoothstep(0.02, 0.08, v.co.z)
            offs.append((v, v.normal * amt))
        for v, o in offs:
            v.co += o
        bm.normal_update()

    # ---------------------------------------------------------- details
    def details(self, mb):
        S, H = self.S, self.H
        r = S["eye_r"] * H.k
        lid = S["lid_col"] or tuple(v * 0.6 for v in S["face_col"])
        for centre, gaze, sx in self.eyes:
            bm, col = eyeball(centre, r, gaze, S["iris"], iris_r=S["iris_r"], pupil_r=S["pupil_r"], sclera=S["sclera"])
            mb.add(bm, col)
            # lids: a thin torus-like ring round the opening, thicker above
            up = H.v(0, 0, 1)
            side = gaze.cross(up).normalized()
            up2 = side.cross(gaze).normalized() * -1
            if up2.z < 0:
                up2 = -up2
            ring = []
            for k in range(13):
                a = k / 12 * math.tau
                ring.append(centre + gaze * r * 0.55 + (side * math.cos(a) * 1.0 + up2 * math.sin(a) * 0.9) * r * 0.86)
            rads = [r * S["lid"] * (1.0 + 0.8 * max(0.0, math.sin(k / 12 * math.tau))) for k in range(13)]
            mb.add(nh.tube(ring, rads, sides=8, cap_start=False, cap_end=False), lid)
        ear = S["ear"]
        if ear:
            for sx in (-1, 1):
                bm = ear_shell(ear["outline"], ear.get("thick", 0.05), ear.get("cup", 0.25))
                k = ear["size"] * H.k
                nh.transform(bm, Matrix.Scale(k, 4))
                # local u back, v up, w out -> x out, y back, z up
                rot = Matrix(((0, 0, sx), (1, 0, 0), (0, 1, 0))).to_4x4()
                nh.transform(bm, rot)
                nh.transform(bm, Matrix.Rotation(math.radians(-sx * ear.get("yaw", 20)), 4, "Z"))
                nh.transform(bm, Matrix.Rotation(math.radians(ear.get("tilt", 0)), 4, "X"))
                nh.transform(bm, Matrix.Rotation(math.radians(S["pitch"]), 4, "X"))
                ec = ear["c"]
                nh.transform(bm, Matrix.Translation(H.p(sx * ec[0], ec[1], ec[2])))
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                ecol, icol = ear["col"], ear.get("inner", ear["col"])
                mb.add(bm, lambda co, n, sx=sx: nh.lerp(ecol, icol, nh.smoothstep(0.2, -0.4, n.x * sx)))
        for tips in self.feet:
            for tip, d in tips:
                dr = S["digit_r"]
                if S["claws"]:
                    mb.add(nh.tube([tip - d * dr * 0.3, tip + d * dr * 1.6 + Vector((0, 0, -dr * 0.6))],
                                   [dr * 0.6, 0.0], sides=6), S["nail"])
                else:
                    mb.add(oriented(tip + d * dr * 0.35 + Vector((0, 0, dr * 0.45)), (dr * 0.7, dr * 0.75, dr * 0.25),
                                    seg=8, rings=6), S["nail"])

    def keep(self, co):
        q = self.H.local(co)
        face = nh.smoothstep(0.2, -0.1, q.y) * nh.smoothstep(1.2, 0.8, Vector((q.x, q.y + 0.3, q.z)).length)
        hands = nh.smoothstep(0.06, 0.02, co.z) * 0.6
        return max(face, hands)


def build_primate(S, extra=None, more=None):
    """S: dict over DEFAULT. extra(b, K): more shells before fusing; more(mb, K): crisp parts."""
    S = dict(DEFAULT, **S)
    K = Kit(S)
    b = nh.MeshBuilder()
    K.trunk(b)
    if S["biped"]:
        S["arm_pose"](b, K)
    else:
        K.quad_limbs(b)
    K.head(b)
    K.tail(b)
    if extra:
        extra(b, K)
    fused = b.fuse(voxel=S["voxel"], smooth=S["smooth"], smooth_factor=0.5)
    K.carve(fused)
    K.fur(fused)
    fused = decimate(fused, S["max_tris"], keep=K.keep)
    mb = nh.MeshBuilder()
    mb.add(fused, K.colour)
    K.details(mb)
    if more:
        more(mb, K)
    obj = mb.to_object(S["name"], roughness=S["roughness"])
    nh.ground_to_zero(obj)
    zs = [v.co.z for v in obj.data.vertices]
    top = max(zs)
    print(f"{S['name']}: height {top:.3f}, tris {sum(len(p.vertices) - 2 for p in obj.data.polygons)}")
    return obj


# ================================================================ Japanese macaque

COAT = (0.56, 0.51, 0.44)
BACK = (0.47, 0.41, 0.33)
BELLY = (0.70, 0.66, 0.60)
RED = (0.80, 0.36, 0.34)


def macaque_paint(p, n, K, c):
    H = K.H
    q = H.local(p)
    # shaggy streaks and a warmer crown cap
    s_ = noise.noise(Vector((p.x * 22, p.y * 22, p.z * 6)))
    c = nh.lerp(c, BACK, 0.3 * nh.smoothstep(0.0, 0.6, s_))
    if q.z > 0.2 and q.y > -0.35:
        c = nh.lerp(c, (0.52, 0.44, 0.34), 0.5 * nh.smoothstep(0.2, 0.45, q.z))
    # pale cheek whiskers framing the face
    side = nh.smoothstep(0.22, 0.32, abs(q.x)) * nh.smoothstep(-0.05, -0.25, q.y) * nh.smoothstep(0.1, -0.1, q.z)
    c = nh.lerp(c, BELLY, 0.45 * side)
    # the red bare face: forehead to chin, widest across the eyes, the nose and upper lip
    if q.y < -0.1:
        e1 = (q.x / 0.21) ** 2 + ((q.z - 0.04) / 0.14) ** 2
        e2 = (q.x / 0.12) ** 2 + ((q.z + 0.16) / 0.22) ** 2
        f = max(nh.smoothstep(1.0, 0.7, e1), nh.smoothstep(1.0, 0.7, e2)) * nh.smoothstep(-0.1, -0.24, q.y)
        c = nh.lerp(c, RED, f)
    return c


TAIL = [(0, 0.33, 0.62), (0, 0.39, 0.60), (0, 0.43, 0.555), (0, 0.445, 0.50)]

SPEC = dict(
    name="MacacaFuscata",
    body=[(-0.38, 0.67, 0.138, 0.097, 0.108, 0.5),
          (-0.29, 0.625, 0.178, 0.13, 0.162, 0.5),
          (-0.12, 0.615, 0.184, 0.135, 0.162, 0.5),
          (0.05, 0.625, 0.161, 0.13, 0.14, 0.48),
          (0.19, 0.635, 0.149, 0.124, 0.13, 0.5),
          (0.3, 0.625, 0.127, 0.108, 0.108, 0.5),
          (0.36, 0.61, 0.052, 0.049, 0.049, 0.5)],
    shoulder=(0.125, -0.26, 0.60), hip=(0.10, 0.24, 0.61),
    arm=(0.27, 0.26), hand=(0.16, 0.06), leg=(0.30, 0.29), foot=(0.25, 0.065),
    arm_r=(0.065, 0.05, 0.032), leg_r=(0.085, 0.058, 0.035),
    stride=0.08, wrist_up=0.12, heel_up=0.12,
    digit_r=0.012, claws=False, nail=(0.30, 0.24, 0.20),
    neck=[(0, -0.30, 0.66), (0, -0.46, 0.68)], neck_r=(0.13, 0.11),
    head_c=(0, -0.56, 0.70), head=0.23, pitch=0.0,
    cran=(0.45, 0.52, 0.45), cran_c=(0, 0.06, 0.07),
    face_w=0.36, orbit=(0.115, -0.42, 0.03), eye_r=0.052, eye_sink=1.25, eye_cast="orbit", eye_fwd=0.95,
    brow=0.075, brow_z=0.11, iris=(0.45, 0.28, 0.10), sclera=(0.16, 0.10, 0.07),
    muzzle=(0.19, 0.12, 0.14), muzzle_c=(0, -0.47, -0.19), muzzle_tilt=-5.0,
    nose=(0.04, 0.03), nose_z=-0.03, nostril="cat",
    chin=(0.13, 0.09, 0.085), chin_c=(0, -0.48, -0.33),
    cheek=(0.16, 0.15, 0.15), cheek_c=(0.21, -0.30, -0.16),
    jaw_c=(0, -0.22, -0.30), jaw=(0.27, 0.30, 0.15),
    ear=dict(c=(0.40, 0.02, 0.06), size=0.24, yaw=15, tilt=-5, cup=0.2, thick=0.05,
             outline=[(0.0, 0.0), (0.15, 0.05), (0.4, 0.35), (0.48, 0.7), (0.35, 0.92), (0.15, 0.95),
                      (0.03, 0.7), (-0.02, 0.35)],
             col=(0.62, 0.40, 0.36), inner=(0.72, 0.45, 0.42)),
    ruff=[((0.34, -0.12, -0.08), (0.16, 0.24, 0.32), 0.0),       # cheek whiskers
          ((0.0, -0.33, 0.0), (0.30, 0.12, 0.24), 0.0),         # flat upper face round the orbits
          ((0.0, 0.30, -0.14), (0.38, 0.30, 0.30), 0.0)],       # nape
    tail=dict(pts=TAIL, r=[0.05, 0.045, 0.04, 0.032]),
    fur=0.026, fur_freq=18.0, head_fur=0.35,
    coat=COAT, back=BACK, belly=BELLY, belly_amt=0.6, hand_col=(0.40, 0.33, 0.28),
    face_col=RED, face_mask=(0.12, 0.1, -0.1, 0.95),
    paint=macaque_paint, voxel=0.007, max_tris=8500,
)


def build():
    return build_primate(SPEC)


if __name__ == "__main__":
    nh.run(build, "MacacaFuscata", ground=(0.42, 0.45, 0.32), views=((35, 20), (-90, 5), (150, 35)))
