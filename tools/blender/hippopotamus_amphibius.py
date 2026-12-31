"""
Procedural common hippopotamus (Hippopotamus amphibius, Pleistocene to today;
Africa, and during warm Ice Age spells as far north as Britain) for map colonies.

A barrel-bodied, short-legged giant about 3.5-5 m long and 1.5-3 tonnes, the
closest living relative of whales: a vast, wide muzzle with big tusk-like canines,
eyes, ears and nostrils set high on the head so they stay above the water, and a
short flat tail. Almost hairless grey-brown skin flushed pink around the eyes,
ears, face and belly.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (HippopotamusAmphibiusRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism);
also exercises the new "pillar" case in nh_neo_quad.feet() (the generic leg_front_rest/
leg_hind_rest previously had no foot at all for pillar-legged species, which this one is).

Usage:
  blender --background --python tools/blender/hippopotamus_amphibius.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/HippopotamusAmphibius.fbx (--rest: …Rest.fbx)
"""

import math  # noqa: F401
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


def nose(mb, L, surf, size=0.022, col=(0.05, 0.04, 0.04)):
    """Dark nose pad at the tip of the muzzle."""
    p, _n = surf.hit(L.h(0.8, 0, 0.02), L.F)
    mb.add(nh.ellipsoid(tuple(p), (size, size * 0.72, size * 0.72), subdivisions=2), col)


def boxy(p):
    """deform for nh.ellipsoid: a superellipsoid (p = 2 round, higher = squarer box with soft edges)."""
    def f(n):
        return 1.0 / (abs(n.x) ** p + abs(n.y) ** p + abs(n.z) ** p) ** (1.0 / p)
    return f


