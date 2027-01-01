"""
Procedural Merycoidodon culbertsoni (North American plains, early Oligocene, ~33-30 Ma) for map colonies. Built with nh_pal_quad.py.

An oreodont, one of the commonest large mammals of the Oligocene Badlands: a sheep- to
pig-sized (about 1.4 m long) even-toed hoofed plant-eater with no living descendants. Stocky
barrel body on short legs with four-toed hooved feet, a long tail, and a short-faced,
deep head with small tusk-like canines. Herds grazed and browsed the open woodlands. Coat:
brown with a darker back (unknown).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/merycoidodon_culbertsoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MerycoidodonCulbertsoni.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_pal_quad as q  # noqa: E402
import nh_pal_pillar as P  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402,F401
from mathutils import Vector  # noqa: E402,F401

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

SPEC = q.Spec(
    name="MerycoidodonCulbertsoniRest" if REST else "MerycoidodonCulbertsoni",
    rest=REST,
    # ~1.4 m long incl. tail, ~0.5 m at the shoulder, ~21 cm skull (Wikipedia; AMNH / ND DMR mounts):
    # a stocky pig-like barrel, the rump a little higher than the withers, short but sturdy legs
    length=0.74, shoulder=0.7, hip=0.71, arch=0.02, width=0.18, depth=0.18, belly=1.05,
    fore_r=0.058, hind_r=0.07, shin=0.68, foot="hoof", foot_r=0.04, hock=0.45, stride=0.07,
    neck_len=0.19, neck_angle=22, neck_r=0.095,
    # big deep skull (~1/4 of the body) with a short face and a very deep lower jaw (AMNH mount)
    head_len=0.34, head_w=0.31, head_h=0.34, snout=0.5, snout_r=(0.33, 0.17), snout_flat=0.75, muzzle="carnivore", snout_tilt=10, head_tilt=-6, jaw=0.9, jaw_r=0.3,
    ear=0.22, ear_angle=35, eye=0.095, eye_pos=(0.3, -0.2, 0.17), nose_col=(0.12, 0.09, 0.08),
    tail_len=0.55, tail_r=0.042, tail_angle=-50, tail_curl=-18, fur=0.5,
    horns=[Horn(base=(0.12, -0.5, -0.32), direction=(0.05, -0.1, -1), length=0.07, radius=0.025, color=(0.9, 0.86, 0.75))],
    coat=(0.50, 0.38, 0.26), back=(0.34, 0.25, 0.17), pale=(0.78, 0.70, 0.56), pale_amt=0.75, muzzle_col=(0.62, 0.53, 0.42), dark_legs=0.4,
    voxel=0.011, max_tris=12000, ground=(0.45, 0.45, 0.32),
    # face rework 2026-12-14 (nh_pal_quad opt-in face params): oreodont face (Merycoidodon skulls;
    # pig / peccary and sheep as the face analogues): a short, deep face, big eyes set in large orbits
    # under a brow, a deep lower jaw with a rounded angle (jowls), a small pig-like nose pad with
    # forward nostrils, a lip line, pointed cupped ears
    eye_style="set", eye_fwd=0.15, eye_sink=0.35, lid=0.3, iris=(0.33, 0.21, 0.1), brow=0.8,
    nose_pad=0.45, nostrils=0.2, nostril_style="side", lip=0.012, lip_corner=0.1, face_res=1, cheek=0.15,
    ear_cup=0.6, ear_w=0.34, ear_turn=30,
)

def extra(b, L):
    """A full barrel between shoulder and haunch, a chest that reaches down, sturdy legs."""
    s = L.s
    mid = L.sh.lerp(L.hp, 0.5)
    cz, rz = P.floor_z(mid.z - s.depth * 0.35, s.depth * 0.75, L)
    b.add(q.nh.ellipsoid((0, mid.y, cz), (s.width * 0.95, s.length * 0.42, rz)), s.coat)
    P.brisket(b, L, drop=0.15, size=0.7)
    P.neck_fill(b, L)
    P.pillar_legs(b, L, thick=0.9)
    h, k = L.h, s.head_len
    for sx in (-1, 1):   # the deep lower jaw's rounded angle and the cheek over it (jowls)
        b.add(q.nh.ellipsoid(h(sx * 0.17, -0.1, -0.33), (0.12 * k, 0.24 * k, 0.2 * k)), s.coat)


if __name__ == "__main__":
    q.main(SPEC, extra=extra)
