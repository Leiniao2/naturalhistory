"""
Procedural Sarkastodon mongoliensis (Inner Mongolia, late Eocene, ~40-35 Ma) for map colonies. Built with nh_pal_quad.py.

A giant oxyaenid ("creodont"), bear-sized and bear-shaped: a heavy, deep body on
short, stout, plantigrade legs with broad five-toed paws, a short neck and a huge,
broad head with a short muzzle, deep jaws, big canines and blunt, bone-crushing
cheek teeth. Short tail. Coat: dark brown with a paler muzzle (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/sarkastodon_mongoliensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SarkastodonMongoliensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402

FANG = (0.90, 0.86, 0.74)

REST = "--rest" in sys.argv   # lying-down pose (SarkastodonMongoliensisRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="SarkastodonMongoliensisRest" if REST else "SarkastodonMongoliensis",
    rest=REST,
    length=1.1, shoulder=0.78, hip=0.76, width=0.22, depth=0.27, belly=1.05, hump=0.04,   # belly ~0.4 of height (Antón-style restorations)
    fore_r=0.08, hind_r=0.085, shin=0.72, foot="paw", foot_r=0.07, toes=5, hock=0.12, stride=0.08,
    neck_len=0.2, neck_angle=14, neck_r=0.16,
    head_len=0.4, head_w=0.44, head_h=0.34, snout=0.42, snout_r=(0.25, 0.14), snout_flat=0.95, snout_tilt=12, muzzle="carnivore", head_tilt=6,   # skull 35 x 38 cm: short, broad
    jaw=0.85, jaw_r=0.18, ear=0.17, ear_shape="round", eye=0.065, eye_pos=(0.32, -0.2, 0.14),
    nose_col=(0.08, 0.06, 0.05), muzzle_col=(0.26, 0.2, 0.15), mask=(0.2, 0.15, 0.11),
    tail_len=1.0, tail_r=0.085, tail_angle=-24, tail_curl=-14, tail_bush=0.3,   # long, thick oxyaenid tail, hanging in a low curve
    horns=[Horn(base=(0.11, -0.6, -0.15), direction=(0.05, -0.15, -1), length=0.1, radius=0.03, color=FANG)],   # lower canines hidden
    coat=(0.42, 0.32, 0.22), back=(0.28, 0.21, 0.15), pale=(0.58, 0.48, 0.36), pale_amt=0.6, dark_legs=0.65,
    voxel=0.013, max_tris=14000, ground=(0.50, 0.46, 0.32),
    # face rework 2026-12-13 (nh_pal_quad opt-in face params): bear-like face, eyes set in under a brow, nose leather with side nostrils, lips, cupped round ears
    eye_style="set", eye_fwd=0.3, eye_sink=0.4, lid=0.2, iris=(0.25, 0.15, 0.06), brow=0.6,
    nose_pad=0.45, nostril_z=0.2, nostrils=0.22, nostril_style="side", lip=0.012, lip_corner=-0.15, face_res=1,
    lip_r=0.045, cheek=0.08,
    ear_cup=0.6, ear_turn=50,
)


def smooth_legs(b, L):
    """Stout plantigrade legs: one smooth tube per leg over the builder's joints (no knee lumps)."""
    if L.s.rest:
        _smooth_legs_rest(b, L)
        return
    s, c, d = L.s, L.s.coat, L.s.depth
    V = q.Vector
    w0 = s.width * 0.78
    for x, st in ((-w0, -s.stride), (w0, s.stride)):
        r = s.fore_r
        top = L.sh + V((x * 0.75, -d * 0.15, -d * 0.1))
        elbow = V((x, L.sh.y + d * 0.12, L.sh.z - d * 0.85))
        foot = V((x * 1.02, L.sh.y - 0.02 + st, s.foot_r * 1.3))
        b.add(q.nh.tube([tuple(top), tuple(elbow), tuple(foot)], [r * 1.4, r * 1.05, r * 0.8], sides=16), c)
    for x, st in ((-w0 * 1.05, s.stride), (w0 * 1.05, -s.stride)):
        r = s.hind_r
        top = L.hp + V((x * 0.8, 0.0, -d * 0.15))
        knee = V((x * 1.04, L.hp.y - d * 0.3, L.hp.z - d * 0.95))
        foot = V((x * 1.02, L.hp.y + 0.03 + st, s.foot_r * 1.3))
        b.add(q.nh.tube([tuple(top), tuple(knee), tuple(foot)], [r * 1.4, r * 1.05, r * 0.8], sides=16), c)


def _smooth_legs_rest(b, L):
    """REST: the same smooth overlay tube, following nh_pal_quad.leg_rest()'s folded-forward
    top/elbow-or-knee/foot geometry instead of the standing leg's joints."""
    s, c, d = L.s, L.s.coat, L.s.depth
    V = q.Vector
    w0 = s.width * 0.78
    for x in (-w0, w0):
        r = s.fore_r
        top = L.sh + V((x * 0.75, -d * 0.15, -d * 0.1))
        reach = s.length * 0.22
        elbow = top + V((0, -reach * 0.4, -d * 0.35))
        foot = V((x, top.y - reach, s.foot_r * 1.3))
        b.add(q.nh.tube([tuple(top), tuple(elbow), tuple(foot)], [r * 1.4, r * 1.05, r * 0.8], sides=16), c)
    for x in (-w0 * 1.05, w0 * 1.05):
        r = s.hind_r
        top = L.hp + V((x * 0.8, 0.0, -d * 0.15))
        reach = s.length * 0.32
        knee = top + V((0, -reach * 0.4, -d * 0.55))
        foot = V((x, top.y - reach, s.foot_r * 1.3))
        b.add(q.nh.tube([tuple(top), tuple(knee), tuple(foot)], [r * 1.4, r * 1.05, r * 0.8], sides=16), c)


def face(b, L):
    """Bear-like oxyaenid face (AMNH skull 35 cm long, 38 cm across the cheekbones; brown bear as the
    living analogue): broad cheeks flaring behind the eyes, a forehead rising in a clear stop above
    a broad, blunt, parallel-sided muzzle, and heavy upper lips (flews) hanging over the canines."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    E = q.nh.ellipsoid
    for sx in (-1, 1):
        b.add(E(h(sx * 0.31, -0.02, -0.06), (0.14 * k, 0.26 * k, 0.17 * k)), c)
        b.add(E(h(sx * 0.12, -0.55, -0.25), (0.07 * k, 0.15 * k, 0.085 * k)), c)
    b.add(E(h(0, -0.18, 0.12), (0.24 * k, 0.2 * k, 0.1 * k)), c)


def extra(b, L):
    face(b, L)
    smooth_legs(b, L)


if __name__ == "__main__":
    q.main(SPEC, extra=extra)
