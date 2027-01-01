"""
Procedural Mesonyx obtusidens (Wyoming and Utah, middle Eocene, ~49-43 Ma) for map colonies. Built with nh_pal_quad.py.

A mesonychid, one of an extinct group of wolf-like, meat-eating hoofed mammals: about
1.5 m long, with a large head and long jaws whose blunt, heavy cheek teeth crushed bone and
meat, a slim, long-legged body built for running, a long tail, and toes ending in small
blunt hoof-like nails instead of claws. It hunted and scavenged on the open woodland floor.
Coat: grey-brown with faint dark bands (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/mesonyx_obtusidens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MesonyxObtusidens.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
from mathutils import Vector  # noqa: E402,F401

REST = "--rest" in sys.argv   # lying-down pose (MesonyxObtusidensRest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="MesonyxObtusidensRest" if REST else "MesonyxObtusidens",
    rest=REST,
    length=0.8, shoulder=0.74, hip=0.74, width=0.16, depth=0.185,
    fore_r=0.066, hind_r=0.078, shin=0.6, foot="paw", foot_r=0.045, toes=4, hock=0.7, stride=0.1,
    neck_len=0.25, neck_angle=22, neck_r=0.12,
    head_len=0.38, head_w=0.30, head_h=0.33, snout=0.74, snout_r=(0.31, 0.19), snout_flat=0.68, snout_tilt=6,
    muzzle="carnivore", jaw=0.92, jaw_r=0.19,
    ear=0.0, ear_angle=15, eye=0.085, eye_pos=(0.3, -0.25, 0.14), nose_col=(0.1, 0.08, 0.07),
    tail_len=0.65, tail_r=0.065, tail_angle=-32, tail_curl=-16,
    horns=[Horn(base=(0.075, -1.0, -0.17), direction=(0, -0.1, -1), length=0.1, radius=0.025, color=(0.9, 0.86, 0.75))],
    coat=(0.52, 0.42, 0.30), back=(0.34, 0.27, 0.19), pale=(0.75, 0.70, 0.60), pale_amt=0.7,
    stripes=7, stripe_col=(0.26, 0.22, 0.18), stripe_amt=0.35, dark_legs=0.4,
    voxel=0.011, max_tris=12000, ground=(0.45, 0.45, 0.32),
    # face rework 2026-12-14 (nh_pal_quad opt-in face params): wolf-like face (Mesonyx skull; wolf as
    # the face analogue): eyes set in under a brow, nose leather with side nostrils, long lip line,
    # cheek flare behind the eyes, cupped pointed ears turned forward
    eye_style="set", eye_fwd=0.3, eye_sink=0.45, lid=0.2, iris=(0.30, 0.20, 0.07), brow=0.55,
    nose_pad=0.65, nostrils=0.22, nostril_style="side", lip=0.01, lip_corner=-0.25, face_res=1, cheek=0.09,
)


def nails(mb, L, surf):
    # small blunt hoof-like nails at the toe tips
    import math
    s = SPEC
    w = s.width * 0.78
    if s.rest:
        d = s.depth
        feet = []
        for x, front in ((-w, True), (w, True), (-w * 1.05, False), (w * 1.05, False)):
            if front:
                top = L.sh + Vector((x * 0.75, -d * 0.15, d * 0.1))
                reach = s.length * 0.22
            else:
                top = L.hp + Vector((x * 0.8, 0.0, d * 0.15))
                reach = s.length * 0.32
            feet.append((Vector((x, top.y - reach, 0.0)), front))
    else:
        feet = [(Vector((x * 1.02, (L.sh.y - 0.02 if front else L.hp.y + 0.03) + st, 0)), front)
                for x, st, front in ((-w, -s.stride, True), (w, s.stride, True),
                                     (-w * 1.05, s.stride, False), (w * 1.05, -s.stride, False))]
    for foot, front in feet:
        fr = s.foot_r * (1.0 if front else 1.05)
        for i in range(4):
            a = (i / 3 - 0.5) * 1.5
            t = foot + Vector((math.sin(a) * fr * 0.85, -fr * 1.15 * 0.95 - math.cos(a) * fr * 0.25 - fr * 0.25, fr * 0.22))
            mb.add(nh.ellipsoid(tuple(t), (fr * 0.22, fr * 0.2, fr * 0.2), subdivisions=1), q.HOOF,
                   alpha=nh.HORN_ALPHA)


def face(b, L):
    """Wolf-like muzzle: zygomatic cheeks flaring behind the eyes, a deep muzzle with flat sides that stays
    deep to its blunt end, upper lips (flews) covering the lower jaw."""
    c, h, k = L.s.coat, L.h, L.s.head_len
    for sx in (-1, 1):
        b.add(nh.ellipsoid(h(sx * 0.24, -0.12, -0.06), (0.09 * k, 0.24 * k, 0.13 * k)), c)
        b.add(nh.ellipsoid(h(sx * 0.11, -0.62, -0.17), (0.07 * k, 0.24 * k, 0.1 * k)), c)
    # long low cranium: temporal muscles fill a wedge from the sagittal crest to the cheekbones, so the
    # big head tapers smoothly into the deep muzzle (NHM models, Knight 1896) instead of a ball on a tube
    b.add(nh.ellipsoid(h(0, 0.0, 0.06), (0.24 * k, 0.42 * k, 0.26 * k)), c)
    b.add(nh.ellipsoid(h(0, -0.3, 0.0), (0.2 * k, 0.32 * k, 0.22 * k)), c)
    # pointed ears fused into the head (the builder's loose cupped-ear shells bake black)
    import math
    from mathutils import Matrix
    for sx in (-1, 1):
        ear = nh.ellipsoid((0, 0, 0), (0.045 * k, 0.13 * k, 0.2 * k), subdivisions=3)
        for v in ear.verts:   # taper toward the tip: a pointed ear
            t = max(0.0, v.co.z / (0.2 * k))
            v.co.x *= 1.0 - 0.3 * t
            v.co.y *= 1.0 - 0.65 * t
        nh.transform(ear, Matrix.Translation((0, 0, 0.17 * k)))
        nh.transform(ear, Matrix.Rotation(math.radians(sx * 35), 4, "Z"))
        nh.transform(ear, Matrix.Rotation(math.radians(sx * 15), 4, "Y"))
        nh.transform(ear, Matrix.Rotation(math.radians(-12), 4, "X"))
        nh.transform(ear, Matrix.Translation(h(sx * 0.18, 0.18, 0.24)))
        b.add(ear, c)


def surface(bm, L):
    """The stop: the muzzle root dips a little between the eyes below the forehead."""
    q.sculpt(bm, L, (0, -0.48, 0.25), (0.16, 0.14, 0.12), -0.05, axis=(0, 0, 1), res=1)
    # the muzzle tapers in depth toward the nose: lower the bridge over the front half
    q.sculpt(bm, L, (0, -1.0, 0.0), (0.2, 0.3, 0.12), -0.04, axis=(0, 0, 1), res=1)


def extra(b, L):
    """Deep chest, neck base and the sagittal crest along the skull roof."""
    import nh_pal_pillar as P
    P.brisket(b, L, drop=0.15, size=0.8)
    P.neck_fill(b, L)
    k = L.s.head_len
    face(b, L)
    b.add(nh.tube([L.h(0, 0.3, 0.27), L.h(0, -0.05, 0.34), L.h(0, -0.35, 0.28)], [0.03 * k, 0.045 * k, 0.02 * k],
                  sides=8, scale_xy=(0.5, 1.0)), L.s.coat)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, more=nails, surface=surface)