def hippo_extra(b, L):
    """The hippo's shape: one smooth barrel (no waist between chest and hips) sagging low between
    the short legs, a massive boxy head angled down, its broad squared muzzle swollen by the
    upper-lip pads, raised eye turrets and nostrils on top, round jowls behind the jaw and heavy
    rolls of skin under the throat."""
    s = L.s
    HL = s.head_len
    gy, gz = s.girth
    c = s.coat
    # barrel and low belly
    # one long egg-shaped barrel from chest to rump (a separate rump ball left a groove across the back)
    b.add(nh.ellipsoid((0, 0.02, L.axis_z(0) + gz * 0.06), (gy * 1.17, s.length * 0.86, gz * 1.05), subdivisions=4), c)  # barrel bulges mid-body (top view)
    b.add(nh.ellipsoid((0, L.yh - 0.06, L.zh + gz * 0.04), (gy * 1.02, 0.44, gz * 0.98), subdivisions=3), c)   # rump, blended
    # a smooth lofted back from the withers to the loins, high-res and slightly egg-shaped, that
    # bridges the joins of the barrel, rump and neck so the back is one line from the side and above
    ys_ = [L.ys - 0.12, L.ys + 0.10, -0.15, 0.15, L.yh - 0.10, L.yh + 0.12]
    rr = [0.86, 0.97, 1.02, 1.02, 0.98, 0.88]
    b.add(nh.tube([(0, y, L.axis_z(y) + gz * 0.05) for y in ys_], [gz * k for k in rr], sides=24,
                  scale_xy=(gy * 1.06 / gz, 1.0)), c)
    b.add(nh.ellipsoid((0, 0.05, L.axis_z(0) - gz * 0.35), (gy * 0.95, s.length * 0.5, gz * 0.75), subdivisions=3), c)
    rot = Matrix((Vector((1, 0, 0)), L.F, L.U)).transposed()   # local x across, y along the head, z up the head
    # FACE (photo-matched, front and side). Head-local: t along the head, sd across, u up (all x head_len).
    # muzzle: broad, rounded-square block, its top a little below the eye line (a dip, the "stop", in front of the eyes)
    b.add(nh.ellipsoid(L.h(0.84, 0, -0.08), (0.25, 0.17, 0.14), subdivisions=4, rotation=rot, deform=boxy(3.0)), c)
    # bridge between the eyes and the muzzle: narrower, so the face pinches in behind the muzzle seen from the front/top
    b.add(nh.ellipsoid(L.h(0.58, 0, 0.02), (0.16, 0.17, 0.13), subdivisions=3, rotation=rot, deform=boxy(2.4)), c)
    # broad brow block carrying the eyes: the head is as wide at the eyes as at the muzzle
    b.add(nh.ellipsoid(L.h(0.34, 0, 0.16), (0.20, 0.15, 0.12), subdivisions=3, rotation=rot, deform=boxy(2.4)), c)
    for sx in (-1, 1):
        # upper-lip pads: the big rounded lobes at the lower corners of the muzzle, hanging below the mouth line
        b.add(nh.ellipsoid(L.h(0.86, sx * 0.33, -0.24), (0.13, 0.18, 0.14), subdivisions=3, rotation=rot,
                           deform=boxy(2.2)), c)
        b.add(nh.ellipsoid(L.h(0.66, sx * 0.32, -0.27), (0.12, 0.16, 0.13), subdivisions=3, rotation=rot), c)
        # nostril mounds: raised domes on top of the muzzle front, wide-set
        b.add(nh.ellipsoid(L.h(1.0, sx * 0.17, 0.15), (0.048, 0.055, 0.035), subdivisions=3, rotation=rot), c)
        # eye turrets: domes at the top corners of the skull, standing above the forehead
        b.add(nh.ellipsoid(L.h(0.36, sx * 0.28, 0.32), (0.062, 0.075, 0.055), subdivisions=3, rotation=rot), c)
        # ears: small, upright, rounded leaves behind the eyes, a little narrower-set than the eyes
        er = Matrix.Rotation(sx * 0.35, 3, L.F) @ rot
        b.add(nh.ellipsoid(L.h(0.08, sx * 0.25, 0.44), (0.068, 0.030, 0.085), subdivisions=3, rotation=er), c)
        b.add(nh.ellipsoid(L.h(0.30, sx * s.head_r[0] / HL * 0.75, -0.26), (0.14, 0.20, 0.17)), c)   # jowl
    b.add(nh.ellipsoid(L.h(0.60, 0, -0.36), (0.22, 0.32, 0.14), rotation=rot, deform=boxy(2.5)), c)   # deep lower jaw
    b.add(nh.ellipsoid(L.h(0.86, 0, -0.34), (0.17, 0.14, 0.11), rotation=rot, deform=boxy(2.5)), c)   # broad chin
    # legs: one smooth tapering column each over the builder's muscles, so they read as pillars
    for x, y, zt, r in ((-gy * 0.62, L.ys, s.leg_f, s.leg_r[0]), (gy * 0.62, L.ys, s.leg_f, s.leg_r[0]),
                        (-gy * 0.62, L.yh, s.leg_h, s.leg_r[1]), (gy * 0.62, L.yh, s.leg_h, s.leg_r[1])):
        b.add(nh.tube([(x * 0.8, y, zt + gz * 0.6), (x, y, zt * 0.95), (x, y, zt * 0.5), (x, y, r * 0.7)],
                      [r * 0.9, r * 1.55, r * 1.3, r * 1.12], sides=14), c)
        b.add(nh.ellipsoid((x, y - r * 0.1, r * 0.55), (r * 1.22, r * 1.28, r * 0.6), subdivisions=3), c)   # round foot
    # the short, immensely thick neck, as rounded masses (a wide tube's end cap would stick out flat)
    n0, n1 = L.neck0, L.head0
    b.add(nh.ellipsoid(tuple(n0.lerp(n1, 0.4) - Vector((0, 0, gz * 0.35))), (gy * 0.95, 0.24, gz * 0.80), subdivisions=3), c)
    # the nape: a broad mass at full height bridging the back of the skull into the shoulders (no crease from above)
    b.add(nh.ellipsoid(tuple(n0.lerp(n1, 0.55) - Vector((0, 0, gz * 0.12))), (gy * 0.88, 0.26, gz * 0.70), subdivisions=3), c)
    # throat rolls
    n0, n1 = L.neck0, L.head0
    for k, t in enumerate((0.25, 0.7)):
        p = n0.lerp(n1, t) - Vector((0, 0, s.neck_r[1] * 0.75))
        b.add(nh.ellipsoid(tuple(p), (s.neck_r[0] * 0.85, 0.07, 0.10)), c)


