"""
Procedural Archaeotherium mortoni (North America, late Eocene to Oligocene, ~35-28 Ma) for map colonies. Built with nh_pal_quad.py.

An entelodont, one of the pig-like "hell pigs": about 1.2 m at the shoulder,
with a hump over the shoulders, slim legs on two-toed hooves, and a huge head
carrying bony flanges under the eyes and knobs under the chin. An omnivore that
dug roots and scavenged or killed other mammals. Coat: dark brown, bristly
(unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/archaeotherium_mortoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArchaeotheriumMortoni.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
import nh_pal_pillar as P  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="ArchaeotheriumMortoniRest" if REST else "ArchaeotheriumMortoni",
    rest=REST,
    length=0.95, shoulder=1.0, hip=0.86, width=0.22, depth=0.23, hump=0.1, belly=1.0, arch=0.035,
    fore_r=0.075, hind_r=0.082, shin=0.48, foot="hoof", foot_r=0.042, hock=0.5, stride=0.09,
    neck_len=0.2, neck_angle=8, neck_r=0.14,
    head_len=0.38, head_w=0.3, head_h=0.43, snout=0.9, snout_r=(0.33, 0.17), snout_tilt=16, head_tilt=-6, muzzle="carnivore", snout_flat=0.68, jaw=0.95, jaw_r=0.2,
    ear=0.28, ear_angle=20, eye=0.07, eye_pos=(0.28, -0.18, 0.2), nose_col=(0.25, 0.18, 0.16),
    mane=0.04, mane_col=(0.15, 0.11, 0.09),
    tail_len=0.3, tail_r=0.025, tail_angle=-72, tail_tuft=0.03,
    horns=[
        Horn(base=(0.3, -0.2, -0.12), direction=(0.5, 0.1, -1), length=0.3, radius=0.13, tip=0.6, fuse=True,
             color=(0.30, 0.23, 0.19), material="skin"),
        Horn(base=(0.09, -0.82, -0.47), direction=(0.3, 0.1, -1), length=0.07, radius=0.07, tip=0.6, fuse=True,
             color=(0.30, 0.23, 0.19), material="skin"),
        Horn(base=(0.13, -1.0, -0.3), direction=(0.1, -0.15, -1), length=0.38, radius=0.05,
             color=(0.9, 0.86, 0.75)),
        Horn(base=(0.1, -1.12, -0.46), direction=(0.08, -0.25, 1), length=0.12, radius=0.035,
             color=(0.9, 0.86, 0.75)),
    ],
    coat=(0.30, 0.23, 0.19), back=(0.18, 0.14, 0.12), pale=(0.45, 0.37, 0.31), pale_amt=0.6, dark_legs=0.5,
    voxel=0.012, max_tris=12000, ground=(0.50, 0.48, 0.32),
    # face rework 2026-12-14 (nh_pal_quad opt-in face fields + face() below): entelodont face (skulls,
    # Horsfall / Harder restorations; wild boar / warthog as the soft-tissue analogue): small set eyes high
    # under a brow, the jugal flanges and chin tubercles (horns above), a pig-like nose disc, long lips
    eye_style="set", eye_sink=0.7, lid=0.3, iris=(0.15, 0.09, 0.05), brow=0.85,
    nose_pad=0.9, nostrils=0.26, nostril_style="slit", nostril_z=0.05, nostril_spread=0.9,
    lip=0.012, lip_r=0.045, lip_corner=0.05, face_res=1, ear_cup=0.55, ear_turn=30,
)


def face(b, L):
    """Entelodont muzzle: the long snout deep at the canines (upper lip flews over the tusk roots),
    a straight top line, the deep lower jaw."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    E = q.nh.ellipsoid
    for sx in (-1, 1):
        b.add(E(h(sx * 0.12, -0.98, -0.36), (0.1 * k, 0.2 * k, 0.15 * k)), c)        # canine flews
        b.add(E(h(sx * 0.14, -0.6, -0.33), (0.13 * k, 0.42 * k, 0.2 * k)), c)
        b.add(E(h(sx * 0.16, -0.22, -0.28), (0.14 * k, 0.25 * k, 0.24 * k)), c)        # cheek / masseter
    b.add(E(h(0, -0.55, -0.42), (0.17 * k, 0.5 * k, 0.14 * k)), c)                    # deep lower jaw         # upper lip / cheek teeth


