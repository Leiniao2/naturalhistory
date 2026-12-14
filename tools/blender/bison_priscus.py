"""
Procedural steppe bison (Bison priscus, Pleistocene of Eurasia and North
America) for map colonies.

The great wild cattle of the Ice Age mammoth steppe, about 3 m long and up to
2 m at the shoulder, the bison painted in the caves of Lascaux and Altamira: a
towering shoulder hump, a low rump, a massive head carried low with long,
upward-curving horns, a shaggy dark-brown mane and beard over the head, neck and
forelegs and a paler, shorter-haired body.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/bison_priscus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BisonPriscus.fbx
"""

import math  # noqa: F401

import bmesh  # noqa: E402
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402,F401
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


BODY = (0.25, 0.16, 0.10)      # short-haired barrel and rump, dark chocolate brown
CAPE = (0.36, 0.24, 0.13)      # long wool over the hump and shoulders, a little lighter and warmer
DARK = (0.10, 0.07, 0.05)      # head, beard, throat and the long hair of the forelegs, near black


def mane_line(L):
    """y of the clear rear edge of the mane at height z: well behind the withers on the back,
    slanting forward and down to just behind the elbow."""
    ys = L.ys
    return lambda z: ys + 0.10 + 0.32 * nh.smoothstep(L.s.leg_f * 0.9, L.zf + L.s.girth[1] * 1.4, z)


def ridge_profile(L):
    """(y, top z, half-width) of the withers ridge: rising steeply from the poll to its peak above
    the forelegs (tall spines of the thoracic vertebrae), then falling in a long slope to the low,
    narrow rump."""
    ys, zf, k = L.ys, L.zf, L.s.length
    return [(ys - 0.26, zf + 0.08, 0.13), (ys - 0.15, zf + 0.30, 0.17), (ys - 0.04, zf + 0.47, 0.19),
            (ys + 0.08, zf + 0.56, 0.20), (ys + 0.20 * k, zf + 0.56, 0.20), (ys + 0.34 * k, zf + 0.49, 0.19),
            (ys + 0.50 * k, zf + 0.40, 0.18), (ys + 0.66 * k, zf + 0.33, 0.16), (ys + 0.84 * k, zf + 0.27, 0.13),
            (ys + 1.00 * k, zf + 0.20, 0.08)]


def _catmull(pts, t):
    """Point on a Catmull-Rom curve through tuples pts at t in [0, 1]."""
    n = len(pts) - 1
    f = min(t * n, n - 1e-6)
    i = int(f)
    u = f - i
    p0, p1, p2, p3 = (pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n)])
    return tuple(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3)
                 for a, b, c, d in zip(p0, p1, p2, p3))


