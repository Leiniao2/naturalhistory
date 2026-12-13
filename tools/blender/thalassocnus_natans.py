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

Usage:
  blender --background --python tools/blender/thalassocnus_natans.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ThalassocnusNatans.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402
from mathutils import Vector  # noqa: E402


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
            ln = 0.075 + (0.025 if k == 1 else 0.0)
            mb.add(q.bent_tube(root, (a * 0.25, -1.0, -0.15), ln, r * 0.30, bend=(0, 0.2, -1.6), tip_r=0.002, flat=0.75),
                   q.CLAW, alpha=nh.HORN_ALPHA)


def extra(b, L):
    s = L.s
    gy, gz = s.girth
    c = s.coat
    # broad sloth pelvis: the hips are the widest, highest part of the back
    b.add(nh.ellipsoid((0, L.yh - s.length * 0.12, L.zh + gz * 0.02), (gy * 1.12, s.length * 0.36, gz * 0.98), subdivisions=3), c)
    # deep, rounded rib cage behind the shoulders
    b.add(nh.ellipsoid((0, L.ys + s.length * 0.42, L.axis_z(L.ys + s.length * 0.42) - gz * 0.08),
                       (gy * 1.14, s.length * 0.56, gz * 1.02), subdivisions=3), c)
    # fill the waist behind the shoulder blades so the trunk reads as one smooth barrel from above
    b.add(nh.ellipsoid((0, L.ys + s.length * 0.12, L.zf + gz * 0.05), (gy * 1.1, s.length * 0.3, gz * 1.02), subdivisions=3), c)
    # thick neck base sloping smoothly out of the chest (no step at the withers)
    nb = L.neck0 + L.neck_dir * s.neck_len * 0.28
    b.add(nh.ellipsoid(tuple(nb + Vector((0, 0.02, -0.02))), (s.neck_r[0] * 1.05, s.neck_len * 0.38, s.neck_r[0] * 1.12),
                       subdivisions=3), c)
    # thick tail base blending out of the rump
    root = Vector((0, L.yh + gy * 0.75, L.zh + gz * 0.35))
    b.add(nh.ellipsoid(tuple(root + Vector((0, -gy * 0.15, -gz * 0.1))), (s.tail_r * 1.25, gy * 0.9, s.tail_r * 1.3)), c)
    # the builder's tail ends blunt: continue it to a tapering point near the ground
    pts = tail_points(L)
    d = (pts[-1] - pts[-2]).normalized()
    end = pts[-1] + (d + Vector((0, 0, -0.25))).normalized() * s.tail_len * 0.28
    b.add(nh.tube([tuple(pts[-2]), tuple(pts[-1]), tuple(end)], [s.tail_r * 0.55, s.tail_r * 0.4, s.tail_r * 0.08],
                  sides=10), c)
    # downturned premaxilla: the snout tip drops over the front of the lower jaw as a broad, flat
    # spatula (the cropping pad)
    HL = s.head_len
    tip = Vector(L.h(1.0, 0, -0.07))
    b.add(nh.tube([L.h(0.82, 0, -0.01), tuple(tip), tuple(tip + Vector((0, -HL * 0.05, -HL * 0.09)))],
                  [s.snout_r[1] * 0.95, s.snout_r[1] * 0.85, s.snout_r[1] * 0.55], sides=12, scale_xy=(1.45, 0.8)),
          s.skin)
    # deep jugal flange under the eye and the masseter over it: the sloth's deep cheek
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.36, sx * s.head_r[0] / HL * 0.75, -0.13), (s.head_r[0] * 0.35, HL * 0.16, s.head_r[1] * 0.75)), c)
    # deep lower jaw (long mandibular spout under the snout)
    b.add(nh.tube([L.h(0.30, 0, -0.20), L.h(0.62, 0, -0.17), L.h(0.93, 0, -0.14)],
                  [s.head_r[1] * 0.7, s.head_r[1] * 0.55, s.snout_r[1] * 0.6], sides=12, scale_xy=(1.15, 1.0)), c)


SPEC = q.Spec(
    name="ThalassocnusNatans",
    leg_f=0.46, leg_h=0.60, length=0.95, girth=(0.30, 0.27), belly=1.12,
    leg_r=(0.078, 0.085), leg_taper=0.70, foot="knuckle", foot_r=1.35, stride=0.10,
    neck_len=0.40, neck_angle=20, neck_r=(0.16, 0.105),
    head_len=0.40, head_r=(0.095, 0.125), snout_r=(0.06, 0.055), head_pitch=26, cranium=1.1, jaw=0.0,
    eye_t=0.30, eye_u=0.30,
    ears="round", ear_size=0.035,
    tail_len=0.88, tail_r=0.13, tail_droop=0.42,
    coat=(0.34, 0.27, 0.20), dark=(0.21, 0.16, 0.12), pale=(0.50, 0.42, 0.33), skin=(0.24, 0.21, 0.18),
    shag=0.009, voxel=0.017, max_tris=6500,
    extra=extra, extra_details=claws,
)

if __name__ == "__main__":
    q.main(SPEC)
