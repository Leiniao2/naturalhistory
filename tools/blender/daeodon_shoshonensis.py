"""
Procedural Daeodon shoshonensis (latest Oligocene - Early Miocene of North
America) for map colonies: the largest entelodont, or "hell pig".

A cow-sized, pig-like omnivore with a huge, long head nearly a metre long, its
cheekbones flaring into bony flanges below the eyes and knobs under the
chin; a tall shoulder hump over a short back, long slender legs on two-toed
hooves and a thin tail. Dark, bristly coat. Faces -Y, pivot on the ground.

2026-12-28 rebuild: moved from nh_neo_quad (lumpy blob trunk, anteater-like tapering head) to
nh_pal_quad with the entelodont head and jointed legs of archaeotherium_mortoni.py, re-proportioned
from the CM 1594 skeletal (Wikipedia): snout-rump ~1.8 x withers height, skull ~0.46 x withers
height, ribcage floor ~0.44 of withers height, tall thoracic spines (withers well above the rump),
smaller jugal flanges and chin knobs than Archaeotherium, a deeper, heavier snout.

Usage:
  blender --background --python tools/blender/daeodon_shoshonensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DaeodonShoshonensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_quad as q  # noqa: E402
from nh_pal_quad import Horn  # noqa: E402
import nh_pal_pillar as P  # noqa: E402
import archaeotherium_mortoni as arch  # noqa: E402  (entelodont face / leg helpers)

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

SKIN = (0.27, 0.21, 0.17)
SPEC = q.Spec(
    name="DaeodonShoshonensisRest" if REST else "DaeodonShoshonensis",
    rest=REST,
    length=0.95, shoulder=1.12, hip=0.9, width=0.22, depth=0.26, hump=0.11, belly=1.0, arch=0.02,
    fore_r=0.072, hind_r=0.078, shin=0.45, foot="hoof", foot_r=0.04, hock=0.5, stride=0.1,
    neck_len=0.2, neck_angle=4, neck_r=0.15,
    head_len=0.42, head_w=0.29, head_h=0.44, snout=0.9, snout_r=(0.4, 0.24), snout_tilt=16, head_tilt=-8,
    muzzle="carnivore", snout_flat=0.58, jaw=0.95, jaw_r=0.2,
    ear=0.24, ear_angle=20, eye=0.06, eye_pos=(0.28, -0.18, 0.2), nose_col=(0.2, 0.15, 0.13),
    mane=0.045, mane_col=(0.13, 0.10, 0.08),
    tail_len=0.3, tail_r=0.022, tail_angle=-75, tail_tuft=0.03,
    horns=[
        # jugal flanges (smaller than in Archaeotherium) and the small chin knobs
        Horn(base=(0.32, -0.2, -0.16), direction=(0.5, 0.1, -1), length=0.27, radius=0.12, tip=0.6, fuse=True,
             color=SKIN, material="skin"),
        Horn(base=(0.09, -0.84, -0.5), direction=(0.3, 0.1, -1), length=0.06, radius=0.06, tip=0.6, fuse=True,
             color=SKIN, material="skin"),
        # upper canine (tip showing below the lip) and lower canine
        Horn(base=(0.13, -1.02, -0.3), direction=(0.1, -0.15, -1), length=0.36, radius=0.05,
             color=(0.88, 0.84, 0.72)),
        Horn(base=(0.1, -1.12, -0.48), direction=(0.08, -0.25, 1), length=0.12, radius=0.035,
             color=(0.88, 0.84, 0.72)),
    ],
    coat=(0.29, 0.23, 0.19), back=(0.15, 0.12, 0.10), pale=(0.42, 0.35, 0.29), pale_amt=0.5, dark_legs=0.55,
    voxel=0.012, max_tris=16000, ground=(0.50, 0.48, 0.32),
    eye_style="set", eye_sink=0.7, lid=0.3, iris=(0.14, 0.09, 0.05), brow=0.9,
    nose_pad=0.9, nostrils=0.26, nostril_style="slit", nostril_z=0.05, nostril_spread=0.9,
    lip=0.012, lip_r=0.045, lip_corner=0.05, face_res=1, ear_cup=0.55, ear_turn=30,
)


def extra(b, L):
    """Entelodont face (deep snout, canine flews, masseter, deep jaw), a deep chest, the tall
    withers (thoracic spines) running back into the sloping loins, jointed slim legs."""
    s = L.s
    arch.face(b, L)
    mid = L.sh.lerp(L.hp, 0.5)
    cz, rz = P.floor_z(mid.z - s.depth * 0.1, s.depth * 0.72, L)
    b.add(q.nh.ellipsoid((0, mid.y, cz), (s.width * 0.95, s.length * 0.42, rz)), s.coat)
    # withers: the long thoracic spines make a tall, narrow-topped ridge sloping back to the loins
    b.add(q.nh.tube([tuple(L.sh + q.Vector((0, -s.depth * 0.2, s.depth * 0.95))),
                     tuple(L.sh + q.Vector((0, s.length * 0.3, s.depth * 0.85))),
                     tuple(mid + q.Vector((0, s.length * 0.12, s.depth * 0.55)))],
                    [s.width * 0.55, s.width * 0.6, s.width * 0.5], sides=14, scale_xy=(1.0, 0.8)), s.coat)
    P.brisket(b, L, drop=0.15, size=0.74)
    P.neck_fill(b, L)
    P.pillar_legs(b, L, thick=0.78)
    arch.limb_detail(b, L)


if __name__ == "__main__":
    q.main(SPEC, extra=extra, surface=arch.surface)