def ridge(L, rings=28, sides=18):
    """The withers ridge as one smooth loft of elliptical cross-sections (so it has no seams or
    scallops): each section reaches from inside the trunk up to the profile, flattened from the
    sides toward the top."""
    s = L.s
    gz = s.girth[1]
    prof = ridge_profile(L)
    bm = bmesh.new()
    loops = []
    for i in range(rings + 1):
        y, top, w = _catmull(prof, i / rings)
        base = L.axis_z(y) - gz * 0.6
        hh = (top - base) * 0.5
        zc = base + hh
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            sa = math.sin(a)
            # as wide as the barrel at the bottom, narrowing to the crest: a ridge, not a dome, and
            # no step where it meets the flanks
            ww = s.girth[0] * (w / 0.20) * (1.0 - 0.55 * ((sa + 1) * 0.5) ** 1.5)
            ring.append(bm.verts.new(Vector((math.cos(a) * ww, y, zc + sa * hh))))
        loops.append(ring)
    for a_, c_ in zip(loops, loops[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a_[k], a_[j], c_[j], c_[k]])
    bm.faces.new(list(reversed(loops[0])))
    bm.faces.new(loops[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bison_extra(b, L):
    """The bison's front end as one sweep of muscle and wool: the tall withers ridge flowing down
    into the low-hung head, a woolly cape widening the forequarters, the hair bonnet over the
    skull, the beard and throat hair, and the long 'chaps' on the forelegs."""
    s = L.s
    gy, gz = s.girth
    ys = L.ys
    # withers ridge: one smooth loft rising out of the trunk
    b.add(ridge(L), CAPE)
    # cape: the forequarters broader and deeper than the barrel behind them
    b.add(nh.ellipsoid((0, ys + 0.04, L.zf + 0.08), (gy * 1.45, 0.38, gz * 1.10), subdivisions=3), CAPE)
    # flank filler: the barrel runs straight into the haunch without a groove
    b.add(nh.ellipsoid((0, L.yh - 0.12, L.zh + gz * 0.05), (gy * 1.0, 0.36, gz * 0.98), subdivisions=3), BODY)
    # neck: thick and deep, no gap between the hump and the head
    n0, n1 = L.neck0, L.head0
    b.add(nh.ellipsoid(tuple(n0.lerp(n1, 0.5) + Vector((0, 0, 0.02))), (gy * 1.0, 0.20, gz * 0.95), subdivisions=3), DARK)
    # head hair: a bonnet of curly wool over the skull and between the horns, cheek tufts
    HL = s.head_len
    hr = s.head_r
    b.add(nh.ellipsoid(L.h(0.16, 0, 0.06), (hr[0] * 1.40, HL * 0.30, HL * 0.30), subdivisions=3), DARK)
    for sx in (-1, 1):
        b.add(nh.ellipsoid(L.h(0.36, sx * hr[0] / HL * 0.75, -0.08), (hr[0] * 0.55, HL * 0.22, HL * 0.28)), DARK)
    # beard and throat hair hanging below the jaw and neck
    chin = Vector(L.h(0.62, 0, -hr[1] / HL * 0.9))
    b.add(nh.tube([tuple(chin + Vector((0, 0.06, 0.06))), tuple(chin + Vector((0, 0.06, -0.10))),
                   tuple(chin + Vector((0, 0.08, -0.24)))], [0.085, 0.07, 0.035], sides=10, scale_xy=(0.75, 1.0)), DARK)
    b.add(nh.ellipsoid(tuple(n0.lerp(n1, 0.6) - Vector((0, -0.02, gz * 0.75))), (0.12, 0.18, 0.16)), DARK)
    # the forelegs' long hair, from the shoulder down to just above the knee
    r = s.leg_r[0]
    zt = s.leg_f
    for x, st in ((-gy * 0.62, -s.stride), (gy * 0.62, s.stride * 0.8)):
        elbow = Vector((x, ys + r * 0.6, zt * 0.88))
        knee = Vector((x, ys + st * 0.55, zt * 0.36))
        b.add(nh.tube([(x * 0.85, ys - 0.02, zt + 0.16), tuple(elbow), tuple(elbow.lerp(knee, 0.55)),
                       tuple(elbow.lerp(knee, 0.85))], [r * 1.9, r * 1.65, r * 1.35, r * 0.95], sides=12), DARK)
    # hind legs: the gaskin tapering smoothly into the hock instead of a thin shank with a knob
    r = s.leg_r[1]
    zt = s.leg_h
    for x, st in ((-gy * 0.62, s.stride * 0.7), (gy * 0.62, -s.stride)):
        stifle = Vector((x * 1.02, L.yh - r * 1.0, zt * 0.72))
        hock = Vector((x, L.yh + r * 0.9 + st * 0.5, zt * 0.36))
        b.add(nh.tube([tuple(stifle + Vector((0, -r * 0.2, r * 0.6))), tuple(stifle.lerp(hock, 0.5)), tuple(hock)],
                      [r * 1.45, r * 1.2, r * 0.95], sides=12), BODY)


def coat(co, n, c, s):
    """Colour by region: the dark head, beard and leg hair, the tawny cape ending in a clear
    line behind the shoulders, the shorter, darker brown body."""
    L = q.Layout(s)
    edge = mane_line(L)(co.z)
    cape = nh.smoothstep(edge + 0.04, edge - 0.04, co.y)
    k_dark = max(nh.smoothstep(L.ys - 0.12, L.ys - 0.30, co.y),          # the head and neck
                 nh.smoothstep(L.zf - 0.02, L.zf - 0.30, co.z))           # beard, chest, forelegs
    top = nh.lerp(CAPE, DARK, k_dark)
    c = nh.lerp(BODY, top, cape)
    if co.z < s.leg_h * 0.7:                                             # lower legs dark
        c = nh.lerp(c, DARK, nh.smoothstep(s.leg_h * 0.7, s.leg_h * 0.45, co.z))
    c = nh.lerp(c, nh.lerp(c, (0.0, 0.0, 0.0), 0.5), 0.35 * max(0.0, noise.noise(Vector(co) * 6.0)))
    return c


def shag(co, s):
    """Long, shaggy hair inside the mane, short on the barrel, rump and hind legs."""
    L = q.Layout(s)
    edge = mane_line(L)(co.z)
    return 0.25 + 0.75 * nh.smoothstep(edge + 0.05, edge - 0.05, co.y)


def nose(mb, L, surf, size=0.022, col=(0.05, 0.04, 0.04)):
    """Dark nose pad at the tip of the muzzle."""
    for sx in (-1, 1):  # the two nostrils on the broad, dark muzzle
        p, n = surf.hit(L.h(0.9, sx * 0.09, 0.0), L.F)
        mb.add(nh.ellipsoid(tuple(p - n * size * 0.3), (size, size * 0.8, size * 0.8), subdivisions=2), col)


SPEC = q.Spec(
    name="BisonPriscus",
    leg_f=0.54, leg_h=0.53, length=1.20, girth=(0.26, 0.29), belly=1.04,
    hump=0.0,
    leg_r=(0.082, 0.062), leg_taper=0.70, foot="hoof", foot_r=1.1, stride=0.12,
    neck_len=0.22, neck_angle=-22, neck_r=(0.25, 0.23),
    head_len=0.40, head_r=(0.16, 0.17), snout_r=(0.12, 0.095), head_pitch=68, cranium=1.1,
    eye_t=0.34, eye_u=0.35,
    ears="point", ear_size=0.045, mane=0.0, beard=0.0,
    tail_len=0.42, tail_r=0.028, tail_tuft=0.05, tail_droop=0.95,
    horns=[dict(t=0.17, s=sx * 0.42, u=0.02, len=0.56, r=0.066, tip=0.008, dir=(sx * 1, -0.15, -0.40),
                bend=(-sx * 1.5, -0.45, 2.0), color=(0.40, 0.36, 0.30), tip_color=(0.07, 0.06, 0.05),
                surface=False) for sx in (-1, 1)],
    coat=BODY, dark=(0.12, 0.08, 0.05), pale=(0.26, 0.18, 0.12), countershade=0.35,
    mane_col=DARK, leg_col=DARK,
    pattern=coat, extra=bison_extra, extra_details=lambda mb, L, surf: nose(mb, L, surf, 0.022),
    shag=0.022, shag_mask=shag, voxel=0.018, max_tris=7000,
)

if __name__ == "__main__":
    q.main(SPEC)
