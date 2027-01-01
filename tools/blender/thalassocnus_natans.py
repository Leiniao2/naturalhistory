"""
Procedural Thalassocnus natans (Late Miocene, ~6 Ma, Pisco Formation, Peru) for
map colonies: an aquatic ground sloth (Nothrotheriidae) that waded and swam
in shallow seas to graze on seagrass and seaweed. About 2.5 m snout to tail.

Shape (dossier tools/dossiers/animals/thalassocnus_natans.md): a heavy,
barrel-chested sloth with the back highest over the broad hips, a long, very
thick tail (about a third of the length, carried low as ballast), a moderately
long, thick neck holding the head low and forward, a long, deep skull with a
downturned, spatulate premaxillary snout over a deep lower jaw, strong
forelimbs standing on the knuckles with long curved claws turned inward, and
short hind legs on big, inturned feet. Short, dark grey-brown coat.
Built with nh_neo_quad.py plus species parts in extra(). Faces -Y, pivot on
the ground.

--rest: the lying-down pose (ThalassocnusNatansRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism);
this script's own barrel/head/tail (extra=extra) are placed through nh_neo_quad's own Layout, so
they settle down with the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/thalassocnus_natans.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/ThalassocnusNatans.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402
from mathutils import Vector  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged


def tail_points(L):
    """The builder's tail centreline (nh_neo_quad.tail)."""
    import math
    s = L.s
    pts = [Vector((0, L.yh + s.girth[0] * 0.75, L.zh + s.girth[1] * 0.35))]
    d = s.tail_droop
    for i in range(4):
        t = (i + 1) / 4
        ang = (0.25 + d * 1.2 * t) * (math.pi / 2) * min(1.0, d * 1.3 + 0.2)
        pts.append(pts[-1] + Vector((0, math.cos(ang), -math.sin(ang))) * (s.tail_len / 4))
    return pts


def claws(mb, L, surf):
    """Long, curved fore claws (the sloth's mark): three per hand, hooked forward and down in
    front of the knuckles, where the builder's knuckle claws are tucked out of sight."""
    s = L.s
    gy = s.girth[0]
    r = s.leg_r[0] * s.leg_taper
    for x, st in ((-gy * 0.62, -s.stride), (gy * 0.62, s.stride * 0.8)):
        foot = Vector((x, L.ys + st, 0.0))
        for k, a in enumerate((-0.55, 0.0, 0.55)):
            root = foot + Vector((a * r * 1.1, -r * 1.55, r * 0.75))
            ln = 0.11 + (0.03 if k == 1 else 0.0)  # long hooked claws (restorations 06/07, mount 01)
            mb.add(q.bent_tube(root, (a * 0.25, -1.0, -0.15), ln, r * 0.34, bend=(0, 0.2, -1.8), tip_r=0.002, flat=0.75),
                   q.CLAW, alpha=nh.HORN_ALPHA)


def nh_catmull(points, steps):
    """Catmull-Rom resample of a list of tuples (local helper)."""
    pts = [Vector(p) for p in points]
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for k in range(steps):
            t = k / steps
            out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    out.append(pts[-1])
    return [tuple(p) for p in out]


