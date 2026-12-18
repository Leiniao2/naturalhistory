"""
Procedural pronghorn (Antilocapra americana, living, western North America) for
map colonies: the fastest land animal of the Americas, the sole survivor of the
Antilocapridae.

A slender, deer-sized runner about 1.4 m long: long thin legs with small black
hooves, a compact deep-chested body, a medium neck and a long head with very
large eyes set high and the black, forked, backward-hooked horn sheaths of the
male. Coat tan-cinnamon above with a white belly and flanks, two white bands
across the throat, white cheeks, a black face patch and a big white rump patch
around the short tail. Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--female: the doe (AntilocapraAmericanaFemale.fbx, species.json femaleModel): short straight
horn spikes no longer than a third of the ear, no prong, and a brown (not black) face mask.

Usage:
  blender --background --python tools/blender/antilocapra_americana.py -- [--female] [--render out.png]

Output: Assets/Resources/Models/Species/AntilocapraAmericana.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

WHITE = (0.94, 0.92, 0.88)


FEMALE = "--female" in sys.argv
NAME = "AntilocapraAmericanaFemale" if FEMALE else "AntilocapraAmericana"
BLACK = (0.07, 0.05, 0.04)
MASK = (0.30, 0.19, 0.11) if FEMALE else BLACK   # does have a brown face, bucks a black mask
TAN = (0.74, 0.50, 0.27)


def markings(co, n, c, s):
    """Tan above; white belly and lower flanks rising in a curve behind the shoulder, a big white
    rump disc, two white bands across the throat, white cheeks and chin, a dark brown-black mask
    down the face."""
    L = q.Layout(s)
    gy, gz = s.girth
    W = 0.0
    # white lower flanks / belly, between the elbow and the stifle; the boundary rises toward the
    # middle of the flank (higher behind the shoulder than the photo's straight line would be)
    if L.ys + 0.02 < co.y < L.yh - 0.06 and co.z > s.leg_f * 0.97:
        mid = 1.0 - abs((co.y - (L.ys + L.yh) * 0.5) / ((L.yh - L.ys) * 0.5 + 0.02))
        line = L.axis_z(co.y) - gz * 0.15 + gz * 0.25 * mid
        W = max(W, nh.smoothstep(line + 0.02, line - 0.02, co.z))
    # inner thighs white down to the stifle
    if co.y > L.yh - 0.05 and co.z > s.leg_h * 0.55 and abs(co.x) < gy * 0.6 and n.y > -0.2:
        W = max(W, nh.smoothstep(-0.2, 0.3, n.y) * nh.smoothstep(s.leg_h * 0.55, s.leg_h * 0.75, co.z))
    # big white rump disc around the tail
    rump = Vector((0, L.yh + gy * 0.9, L.zh + gz * 0.15))
    d = (Vector(co) - rump)
    if co.y > L.yh - 0.05 and n.y > -0.2:
        disc = nh.smoothstep(0.23, 0.17, Vector((d.x * 0.85, 0.0, d.z * 0.9)).length)
        W = max(W, nh.smoothstep(-0.2, 0.25, n.y) * disc)
        # down the backs of the thighs
        if co.z > s.leg_h * 0.72 and n.y > 0.25:
            W = max(W, nh.smoothstep(0.25, 0.5, n.y) * nh.smoothstep(s.leg_h * 0.72, s.leg_h * 0.85, co.z))
    # two white bands across the throat
    dn = Vector(co) - L.neck0
    t = dn.dot(L.neck_dir) / max(s.neck_len, 1e-3)
    on_neck = (dn - L.neck_dir * dn.dot(L.neck_dir)).length < s.neck_r[0] * 1.5 and 0.0 < t < 1.1
    if on_neck and n.y < 0.15 and n.z < 0.5:
        for b0, w in ((0.30, 0.12), (0.78, 0.09)):
            W = max(W, (1 - nh.smoothstep(w * 0.6, w, abs(t - b0))) * nh.smoothstep(0.15, -0.35, n.y + n.z * 0.3))
    # white lower chest between the forelegs
    if L.ys - gy * 1.2 < co.y < L.ys + 0.05 and s.leg_f * 0.97 < co.z < L.zf - gz * 0.1 and n.y < -0.3 \
            and abs(co.x) < gy * 0.5:
        W = max(W, nh.smoothstep(-0.3, -0.6, n.y))
    c = nh.lerp(c, WHITE, 0.95 * W)
    # head: mask, cheeks, ear patch
    d = Vector(co) - L.hb
    tt = d.dot(L.F) / s.head_len
    up = d.dot(L.U) / s.head_len
    side = abs(co.x)
    on_head = (d - L.F * d.dot(L.F)).length < s.head_r[1] * 1.8
    if on_head and -0.1 < tt < 1.15:
        if 0.22 < tt < 0.93 and up > 0.0 and side < s.head_r[0] * (0.62 - tt * 0.25):   # dark mask down the face
            c = nh.lerp(c, MASK, 0.85)
        elif 0.30 < tt < 0.95 and up < 0.02:                                          # white cheeks and lips
            c = nh.lerp(c, WHITE, 0.85)
        elif tt > 0.95:
            c = nh.lerp(c, BLACK, 0.8)                                              # nose pad
    # short dark mane along the top of the neck
    if on_neck and 0.05 < t < 1.0 and n.z > 0.55 and n.y > -0.6 and co.z > L.zf:
        c = nh.lerp(c, (0.30, 0.20, 0.12), 0.6)
    return c


HORN = (0.20, 0.18, 0.16)      # sheath: dark grey at the root ...
HORN_TIP = (0.05, 0.045, 0.04)  # ... black toward the tips


def horns(mb, L, surf):
    """Black forked horn sheaths of the male: tall and upright above the eyes, longer than the
    ears, the tips hooked back and in, a broad flat forward prong half way up (keratin:
    nh.HORN_ALPHA)."""
    for sx in (-1, 1):
        o = Vector(L.h(0.30, sx * 0.20, 0.18))
        p, nrm = surf.near(o)
        if FEMALE:   # short straight spikes, no prong
            dirn, ln = (sx * 0.25, 0.05, 1), 0.07
            root = p - nrm * 0.02 - Vector(dirn).normalized() * 0.02
            col = nh.horn_gradient(root, q.tube_tip(root, dirn, ln, (0, 0, 0)), nh.contrast(HORN, L.s.coat), HORN_TIP, start=0.05)
            mb.add(q.bent_tube(root, dirn, ln + 0.02, 0.016, bend=(0, 0, 0), tip_r=0.004, flat=0.7), col, alpha=nh.HORN_ALPHA)
            continue
        # erect lyre: straight up, only the top third hooks back and in
        dirn, bend, ln = (sx * 0.30, -0.08, 1), (-sx * 0.55, 0.55, -0.1), 0.30
        # start well inside the skull so the sheath's flat base cap is buried, not a dark block by the eye
        root = p - nrm * 0.03 - Vector(dirn).normalized() * 0.03
        col = nh.horn_gradient(root, q.tube_tip(root, dirn, ln, bend), nh.contrast(HORN, L.s.coat), HORN_TIP, start=0.05)
        mb.add(q.bent_tube(root, dirn, ln + 0.03, 0.034, bend=bend, tip_r=0.005, flat=0.62), col, alpha=nh.HORN_ALPHA)
        mb.add(q.bent_tube(root + Vector((sx * 0.040, -0.022, 0.13)), (sx * 0.05, -1, 0.75), 0.065, 0.02,  # prong on the horn's front
                           bend=(0, 0, 0.5), tip_r=0.004, flat=0.55), col, alpha=nh.HORN_ALPHA)


def joints(b, foot, r):
    """Fetlock knob above the sloping pastern (the builder's hoof leg: fetlock at foot + (0, -0.4r, 1.6r))."""
    fet = foot + Vector((0, -r * 0.4, r * 1.6))
    b.add(nh.ellipsoid(tuple(fet + Vector((0, r * 0.15, 0))), (r * 1.2, r * 1.35, r * 1.3)), TAN)


def body_extra(b, L):
    """Shape the light runner's body: a smooth barrel (no bulges at chest and hip), a deep
    brisket, lean upper legs tapering smoothly into thin cannons."""
    s = L.s
    gy, gz = s.girth
    b.add(nh.ellipsoid((0, (L.ys + L.yh) * 0.5, L.axis_z(0) + gz * 0.05), (gy * 1.0, s.length * 0.62, gz * 0.95),
                       subdivisions=3), TAN)
    b.add(nh.ellipsoid((0, L.ys + gy * 0.2, L.zf - gz * 0.3), (gy * 0.85, gy * 1.2, gz * 0.8), subdivisions=3), TAN)
    for x, st in ((-gy * 0.62, -s.stride), (gy * 0.62, s.stride * 0.8)):
        r = s.leg_r[0]
        zt = s.leg_f
        elbow = Vector((x, L.ys + r * 0.6, zt * 0.88))
        knee = Vector((x, L.ys + st * 0.55, zt * 0.36))
        b.add(nh.tube([(x * 0.9, L.ys, zt + gz * 0.4), tuple(elbow), tuple(elbow.lerp(knee, 0.6)), tuple(knee)],
                      [r * 1.6, r * 1.42, r * 1.12, r * 0.6], sides=12), TAN)
        # the knee (carpus): a flat-fronted knob wider than the cannon below it
        b.add(nh.ellipsoid(tuple(knee + Vector((0, -r * 0.08, 0))), (r * 0.7, r * 0.74, r * 0.95)), TAN)
        foot = Vector((x, L.ys + st, 0.0))
        joints(b, foot, r * s.leg_taper)
    for x, st in ((-gy * 0.62, s.stride * 0.7), (gy * 0.62, -s.stride)):
        r = s.leg_r[1]
        zt = s.leg_h
        stifle = Vector((x * 1.02, L.yh - r * 1.0, zt * 0.72))
        hock = Vector((x, L.yh + r * 0.9 + st * 0.5, zt * 0.36))
        b.add(nh.tube([(x * 0.85, L.yh, zt + gz * 0.3), tuple(stifle), tuple(stifle.lerp(hock, 0.55)), tuple(hock)],
                      [r * 1.6, r * 1.35, r * 1.0, r * 0.58], sides=12), TAN)
        # the hock: a bony point jutting back above the joint, so the leg bends visibly here
        b.add(nh.ellipsoid(tuple(hock + Vector((0, r * 0.3, r * 0.3))), (r * 0.42, r * 0.5, r * 0.85)), TAN)
        foot = Vector((x, L.yh + st * 0.7, 0.0))
        joints(b, foot, r * s.leg_taper * 0.9)


SPEC = q.Spec(
    name=NAME,
    leg_f=0.62, leg_h=0.65, length=0.66, girth=(0.155, 0.215),
    leg_r=(0.042, 0.05), leg_taper=0.5, foot="hoof", foot_r=0.75, stride=0.15,
    neck_len=0.40, neck_angle=52, neck_r=(0.085, 0.058),
    head_len=0.31, head_r=(0.07, 0.085), snout_r=(0.034, 0.045), head_pitch=60, eye_t=0.30, eye_u=0.62, eye_r=0.026,
    ears="point", ear_size=0.13,
    tail_len=0.08, tail_r=0.03, tail_droop=0.6,
    coat=TAN, dark=(0.60, 0.38, 0.20), pale=(0.86, 0.70, 0.50), hoof_col=(0.05, 0.05, 0.05), countershade=0.4,
    pattern=markings, extra=body_extra, extra_details=horns, shag=0.003, voxel=0.014,
)

if __name__ == "__main__":
    q.main(SPEC)
