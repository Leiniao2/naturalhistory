"""
Sauropod body-plan builder (model-iterate skill): one smooth lofted spine from the tail tip
through the trunk and neck into the skull, column legs with the real sauropod feet (a
horseshoe manus with or without the thumb claw, a hind foot with three big outward claws),
muscle masses at the shoulders, thighs and tail base, a lofted head with sunk eyes, lids and
nostrils, pebbly skin, and optional midline spines (diplodocids) or osteoderms (titanosaurs).

Units are metres / 10 (a 30 m animal is 3 units long). The animal faces -Y, stands on z = 0,
and the spine lies in the x = 0 plane. Species scripts fill a Spec with measured rows and call
run(spec). Rows:

  spine: (y, z, half width, half height above, half height below), tail tip -> back of skull
  head:  same, relative to the back of the skull, y < 0 forward, before head_pitch is applied
  legs:  Leg(x, y, joints=[(dy, z, r) ...] from the hip/shoulder down to the sole)

Opt-in extras (defaults keep every species unchanged):
  Leg.splay   sideways offset of the joints, outward on each side: a float (the sole's offset,
              growing linearly with the drop from the top joint) or a per-joint list of dx;
              0 = vertical columns. For wide-gauge titanosaurs.
  Spec.crisp  crisp(mb, spec, ctx, tree): species-specific crisp details added after details()
              (club spikes, tooth rows, bony plates) without copying build().
"""

import math
from dataclasses import dataclass, field
from typing import Callable, Optional

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

import nh_model as nh

CLAW = (0.20, 0.17, 0.14)
NAIL = (0.30, 0.27, 0.22)
PUPIL = (0.03, 0.02, 0.02)


@dataclass
class Leg:
    x: float
    y: float
    joints: list                 # (dy, z, r) from the top of the limb to the sole, right side
    front: bool = False
    muscle: Optional[tuple] = None   # (dx, dy, z, rx, ry, rz) mass over the top of the limb
    splay: object = 0.0              # outward x offset: float at the sole (linear in drop) or per-joint list


@dataclass
class Spec:
    name: str
    spine: list
    head: list
    hind: Leg
    fore: Leg
    head_pitch: float = 20.0          # nose-down degrees
    head_extras: list = field(default_factory=list)   # (dy, dz, rx, ry, rz, pitch) head-local ellipsoids
    blobs: list = field(default_factory=list)          # (x, y, z, rx, ry, rz, mirror) body ellipsoids
    stride: float = 0.05              # left/right fore and hind feet offset (walking pose)
    thumb_claw: bool = True           # titanosaurs had lost the manus claw
    hind_claws: int = 3
    claw_len: float = 0.06
    eye: tuple = (0.30, 0.86, 0.25, 0.012)   # (fraction along the head, x of half width, z of half height, radius)
    nostril: Optional[tuple] = (0.62, 0.45, 0.85, 0.010)  # (fraction, x frac, z frac, radius) dark spot
    spines: Optional[tuple] = None    # (s0, s1, count, base height, height per hh, colour) midline spines
    osteoderms: int = 0               # scattered low bumps on the back and flanks (titanosaurs)
    back: tuple = (0.36, 0.33, 0.28)
    flank: tuple = (0.50, 0.47, 0.41)
    belly: tuple = (0.78, 0.74, 0.64)
    band: tuple = (0.26, 0.24, 0.21)
    band_freq: float = 0.0            # transverse bands along y (0 = none)
    band_amt: float = 0.4
    spot_scale: float = 0.0
    mottle: float = 0.3
    throat: bool = True               # pale underside of the neck
    paint: Optional[Callable] = None  # paint(co, n, c) -> c, applied last
    crisp: Optional[Callable] = None  # crisp(mb, spec, ctx, tree): extra crisp details after details()
    pebble: float = 0.0014
    tubercle: float = 0.003
    neck_folds: float = 0.0025
    mouth_groove: float = 0.005
    lip: float = 0.25                 # lip line height: fraction of the lower half height below the head axis
    neck_base_y: Optional[float] = None   # y of the neck base: skin folds just in front of it
    voxel: float = 0.011
    fine_head: bool = True            # decimate the head less than the body
    max_tris: int = 18000
    sides: int = 24


