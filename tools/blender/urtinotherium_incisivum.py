"""
Procedural Urtinotherium incisivum (Inner Mongolia and northern China, late Eocene to early
Oligocene, ~37-30 Ma) for map colonies. Built with nh_pal_quad.py.

One of the earliest giant indricotheres, a hornless rhinoceros close to
Paraceratherium in size: very long, pillar-like legs, a long neck for browsing
high branches and a fairly small head that still kept a full set of front teeth
(incisors and canines). Skin: warm grey-brown with a paler belly, nearly hairless
(unknown). Dossier: tools/dossiers/animals/urtinotherium_incisivum.md.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/urtinotherium_incisivum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/UrtinotheriumIncisivum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402

SPEC = q.Spec(
    name="UrtinotheriumIncisivum",
    # body proportions inferred from Paraceratherium (only jaws, teeth and few limb bones known):
    # trunk ~1.25x shoulder height, belly clearance ~0.45 of it, back sloping to the hips
    length=1.1, shoulder=1.38, hip=1.15, width=0.3, depth=0.36, hump=0.07, belly=0.95,
    fore_r=0.105, hind_r=0.125, shin=0.62, foot="pad", foot_r=0.092, hock=0.06, stride=0.06,
    neck_len=0.8, neck_angle=34, neck_r=0.16,
    head_len=0.34, head_w=0.29, head_h=0.31, snout=0.85, snout_r=(0.25, 0.19), snout_tilt=20, jaw=0.75, jaw_r=0.17,
    ear=0.28, ear_angle=18, eye=0.06, eye_pos=(0.28, -0.22, 0.08),
    tail_len=0.52, tail_r=0.045, tail_angle=-78, tail_tuft=0.03,
    # the full set of front teeth: tusk-like upper incisors under the overhanging lip
    horns=[Horn(base=(0.06, -1.05, -0.43), direction=(0.05, -0.25, -1), length=0.19, radius=0.038,
                color=(0.88, 0.84, 0.72))],
    coat=(0.55, 0.45, 0.36), back=(0.43, 0.35, 0.28), pale=(0.68, 0.60, 0.50), pale_amt=0.6, skin=0.6, fur=0.3,
    dark_legs=0.25, voxel=0.012, max_tris=20000, ground=(0.54, 0.50, 0.34),
)


def extra(b, L):
    """The mobile, overhanging upper lip (a short prehensile muzzle) and the deep base of the neck."""
    s, c, h, k = L.s, L.s.coat, L.h, L.s.head_len
    tip = L.snout_pt(1.0)
    b.add(q.nh.ellipsoid(h(tip.x, tip.y - 0.06, tip.z - 0.05), (0.17 * k, 0.15 * k, 0.15 * k)), c)
    # the neck is deep (dorsoventrally) at the base: a throat line running from the chest to the jaw
    d = s.depth
    p0 = L.sh + q.Vector((0, -d * 0.7, d * 0.1))
    p2 = q.Vector(h(0, 0.25, -0.3))
    p1 = p0 * 0.55 + p2 * 0.45 + q.Vector((0, 0, -0.02))
    b.add(q.nh.tube([tuple(p0), tuple(p1), tuple(p2)], [d * 0.5, s.neck_r * 0.85, s.neck_r * 0.6], sides=12), c)
    # the nuchal crest line: a smooth dorsal neck from the withers to the back of the skull
    n0 = L.sh + q.Vector((0, -d * 0.2, d * 0.85))
    n2 = q.Vector(h(0, 0.3, 0.12))
    b.add(q.nh.tube([tuple(n0), tuple(n0 * 0.5 + n2 * 0.5 + q.Vector((0, 0, 0.01))), tuple(n2)],
                    [s.neck_r * 0.8, s.neck_r * 0.65, s.neck_r * 0.5], sides=12), c)
    # pillar legs: fill the step under the shoulder and haunch masses so the thigh and upper arm
    # run smoothly into the long lower legs (no groove at the knee / elbow)
    w0 = s.width * 0.78
    for x, st in ((-w0, -s.stride), (w0, s.stride)):
        r = s.fore_r
        top = L.sh + q.Vector((x * 0.75, -d * 0.15, d * 0.1))
        elbow = q.Vector((x, L.sh.y + d * 0.15, L.sh.z - d * 0.85))
        wrist = q.Vector((x * 1.02, L.sh.y - 0.02 + st + 0.005, s.foot_r * 1.6 + (elbow.z - s.foot_r) * 0.18))
        b.add(q.nh.tube([tuple(top + q.Vector((0, 0, -d * 0.2))), tuple(elbow), tuple(wrist)],
                        [r * 1.35, r * 1.1, r * s.shin], sides=14), c)
    for x, st in ((-w0 * 1.05, s.stride), (w0 * 1.05, -s.stride)):
        r = s.hind_r
        top = L.hp + q.Vector((x * 0.8, 0.0, d * 0.15))
        knee = q.Vector((x * 1.04, L.hp.y - d * 0.35, L.hp.z - d * 0.95))
        foot = q.Vector((x * 1.02, L.hp.y + 0.03 + st, 0))
        hz = s.foot_r * 1.6 + (knee.z - s.foot_r) * (0.15 + 0.35 * s.hock)
        hock = q.Vector((foot.x, foot.y + s.hock * (knee.z * 0.35) + 0.01, hz))
        b.add(q.nh.tube([tuple(top + q.Vector((0, 0, -d * 0.3))), tuple(knee), tuple(hock)],
                        [r * 1.35, r * 1.1, r * s.shin * 0.95], sides=14), c)
    # three-toed feet: a hoofed toe each side of the broad middle one
    w = s.width * 0.78
    feet = [(-w, L.sh.y - 0.02 - s.stride), (w, L.sh.y - 0.02 + s.stride),
            (-w * 1.05, L.hp.y + 0.03 + s.stride), (w * 1.05, L.hp.y + 0.03 - s.stride)]
    fr = s.foot_r
    for x, y in feet:
        x *= 1.02
        for a in (-0.8, 0.0, 0.8):
            ctr = (x + q.math.sin(a) * fr * 0.85, y - q.math.cos(a) * fr * 0.85, fr * 0.32)
            b.add(q.nh.ellipsoid(ctr, (fr * 0.5, fr * 0.5, fr * 0.36)), c)

def surface(bm, L):
    """Heavy hide folds: neck-shoulder, girth (behind the elbow), flank (before the thigh),
    neck wrinkles (leg wrinkles are left to the normal map)."""
    s = L.s
    sy, hy = L.sh.y, L.hp.y
    big, w = 0.02, 0.03
    q.skin_fold(bm, [(sy - 0.2, 1.54), (sy - 0.27, 1.24), (sy - 0.26, 0.95), (sy - 0.2, 0.82)], big, w, x_min=0.05)
    q.skin_fold(bm, [(sy + 0.14, 1.3), (sy + 0.17, 1.0), (sy + 0.1, 0.74)], big, w, x_min=0.08)
    q.skin_fold(bm, [(hy - 0.16, 1.2), (hy - 0.24, 0.95), (hy - 0.18, 0.74)], big, w, x_min=0.08)
    for i in range(4):  # neck wrinkles
        f = 0.25 + i * 0.17
        p = L.neck0 + (q.Vector(L.h(0, 0.15, -0.05)) - L.neck0) * f
        q.skin_fold(bm, [(p.y - 0.06, p.z + 0.18), (p.y + 0.02, p.z - 0.2)], big * 0.3, w * 0.8, lip=0.3)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, surface=surface)