def hippo_details(mb, L, surf):
    for sx in (-1, 1):
        root = Vector(L.h(0.84, sx * 0.24, -0.26))
        base, tipc = q.ivory_colours(L.s, {})
        tip = q.tube_tip(root, (sx * 0.15, -0.3, 1), 0.10, (0, -0.4, 0))
        mb.add(q.bent_tube(root, (sx * 0.15, -0.3, 1), 0.10, 0.022, bend=(0, -0.4, 0), tip_r=0.006),
               nh.horn_gradient(root, tip, base, tipc), alpha=nh.IVORY_ALPHA)
        # nostrils: dark comma-shaped slits on the top-front of each nostril mound, slanting inward
        o = Vector(L.h(1.0, sx * 0.17, 0.12))
        p, n = surf.hit(o, tuple((L.U * 0.75 + L.F * 0.66).normalized()))
        n = Vector(n).normalized()
        sl = L.F * 0.6 + Vector((-sx * 0.55, 0, 0))
        sl = (sl - n * sl.dot(n)).normalized()
        across = n.cross(sl).normalized()
        rot = Matrix((sl, across, n)).transposed()
        mb.add(nh.ellipsoid(tuple(p - n * 0.004), (0.026, 0.013, 0.006), subdivisions=2, rotation=rot),
               (0.10, 0.06, 0.06))


def pink(co, n, c, s):
    L = q.Layout(s)
    d = Vector(co) - L.hb
    HL = s.head_len
    t = d.dot(L.F) / HL
    u = d.dot(L.U) / HL
    sd = abs(d.x) / HL
    k = 0.0
    if t > 0.25 and (d - L.F * d.dot(L.F)).length < s.head_r[1] * 2.2:
        k = 0.12 * nh.smoothstep(0.25, 0.9, t)
        k += 0.30 * nh.smoothstep(0.1, -0.5, n.z) * nh.smoothstep(0.2, 0.5, t)   # pink lips and cheeks
        # pink rims round the eye turrets and on the ears
        k = max(k, 0.55 * (1 - nh.smoothstep(0.06, 0.14, (Vector((sd, t, u)) - Vector((0.30, 0.37, 0.30))).length)))
    if t > -0.1 and t < 0.25 and u > 0.36 and sd > 0.15:
        k = max(k, 0.6 * nh.smoothstep(0.38, 0.46, u))
    k = max(k, 0.55 * nh.smoothstep(-0.3, -0.8, n.z))
    c = nh.lerp(c, (0.78, 0.50, 0.45), k)
    # the gape: a long dark mouth line from the front of the muzzle curving back and up under the eye
    if 0.38 < t < 1.12 and sd > 0.12:
        ul = -0.25 + 0.24 * nh.smoothstep(0.80, 0.40, t) ** 1.6
        m = 1 - nh.smoothstep(0.015, 0.06, abs(u - ul))
        m *= nh.smoothstep(0.36, 0.44, t)
        c = nh.lerp(c, (0.18, 0.11, 0.11), 0.8 * m)
    return c


REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
SPEC = q.Spec(
    name="HippopotamusAmphibiusRest" if REST else "HippopotamusAmphibius",
    rest=REST,
    leg_f=0.29, leg_h=0.30, length=1.05, girth=(0.38, 0.37), belly=1.15,
    leg_r=(0.105, 0.115), leg_taper=0.85, foot="pillar", foot_r=1.0, stride=0.07,
    neck_len=0.14, neck_angle=-15, neck_r=(0.24, 0.26),
    head_len=0.56, head_r=(0.23, 0.21), snout_r=(0.17, 0.13), head_pitch=40, cranium=1.0, jaw=1.3,
    eye_t=0.42, eye_u=0.84, eye_r=0.029,
    ears="none",
    tail_len=0.16, tail_r=0.04, tail_droop=0.85, tail_tuft=0.025,
    # grey-brown back over pinkish flanks and belly (iNat photos: dry skin grey, wet/belly flushed pink)
    coat=(0.42, 0.35, 0.34), dark=(0.27, 0.23, 0.24), pale=(0.74, 0.52, 0.47), countershade=0.7,
    pattern=pink, extra=hippo_extra, extra_details=hippo_details,
    shag=0.0, voxel=0.019, max_tris=7600,
)

if __name__ == "__main__":
    q.main(SPEC)
