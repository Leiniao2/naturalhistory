"""
Procedural Toxodon platensis (Pleistocene of South America) for map colonies:
a toxodontid notoungulate, one of South America's native hoofed mammals,
described by Owen from the skull Darwin bought in Uruguay.

Rhino-sized (~2.7 m, ~1.1 t) and barrel-bodied on short, straight, pillar legs
with three-toed feet; the hind legs are longer than the front, but the tall
withers spines keep the back about level from shoulders to rump. Short thick
neck carrying a huge head low: the skull is about as deep as long (very deep
lower jaw), broad across the cheek arches, pinched behind a broad, squared
muzzle (triangular from above). Small round ears high on the skull, short
hanging tail. Grey-brown, sparsely haired skin (inferred).
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (ToxodonPlatensisRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism).
Stands in for a rhino in this batch: the real rhinos in this game all share nh_rhino.py, a
separate lofted-body kit with no rest support of its own (adding one would be new pose-design
work, not a flag flip) - toxodon is pillar-legged like a rhino and uses the plain nh_neo_quad
builder directly, so this also exercises the new "pillar" case in nh_neo_quad.feet() (the generic
leg_front_rest/leg_hind_rest previously had no foot at all for pillar-legged species).

Usage:
  blender --background --python tools/blender/toxodon_platensis.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/ToxodonPlatensis.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402


def _head_rot(s, roll=0.0, yaw=0.0):
    """Rotation that lines an ellipsoid's local y up with the head axis (pitched down by
    head_pitch), optionally tilted outward (roll about the head axis) and yawed."""
    r = Matrix.Rotation(math.radians(s.head_pitch), 3, "X")
    if roll or yaw:
        r = r @ Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(roll), 3, "Y")
    return r


def _boxy(p):
    """deform for nh.ellipsoid: a superellipsoid (p > 2 squares the outline off)."""
    def f(n):
        return (abs(n.x) ** p + abs(n.y) ** p + abs(n.z) ** p) ** (-1.0 / p)
    return f


def _extra(b, L):
    """Toxodont head and neck (skulls MLP / NHM / Valencia, Owen 1840 top view, Lydekker 1894,
    Horsfall 1913): a very deep lower jaw with a broad rounded angle; wide cheek arches flaring
    well beyond the cranium (from the front the head is broadest across the cheeks); a broad,
    flat forehead running forward into a flat-topped nose; small eyes set high and far back
    under a low bony brow; a broad squared, truncated muzzle (wide incisor arcade) with the
    nostrils high on its front, an upper lip overhanging the shorter lower lip, and a long mouth
    line; small leaf-shaped ears set high at the back of the skull. Then the thick neck and the
    withers spines that keep the back level."""
    s = L.s
    HL = s.head_len
    hr, sr = s.head_r, s.snout_r
    c = s.coat
    R = _head_rot(s)
    # mandible: deep rounded angle under the back of the skull, deep body under the cheek teeth
    b.add(nh.ellipsoid(L.h(0.28, 0, -hr[1] / HL * 1.05), (hr[0] * 0.92, HL * 0.22, hr[1] * 0.78)), c)
    b.add(nh.ellipsoid(L.h(0.58, 0, -sr[1] / HL * 1.10), (sr[0] * 0.92, HL * 0.24, sr[1] * 0.62), rotation=R), c)
    # cheek arches: the zygomatic flare, broadest just below and behind the eye
    # (long, low arches under masseter bulk: wide but smooth in life, not separate knobs)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.31, sx * hr[0] / HL * 1.0, -0.075), (0.085, HL * 0.30, 0.10), rotation=R), c)
        b.add(nh.ellipsoid(L.h(0.30, sx * hr[0] / HL * 0.70, -0.17), (0.14, HL * 0.24, 0.17), rotation=R), c)
    # broad, flat forehead and nose bridge
    b.add(nh.ellipsoid(L.h(0.42, 0, hr[1] / HL * 0.50), (hr[0] * 0.86, HL * 0.30, 0.075), rotation=R), c)
    # low bony brow over each eye
    eu = hr[1] / HL * s.eye_u
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(s.eye_t + 0.01, sx * hr[0] / HL * 0.68, eu + 0.10), (0.040, 0.070, 0.015), rotation=R), c)
    # squared, truncated muzzle (wide incisor arcade), nostrils high on the front
    b.add(nh.ellipsoid(L.h(0.93, 0, -0.015), (sr[0] * 1.12, 0.10, sr[1] * 0.98), subdivisions=4, rotation=R,
                       deform=_boxy(3.2)), c)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.98, sx * 0.075 / HL, 0.05), (0.05, 0.05, 0.042), rotation=R), c)
    # upper lip overhanging the shorter, receding lower lip and chin
    b.add(nh.ellipsoid(L.h(0.88, 0, -sr[1] / HL * 0.78), (sr[0] * 1.06, 0.15, 0.065), rotation=R,
                       deform=_boxy(2.6)), c)
    b.add(nh.ellipsoid(L.h(0.84, 0, -sr[1] / HL * 1.42), (sr[0] * 0.80, 0.12, 0.06), rotation=R), c)
    # small leaf-shaped ears, high at the back of the skull, angled out and back
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.10, sx * hr[0] / HL * 0.80, hr[1] / HL * 0.80),
                           (0.024, 0.055, 0.062), rotation=_head_rot(s, roll=sx * 55, yaw=sx * -30) @
                           Matrix.Rotation(math.radians(-55), 3, "X")), s.dark)
    # thick neck: one smooth mass from the chest to the back of the skull
    mid = (L.neck0 + L.head0) * 0.5
    b.add(nh.ellipsoid(tuple(mid + Vector((0, 0.03, -0.01))), (0.24, s.neck_len * 0.9, 0.25)), c)
    # withers: long low ridge over the shoulders, fading back along the spine, so the back line
    # stays level although the front legs are the shorter pair
    gy, gz = s.girth
    b.add(nh.ellipsoid((0, L.ys + gy * 0.75, L.zf + gz * 0.55), (gy * 0.70, s.length * 0.45, gz * 0.62)), c)
    # rump: rounded croup over the hips, tail set low
    b.add(nh.ellipsoid((0, L.yh - gy * 0.25, L.zh + gz * 0.12), (gy * 0.98, gy * 1.6, gz * 0.88)), c)


def _face_paint(co, n, c, s):
    """Dark nostril slits high on the muzzle front, a dark mouth line under the overhanging
    upper lip, a darker bare muzzle and a dark rim round the eyes."""
    L = q.Layout(s)
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u, x = d.dot(L.F) / HL, d.dot(L.U) / HL, abs(co.x)
    if t < 0.15:
        return c
    sr = s.snout_r
    if t > 0.80:   # bare muzzle
        c = nh.lerp(c, s.dark, 0.35 * nh.smoothstep(0.80, 0.95, t))
    # nostrils: comma-shaped slits, high on the front, angled out
    nu, nx = 0.09, 0.075
    if t > 0.90 and n.dot(L.F) > 0.3:
        dx, du = (x - nx) / 0.028, (u - nu - (x - nx) * 0.25 / HL) / (0.020 / HL)
        if dx * dx + du * du < 1.0:
            return nh.lerp(c, (0.06, 0.05, 0.04), 0.95)
    # mouth line: just under the upper-lip rim, from the corner (t 0.62) round the front
    mu = -sr[1] / HL * 1.10
    if t > 0.60 and abs(u - mu) < 0.020 / HL:
        return nh.lerp(c, (0.08, 0.06, 0.05), 0.9 * nh.smoothstep(0.60, 0.66, t))
    return c


REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
SPEC = q.Spec(
    name="ToxodonPlatensisRest" if REST else "ToxodonPlatensis",
    rest=REST,
    # Lydekker 1894 skeleton, Museo de La Plata and Ghent mounts, Horsfall 1913 restoration:
    # height (withers) / length (snout-rump) ~0.52; belly clearance ~0.30 of height; head ~0.22 of
    # length, about as deep as long, carried low; hind legs longer than front, back about level
    leg_f=0.40, leg_h=0.50, length=1.00, girth=(0.34, 0.33), belly=1.22,
    leg_r=(0.118, 0.125), leg_taper=0.80, foot="pillar", foot_r=1.15, stride=0.10,
    neck_len=0.30, neck_angle=-40, neck_r=(0.20, 0.19),
    head_len=0.56, head_r=(0.20, 0.23), snout_r=(0.17, 0.15), head_pitch=42, jaw=1.9,
    # small eyes, high and far back under a low brow (orbit over the back of the tooth row)
    eye_t=0.40, eye_u=0.45, eye_r=0.032,
    ears="none",  # leaf ears built in _extra
    tail_len=0.36, tail_r=0.045, tail_tuft=0.025, tail_droop=0.85,
    coat=(0.43, 0.39, 0.34), dark=(0.30, 0.27, 0.23), pale=(0.58, 0.54, 0.47), countershade=0.5,
    shag=0.004, voxel=0.02, max_tris=6000,
    pattern=_face_paint,
    extra=_extra,
)

if __name__ == "__main__":
    q.main(SPEC)
