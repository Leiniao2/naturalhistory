"""
Procedural Paraceratherium transouralicum (Central Asia, Oligocene, ~34-23 Ma) for map colonies. Built with nh_pal_quad.py.

A hornless rhinoceros and one of the largest land mammals ever, about 4.8 m
at the shoulder and 15-20 tonnes. Long, pillar-like three-toed legs and a long
neck let it browse treetops like a giraffe; the small head had a mobile upper lip
and downward-pointing tusk-like incisors. Skin: grey, nearly hairless.
Dossier: tools/dossiers/animals/paraceratherium_transouralicum.md.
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

REST = "--rest" in sys.argv   # lying-down pose (ParaceratheriumTransouralicumRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="ParaceratheriumTransouralicumRest" if REST else "ParaceratheriumTransouralicum",
    rest=REST,
    # trunk (withers-rump) ~1.25x shoulder height and belly clearance ~0.45 of it (Bogdanov
    # restoration; Granger & Gregory 1936 skeletal); back slopes down to the hips
    length=1.15, shoulder=1.45, hip=1.2, width=0.3, depth=0.38, hump=0.08, belly=0.92,
    fore_r=0.11, hind_r=0.13, shin=0.62, foot="pad", foot_r=0.078, hock=0.06, stride=0.06,
    neck_len=0.88, neck_angle=38, neck_r=0.155,
    head_len=0.4, head_w=0.28, head_h=0.3, snout=0.85, snout_r=(0.24, 0.19), snout_tilt=18, jaw=0.7, jaw_r=0.16,
    ear=0.28, ear_angle=15, eye=0.06, eye_pos=(0.28, -0.22, 0.08),
    tail_len=0.55, tail_r=0.045, tail_angle=-78, tail_tuft=0.03,
    # downward-pointing, tusk-like upper incisors under the overhanging lip
    horns=[Horn(base=(0.06, -1.1, -0.54), direction=(0.05, -0.25, -1), length=0.17, radius=0.04,
                color=(0.88, 0.84, 0.72))],
    coat=(0.52, 0.49, 0.45), back=(0.42, 0.40, 0.37), pale=(0.62, 0.59, 0.55), pale_amt=0.5, skin=0.6, fur=0.3,
    voxel=0.012, max_tris=16000, ground=(0.52, 0.48, 0.34),
    # face rework 2026-12-13 (nh_pal_quad opt-in face params): rhino face, small eyes set in under a brow, side nostrils, prehensile upper lip, cupped pointed ears
    eye_style="set", eye_sink=0.5, lid=0.25, iris=(0.12, 0.08, 0.05), nostril_style="slit",
    nostril_spread=1.7, nostril_z=0.55, nostril_back=0.2, lip=0.015, lip_corner=0.1,
    lip_path=[(-0.33, -0.23), (-0.6, -0.33), (-0.85, -0.45), (-1.0, -0.53), (-1.12, -0.6), (-1.21, -0.62)], face_res=1, brow=0.6, nostrils=0.24,
    lip_r=0.07, ear_cup=0.5, ear_shape="point", ear_turn=30,
)


def face(b, L):
    """Rhinocerotoid face (Bogdanov restoration, AMNH skull): a straight nasal bridge ending in a
    blunt overhang above the retracted nasal notch, a heavy prehensile upper lip hanging down in
    front of the short lower lip with a pointed middle, and deep rounded cheeks over the jaw."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    E = q.nh.ellipsoid
    # nasal bridge: flat-topped, running straight from the forehead to the overhanging nasal tip
    b.add(q.nh.tube([h(0, -0.36, 0.11), h(0, -0.65, 0.03), h(0, -0.93, -0.08)],
                    [0.15 * k, 0.12 * k, 0.085 * k], sides=14, scale_xy=(1.15, 0.8)), c)
    b.add(E(h(0, -1.0, -0.1), (0.12 * k, 0.1 * k, 0.075 * k)), c)
    # the prehensile upper lip: a broad, deep mass in front of and below the notch, its middle
    # drawn down into a blunt point over the lower lip
    b.add(E(h(0, -1.08, -0.38), (0.18 * k, 0.15 * k, 0.17 * k)), c)
    b.add(E(h(0, -0.98, -0.47), (0.16 * k, 0.15 * k, 0.1 * k)), c)
    b.add(E(h(0, -1.2, -0.55), (0.07 * k, 0.08 * k, 0.1 * k)), c)
    # the short lower lip, set back under the overhanging upper lip
    b.add(E(h(0, -0.97, -0.63), (0.1 * k, 0.13 * k, 0.07 * k)), c)
    # deep rounded cheeks over the jaw, behind and below the eye
    for sx in (-1, 1):
        b.add(E(h(sx * 0.17, -0.12, -0.27), (0.14 * k, 0.26 * k, 0.19 * k)), c)


def extra(b, L):
    """The mobile, overhanging upper lip (a short prehensile muzzle) and the deep base of the neck."""
    s, c, h, k = L.s, L.s.coat, L.h, L.s.head_len
    face(b, L)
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
    if s.rest:
        _legs_feet_rest(b, L)
    else:
        _legs_feet_stand(b, L)


