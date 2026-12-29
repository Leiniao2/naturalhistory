"""
Lofted hoofed-mammal body for the model-iterate mammal batch (horses, giraffids...).

nh_neo_quad's body is a fixed set of tubes and balls (a cylinder trunk, sausage legs with
ball muscles, a tube snout) that reads crude close up. Here every part is LOFTED through
measured cross-sections that the species script gives as tables, so the shape comes from the
animal's own numbers:

  * trunk:  stations along the body (y, centre z, half-width, height above / depth below the
            centre, top pinch for a sharp withers / spine, bottom pinch for the narrow sternum);
  * neck:   a curve from the chest to the poll with (depth, width) stations;
  * head:   stations along the head axis (t 0 = poll ... 1 = muzzle tip) giving half-width,
            height above and depth below the axis, so jowls, the flat forehead, the tapering
            nasal bridge and the muzzle are all in the outline, not stuck on;
  * legs:   joint chains (shoulder, elbow, knee, fetlock, hoof...) with front-back / side radii,
            swung mid-stride about the shoulder / hip like the other ground mammals;
  * extras: muscle masses, eyes set into sockets, cupped ears, nostrils, an upright mane brush,
            a hairy tail, ossicones and other head gear come from small helpers below.

Everything soft is fused (nh.MeshBuilder.fuse) into one surface and repainted by the species'
paint(co, n) function; crisp parts (eyes, ears, mane brush, hooves, horns) are added on top.
Faces -Y, pivot on the ground. Nothing here is species-specific: the numbers live in the
species scripts (dinohippus_mexicanus.py, equus_przewalskii.py, okapia_johnstoni.py ...).
"""

import math
import sys
from dataclasses import dataclass, field

import bmesh
import bpy
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

import nh_model as nh


# ---------------------------------------------------------------- interpolation

def _cr(p0, p1, p2, p3, t):
    """Catmull-Rom on floats or Vectors."""
    t2, t3 = t * t, t * t * t
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)


def sample(keys, x):
    """keys: [(x, (v0, v1, ...)), ...] sorted by x -> smooth tuple at x (Catmull-Rom)."""
    xs = [k[0] for k in keys]
    if x <= xs[0]:
        return tuple(keys[0][1])
    if x >= xs[-1]:
        return tuple(keys[-1][1])
    i = max(j for j in range(len(xs) - 1) if xs[j] <= x)
    t = (x - xs[i]) / (xs[i + 1] - xs[i])
    a = keys[max(0, i - 1)][1]
    b, c = keys[i][1], keys[i + 1][1]
    d = keys[min(len(keys) - 1, i + 2)][1]
    return tuple(_cr(a[k], b[k], c[k], d[k], t) for k in range(len(b)))


def bezier(pts, t):
    """Point on a Bezier curve of any degree (de Casteljau)."""
    p = [Vector(q) for q in pts]
    while len(p) > 1:
        p = [a.lerp(b, t) for a, b in zip(p, p[1:])]
    return p[0]


# ---------------------------------------------------------------- loft

def section(w, top, bot, pinch=0.0, bpinch=0.0, n=2.0, sides=28, ntop=None):
    """2D ring (x, z) of an egg-like cross-section: half-width w, height top above / depth bot
    below the centre. pinch narrows the top (a sharp withers or spine), bpinch the bottom (the
    narrow sternum / throat). n > 2 squares it a little (fuller flanks), n < 2 makes it diamond.
    ntop: a different squareness for the upper half (a broad flat forehead)."""
    out = []
    for k in range(sides):
        a = k / sides * math.tau
        c, s = math.cos(a), math.sin(a)
        e = 2.0 / (ntop if (ntop and s > 0) else n)
        x = math.copysign(abs(c) ** e, c)
        z = math.copysign(abs(s) ** e, s)
        if z > 0:
            x *= 1.0 - pinch * z * z
            z = z * top
        else:
            x *= 1.0 - bpinch * z * z
            z = z * bot
        out.append((x * w, z))
    return out