# ---------------------------------------------------------------- geometry helpers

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


def loft(rows, steps=4, sides=24, xform=None):
    """rows (y, z, hw, ht, hb) in the x = 0 plane, resampled smoothly; rings perpendicular to
    the path, the upper and lower half heights separate. A zero width closes the end."""
    pts = catmull([Vector((0.0,) + tuple(r)) for r in rows], steps)   # (x=0, y, z, hw, ht, hb)
    bm = bmesh.new()
    cs = [Vector((0.0, p[1], p[2])) for p in pts]
    if xform is not None:
        cs = [xform @ c for c in cs]
    side = Vector((1, 0, 0))
    rings = []
    for i, p in enumerate(pts):
        c = cs[i]
        fwd = (cs[min(i + 1, len(cs) - 1)] - cs[max(i - 1, 0)]).normalized()
        up = fwd.cross(side).normalized()
        hw, ht, hb = max(0.0, p[3]), max(0.0, p[4]), max(0.0, p[5])
        if hw <= 1e-6:
            rings.append([bm.verts.new(c)])
            continue
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            s = math.sin(a)
            ring.append(bm.verts.new(c + side * math.cos(a) * hw + up * s * (ht if s > 0 else hb)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for k in range(sides):
                bm.faces.new([a[0], b[k], b[(k + 1) % sides]])
        elif len(b) == 1:
            for k in range(sides):
                bm.faces.new([a[k], a[(k + 1) % sides], b[0]])
        else:
            for k in range(sides):
                j = (k + 1) % sides
                bm.faces.new([a[k], a[j], b[j], b[k]])
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def smooth_tube(points, radii, steps=4, sides=16):
    pts = catmull([(*p, r) for p, r in zip(points, radii)], steps)
    return nh.tube([p.xyz for p in pts], [max(0.0, p.w) for p in pts], sides=sides)


def oriented(center, radii, pitch=0.0, yaw=0.0, segments=20, rings=14):
    bm = nh.uv_ellipsoid((0, 0, 0), radii, segments=segments, rings=rings)
    rot = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(pitch), 4, "X")
    nh.transform(bm, rot)
    nh.transform(bm, Matrix.Translation(Vector(center)))
    return bm


def sample_rows(rows, y):
    """(z, hw, ht, hb) of a row list at y by linear interpolation."""
    rs = sorted(rows, key=lambda r: r[0])
    if y <= rs[0][0]:
        return rs[0][1:]
    for a, b in zip(rs, rs[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / max(1e-6, b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * t for i in range(1, 5))
    return rs[-1][1:]


# ---------------------------------------------------------------- the animal

class Ctx:
    def __init__(self, spec):
        self.spec = spec
        sb = spec.spine[-1]
        self.skull = Vector((0.0, sb[0], sb[1]))
        self.head_m = Matrix.Translation(self.skull) @ Matrix.Rotation(math.radians(spec.head_pitch), 4, "X")

    def head_pt(self, x, dy, dz):
        return self.head_m @ Vector((x, dy, dz))

    def head_dir(self, v):
        return (self.head_m.to_3x3() @ Vector(v)).normalized()

    def head_at(self, f):
        """(dy, dz, hw, ht, hb) of the head at fraction f from the back of the skull to the tip."""
        rows = self.spec.head
        L = -rows[-1][0]
        y = -f * L
        for a, b in zip(rows, rows[1:]):
            if b[0] <= y <= a[0]:
                t = (a[0] - y) / max(1e-6, a[0] - b[0])
                return (y,) + tuple(a[i] + (b[i] - a[i]) * t for i in range(1, 5))
        return (y,) + tuple(rows[-1][1:])


def leg_splay(leg: Leg, i):
    """Outward x offset of joint i (0 unless the species sets Leg.splay)."""
    s = leg.splay
    if not s:
        return 0.0
    if isinstance(s, (list, tuple)):
        return s[i]
    z0, z1 = leg.joints[0][1], leg.joints[-1][1]
    return s * (z0 - leg.joints[i][1]) / max(1e-6, z0 - z1)


def leg_points(leg: Leg, sx, phase):
    pts, radii = [], []
    n = len(leg.joints)
    for i, (dy, z, r) in enumerate(leg.joints):
        w = (i / (n - 1)) ** 1.2      # the hip stays put, the foot moves the most
        pts.append((sx * (leg.x + leg_splay(leg, i)), leg.y + dy + phase * w, z))
        radii.append(r)
    return pts, radii


def build_body(spec: Spec, ctx: Ctx):
    b = nh.MeshBuilder()
    b.add(loft(spec.spine, steps=4, sides=spec.sides), (0.5, 0.5, 0.5))
    b.add(loft(spec.head, steps=3, sides=spec.sides - 4, xform=ctx.head_m), (0.5, 0.5, 0.5))
    for dy, dz, rx, ry, rz, pitch in spec.head_extras:
        bm = oriented((0, 0, 0), (rx, ry, rz), pitch=pitch, segments=16, rings=10)
        nh.transform(bm, ctx.head_m @ Matrix.Translation(Vector((0, dy, dz))))
        b.add(bm, (0.5, 0.5, 0.5))
    for x, y, z, rx, ry, rz, mir in spec.blobs:
        for sx in ((1, -1) if mir else (1,)):
            b.add(oriented((sx * x, y, z), (rx, ry, rz)), (0.5, 0.5, 0.5))
    for leg, sign in ((spec.hind, 1), (spec.fore, -1)):
        for sx in (1, -1):
            phase = spec.stride * sx * sign
            pts, radii = leg_points(leg, sx, phase)
            b.add(smooth_tube(pts, radii, steps=3, sides=18), (0.5, 0.5, 0.5))
            foot = Vector(pts[-1])
            r = radii[-1]
            if leg.front:   # horseshoe manus: a round, slightly concave-backed column end
                b.add(oriented(foot + Vector((0, -0.004, r * 0.35)), (r * 1.08, r * 1.0, r * 0.4)), (0.5,) * 3)
            else:           # hind foot: broad, the toes spread forward and out
                b.add(oriented(foot + Vector((sx * r * 0.15, -r * 0.45, r * 0.32)), (r * 1.15, r * 1.45, r * 0.38)),
                      (0.5,) * 3)
            if leg.muscle:
                dx, dy, z, rx, ry, rz = leg.muscle
                b.add(oriented((sx * (leg.x + dx), leg.y + dy + phase * 0.1, z), (rx, ry, rz),
                               pitch=-8 if leg.front else 8), (0.5,) * 3)
    return b.fuse(voxel=spec.voxel, smooth=6, smooth_factor=0.5)


def sculpt(bm, spec: Spec, ctx: Ctx):
    """Pebbly scales, larger tubercles and folds at the neck base and the knees."""
    joints = []
    for leg in (spec.hind, spec.fore):
        for sx in (1, -1):
            m = len(leg.joints) // 2
            dy, z, r = leg.joints[m]
            joints.append((Vector((sx * (leg.x + leg_splay(leg, m)), leg.y + dy, z)), r * 1.6))
    chest_y = spec.neck_base_y if spec.neck_base_y is not None else spec.fore.y - 0.2
    L = -spec.head[-1][0]
    inv = ctx.head_m.inverted()
    bm.normal_update()
    offs = []
    for v in bm.verts:
        co, n = v.co, v.normal
        if (co - ctx.skull).length < L * 1.4:   # the mouth: a groove along the lip line, the gape behind the eye
            local = inv @ co
            f = -local.y / L
            if 0.12 < f < 1.0 and abs(local.x) > 0.2 * ctx.head_at(f)[2]:
                row = ctx.head_at(f)
                lip = row[1] - row[4] * spec.lip
                g = 1.0 - nh.smoothstep(0.0, L * 0.035, abs(local.z - lip))
                d0 = -spec.mouth_groove * g * nh.smoothstep(0.12, 0.25, f) * (1.0 - nh.smoothstep(0.92, 1.0, f))
                offs.append((v, n * d0))
        d = spec.pebble * (1.0 - nh.smoothstep(0.0, 0.5, noise.cell(co * 45.0)))
        big = noise.voronoi(co * 14.0)[0]
        d += spec.tubercle * nh.smoothstep(0.0, 0.08, big[1] - big[0])
        if spec.neck_folds and chest_y - 0.16 < co.y < chest_y + 0.06 and co.z > 0.3:
            fade = nh.smoothstep(chest_y - 0.16, chest_y - 0.06, co.y) * nh.smoothstep(chest_y + 0.06, chest_y, co.y)
            d += spec.neck_folds * fade * math.sin((co.z - co.y * 0.6) * 80.0) * nh.smoothstep(0.2, 0.7, abs(n.x) + max(0.0, -n.z))
        for c, rad in joints:
            r = (co - c).length
            if r < rad:
                d += 0.0035 * math.sin(co.z * 110.0) * (1.0 - r / rad)
        offs.append((v, n * d))
    for v, o in offs:
        v.co += o
    bm.normal_update()


def make_skin(spec: Spec, ctx: Ctx):
    nose = [ctx.head_pt(sx * spec.nostril[1] * ctx.head_at(spec.nostril[0])[2], ctx.head_at(spec.nostril[0])[0],
                        ctx.head_at(spec.nostril[0])[1] + spec.nostril[2] * ctx.head_at(spec.nostril[0])[3])
            for sx in (1, -1)] if spec.nostril else []
    hb = ctx.skull
    L = -spec.head[-1][0]
    mouth_f = [ctx.head_at(f / 10.0) for f in range(2, 11)]

    def skin(co, n):
        c = nh.lerp(spec.belly, spec.flank, nh.smoothstep(-0.6, -0.1, n.z))
        c = nh.lerp(c, spec.back, nh.smoothstep(0.0, 0.7, n.z))
        if spec.throat and co.z > hb.z * 0.35 and co.y < spec.fore.y - 0.1:
            c = nh.lerp(c, spec.belly, 0.6 * nh.smoothstep(-0.2, -0.75, n.z))
        if spec.band_freq:
            t = co.y * spec.band_freq + noise.noise(co * 3.0) * 1.5
            band = 0.5 + 0.5 * math.sin(t)
            c = nh.lerp(c, spec.band, spec.band_amt * nh.smoothstep(0.65, 0.95, band) * nh.smoothstep(-0.1, 0.6, n.z))
        if spec.spot_scale:
            sp = 1.0 - nh.smoothstep(0.15, 0.25, noise.cell(co * spec.spot_scale))
            c = nh.lerp(c, spec.band, 0.6 * sp * nh.smoothstep(-0.3, 0.4, n.z))
        m = noise.noise(co * 9.0)
        c = nh.lerp(c, spec.band, spec.mottle * nh.smoothstep(0.2, 0.6, m) * nh.smoothstep(0.1, 0.8, n.z))
        c = nh.lerp(c, nh.lerp(spec.flank, spec.band, 0.5), 0.45 * nh.smoothstep(0.30, 0.08, co.z))   # darker feet
        for p in nose:
            if (co - p).length < spec.nostril[3]:
                c = PUPIL
        # the mouth line along the side of the head
        if (co - hb).length < -spec.head[-1][0] * 1.3:
            local = ctx.head_m.inverted() @ co
            if local.y < -0.15 * -spec.head[-1][0]:
                row = ctx.head_at(min(1.0, -local.y / -spec.head[-1][0]))
                lip = row[1] - row[4] * spec.lip
                if abs(local.z - lip) < L * 0.03 and abs(local.x) > row[2] * 0.5:
                    c = tuple(v * 0.45 for v in c)
        if spec.paint:
            c = spec.paint(co, n, c)
        cell = noise.cell(co * 45.0)
        return tuple(max(0.0, v * (0.92 + 0.12 * (1.0 - nh.smoothstep(0.2, 0.7, cell)))) for v in c)
    return skin


def cone(base, tip, r, sides=5):
    return nh.tube([base, tip], [r, 0.0], sides=sides)


def details(mb, spec: Spec, ctx: Ctx, skin, tree=None):
    # eyes: sunk into the side of the skull with a lid, looking out and a little forward
    f, xf, zf, r = spec.eye
    dy, dz, hw, ht, hb = ctx.head_at(f)
    for sx in (1, -1):
        at = ctx.head_pt(sx * hw * xf, dy, dz + ht * zf)
        out = ctx.head_dir((sx * 1.0, -0.15, 0.35))
        if tree is not None:   # put the eye on the real (fused, smoothed) skin
            hit = tree.ray_cast(at + out * 0.05, -out, 0.1)
            if hit[0] is not None:
                at = hit[0] - out * r * 0.15
        col = skin(at, out)
        nh.eye(mb, at, out, r, col, iris=(0.42, 0.30, 0.12), forward=tuple(ctx.head_dir((0, -1, 0))))
    # claws
    for leg, sign in ((spec.hind, 1), (spec.fore, -1)):
        for sx in (1, -1):
            pts, radii = leg_points(leg, sx, spec.stride * sx * sign)
            foot, r = Vector(pts[-1]), radii[-1]
            if leg.front:
                if spec.thumb_claw:   # digit I: the big thumb claw on the inner side
                    base = foot + Vector((-sx * r * 0.75, -r * 0.65, r * 0.45))
                    mb.add(cone(base, base + Vector((-sx * 0.25, -0.75, -0.55)).normalized() * spec.claw_len * 0.8,
                                r * 0.22, 6), CLAW, alpha=nh.HORN_ALPHA)
                for k in range(3):    # blunt nail-less pads round the front of the column
                    a = math.radians(-50 + k * 50)
                    base = foot + Vector((math.sin(a) * r * 0.9, -math.cos(a) * r * 0.9, r * 0.12))
                    mb.add(nh.ellipsoid(base, (r * 0.22, r * 0.18, r * 0.14), subdivisions=1), NAIL, alpha=nh.HORN_ALPHA)
            else:
                for k in range(5):    # digits I-III clawed (big, turned outward), IV-V small nails
                    a = math.radians(-35 + k * 22) * sx
                    base = foot + Vector((math.sin(a) * r * 1.05, -r * 0.45 - math.cos(a) * r * 1.15, r * 0.3))
                    if k < spec.hind_claws:
                        L = spec.claw_len * (1.0 - 0.18 * k)
                        tip = base + Vector((math.sin(a) + sx * 0.6, -math.cos(a) * 0.8, -0.45)).normalized() * L
                        mb.add(cone(base, tip, r * 0.2, 6), CLAW, alpha=nh.HORN_ALPHA)
                    else:
                        mb.add(nh.ellipsoid(base, (r * 0.18, r * 0.16, r * 0.12), subdivisions=1), NAIL,
                               alpha=nh.HORN_ALPHA)
    # midline spines (diplodocids: a row of keratinous spines down the back and tail)
    if spec.spines:
        y0, y1, count, h0, hk, colr = spec.spines
        for i in range(count):
            y = y0 + (y1 - y0) * i / max(1, count - 1)
            z, hw, ht, hb = sample_rows(spec.spine, y)
            h = h0 + hk * ht
            base = Vector((0, y, z + ht - h * 0.25))
            mb.add(cone(base, base + Vector((0, 0.15 * h, h)), h * 0.42, 4), colr, alpha=nh.HORN_ALPHA)


def build(spec: Spec):
    ctx = Ctx(spec)
    if spec.osteoderms:
        import random
        rnd = random.Random(7)
        for _ in range(spec.osteoderms):
            y = rnd.uniform(spec.fore.y + 0.05, spec.hind.y + 0.35)
            z, hw, ht, hb = sample_rows(spec.spine, y)
            a = rnd.uniform(0.35, 1.25)
            r = 0.012 + 0.012 * rnd.random()
            for sx in (1, -1):
                spec.blobs.append((sx * math.cos(a) * hw * 0.96, y, z + math.sin(a) * ht * 0.96, r, r * 1.3, r * 0.7, False))
    fused = build_body(spec, ctx)
    sculpt(fused, spec, ctx)
    L = -spec.head[-1][0]
    keep = [(ctx.head_pt(0, -L * 0.5, 0), L * 0.95)] if spec.fine_head else None
    fused = nh_decimate(fused, spec.max_tris, keep)
    skin = make_skin(spec, ctx)
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused.copy(), skin)
    details(mb, spec, ctx, skin, tree)
    if spec.crisp is not None:
        spec.crisp(mb, spec, ctx, tree)
    fused.free()
    obj = mb.to_object(spec.name, roughness=0.75)
    nh.ground_to_zero(obj)
    return obj


def nh_decimate(bm, max_tris, keep=None):
    """Collapse-decimate to about max_tris. keep: [(centre, radius)] regions (the head, the feet)
    decimated less, so the faces that show stay fine."""
    mesh = bpy.data.meshes.new("_dec")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("_dec", mesh)
    bpy.context.scene.collection.objects.link(obj)
    n = sum(len(p.vertices) - 2 for p in mesh.polygons)
    mod = obj.modifiers.new("dec", "DECIMATE")
    if keep:
        vg = obj.vertex_groups.new(name="thin")
        for v in mesh.vertices:
            w = 1.0
            for c, r in keep:
                w = min(w, nh.smoothstep(r * 0.7, r, (v.co - c).length))
            vg.add([v.index], max(0.0, w), "REPLACE")
        mod.vertex_group = "thin"
        mod.vertex_group_factor = 1.0
    mod.ratio = min(1.0, max_tris / max(n, 1))
    dg = bpy.context.evaluated_depsgraph_get()
    out = bmesh.new()
    out.from_mesh(obj.evaluated_get(dg).to_mesh())
    obj.evaluated_get(dg).to_mesh_clear()
    print(f"decimate: {n} -> {len(out.faces)} faces")
    bpy.data.objects.remove(obj)
    bpy.data.meshes.remove(mesh)
    return out


VIEWS = dict(ground=(0.36, 0.44, 0.26), views=((35, 22), (-90, 6), (20, 60), (0, 8)))


def render_head(spec, path):
    """Close-up of the head (after nh.run has set up the scene): --render x.png -> x_head.png."""
    from pathlib import Path
    ctx = Ctx(spec)
    L = -spec.head[-1][0]
    target = ctx.head_pt(0, -L * 0.45, 0)
    cam = bpy.context.scene.camera
    cam.location = target + Vector((-L * 3.2, -L * 2.6, L * 1.2))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    out = Path(path)
    bpy.context.scene.render.filepath = str(out.with_name(f"{out.stem}_head.png"))
    bpy.ops.render.render(write_still=True)


def run(spec_fn, name):
    import sys
    spec = spec_fn()
    nh.run(lambda: build(spec), name, **VIEWS)
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        render_head(spec_fn(), argv[argv.index("--render") + 1])