def body_loft(rows, sides=28):
    """Closed tube along y through elliptical rings (y, centre z, half width, half depth)."""
    import math
    import bmesh
    bm = bmesh.new()
    loops = []
    for y, z, w, d in rows:
        loops.append([bm.verts.new((math.cos(k / sides * math.tau) * w, y, z + math.sin(k / sides * math.tau) * d))
                      for k in range(sides)])
    for a, c in zip(loops, loops[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], c[j], c[k]])
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def extra(b, L):
    s = L.s
    gy, gz = s.girth
    c = s.coat
    # one smooth barrel from the shoulders to the broad hips: a dense run of overlapping
    # ellipsoids that envelops the builder's chest/waist/pelvis parts (separate balls read as
    # three segments from above). (y fraction shoulder->hip, half width / gy, half depth / gz, dz / gz)
    # a deep barrel that sags a little below and rises to the hips (restoration 07, mount 01)
    prof = [(0.0, 0.88, 0.96, 0.0), (0.12, 1.04, 1.10, -0.03), (0.3, 1.18, 1.17, -0.06), (0.52, 1.22, 1.17, -0.06),
            (0.75, 1.20, 1.12, -0.03), (1.0, 1.14, 1.02, 0.02), (1.2, 0.96, 0.88, 0.05)]
    rows = []
    for t, hw, hd, dz in nh_catmull(prof, 4):
        y = L.ys + (L.yh - L.ys) * t
        rows.append((y, L.axis_z(y) + gz * dz, gy * hw, gz * hd))
    # round the two ends off so the closed loft has no flat caps
    (y0, z0, w0, d0), (y1, z1, w1, d1) = rows[0], rows[-1]
    rows = [(y0 - w0 * 0.35, z0, w0 * 0.45, d0 * 0.45), (y0 - w0 * 0.2, z0, w0 * 0.82, d0 * 0.82)] + rows + \
           [(y1 + w1 * 0.3, z1, w1 * 0.8, d1 * 0.8), (y1 + w1 * 0.55, z1, w1 * 0.45, d1 * 0.45)]
    b.add(body_loft(rows), c)
    # thick neck base sloping smoothly out of the chest (no step at the withers)
    nb = L.neck0 + L.neck_dir * s.neck_len * 0.28
    b.add(nh.ellipsoid(tuple(nb + Vector((0, 0.02, -0.02))), (s.neck_r[0] * 1.05, s.neck_len * 0.38, s.neck_r[0] * 1.12),
                       subdivisions=3), c)
    # thick tail base blending out of the rump
    root = Vector((0, L.yh + gy * 0.75, L.zh + gz * 0.35))
    b.add(nh.ellipsoid(tuple(root + Vector((0, -gy * 0.15, -gz * 0.1))), (s.tail_r * 1.25, gy * 0.9, s.tail_r * 1.3)), c)
    if not s.rest:
        # the builder's WALKING tail (nh_neo_quad.tail) ends blunt: continue it to a tapering point
        # near the ground. Under REST the builder draws a different curve (tail_rest, trailing flat
        # along the ground) that already tapers to a point, so this extra bit - which assumes the
        # walking tail's own curve via tail_points() - would land off in space; skipped instead of
        # guessed at.
        pts = tail_points(L)
        d = (pts[-1] - pts[-2]).normalized()
        end = pts[-1] + (d + Vector((0, 0, -0.25))).normalized() * s.tail_len * 0.28
        b.add(nh.tube([tuple(pts[-2]), tuple(pts[-1]), tuple(end)], [s.tail_r * 0.55, s.tail_r * 0.4, s.tail_r * 0.08],
                      sides=10), c)
    head(b, L)


# ---------------------------------------------------------------- face
# The head is lofted here (the builder's own cranium/snout are shrunk inside it, see SPEC):
# a long, low, tapir-like skull, straight on top, with the deep jugal cheek under the eye and a
# downturned, slightly broadened snout tip (the cropping pad), over a long, deep lower jaw that
# stops short of the tip. A dark gape line separates the jaws back to the corner of the mouth
# (refs: Commons restorations 07 and 06, Boersma/NHM painting, skull photos 02/04).
# Rings: (t along the head axis, u centre, half width, half height above, half height below), all
# in head lengths.
UPPER = [(-0.10, 0.02, 0.19, 0.19, 0.20), (0.06, 0.03, 0.22, 0.21, 0.17), (0.24, 0.02, 0.215, 0.185, 0.13),
         (0.42, 0.00, 0.15, 0.145, 0.095), (0.60, -0.02, 0.11, 0.115, 0.08), (0.78, -0.04, 0.105, 0.105, 0.075),
         (0.91, -0.075, 0.14, 0.095, 0.075), (0.985, -0.11, 0.125, 0.07, 0.06), (1.01, -0.125, 0.06, 0.04, 0.035)]
LOWER = [(0.10, -0.19, 0.17, 0.11, 0.12), (0.30, -0.185, 0.145, 0.085, 0.10), (0.50, -0.175, 0.105, 0.075, 0.08),
         (0.70, -0.18, 0.09, 0.06, 0.065), (0.86, -0.195, 0.08, 0.05, 0.05), (0.93, -0.215, 0.045, 0.03, 0.03)]


