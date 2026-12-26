"""
Procedural the wolverine (Gulo gulo, living, northern forests and tundra) for map colonies. A stocky, bear-like mustelid about 90 cm long: broad paws, a bushy tail and dark brown fur with a pale golden band along each flank.
Built with nh_neo_quad.py (nh_sabretooth.py for the cats). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/gulo_gulo.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GuloGulo.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402,F401
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402


def flank_stripe(co, n, c, s):
    """Pale band along each flank from shoulder to rump, joining over the rump."""
    L = q.Layout(s)
    zc = L.axis_z(co.y)
    k = nh.smoothstep(0.02, 0.0, abs(co.z - (zc - s.girth[1] * 0.05)) - s.girth[1] * 0.28) if L.ys - 0.05 < co.y < L.yh + 0.05 else 0.0
    k *= nh.smoothstep(0.02, 0.06, abs(co.x))
    return nh.lerp(c, (0.62, 0.50, 0.30), 0.85 * k)


SPEC = q.Spec(
    name="GuloGulo",
    leg_f=0.20, leg_h=0.21, length=0.55, girth=(0.15, 0.15), belly=1.0, hump=0.05, hump_y=0.1,
    leg_r=(0.06, 0.062), leg_taper=0.72, foot="plantigrade", foot_r=1.3, stride=0.09,
    neck_len=0.10, neck_angle=12, neck_r=(0.13, 0.12),
    head_len=0.20, head_r=(0.075, 0.075), snout_r=(0.04, 0.04), head_pitch=18, eye_t=0.5, eye_u=0.5,
    ears="round", ear_size=0.04,
    tail_len=0.22, tail_r=0.05, tail_droop=0.6, tail_tuft=0.05,
    coat=(0.17, 0.12, 0.08), dark=(0.09, 0.065, 0.045), pale=(0.3, 0.22, 0.14), countershade=0.15,
    pattern=flank_stripe, shag=0.012, voxel=0.012, max_tris=6000,
)

if __name__ == "__main__":
    q.main(SPEC)
