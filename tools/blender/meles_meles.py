"""
Procedural the European badger (Meles meles, living, Europe and western Asia) for map colonies. A low, heavy, wedge-shaped mustelid about 80 cm long with short digging legs, long claws, a grizzled grey back and a white head with two black stripes.
Built with nh_neo_quad.py (nh_sabretooth.py for the cats). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/meles_meles.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MelesMeles.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402


def badger_face(co, n, c, s):
    """Grey back, black underside and legs, white head with a black stripe through each eye and ear."""
    L = q.Layout(s)
    d = Vector(co) - L.hb
    t = d.dot(L.F) / s.head_len
    if t > -0.3 and co.y < L.ys:
        stripe = nh.smoothstep(0.045, 0.03, abs(abs(co.x) - s.head_r[0] * 0.55))
        white = (0.9, 0.88, 0.83)
        return nh.lerp(white, (0.04, 0.04, 0.04), stripe) if co.z > L.h(0.5)[2] - s.head_r[1] * 1.3 else white
    low = 1.0 - nh.smoothstep(0.55, 0.85, co.z / max(s.leg_f + s.girth[1] * 1.4, 0.05))
    return nh.lerp(c, (0.04, 0.04, 0.04), 0.9 * low)


SPEC = q.Spec(
    name="MelesMeles",
    leg_f=0.13, leg_h=0.13, length=0.50, girth=(0.17, 0.14), belly=1.1,
    leg_r=(0.055, 0.055), leg_taper=0.75, foot="plantigrade", foot_r=1.25, stride=0.08,
    neck_len=0.08, neck_angle=10, neck_r=(0.13, 0.11),
    head_len=0.22, head_r=(0.065, 0.06), snout_r=(0.025, 0.025), head_pitch=12, eye_t=0.5, eye_u=0.5,
    ears="round", ear_size=0.03,
    tail_len=0.14, tail_r=0.04, tail_droop=0.6,
    coat=(0.45, 0.45, 0.43), dark=(0.2, 0.2, 0.2), pale=(0.7, 0.7, 0.68), countershade=0.1,
    pattern=badger_face, shag=0.010, voxel=0.011, max_tris=5500,
)

if __name__ == "__main__":
    q.main(SPEC)