def loft(L, rings, sides=18):
    """A closed tube through egg-shaped rings in the head frame (x across, U up)."""
    import math
    import bmesh
    HL = L.s.head_len
    X = Vector((1, 0, 0))
    bm = bmesh.new()
    loops = []
    for t, u, w, ht, hb in rings:
        c = Vector(L.h(t, 0, u))
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sn = math.sin(a)
            ring.append(bm.verts.new(c + X * (math.cos(a) * w * HL) + L.U * (sn * (ht if sn > 0 else hb) * HL)))
        loops.append(ring)
    for a, c in zip(loops, loops[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], c[j], c[k]])
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def head(b, L):
    s = L.s
    HL = s.head_len
    c = s.coat
    b.add(loft(L, UPPER), c)
    b.add(loft(L, LOWER), c)
    # dark gape: a thin, recessed strip between the jaws from the corner of the mouth to the tip
    gape = [(0.46, -0.11, 0.065, 0.005, 0.005), (0.62, -0.125, 0.07, 0.006, 0.006), (0.80, -0.145, 0.075, 0.007, 0.007),
            (0.93, -0.175, 0.045, 0.006, 0.006)]
    b.add(loft(L, gape, sides=10), (0.07, 0.05, 0.04))
    for sx in (-1, 1):
        # deep jugal flange / masseter: the sloth's deep cheek below and behind the eye
        b.add(nh.ellipsoid(L.h(0.24, sx * 0.15, -0.11), (HL * 0.075, HL * 0.17, HL * 0.12)), c)
        # small rounded ear behind and above the eye, turned outward-back
        e = s.ear_size
        base = Vector(L.h(-0.05, sx * 0.17, 0.05))
        b.add(nh.ellipsoid(tuple(base + Vector((sx * e * 0.3, e * 0.2, e * 0.1))), (e * 0.3, e * 0.45, e * 0.42)), c)
        # low orbital rim over the small eye, so the lid sits on skin
        b.add(nh.ellipsoid(L.h(0.28, sx * 0.165, 0.115), (HL * 0.045, HL * 0.09, HL * 0.035)), c)


def face_details(mb, L, surf):
    """Nostrils: two dark, sunk slits on the front of the downturned snout tip."""
    HL = L.s.head_len
    for sx in (-1, 1):
        o = Vector(L.h(0.9, sx * 0.035, -0.115))
        p, n = surf.hit(o, L.F + Vector((sx * 0.35, 0, 0)))
        mb.add(nh.ellipsoid(tuple(p - n * HL * 0.012), (HL * 0.016, HL * 0.016, HL * 0.022)), (0.04, 0.03, 0.03))


def details(mb, L, surf):
    claws(mb, L, surf)
    face_details(mb, L, surf)

SPEC = q.Spec(
    name="ThalassocnusNatansRest" if REST else "ThalassocnusNatans",
    rest=REST,
    leg_f=0.53, leg_h=0.65, length=0.95, girth=(0.30, 0.27), belly=1.12,
    leg_r=(0.098, 0.105), leg_taper=0.76, foot="knuckle", foot_r=1.35, stride=0.10,
    neck_len=0.40, neck_angle=20, neck_r=(0.16, 0.105),
    # the builder's skull is shrunk inside the lofted head (head()); head_r[1] / head_len * eye_u
    # puts the eye 0.08 head lengths above the axis
    head_len=0.40, head_r=(0.05, 0.06), snout_r=(0.012, 0.012), head_pitch=26, cranium=1.0, jaw=0.0,
    eye_t=0.28, eye_u=0.53, eye_r=0.014,
    ears="none", ear_size=0.028,
    tail_len=0.88, tail_r=0.13, tail_droop=0.42,
    coat=(0.34, 0.27, 0.20), dark=(0.21, 0.16, 0.12), pale=(0.50, 0.42, 0.33), skin=(0.24, 0.21, 0.18),
    shag=0.009, voxel=0.014, max_tris=7200,
    extra=extra, extra_details=details,
)

if __name__ == "__main__":
    q.main(SPEC)