def _legs_feet_stand(b, L):
    """Standing: pillar legs fill the step under the shoulder and haunch masses so the thigh and
    upper arm run smoothly into the long lower legs (no groove at the knee / elbow), and
    three-toed feet (a hoofed toe each side of the broad middle one)."""
    s, c, d = L.s, L.s.coat, L.s.depth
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
            ctr = (x + q.math.sin(a) * fr * 0.8, y - q.math.cos(a) * fr * 0.85, fr * 0.26)
            b.add(q.nh.ellipsoid(ctr, (fr * 0.4, fr * 0.42, fr * 0.28)), c)


def _legs_feet_rest(b, L):
    """REST: the same pillar-leg fill and three-toed feet, following nh_pal_quad.leg_rest()'s
    folded-forward top/elbow-or-knee/foot geometry instead of the standing leg's joints."""
    s, c, d = L.s, L.s.coat, L.s.depth
    w0 = s.width * 0.78
    feet = []
    for x in (-w0, w0):
        r = s.fore_r
        top = L.sh + q.Vector((x * 0.75, -d * 0.15, d * 0.1))
        reach = s.length * 0.22
        elbow = top + q.Vector((0, -reach * 0.4, -d * 0.35))
        foot = q.Vector((x, top.y - reach, 0.0))
        wrist = elbow.lerp(foot, 0.5) + q.Vector((0, 0, r * 0.3))
        b.add(q.nh.tube([tuple(top + q.Vector((0, 0, -d * 0.2))), tuple(elbow), tuple(wrist)],
                        [r * 1.35, r * 1.1, r * s.shin], sides=14), c)
        feet.append(foot)
    for x in (-w0 * 1.05, w0 * 1.05):
        r = s.hind_r
        top = L.hp + q.Vector((x * 0.8, 0.0, d * 0.15))
        reach = s.length * 0.32
        knee = top + q.Vector((0, -reach * 0.4, -d * 0.55))
        foot = q.Vector((x, top.y - reach, 0.0))
        hock = knee.lerp(foot, 0.5) + q.Vector((0, 0, r * 0.25))
        b.add(q.nh.tube([tuple(top + q.Vector((0, 0, -d * 0.3))), tuple(knee), tuple(hock)],
                        [r * 1.35, r * 1.1, r * s.shin * 0.95], sides=14), c)
        feet.append(foot)
    # three-toed feet: a hoofed toe each side of the broad middle one, at the folded-forward feet
    fr = s.foot_r
    for foot in feet:
        x, y = foot.x, foot.y
        for a in (-0.8, 0.0, 0.8):
            ctr = (x + q.math.sin(a) * fr * 0.8, y - q.math.cos(a) * fr * 0.85, fr * 0.26)
            b.add(q.nh.ellipsoid(ctr, (fr * 0.4, fr * 0.42, fr * 0.28)), c)

def surface(bm, L):
    """Heavy hide folds: neck-shoulder, girth (behind the elbow), flank (before the thigh),
    neck wrinkles (leg wrinkles are left to the normal map). Face: the nasal notch."""
    s = L.s
    # nasal notch: a deep hollow on each side under the nasal overhang, round the nostril, running
    # back as a groove; the upper lip mass bulges below it
    q.sculpt(bm, L, (0.18, -0.94, -0.2), (0.11, 0.16, 0.085), -0.08, axis=(1, 0, 0), res=1)
    q.sculpt(bm, L, (0.18, -0.76, -0.21), (0.08, 0.17, 0.05), -0.035, axis=(1, 0, 0))
    sy, hy = L.sh.y, L.hp.y
    big, w = 0.02, 0.03
    # these fold lines are pinned to absolute (standing-pose) z heights; REST lowers the torso by a
    # constant drop (rest_spec()), so shift them down by the same amount to keep them registered on
    # the (now much lower) back / girth / flank instead of floating above the settled body
    dz = (SPEC.shoulder - s.shoulder) if s.rest else 0.0
    q.skin_fold(bm, [(sy - 0.2, 1.62 - dz), (sy - 0.27, 1.3 - dz), (sy - 0.26, 1.0 - dz), (sy - 0.2, 0.86 - dz)],
                big, w, x_min=0.05)
    q.skin_fold(bm, [(sy + 0.14, 1.36 - dz), (sy + 0.17, 1.05 - dz), (sy + 0.1, 0.78 - dz)], big, w, x_min=0.08)
    q.skin_fold(bm, [(hy - 0.16, 1.28 - dz), (hy - 0.24, 1.0 - dz), (hy - 0.18, 0.78 - dz)], big, w, x_min=0.08)
    for i in range(4):  # neck wrinkles
        f = 0.25 + i * 0.17
        p = L.neck0 + (q.Vector(L.h(0, 0.15, -0.05)) - L.neck0) * f
        q.skin_fold(bm, [(p.y - 0.06, p.z + 0.18), (p.y + 0.02, p.z - 0.2)], big * 0.3, w * 0.8, lip=0.3)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, surface=surface)