def loft(frames, rings, cap=True):
    """frames: [(centre, side, up)], rings: [[(x, z), ...]] (same length per ring) -> bmesh."""
    bm = bmesh.new()
    vr = []
    for (c, sd, up), ring in zip(frames, rings):
        vr.append([bm.verts.new(Vector(c) + Vector(sd) * x + Vector(up) * z) for x, z in ring])
    n = len(vr[0])
    for a, b in zip(vr, vr[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([a[k], a[j], b[j], b[k]])
    if cap:
        for ring, rev in ((vr[0], True), (vr[-1], False)):
            c = bm.verts.new(sum((v.co for v in ring), Vector()) / n)
            for k in range(n):
                j = (k + 1) % n
                bm.faces.new([c, ring[j], ring[k]] if rev else [c, ring[k], ring[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def trunk(keys, steps=40, sides=32):
    """keys: [(y, (zc, w, top, bot, pinch, bpinch, n))] from the breast (-y) to the buttock."""
    y0, y1 = keys[0][0], keys[-1][0]
    frames, rings = [], []
    for i in range(steps + 1):
        y = y0 + (y1 - y0) * i / steps
        zc, w, top, bot, pinch, bpinch, n = sample(keys, y)
        frames.append(((0, y, zc), (1, 0, 0), (0, 0, 1)))
        rings.append(section(w, top, bot, pinch, bpinch, n, sides))
    return loft(frames, rings)


def curve_loft(ctrl, keys, steps=24, sides=24, up_hint=(0, 0, 1)):
    """A loft along a Bezier curve. keys: [(t, (w, top, bot, pinch, bpinch, n))]; the section's
    'up' is the curve normal toward up_hint (dorsal)."""
    frames, rings = [], []
    for i in range(steps + 1):
        t = i / steps
        p = bezier(ctrl, t)
        d = (bezier(ctrl, min(1, t + 0.01)) - bezier(ctrl, max(0, t - 0.01))).normalized()
        sd = d.cross(Vector(up_hint)).normalized()
        if sd.x < 0:
            sd = -sd
        up = sd.cross(d).normalized()
        if up.dot(Vector(up_hint)) < 0:
            up = -up
        w, top, bot, pinch, bpinch, n = sample(keys, t)
        frames.append((p, sd, up))
        rings.append(section(w, top, bot, pinch, bpinch, n, sides))
    return loft(frames, rings)


class Head:
    """Head frame: t along the axis from the poll (0) to the muzzle tip (1), s sideways, u dorsal,
    all in head lengths."""

    def __init__(self, poll, pitch_deg, length):
        p = math.radians(pitch_deg)
        self.poll = Vector(poll)
        self.F = Vector((0, -math.cos(p), -math.sin(p)))
        self.U = Vector((0, -math.sin(p), math.cos(p)))
        self.L = length

    def at(self, t, s=0.0, u=0.0):
        return self.poll + self.F * (t * self.L) + Vector((s * self.L, 0, 0)) + self.U * (u * self.L)

    def rot(self):
        """Rotation taking (x, y, z) to (side, along the face toward the muzzle, dorsal)."""
        return Matrix((Vector((1, 0, 0)), self.F, self.U)).transposed()

    def loft(self, keys, steps=36, sides=28):
        """keys: [(t, (uc, w, top, bot, pinch, bpinch, n[, ntop]))] in head lengths (all keys the same length): uc = centre offset
        dorsal of the axis, w half-width, top / bot above / below the centre."""
        t0, t1 = keys[0][0], keys[-1][0]
        frames, rings = [], []
        for i in range(steps + 1):
            t = t0 + (t1 - t0) * (i / steps) ** 0.95
            v = sample(keys, t)
            uc, w, top, bot, pinch, bpinch, n = v[:7]
            ntop = v[7] if len(v) > 7 else None
            frames.append((self.at(t, 0, uc), (1, 0, 0), self.U))
            rings.append([(x * self.L, z * self.L) for x, z in section(w, top, bot, pinch, bpinch, n, sides, ntop)])
        return loft(frames, rings)


# ---------------------------------------------------------------- legs

def swing(pts, pivot, ang_deg):
    """Rotate joint points about the x axis through pivot (positive = the foot swings forward, -y)."""
    R = Matrix.Rotation(math.radians(ang_deg), 3, "X")
    pv = Vector(pivot)
    return [pv + R @ (Vector(p) - pv) for p in pts]


def limb(pts, radii, sides=16):
    """Leg as a smooth tube through joints; radii: (side half-width, front-back half-depth) per
    joint. Built as a loft with elliptical rings oriented along the limb."""
    pts = [Vector(p) for p in pts]
    # densify with Catmull-Rom for smooth bends
    dense, drad = [], []
    sub = 4
    for i in range(len(pts) - 1):
        for k in range(sub):
            t = k / sub
            a = pts[max(0, i - 1)]
            b, c = pts[i], pts[i + 1]
            d = pts[min(len(pts) - 1, i + 2)]
            dense.append(_cr(a, b, c, d, t))
            ra = radii[max(0, i - 1)]
            rb, rc = radii[i], radii[i + 1]
            rd = radii[min(len(radii) - 1, i + 2)]
            drad.append((max(0.001, _cr(ra[0], rb[0], rc[0], rd[0], t)), max(0.001, _cr(ra[1], rb[1], rc[1], rd[1], t))))
    dense.append(pts[-1])
    drad.append(radii[-1])
    frames, rings = [], []
    for i, p in enumerate(dense):
        d = (dense[min(len(dense) - 1, i + 1)] - dense[max(0, i - 1)]).normalized()
        sd = Vector((1, 0, 0))
        fw = d.cross(sd).normalized()   # front-back direction in the limb's plane
        frames.append((p, sd, fw))
        w, dep = drad[i]
        rings.append([(math.cos(k / sides * math.tau) * w, math.sin(k / sides * math.tau) * dep) for k in range(sides)])
    return loft(frames, rings)


def hoof(mb, heel, toe_dir, r_top, r_bot, height, colour, alpha=None):
    """A crisp hoof: a truncated cone, toe sloping forward, sole flat on the ground."""
    bm = bmesh.new()
    sides = 18
    rings = []
    fwd = Vector(toe_dir).normalized()
    for k, (h, r, shift) in enumerate(((0.0, r_bot, r_bot * 0.25), (height * 0.55, (r_bot + r_top) / 2, r_bot * 0.08),
                                       (height, r_top, -r_top * 0.15))):
        ring = []
        for j in range(sides):
            a = j / sides * math.tau
            x, y = math.cos(a) * r, math.sin(a) * r * 1.1
            ring.append(bm.verts.new(Vector(heel) + Vector((x, 0, h)) + fwd * (-y * 1.0 + shift)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(sides):
            q = (j + 1) % sides
            bm.faces.new([a[j], a[q], b[q], b[j]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mb.add(bm, colour, alpha=alpha if alpha is not None else nh.HORN_ALPHA)


# ---------------------------------------------------------------- crisp head parts

def oriented_ellipsoid(center, radii, rot=None, sub=3):
    return nh.ellipsoid(tuple(center), radii, subdivisions=sub, rotation=rot)


def frame_rot(x, y, z):
    return Matrix((Vector(x), Vector(y), Vector(z))).transposed()


def cup_ear(base, length, width, depth, up, out, fwd, cup=0.6, tip=0.25, segs=(12, 10), thick=0.006):
    """A cupped mammal ear: half an ellipsoid shell opening toward `fwd`, blunt or pointed tip
    (tip 0 = round, 1 = sharp), solidified; posed with its long axis along `up`."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs[0], v_segments=segs[1], radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.2], context="VERTS")
    for v in bm.verts:
        z01 = (v.co.z + 1) * 0.5
        taper = (math.sin(math.pi * min(1.0, z01 * 0.92 + 0.08)) ** (0.55 + tip)) * (1 - tip * z01 ** 3)
        taper = max(taper, 0.06)
        v.co = Vector((v.co.x * width * taper, v.co.y * depth * cup * (0.4 + 0.6 * taper), z01 * length))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # local: x across, y = back of the ear (opening at -y), z up -> world (out, -fwd, up)
    upv = Vector(up).normalized()
    f = Vector(fwd) - upv * Vector(fwd).dot(upv)
    f.normalize()
    x = upv.cross(-f) * -1
    rot = Matrix((x, -f, upv)).transposed()
    nh.transform(bm, rot.to_4x4())
    nh.transform(bm, Matrix.Translation(Vector(base)))
    return bm


def mane_brush(crest, height_fn, thick, colour_fn, jag=0.006):
    """Upright brush mane: a thin wall standing on the crest points [(point, up)], height from
    height_fn(t), ragged top edge; colour_fn(t, h01) per face."""
    bm = bmesh.new()
    cols = []
    rows = 6
    for i, (c, up) in enumerate(crest):
        t = i / (len(crest) - 1)
        h = height_fn(t) + jag * noise.noise(Vector((t * 37.0, 0.3, 0.7)))
        col = []
        for k in range(rows + 1):
            q = c + up * (-0.025 + (h + 0.025) * k / rows)
            w = thick * 0.5 * (1.0 - 0.7 * k / rows)
            col.append((bm.verts.new(q + Vector((w, 0, 0))), bm.verts.new(q - Vector((w, 0, 0)))))
        cols.append(col)
    for a, b in zip(cols, cols[1:]):
        for k in range(rows):
            bm.faces.new([a[k][0], b[k][0], b[k + 1][0], a[k + 1][0]])
            bm.faces.new([a[k + 1][1], b[k + 1][1], b[k][1], a[k][1]])
        bm.faces.new([a[rows][0], b[rows][0], b[rows][1], a[rows][1]])
    for end in (cols[0], cols[-1]):
        for k in range(rows):
            bm.faces.new([end[k][0], end[k + 1][0], end[k + 1][1], end[k][1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cl = bm.loops.layers.color.new("Col")
    n = len(crest)
    for f in bm.faces:
        m = f.calc_center_median()
        i = min(range(n), key=lambda j: (crest[j][0] - m).length)
        h = max(1e-4, height_fn(i / (n - 1)))
        h01 = max(0.0, min(1.0, (m - crest[i][0]).dot(crest[i][1]) / h))
        c = colour_fn(i / (n - 1), h01)
        for l in f.loops:
            l[cl] = (c[0], c[1], c[2], 1.0)
    return bm


class Surface:
    def __init__(self, bm):
        self.tree = BVHTree.FromBMesh(bm)

    def hit(self, origin, direction):
        loc, normal, _i, _d = self.tree.ray_cast(Vector(origin), Vector(direction).normalized())
        if loc is None:
            loc, normal, _i, _d = self.tree.find_nearest(Vector(origin))
        return loc, normal

    def near(self, p):
        loc, normal, _i, _d = self.tree.find_nearest(Vector(p))
        return loc, normal


def set_eye(mb, at, out, r, skin, forward, iris=(0.20, 0.12, 0.06), lid_col=None, almond=1.25):
    """A large mammal eye set into its socket: the dark glossy eyeball sunk in the skin (only a
    lens of it shows, wider than tall), an upper and a lower lid rim of darker skin, pupil and
    catchlight. Oriented to the skin normal at `at`."""
    at, out = Vector(at), Vector(out).normalized()
    fwd = Vector(forward) - out * Vector(forward).dot(out)
    fwd.normalize()
    up = out.cross(fwd).normalized()
    if up.z < 0:
        up = -up
    rot = frame_rot(fwd, up, out)
    lid = lid_col or tuple(c * 0.72 for c in skin)
    # socket ring, the eyeball, the pupil (a horizontal bar in ungulates), the catchlight, lids
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.38), (r * almond * 1.12, r * 0.92, r * 0.40), subdivisions=2, rotation=rot), lid)
    centre = at - out * r * 0.62
    mb.add(nh.ellipsoid(tuple(centre), (r * almond, r * 0.95, r * 0.95), subdivisions=2, rotation=rot), iris)
    mb.add(nh.ellipsoid(tuple(centre + out * r * 0.80), (r * 0.62, r * 0.30, r * 0.28), subdivisions=2, rotation=rot),
           (0.01, 0.01, 0.01))
    mb.add(nh.ellipsoid(tuple(centre + (out * 0.9 + up * 0.35 + fwd * 0.25).normalized() * r * 0.98), (r * 0.16,) * 3,
                        subdivisions=1), (0.92, 0.92, 0.90))
    mb.add(nh.ellipsoid(tuple(at + up * r * 0.80 - out * r * 0.16), (r * almond * 1.1, r * 0.30, r * 0.24), subdivisions=2,
                        rotation=rot), lid)
    mb.add(nh.ellipsoid(tuple(at - up * r * 0.82 - out * r * 0.26), (r * almond * 0.95, r * 0.22, r * 0.18), subdivisions=2,
                        rotation=rot), lid)


def eye_on(mb, surf, H, t, u, sx, r, skin, fwd=0.25, up=0.1, iris=(0.20, 0.12, 0.06), lid_col=None):
    """Eye at head station t, height u: cast from the head axis outward (sideways, turned a
    little forward / up), facing that same way (not the bumpy surface normal)."""
    d = (Vector((sx, 0, 0)) + H.F * fwd + H.U * up).normalized()
    p, _n = surf.hit(H.at(t, 0, u), d)
    set_eye(mb, p, d, r, skin, H.F, iris=iris, lid_col=lid_col)


def nostril(mb, at, out, fwd, r, colour):
    """A comma-shaped dark nostril opening set flush into the muzzle skin."""
    at, out = Vector(at), Vector(out).normalized()
    f = Vector(fwd) - out * Vector(fwd).dot(out)
    f.normalize()
    up = out.cross(f).normalized()
    rot = frame_rot(f, up, out)
    # slanted: the slit runs up and in; 'up' flips with the side, so the angle does too (mirror pair)
    rot2 = rot @ Matrix.Rotation(math.radians(35 if out.x > 0 else -35), 3, "Z")
    mb.add(nh.ellipsoid(tuple(at - out * r * 0.36), (r * 0.42, r * 1.0, r * 0.34), subdivisions=3, rotation=rot2), colour)


def ossicone(mb, base, dirn, length, r0, r1, colour, knob=0.0, knob_col=None, bend=(0, 0, 0), flat=1.0):
    """A skin-covered bony horn: tapered tube, optional knob (the bare tip in a male giraffe)."""
    pts, radii = [], []
    p, d = Vector(base), Vector(dirn).normalized()
    steps = 7
    for i in range(steps + 1):
        t = i / steps
        pts.append(tuple(p))
        radii.append(r0 * (1 - t) + r1 * t)
        d = (d + Vector(bend) / steps).normalized()
        p = p + d * (length / steps)
    mb.add(nh.tube(pts, radii, sides=12, scale_xy=(1.0, flat)), colour)
    if knob > 0:
        mb.add(nh.ellipsoid(pts[-1], (knob, knob, knob * 0.9), subdivisions=2), knob_col or colour)


# ---------------------------------------------------------------- build

def lower_body(dz, z0=0.12, z1=0.9):
    """warp: lowers everything above z1 by dz and compresses the legs between z0 and z1 to match
    (the joints keep their order, the hooves stay on the ground)."""
    def fn(co):
        z = co.z
        if z > z1:
            co.z = z - dz
        elif z > z0:
            co.z = z0 + (z - z0) * (z1 - dz - z0) / (z1 - z0)
        return co
    return fn


def shade(co, n, c, dark, pale, k=0.5, grain=0.18):
    """Countershading and a little mottling."""
    c = nh.lerp(c, dark, nh.smoothstep(0.35, 0.95, n.z) * k * 0.7)
    c = nh.lerp(c, pale, nh.smoothstep(-0.05, -0.75, n.z) * k)
    c = nh.lerp(c, nh.lerp(c, dark, 0.5), grain * max(0.0, noise.noise(Vector(co) * 9.0)))
    return c


def finish(name, soft, crisp_fn, paint, voxel, smooth, max_tris, smooth_factor=0.55, warp=None):
    """Fuse the soft parts (a MeshBuilder), repaint with paint(co, n) -> rgb, add the crisp parts
    via crisp_fn(mb, surf), make the object, ground it and print mapHip. warp(co) -> co, if given,
    reshapes the finished mesh (e.g. shorter legs: everything above the knees lowered)."""
    fused = soft.fuse(voxel=voxel, smooth=smooth, smooth_factor=smooth_factor, max_tris=max_tris)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            c = paint(l.vert.co, l.vert.normal, l[col])
            l[col] = (c[0], c[1], c[2], 1.0)
    surf = Surface(fused)
    ntri = len(fused.faces)
    mb = nh.MeshBuilder()
    mb.add(fused)
    crisp_fn(mb, surf)
    if warp:
        for v in mb.bm.verts:
            v.co = Vector(warp(v.co.copy()))
    obj = mb.to_object(name)
    nh.ground_to_zero(obj)
    top = max(v.co.z for v in obj.data.vertices)
    belly, _n = surf.hit((0, 0, 0.0), (0, 0, 1))
    if warp:
        belly = Vector(warp(belly.copy()))
    tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    print(f"{name}: body {ntri} tris, total {tris}; belly at {belly.z:.3f}, height {top:.3f}, mapHip ~ {belly.z / top:.2f}")
    return obj


class Ungulate:
    """A whole hoofed mammal from tables. A species script sets the attributes (or subclasses and
    overrides the hooks extra_soft / extra_crisp / pattern) and calls build(). Units: metres;
    faces -Y. Defaults are a generic horse (withers 1.30)."""

    name = "Ungulate"
    # colours
    coat, dark, pale = (0.60, 0.46, 0.30), (0.30, 0.22, 0.15), (0.84, 0.77, 0.63)
    mane_col, legs_col, muzzle_col, hoof_col = (0.17, 0.12, 0.08), (0.22, 0.16, 0.11), (0.30, 0.25, 0.21), (0.13, 0.11, 0.09)
    ear_tip_col = None
    eye_lid_col = None
    countershade, grain = 0.55, 0.12
    leg_dark_z = (0.46, 0.30)        # lower legs darken from z0 down to z1 (None = no stockings)
    dorsal_stripe = 0.6
    muzzle_t = (0.72, 0.92)          # head stations where the muzzle colour fades in
    # body
    trunk_keys = []                  # (y, (zc, w, top, bot, pinch, bpinch, n))
    shoulder_y, hip_y = -0.62, 0.45  # leg swing pivots
    pivot_z = (1.0, 1.05)
    muscles = []                     # (centre, radii) ellipsoids mirrored to both sides (x >= 0 given)
    neck_ctrl = []                   # Bezier control points chest -> poll
    neck_keys = []                   # (t, (w, top, bot, pinch, bpinch, n))
    poll, pitch, head_len = (0, -1.03, 1.62), 54.0, 0.56
    head_keys = []                   # (t, (uc, w, top, bot, pinch, bpinch, n, ntop))
    eye = (0.34, 0.04, 0.020, 0.28, 0.12)   # t, u, radius, turn forward, turn up
    eye_iris = (0.20, 0.12, 0.06)
    cheek = (0.30, 0.13, -0.13, (0.035, 0.16, 0.11))   # masseter: t, s, u, radii (head lengths)
    brow = (0.02, 0.115, (0.03, 0.05, 0.02))          # orbital rim: dt, s, radii
    alar = (0.90, 0.075, 0.035, (0.04, 0.06, 0.045))  # nostril wings: t, s, u, radii
    lips = (0.90, -0.12, (0.07, 0.09, 0.045))         # t, u, radii
    mouth = (0.74, 1.0, -0.115)                       # mouth line from t0 to the front at height u (None = none)
    nostril_r = 0.042
    nostril_at = (0.93, 0.0, (0.6, 0.3))             # t, u, (turn forward, turn up) of the ray             # t, u, (turn back, turn up) of the ray
    ears = dict(t=0.04, s=0.085, u=0.10, length=0.27, width=0.085, depth=0.06, tip=0.35,
                up=(0.25, -0.15, 1.0), fwd=(0.4, -1, 0.1))
    front_x, hind_x = 0.115, 0.12
    front_pts, front_rad, hind_pts, hind_rad = [], [], [], []   # x = 1 (scaled by front_x / hind_x)
    hock_knob = (0.045, 0.02, (0.03, 0.035, 0.05))
    swings = (9.0, -6.0, -6.0, 8.0)  # left front, right front, left hind, right hind (deg, + = forward)
    hoof = (0.032, 0.040, 0.075)     # top radius, sole radius, height (0 = no hooves)
    cloven = False                   # artiodactyls: two claws per foot with a cleft
    tail_pts, tail_rad, tail_flat = [], [], 0.75
    mane = None                      # (height fn(t), thickness, tip colour) or None
    mane_extra_tip = True
    # build
    voxel, smooth, max_tris = 0.008, 8, 11000
    lower = None                     # (dz, z1) shorter legs warp, or None

    # ---------------------------------------------------------- geometry helpers
    def head(self):
        return Head(self.poll, self.pitch, self.head_len)

    def leg(self, kind, side):
        x = (self.front_x if kind == "f" else self.hind_x) * side
        pts = [(x * p[0], p[1], p[2]) for p in (self.front_pts if kind == "f" else self.hind_pts)]
        ang = self.swings[(0 if side < 0 else 1) + (0 if kind == "f" else 2)]
        piv = (0, self.shoulder_y if kind == "f" else self.hip_y, self.pivot_z[0 if kind == "f" else 1])
        return swing(pts, piv, ang), (self.front_rad if kind == "f" else self.hind_rad)

    def head_coords(self, p):
        """(t, s, u) of a point in head lengths (t along the face from the poll, u dorsal)."""
        H = self.head()
        r = Vector(p) - H.poll
        return r.dot(H.F) / H.L, r.x / H.L, r.dot(H.U) / H.L

    def legs(self):
        for kind in ("f", "h"):
            for side in (-1, 1):
                pts, rad = self.leg(kind, side)
                yield kind, side, pts, rad

    def crest_points(self, n=26, t0=0.08):
        out = []
        for i in range(n + 1):
            t = t0 + (1 - t0) * i / n
            p = bezier(self.neck_ctrl, t)
            d = (bezier(self.neck_ctrl, min(1, t + 0.01)) - bezier(self.neck_ctrl, max(0, t - 0.01))).normalized()
            up = Vector((1, 0, 0)).cross(d).normalized()
            if up.z < 0:
                up = -up
            top = sample(self.neck_keys, t)[1]
            out.append((p + up * top * 0.92, (up + Vector((0, 0.25, 0.3))).normalized()))
        return out

    # ---------------------------------------------------------- hooks
    def extra_soft(self, b):
        pass

    def extra_crisp(self, mb, surf):
        pass

    def pattern(self, p, n, c):
        return c

    # ---------------------------------------------------------- soft
    def soft(self):
        b = nh.MeshBuilder()
        C = self.coat
        b.add(trunk(self.trunk_keys, steps=44, sides=32), C)
        for ctr, rad in self.muscles:
            for sx in ((-1, 1) if ctr[0] != 0 else (1,)):
                b.add(nh.ellipsoid((ctr[0] * sx, ctr[1], ctr[2]), rad, subdivisions=3), C)
        b.add(curve_loft(self.neck_ctrl, self.neck_keys, steps=26, sides=26), C)
        H = self.head()
        HL = self.head_len
        b.add(H.loft(self.head_keys, steps=40, sides=28), C)
        for sx in (-1, 1):
            if self.cheek:
                t, s_, u, r = self.cheek
                b.add(nh.ellipsoid(H.at(t, sx * s_, u), tuple(HL * k for k in r), subdivisions=3, rotation=H.rot()), C)
            if self.brow:
                dt, s_, r = self.brow
                b.add(nh.ellipsoid(H.at(self.eye[0] - dt, sx * s_, self.eye[1] + 0.02), tuple(HL * k for k in r),
                                   subdivisions=2, rotation=H.rot()), C)
            if self.alar:
                t, s_, u, r = self.alar
                b.add(nh.ellipsoid(H.at(t, sx * s_, u), tuple(HL * k for k in r), subdivisions=2, rotation=H.rot()),
                      self.muzzle_col)
        if self.lips:
            t, u, r = self.lips
            b.add(nh.ellipsoid(H.at(t, 0, u), tuple(HL * k for k in r), subdivisions=2, rotation=H.rot()), self.muzzle_col)
        for kind, side, pts, rad in self.legs():
            b.add(limb(pts, rad, sides=16), C)
            if kind == "h" and self.hock_knob:
                dy, dz, r = self.hock_knob
                b.add(nh.ellipsoid(tuple(Vector(pts[3]) + Vector((0, dy, dz))), r, subdivisions=2), C)
        if self.tail_pts:
            b.add(nh.tube(self.tail_pts, self.tail_rad, sides=14, scale_xy=(self.tail_flat, 1.0)), self.mane_col)
        self.extra_soft(b)
        return b

    # ---------------------------------------------------------- paint
    def paint(self, co, n, c):
        p = Vector(co)
        c = (c[0], c[1], c[2])
        base = self.coat
        H = self.head()
        rel = p - H.poll
        t = rel.dot(H.F) / self.head_len
        near_head = (p - H.at(0.5)).length < self.head_len * 0.75
        if near_head and self.muzzle_t:
            base = nh.lerp(base, self.muzzle_col, nh.smoothstep(self.muzzle_t[0], self.muzzle_t[1], t))
        keep = nh.luminance(c) < nh.luminance(self.coat) * 0.6  # parts painted dark on purpose (tail hair)
        c = shade(p, n, c if keep else base, self.dark, self.pale, k=self.countershade, grain=self.grain)
        if self.leg_dark_z and p.z < self.leg_dark_z[0]:
            c = nh.lerp(c, self.legs_col, nh.smoothstep(self.leg_dark_z[0], self.leg_dark_z[1], p.z))
        if self.dorsal_stripe and n.z > 0.6 and abs(p.x) < 0.03 and self.trunk_keys[0][0] + 0.15 < p.y < self.trunk_keys[-1][0]:
            c = nh.lerp(c, self.mane_col, self.dorsal_stripe * (1 - abs(p.x) / 0.03))
        return self.pattern(p, n, c)

    # ---------------------------------------------------------- crisp
    def crisp(self, mb, surf):
        H = self.head()
        HL = self.head_len
        et, eu, er, ef, eup = self.eye
        e = self.ears
        for sx in (-1, 1):
            eye_on(mb, surf, H, et, eu, sx, er, self.coat, fwd=ef, up=eup, iris=self.eye_iris, lid_col=self.eye_lid_col)
            if e:
                base = H.at(e["t"], sx * e["s"], e["u"])
                up = Vector((sx * e["up"][0], e["up"][1], e["up"][2]))
                fw = Vector((sx * e["fwd"][0], e["fwd"][1], e["fwd"][2]))
                tipc = self.ear_tip_col or self.dark
                L = HL * e["length"]
                mb.add(cup_ear(base, L, HL * e["width"], HL * e["depth"], up, (sx, 0, 0), fw, tip=e["tip"]),
                       lambda co, n, b0=base, L=L, tc=tipc: nh.lerp(self.coat, tc, nh.smoothstep(0.55 * L, 0.95 * L, (Vector(co) - b0).length)))
            if self.nostril_r:
                t, u, (fw, upn) = self.nostril_at
                d = Vector((sx * 0.8, 0, 0)) + H.F * fw + H.U * upn
                q, nq = surf.hit(H.at(t, sx * 0.04, u), d)
                nostril(mb, q, nq, H.F, HL * self.nostril_r, (0.09, 0.07, 0.06))
        if self.mouth:
            self.mouth_line(mb, surf)
        if self.mane:
            hfn, thick, tip = self.mane
            crest = []
            for p, up in self.crest_points():
                q, _n = surf.near(p)
                crest.append((q - up * 0.004, up))
            mb.add(mane_brush(crest, hfn, thick, lambda t, h: nh.lerp(self.mane_col, tip, h)))
        if self.hoof and self.hoof[0] > 0:
            for kind, side, pts, rad in self.legs():
                foot = Vector(pts[-1])
                if self.cloven:
                    for k in (-1, 1):
                        hoof(mb, (foot.x + k * self.hoof[1] * 0.5, foot.y + 0.005, 0.0), (k * 0.12, -1, 0),
                             self.hoof[0] * 0.56, self.hoof[1] * 0.56, self.hoof[2], self.hoof_col)
                else:
                    hoof(mb, (foot.x, foot.y + 0.005, 0.0), (0, -1, 0), self.hoof[0], self.hoof[1], self.hoof[2], self.hoof_col)
        self.extra_crisp(mb, surf)

    def mouth_line(self, mb, surf):
        """The lip line: a thin dark groove from the mouth corner round the front of the muzzle,
        found by casting sideways / forward from inside the head at height u."""
        H = self.head()
        t0, t1, u = self.mouth
        col = tuple(c * 0.35 for c in self.muzzle_col)
        for sx in (-1, 1):
            pts = []
            for i in range(9):
                k = i / 8
                t = t0 + (t1 - t0) * min(1.0, k * 1.15)
                ang = math.radians(90 * max(0.0, (k - 0.75) / 0.25))   # turns round the front at the end
                d = Vector((sx * math.cos(ang), 0, 0)) + H.F * math.sin(ang)
                p, nrm = surf.hit(H.at(min(t, t1 - 0.06), 0, u), d)
                pts.append(tuple(p - Vector(nrm) * 0.002))
            mb.add(nh.tube(pts, [self.head_len * 0.008] * len(pts), sides=6), col)

    def build(self):
        warp = lower_body(self.lower[0], z1=self.lower[1]) if self.lower else None
        return finish(self.name, self.soft(), self.crisp, self.paint, voxel=self.voxel, smooth=self.smooth,
                      max_tris=self.max_tris, warp=warp)

    def run(self):
        run(self.build, self.name)


def run(build, name, ground=(0.45, 0.42, 0.30)):
    nh.run(build, name, ground=ground, views=((35, 20), (-90, 5), (0, 10)))