def surface(bm, L):
    """Flatten the hump over the muzzle root into a straight, gently sloping entelodont profile."""
    q.sculpt(bm, L, (0, -0.6, 0.14), (0.26, 0.36, 0.2), -0.12, axis=(0, 0, 1), res=1)


def extra(b, L):
    """Deep chest, a full trunk, legs that run from the shoulder and thigh mass into the shank; the face."""
    s = L.s
    face(b, L)
    mid = L.sh.lerp(L.hp, 0.5)
    cz, rz = P.floor_z(mid.z - s.depth * 0.1, s.depth * 0.7, L)
    b.add(q.nh.ellipsoid((0, mid.y, cz), (s.width * 0.95, s.length * 0.42, rz)), s.coat)
    P.brisket(b, L, drop=0.12, size=0.72)
    P.neck_fill(b, L)
    P.pillar_legs(b, L, thick=0.78)
    limb_detail(b, L)


def limb_detail(b, L):
    """Elbow / forearm muscle and carpal and hock knobs so the slim cursorial legs read jointed, not as posts."""
    if L.s.rest:
        _limb_detail_rest(b, L)
        return
    s, c, d = L.s, L.s.coat, L.s.depth
    V = q.Vector
    w0 = s.width * 0.78
    for x, st in ((-w0, -s.stride), (w0, s.stride)):
        elbow = V((x, L.sh.y + d * 0.15, L.sh.z - d * 0.85))
        wrist = V((x * 1.02, L.sh.y - 0.02 + st + 0.005, s.foot_r * 1.6 + (elbow.z - s.foot_r) * 0.18))
        b.add(q.nh.ellipsoid(tuple(elbow + V((0, 0.035, 0.02))), (s.fore_r * 0.95, s.fore_r * 1.1, s.fore_r * 1.5)), c)
        fa = elbow.lerp(wrist, 0.3)
        b.add(q.nh.ellipsoid(tuple(fa), (s.fore_r * 0.85, s.fore_r * 0.95, s.fore_r * 1.9)), c)   # forearm muscle
        b.add(q.nh.ellipsoid(tuple(wrist + V((0, -0.005, 0))), (s.fore_r * 0.52, s.fore_r * 0.55, s.fore_r * 0.7)), c)


def _limb_detail_rest(b, L):
    """REST: the same elbow / forearm muscle and wrist / hock knobs, placed along the folded pillar
    leg (nh_pal_pillar._pillar_legs_rest()'s own top/elbow-or-knee/foot geometry) instead of the
    standing leg's joints, so the detail settles down with the rest of the body."""
    s, c, d = L.s, L.s.coat, L.s.depth
    V = q.Vector
    w0 = s.width * 0.78
    for x in (-w0, w0):
        top = L.sh + V((x * 0.75, -d * 0.15, d * 0.1))
        reach = s.length * 0.22
        elbow = top + V((0, -reach * 0.4, -d * 0.35))
        b.add(q.nh.ellipsoid(tuple(top.lerp(elbow, 0.55)), (s.fore_r * 0.95, s.fore_r * 1.3, s.fore_r * 1.1)), c)
        b.add(q.nh.ellipsoid(tuple(elbow), (s.fore_r * 0.6, s.fore_r * 0.62, s.fore_r * 0.65)), c)
    for x in (-w0 * 1.05, w0 * 1.05):
        top = L.hp + V((x * 0.8, 0.0, d * 0.15))
        reach = s.length * 0.32
        knee = top + V((0, -reach * 0.4, -d * 0.55))
        b.add(q.nh.ellipsoid(tuple(top.lerp(knee, 0.55)), (s.hind_r * 0.95, s.hind_r * 1.3, s.hind_r * 1.1)), c)
        b.add(q.nh.ellipsoid(tuple(knee), (s.hind_r * 0.6, s.hind_r * 0.62, s.hind_r * 0.65)), c)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, surface=surface)
