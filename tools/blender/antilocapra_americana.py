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

--rest: the bedded-down pose (AntilocapraAmericanaRest.fbx / …FemaleRest.fbx, species.json
restModel / femaleRestModel) - nh_neo_quad.py's generic opt-in rest=True lying-down sphinx pose
(see ursus_maritimus.py for the mechanism).

Usage:
  blender --background --python tools/blender/antilocapra_americana.py -- [--female] [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/AntilocapraAmericana.fbx (--rest: …Rest.fbx)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402

WHITE = (0.94, 0.92, 0.88)


FEMALE = "--female" in sys.argv
REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
NAME = ("AntilocapraAmericanaFemale" if FEMALE else "AntilocapraAmericana") + ("Rest" if REST else "")
BLACK = (0.07, 0.05, 0.04)
MASK = (0.30, 0.19, 0.11) if FEMALE else (0.12, 0.08, 0.05)   # does have a brown face, bucks a black-brown mask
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
    # (photos: the white reaches about half way up the flank, its top edge arching higher mid-body)
    if L.ys - 0.01 < co.y < L.yh - 0.03 and co.z > s.leg_f * 0.85:
        mid = 1.0 - abs((co.y - (L.ys + L.yh) * 0.5) / ((L.yh - L.ys) * 0.5 + 0.02))
        line = L.axis_z(co.y) - gz * 0.08 + gz * 0.22 * mid
        W = max(W, nh.smoothstep(line + 0.02, line - 0.02, co.z))
    # inner thighs white down to the stifle
    if co.y > L.yh - 0.05 and co.z > s.leg_h * 0.55 and abs(co.x) < gy * 0.6 and n.y > -0.2:
        W = max(W, nh.smoothstep(-0.2, 0.3, n.y) * nh.smoothstep(s.leg_h * 0.55, s.leg_h * 0.75, co.z))
    # big white rump disc around the tail
    rump = Vector((0, L.yh + gy * 0.9, L.zh + gz * 0.15))
    d = (Vector(co) - rump)
    if co.y > L.yh - 0.05 and n.y > -0.2:
        disc = nh.smoothstep(0.29, 0.22, Vector((d.x * 0.85, 0.0, d.z * 0.9)).length)
        W = max(W, nh.smoothstep(-0.2, 0.25, n.y) * disc)
        # down the backs of the thighs
        if co.z > s.leg_h * 0.72 and n.y > 0.25:
            W = max(W, nh.smoothstep(0.25, 0.5, n.y) * nh.smoothstep(s.leg_h * 0.72, s.leg_h * 0.85, co.z))
    # two white bands across the throat
    dn = Vector(co) - L.neck0
    t = dn.dot(L.neck_dir) / max(s.neck_len, 1e-3)
    on_neck = (dn - L.neck_dir * dn.dot(L.neck_dir)).length < s.neck_r[0] * 1.5 and 0.0 < t < 1.1
    if on_neck and n.y < 0.15 and n.z < 0.5:
        for b0, w in ((0.28, 0.15), (0.74, 0.12)):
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
        if 0.22 < tt < 0.93 and up > 0.0 and side < s.head_r[0] * (0.50 - tt * 0.22):   # dark mask down the face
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
        # Buck sheaths (iNat front/side face photos): rising nearly straight up in front of the ears
        # for two thirds of their length, diverging a little to about the ear spacing, then the top
        # hooks back and in; a broad, flat prong points forward from the front about 40% up.
        # Drawn as an explicit curve: (out, back, up) from the root, and the radius.
        p, nrm = surf.near(Vector(L.h(0.25, sx * 0.15, 0.36)))   # on the skull roof above the eye
        root = p - nrm * 0.012
        prof = [(0.000, 0.003, -0.02, 0.034), (0.000, 0.000, 0.000, 0.034), (0.008, -0.005, 0.050, 0.032),
                (0.018, -0.008, 0.100, 0.029), (0.028, -0.007, 0.150, 0.024), (0.035, 0.000, 0.195, 0.018),
                (0.036, 0.015, 0.232, 0.013), (0.029, 0.038, 0.258, 0.009), (0.019, 0.062, 0.266, 0.005),
                (0.012, 0.078, 0.262, 0.002)]
        pts = [root + Vector((sx * o, b_, u)) for o, b_, u, _r in prof]
        col = nh.horn_gradient(pts[1], pts[-1], nh.contrast(HORN, L.s.coat), HORN_TIP, start=0.05)
        mb.add(nh.tube([tuple(v) for v in pts], [r for *_x, r in prof], sides=12, scale_xy=(1.0, 0.72)), col,
               alpha=nh.HORN_ALPHA)
        pr = [root + Vector((sx * 0.016, -0.008, 0.088)), root + Vector((sx * 0.018, -0.040, 0.098)),
              root + Vector((sx * 0.019, -0.066, 0.116)), root + Vector((sx * 0.019, -0.076, 0.130))]
        mb.add(nh.tube([tuple(v) for v in pr], [0.019, 0.014, 0.007, 0.002], sides=10, scale_xy=(0.55, 1.0)), col,
               alpha=nh.HORN_ALPHA)


def _hoof(b, s, fet, toe, r):
    """Fetlock knob, a short sloping pastern and a small, pointed black hoof (no dewclaws)."""
    b.add(nh.ellipsoid(tuple(fet), (r * 1.1, r * 1.25, r * 1.2)), q.colour_of(s, q.COAT))
    pastern = fet.lerp(toe, 0.55) + Vector((0, 0, 0.004))
    b.add(nh.tube([tuple(fet), tuple(pastern)], [r * 0.95, r * 0.85], sides=10), q.colour_of(s, q.COAT))
    b.add(nh.tube([tuple(pastern), tuple(toe + Vector((0, 0, r * 0.35)))], [r * 0.9, r * 1.05], sides=10),
          q.colour_of(s, q.HOOFC))


def leg_front(b, L, x, stride):
    """A runner's foreleg (refs: iNat side photos): the shoulder and upper arm as one lean mass
    inside the body line, a muscular forearm tapering fast into a flat knee, then a long thin cannon
    (about half the forearm's width), a small fetlock and a pointed hoof. Replaces the builder's
    generic foreleg, whose stacked tubes and knobs read as a lumpy post."""
    s = L.s
    gz = s.girth[1]
    zt, ys = s.leg_f, L.ys
    col = q.colour_of(s, q.COAT)
    elbow = Vector((x, ys + 0.035, zt * 0.93))
    knee = Vector((x, ys + stride * 0.5, 0.30))
    fet = Vector((x, ys + stride * 0.95 - 0.012, 0.085))
    toe = Vector((x, ys + stride - 0.035, 0.0))
    b.add(nh.ellipsoid((x * 0.92, ys + 0.0, zt + gz * 0.15), (0.048, 0.075, 0.15), subdivisions=3), col)  # arm
    b.add(nh.tube([(x * 0.95, ys + 0.01, zt + gz * 0.3), tuple(elbow), tuple(knee)], [0.05, 0.040, 0.021], sides=14), col)
    b.add(nh.ellipsoid(tuple(elbow.lerp(knee, 0.28) + Vector((0, -0.004, 0))), (0.033, 0.038, (knee - elbow).length * 0.36),
                       subdivisions=3), col)                                                              # forearm
    b.add(nh.ellipsoid(tuple(knee + Vector((0, -0.003, 0))), (0.021, 0.022, 0.028), subdivisions=2), col)  # knee
    b.add(nh.tube([tuple(knee), tuple(fet)], [0.0185, 0.0165], sides=10), col)                             # cannon
    _hoof(b, s, fet, toe, 0.0175)


def leg_hind(b, L, x, stride):
    """Hind leg: a big thigh and buttock in the rump, the stifle forward under the flank, a lean
    gaskin angling back to a sharp hock, a long thin cannon, fetlock and hoof."""
    s = L.s
    gz = s.girth[1]
    zt, yh = s.leg_h, L.yh
    col = q.colour_of(s, q.COAT)
    stifle = Vector((x * 1.04, yh - 0.05, zt * 0.86))
    hock = Vector((x, yh + 0.075 + stride * 0.5, 0.34))
    fet = Vector((x, yh + stride * 0.7 + 0.012, 0.085))
    toe = Vector((x, yh + stride * 0.7 - 0.025, 0.0))
    b.add(nh.ellipsoid((x * 0.9, yh + 0.015, zt + gz * 0.2), (0.07, 0.115, 0.19), subdivisions=3), col)    # thigh
    b.add(nh.tube([(x * 0.9, yh, zt + gz * 0.35), tuple(stifle), tuple(hock)], [0.06, 0.046, 0.022], sides=14), col)
    b.add(nh.ellipsoid(tuple(stifle.lerp(hock, 0.33) + Vector((0, 0.006, 0))), (0.034, 0.042, (hock - stifle).length * 0.36),
                       subdivisions=3), col)                                                              # gaskin
    b.add(nh.ellipsoid(tuple(hock + Vector((0, 0.012, 0.012))), (0.018, 0.026, 0.03), subdivisions=2), col)  # point of hock
    b.add(nh.tube([tuple(hock), tuple(fet)], [0.0195, 0.0168], sides=10), col)                             # cannon
    _hoof(b, s, fet, toe, 0.0175)


_set_eye = q.set_eye


def dark_eye(mb, at, out, r, skin, forward, iris=None):
    """The pronghorn's big, bulging, near-black eye in a dark ring (photos)."""
    _set_eye(mb, at, out, r, (0.30, 0.20, 0.12), forward, iris=(0.07, 0.045, 0.03))


q.set_eye = dark_eye
q.leg_front = leg_front   # only inside this run: the shared builder is untouched
q.leg_hind = leg_hind


def body_extra(b, L):
    """Shape the light runner's body: a smooth barrel (no bulges at chest and hip), a deep
    brisket that curves up into a tucked-up flank before the hind legs."""
    s = L.s
    gy, gz = s.girth
    b.add(nh.ellipsoid((0, (L.ys + L.yh) * 0.5 - 0.03, L.axis_z(0) + gz * 0.08), (gy * 1.0, s.length * 0.58, gz * 0.92),
                       subdivisions=3), TAN)
    b.add(nh.ellipsoid((0, L.ys + gy * 0.15, L.zf - gz * 0.25), (gy * 0.9, gy * 1.25, gz * 0.85), subdivisions=3), TAN)
    # from above the barrel is widest over the ribs and belly, narrower at the shoulders
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * gy * 0.35, 0.02, L.axis_z(0) - gz * 0.05), (gy * 0.8, s.length * 0.42, gz * 0.8),
                           subdivisions=3), TAN)
    # withers: a slight rise over the shoulder blades into the base of the neck
    b.add(nh.ellipsoid((0, L.ys - 0.01, L.zf + gz * 0.62), (gy * 0.55, 0.11, gz * 0.4), subdivisions=3), TAN)


SPEC = q.Spec(
    name=NAME,
    rest=REST,
    leg_f=0.60, leg_h=0.63, length=0.58, girth=(0.165, 0.232),
    leg_r=(0.042, 0.05), leg_taper=0.5, foot="hoof", foot_r=0.75, stride=0.15,
    neck_len=0.40, neck_angle=42, neck_r=(0.095, 0.060),
    head_len=0.31, head_r=(0.08, 0.088), snout_r=(0.040, 0.046), head_pitch=55, eye_t=0.30, eye_u=0.58, eye_r=0.031,
    ears="point", ear_size=0.155,
    tail_len=0.08, tail_r=0.03, tail_droop=0.6,
    coat=TAN, dark=(0.60, 0.38, 0.20), pale=(0.86, 0.70, 0.50), hoof_col=(0.05, 0.05, 0.05), countershade=0.4,
    pattern=markings, extra=body_extra, extra_details=horns, shag=0.0, voxel=0.014, max_tris=6000,
)

if __name__ == "__main__":
    q.main(SPEC)
