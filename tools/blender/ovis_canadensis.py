"""
Procedural Ovis canadensis (bighorn sheep; living, western North America) for
map colonies.

A stocky mountain bovid on nh_neo_quad.py's generic quadruped, with massive
curled horns (rams) built as a strongly bent, thick keratin tube. Faces -Y,
pivot on the ground.

Usage:
  blender --background --python tools/blender/ovis_canadensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OvisCanadensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

SPEC = q.Spec(
    name="OvisCanadensis",
    leg_f=0.52, leg_h=0.55, length=0.72, girth=(0.165, 0.185),
    leg_r=(0.044, 0.048), leg_taper=0.6, foot="hoof", stride=0.11,
    neck_len=0.26, neck_angle=20, neck_r=(0.10, 0.075),
    head_len=0.24, head_r=(0.058, 0.058), snout_r=(0.036, 0.036), head_pitch=38, jaw=1.0,
    eye_t=0.35, eye_u=0.30, eye_r=0.014, ears="point", ear_size=0.065,
    tail_len=0.09, tail_r=0.012, tail_tuft=0.0, tail_droop=0.6,
    # massive curled horn: a thick tube bent strongly back, down and forward in one plane, giving
    # a low-poly impression of the ram's tight spiral curl
    horns=[dict(t=0.06, s=sx * 0.10, u=0.5, len=0.30, r=0.034, dir=(sx * 0.35, 0.35, 0.80),
                bend=(sx * -0.55, 0.35, -1.05), tip=0.016,
                color=(0.52, 0.42, 0.30), tip_color=(0.34, 0.27, 0.19)) for sx in (-1, 1)],
    coat=(0.56, 0.50, 0.42), dark=(0.36, 0.31, 0.25), pale=(0.86, 0.82, 0.74),
    hoof_col=(0.20, 0.17, 0.14), countershade=0.45, voxel=0.011, max_tris=4600,
)

if __name__ == "__main__":
    q.main(SPEC)
