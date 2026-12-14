"""
Procedural Daeodon shoshonensis (latest Oligocene - Early Miocene of North
America) for map colonies: the largest entelodont, or "hell pig".

A cow-sized, pig-like omnivore with a huge, long head nearly a metre long, its
cheekbones flaring into big bony flanges below the eyes and knobs under the
chin; a tall shoulder hump over a short back, long slender legs on two-toed
hooves and a thin tail. Dark, bristly coat. Built with nh_neo_quad.py.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/daeodon_shoshonensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DaeodonShoshonensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402
import nh_face_post as fp  # noqa: E402

def head_extra(b, L):
    """Entelodont head: a deep lower jaw with small chin knobs, wide zygomatic arches with the
    small cheek (jugal) flanges hanging below the eyes."""
    s, c = L.s, L.s.coat
    HL = s.head_len
    hr, sr = s.head_r, s.snout_r
    h = L.h
    # deep mandible, from below the ear to the chin
    b.add(q.nh.tube([h(0.2, 0, -hr[1] / HL * 0.75), h(0.5, 0, -hr[1] / HL * 0.7), h(0.85, 0, -sr[1] / HL * 0.9)],
                    [hr[1] * 0.6, hr[1] * 0.42, sr[1] * 0.4], sides=14, scale_xy=(1.1, 1.0)), c)
    # the occiput: blends the back of the skull into the thick neck (no crease)
    b.add(q.nh.ellipsoid(h(0.06, 0, 0.0), (hr[0] * 0.95, HL * 0.17, hr[1] * 0.95)), c)
    r1 = s.neck_r[1]
    b.add(q.nh.ellipsoid(tuple(L.head0 + q.Vector((0, 0.02, 0))), (r1 * 1.02, r1 * 1.1, r1 * 1.08)), c)
    # the back behind the hump falls smoothly to the loins (no hollow seen from above)
    gy, gz = s.girth
    yb = s.hump_y * s.length + s.length * 0.28
    b.add(q.nh.ellipsoid((0, yb, L.axis_z(yb) + gz * 0.55), (gy * 0.62, s.length * 0.26, gz * 0.5)), c)
    r0 = s.neck_r[0]
    b.add(q.nh.ellipsoid(tuple(L.neck0 + q.Vector((0, 0.04, -0.02))), (r0 * 1.0, r0 * 1.2, r0 * 1.15)), c)
    # broader hump base: the withers spread into the shoulders (not a narrow ridge from above)
    yh = s.hump_y * s.length
    for dy, ky in ((0.0, 1.0), (0.12, 0.92)):
        y_ = yh + dy * s.length
        b.add(q.nh.ellipsoid((0, y_, L.axis_z(y_) + gz * 0.5), (gy * 1.0 * ky, s.length * 0.17, gz * 0.5)), c)
    # deep, laterally flattened snout (entelodont): taller than wide, keeping the top line
    for u, kz in ((0.52, 1.75), (0.64, 1.7), (0.76, 1.6), (0.88, 1.45)):
        b.add(q.nh.ellipsoid(h(u, 0, -sr[1] / HL * (kz - 1.0) * 0.8), (sr[0] * 0.95, HL * 0.085, sr[1] * kz)), c)
    for sx in (-1, 1):
        # zygomatic arch: the widest part of the skull, behind the eyes
        b.add(q.nh.ellipsoid(h(0.3, sx * hr[0] / HL * 0.95, -hr[1] / HL * 0.05), (hr[0] * 0.38, HL * 0.13, hr[1] * 0.4)), c)
        # the cheek flange hanging below it
        b.add(q.nh.ellipsoid(h(0.38, sx * hr[0] / HL * 1.0, -hr[1] / HL * 0.75), (hr[0] * 0.2, HL * 0.09, hr[1] * 0.42)), c)
        # chin knobs under the front of the jaw
        b.add(q.nh.ellipsoid(h(0.68, sx * sr[0] / HL * 0.6, -sr[1] / HL * 1.7), (sr[0] * 0.35, HL * 0.05, sr[1] * 0.35)), c)


SPEC = q.Spec(
    name="DaeodonShoshonensis",
    # 1.77 m at the shoulder, 3.7 m long, skull 90 cm (Wikipedia; AMNH/Carnegie mounts): a long,
    # deep trunk (withers-rump ~1.1x shoulder height) under a tall hump of thoracic spines sloping to
    # a lower rump, long slender but sturdy two-toed legs, a huge long head on a short neck
    leg_f=0.92, leg_h=0.8, length=1.0, girth=(0.24, 0.29),
    hump=0.65, hump_y=-0.3,
    leg_r=(0.085, 0.08), leg_taper=0.66, foot="hoof", stride=0.12,
    neck_len=0.3, neck_angle=-38, neck_r=(0.25, 0.21),
    head_len=0.7, head_r=(0.16, 0.23), snout_r=(0.065, 0.1), head_pitch=32, jaw=0.75, eye_u=0.45,
    ears="none", ear_size=0.065, eye_t=0.3,   # ears: cupped shells from FACE
    tail_len=0.32, tail_r=0.025, tail_tuft=0.03, tail_droop=0.9,
    mane=0.0, extra=head_extra,
    coat=(0.30, 0.24, 0.19), dark=(0.16, 0.12, 0.10), pale=(0.48, 0.40, 0.32),
    mane_col=(0.14, 0.11, 0.09), shag=0.008, voxel=0.016, max_tris=7600,  # x2.6 in nh_neo_quad: ~20k LOD0
)

# Face (2026-12 face rework, nh_face_post; nh_neo_quad untouched), model units after the build.
# Entelodont skull and restorations (Harder, Knight) with the wild boar as the living look-alike:
# a long deep snout ending in a flat dark nose disc with forward nostrils, a long lip line
# rising back to the cheek flanges, small deep-set eyes high on the skull under a heavy brow, and
# erect pointed cupped ears. The builder's bead eyes and lids are dropped.
FACE = dict(
    drop=[((0.117, -0.958, 1.151), 0.075)],
    eye=dict(at=(0.11, -0.96, 1.16), out=(1, -0.35, 0.3), r=0.026, sink=0.55, lid=0.25, brow=0.65, bulge=0.05,
             iris=(0.14, 0.09, 0.05), skin=(0.30, 0.24, 0.19)),
    sculpt=[((0.0, -1.385, 0.80), (0.05, 0.03, 0.065), 0.008)],                # nose disc rim
    nostrils=dict(at=(0.02, -1.395, 0.80), out=(0.3, -1, -0.1), r=0.012, depth=0.8, shape=(0.8, 0.5, 0.65)),
    lip=dict(path=[(-1.39, 0.775), (-1.33, 0.775), (-1.26, 0.78), (-1.19, 0.80), (-1.12, 0.83), (-1.06, 0.87)],
             width=0.008, depth=0.008, x_min=0.03, col=(0.12, 0.09, 0.07)),
    paint=[((0.0, -1.392, 0.80), (0.05, 0.02, 0.065), (0.12, 0.09, 0.08))],
    ears=[dict(base=(0.12, -0.80, 1.40), up=(0.4, 0.25, 1), open=(1, -0.6, 0.1), length=0.11, width=0.04,
               cup=0.5, shape="point", coat=(0.22, 0.17, 0.13), inner=(0.40, 0.30, 0.26))],
)
fp.hook(FACE)

if __name__ == "__main__":
    q.main(SPEC)
