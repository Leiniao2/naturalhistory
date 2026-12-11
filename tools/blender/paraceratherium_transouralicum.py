"""
Procedural Paraceratherium transouralicum (Central Asia, Oligocene, ~34-23 Ma) for map colonies. Built with nh_pal_quad.py.

A hornless rhinoceros and one of the largest land mammals ever, about 4.8 m
at the shoulder and 15-20 tonnes. Long, pillar-like three-toed legs and a long
neck let it browse treetops like a giraffe; the small head had a mobile upper lip
and downward-pointing tusk-like incisors. Skin: grey, nearly hairless.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/paraceratherium_transouralicum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ParaceratheriumTransouralicum.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402

SPEC = q.Spec(
    name="ParaceratheriumTransouralicum",
    length=0.92, shoulder=1.45, hip=1.22, width=0.3, depth=0.34, hump=0.08, belly=0.92,
    fore_r=0.11, hind_r=0.11, shin=0.68, foot="pad", foot_r=0.095, hock=0.15, stride=0.1,
    neck_len=0.88, neck_angle=38, neck_r=0.155,
    head_len=0.33, head_w=0.28, head_h=0.3, snout=0.85, snout_r=(0.24, 0.19), snout_tilt=18, jaw=0.7, jaw_r=0.16,
    ear=0.4, ear_angle=15, eye=0.06, eye_pos=(0.28, -0.22, 0.08),
    tail_len=0.55, tail_r=0.035, tail_angle=-75, tail_tuft=0.02,
    # downward-pointing, tusk-like upper incisors under the overhanging lip
    horns=[Horn(base=(0.06, -1.04, -0.42), direction=(0.05, -0.25, -1), length=0.2, radius=0.04,
                color=(0.88, 0.84, 0.72))],
    coat=(0.52, 0.49, 0.45), back=(0.42, 0.40, 0.37), pale=(0.62, 0.59, 0.55), pale_amt=0.5, skin=0.6, fur=0.3,
    voxel=0.016, max_tris=14000, ground=(0.52, 0.48, 0.34),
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
    neck wrinkles and rings of wrinkles round the wrists and knees."""
    s = L.s
    sy, hy = L.sh.y, L.hp.y
    big, w = 0.03, 0.03
    q.skin_fold(bm, [(sy - 0.2, 1.62), (sy - 0.27, 1.3), (sy - 0.26, 1.0), (sy - 0.2, 0.86)], big, w, x_min=0.05)
    q.skin_fold(bm, [(sy + 0.14, 1.36), (sy + 0.17, 1.05), (sy + 0.1, 0.78)], big, w, x_min=0.08)
    q.skin_fold(bm, [(hy - 0.16, 1.28), (hy - 0.24, 1.0), (hy - 0.18, 0.78)], big, w, x_min=0.08)
    for i in range(4):  # neck wrinkles
        f = 0.25 + i * 0.17
        p = L.neck0 + (q.Vector(L.h(0, 0.15, -0.05)) - L.neck0) * f
        q.skin_fold(bm, [(p.y - 0.06, p.z + 0.18), (p.y + 0.02, p.z - 0.2)], big * 0.3, w * 0.8, lip=0.3)
    for z in (0.34, 0.42, 0.56):  # wrinkle rings on the lower legs (all four)
        q.skin_fold(bm, [(sy - 0.4, z), (hy + 0.4, z)], big * 0.3, w * 0.6, lip=0.5, z_min=0.0)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, surface=surface)
