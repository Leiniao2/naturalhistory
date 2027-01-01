"""
Procedural Nesodon imbricatus (Early Miocene of Patagonia) for map colonies:
a toxodontid notoungulate, a South American hoofed mammal with no living kin.

A tapir- to cow-sized grazer with a barrel body, short stout legs on three-toed
feet, a big, broad head with a blunt muzzle and chisel-like front teeth, small
ears and a short tail. Grey-brown hide.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (NesodonImbricatusRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism);
this script's own head/neck/withers (extra=_extra) are placed through nh_neo_quad's own Layout, so
they settle down with the rest of the body with no separate change. foot="pillar" already has a
generic REST foot pad (nh_neo_quad.feet()).

Usage:
  blender --background --python tools/blender/nesodon_imbricatus.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/NesodonImbricatus.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged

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
    """Toxodont head (Nesodon skulls AMNH / Abel 1912 / Scott 1912; Uchytel 2014, 2020 and Knight
    1905 restorations; Toxodon skull front view for the face width): a deep skull with a very
    deep lower jaw and broad rounded angle; cheek arches flaring wider than the cranium; a flat,
    straight forehead and nose bridge; small eyes high on the side, a little behind mid-head,
    under a low brow; a blunt, truncated muzzle with large nostrils high on its front, an upper
    lip overhanging the lower and a long mouth line; small upright oval ears at the back of the
    skull. Then the thick neck and the withers."""
    s = L.s
    HL = s.head_len
    hr, sr = s.head_r, s.snout_r
    c = s.coat
    R = _head_rot(s)
    # mandible angle and jowls: deep, wide, behind the cheek teeth
    b.add(nh.ellipsoid(L.h(0.30, 0, -hr[1] / HL * 0.90), (hr[0] * 0.92, HL * 0.26, hr[1] * 0.80), rotation=R), c)
    b.add(nh.ellipsoid(L.h(0.52, 0, -sr[1] / HL * 1.15), (sr[0] * 1.0, HL * 0.32, sr[1] * 0.62), rotation=R), c)
    # cheek arches: the zygomatic flare, broadest just below and behind the eye
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.32, sx * hr[0] / HL * 0.88, -0.07), (0.045, HL * 0.30, 0.06), rotation=R), c)
        b.add(nh.ellipsoid(L.h(0.30, sx * hr[0] / HL * 0.55, -0.15), (0.10, HL * 0.24, 0.13), rotation=R), c)
    # flat forehead and nose bridge
    b.add(nh.ellipsoid(L.h(0.45, 0, hr[1] / HL * 0.45), (hr[0] * 0.80, HL * 0.34, 0.06), rotation=R), c)
    # low bony brow over each eye
    eu = hr[1] / HL * s.eye_u
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(s.eye_t + 0.01, sx * hr[0] / HL * 0.70, eu + 0.09), (0.032, 0.055, 0.013), rotation=R), c)
    # blunt, truncated muzzle, nostrils high on the front
    b.add(nh.ellipsoid(L.h(0.92, 0, -0.01), (sr[0] * 1.05, 0.08, sr[1] * 0.98), subdivisions=4, rotation=R,
                       deform=_boxy(3.0)), c)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.97, sx * 0.06 / HL, 0.05), (0.04, 0.04, 0.034), rotation=R), c)
    # upper lip overhanging the shorter, receding lower lip and chin
    b.add(nh.ellipsoid(L.h(0.87, 0, -sr[1] / HL * 0.80), (sr[0] * 1.0, 0.12, 0.05), rotation=R,
                       deform=_boxy(2.6)), c)
    b.add(nh.ellipsoid(L.h(0.82, 0, -sr[1] / HL * 1.40), (sr[0] * 0.78, 0.10, 0.05), rotation=R), c)
    # small upright oval ears, high at the back of the skull, angled out and a little back
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.08, sx * hr[0] / HL * 0.78, hr[1] / HL * 0.85),
                           (0.040, 0.013, 0.068), rotation=_head_rot(s, roll=sx * 30, yaw=sx * 30) @
                           Matrix.Rotation(math.radians(-50), 3, "X")), s.dark)
    # thick neck: one smooth mass from the chest to the back of the skull (the builder's neck
    # tube is kept thin so its flat end stays buried in the chest instead of ridging the withers)
    mid = (L.neck0 + L.head0) * 0.5
    b.add(nh.ellipsoid(tuple(mid + Vector((0, 0.02, -0.02))), (0.21, s.neck_len * 0.85, 0.22)), c)
    # withers: a long low ridge over the shoulders, fading back along the spine
    gy, gz = s.girth
    b.add(nh.ellipsoid((0, L.ys + gy * 0.6, L.zf + gz * 0.60), (gy * 0.66, s.length * 0.42, gz * 0.58)), c)


def _nostrils(mb, L, surf):
    """Large oval nostrils high on the front corners of the blunt muzzle (Uchytel 2014/2020; the
    nasal opening of the skull sits high over the incisors): dark ovals set into the skin, long
    axis slanting up and out, so they read from the front and in profile."""
    s = L.s
    HL = s.head_len
    for sx in (-1, 1):
        o = Vector(L.h(0.80, sx * 0.03 / HL, 0.03 / HL))
        d = (L.F * 1.0 + Vector((sx * 0.45, 0, 0)) + L.U * 0.35).normalized()
        p, n = surf.hit(o, tuple(d))
        n = Vector(n).normalized()
        up = L.U - n * L.U.dot(n)
        up.normalize()
        side = up.cross(n).normalized()
        tilt = Matrix.Rotation(math.radians(sx * -25), 3, n)
        rot = (tilt @ Matrix((side, up, n)).transposed())
        mb.add(nh.ellipsoid(tuple(p - n * 0.0038), (0.011, 0.019, 0.005), subdivisions=3, rotation=rot),
               (0.05, 0.04, 0.035))


def _face_paint(co, n, c, s):
    """A dark mouth line under the overhanging upper lip,
    a darker bare muzzle."""
    L = q.Layout(s)
    HL = s.head_len
    d = Vector(co) - L.hb
    t, u, x = d.dot(L.F) / HL, d.dot(L.U) / HL, abs(co.x)
    if t < 0.15:
        return c
    sr = s.snout_r
    if t > 0.78:   # bare muzzle
        c = nh.lerp(c, s.dark, 0.35 * nh.smoothstep(0.78, 0.95, t))
    mu = -sr[1] / HL * 0.92
    k = 1.0 - nh.smoothstep(0.008 / HL, 0.020 / HL, abs(u - mu))
    if t > 0.50 and k > 0:
        return nh.lerp(c, (0.08, 0.06, 0.05), 0.85 * k * nh.smoothstep(0.50, 0.60, t))
    return c


SPEC = q.Spec(
    name="NesodonImbricatusRest" if REST else "NesodonImbricatus",
    rest=REST,
    # Scott 1912 skeleton / Knight 1905: back highest at the withers, sloping to the rump;
    # belly clearance ~0.31 of height; short thick neck carrying a huge, deep head low
    leg_f=0.40, leg_h=0.34, length=0.90, girth=(0.29, 0.31), belly=1.08,
    leg_r=(0.102, 0.108), leg_taper=0.80, foot="pillar", foot_r=1.1, stride=0.10,
    neck_len=0.27, neck_angle=-36, neck_r=(0.18, 0.18),
    head_len=0.40, head_r=(0.16, 0.18), snout_r=(0.115, 0.10), head_pitch=32, jaw=1.5,
    # small eyes, high on the side a little behind mid-head, under a low brow
    eye_t=0.38, eye_u=0.45, eye_r=0.030,
    ears="none",  # upright oval ears built in _extra
    tail_len=0.34, tail_r=0.035, tail_tuft=0.025, tail_droop=0.9,
    coat=(0.42, 0.38, 0.33), dark=(0.30, 0.27, 0.23), pale=(0.58, 0.54, 0.47), countershade=0.5,
    shag=0.004, voxel=0.019, max_tris=6000,
    pattern=_face_paint,
    extra_details=_nostrils,
    extra=_extra,
)

if __name__ == "__main__":
    q.main(SPEC)
