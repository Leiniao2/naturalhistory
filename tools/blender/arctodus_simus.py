"""
Procedural giant short-faced bear (Arctodus simus, Pleistocene of North
America) for map colonies.

One of the largest carnivorous land mammals, standing about 1.6 m at the
shoulder on all fours: long legs, a shoulder hump with the back sloping to the
hips, a short back, a broad head with a short, deep muzzle and black nose pad,
small round ears and a stub tail. Dark brown-black shaggy coat (recovered hair
is black and coarse) with a paler muzzle (inferred). Built with nh_neo_quad.py.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/arctodus_simus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ArctodusSimus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

def _muzzle(co, n, c, s):
    """Paler, tan muzzle in front of the eyes (inferred from tremarctine relatives and the usual
    restorations); the rest of the coat stays dark."""
    L = q.Layout(s)
    y_eye = L.h(0.62)[1]
    k = q.nh.smoothstep(y_eye, y_eye - 0.06, co.y)
    return q.nh.lerp(c, (0.40, 0.31, 0.21), 0.65 * k)


def _nose(mb, L, surf):
    """Black rhinarium (nose pad) on the muzzle tip."""
    s = L.s
    o = q.Vector(L.h(0.85, 0, -0.01))
    p, n = surf.hit(o, L.F)
    r = s.snout_r[0]
    mb.add(q.nh.ellipsoid(tuple(p - n * r * 0.15 + q.Vector((0, 0, r * 0.15))), (r * 0.72, r * 0.35, r * 0.5), subdivisions=2),
           (0.03, 0.025, 0.02))


# Proportions from the FMNH P 24880 skeletal (scaled side view) and a fleshed restoration
# (Sergio De la Rosa), cross-checked on the Page Museum / FMNH mounts: shoulder height : snout-rump
# length ~0.66, back sloping down to the hips (hip ~0.9 of shoulder height), short back
# (shoulder-hip joints ~0.5 of length), deep chest, short thick neck with the head carried
# about level with the back, broad short-snouted head ~0.22 of length, thick legs, big paws,
# stub tail.
SPEC = q.Spec(
    name="ArctodusSimus",
    leg_f=0.44, leg_h=0.36, length=0.82, girth=(0.27, 0.28), belly=1.08,
    hump=0.30, hump_y=-0.30,
    leg_r=(0.105, 0.115), leg_taper=0.78, foot="plantigrade", foot_r=1.0, stride=0.14,
    neck_len=0.17, neck_angle=18, neck_r=(0.26, 0.21),
    head_len=0.28, head_r=(0.18, 0.165), snout_r=(0.074, 0.080), head_pitch=20, jaw=1.0, cranium=1.12,
    eye_t=0.44, eye_u=0.32, eye_r=0.02,
    ears="round", ear_size=0.10,
    tail_len=0.06, tail_r=0.04, tail_droop=0.9,
    coat=(0.20, 0.145, 0.10), dark=(0.11, 0.08, 0.055), pale=(0.42, 0.33, 0.23), countershade=0.45,
    pattern=_muzzle, extra_details=_nose,
    shag=0.018, voxel=0.018, max_tris=7000,
)

if __name__ == "__main__":
    q.main(SPEC)
