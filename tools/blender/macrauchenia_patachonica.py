"""
Procedural Macrauchenia patachonica (Late Pleistocene of South America) for map
colonies: a litoptern, one of South America's native hoofed mammals.

Camel-like in build, with long legs ending in three-toed feet, a long neck and
a small head whose nostrils sat high between the eyes - usually reconstructed
with a short trunk or tapir-like proboscis hanging over the mouth. Short tail.
Sandy brown coat with a paler belly. Built with nh_neo_quad.py.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/macrauchenia_patachonica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MacraucheniaPatachonica.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_quad as q  # noqa: E402

# Proportions in metres from Iofrida's 2023 skeletal (1 m scale bar) and the AMNH mount:
# nose-to-rump ~3.3 m, withers ~1.8 m, head top ~2.0 m, chest bottom ~0.93 m, trunk depth ~0.86 m,
# shoulder-to-hip joint ~1.55 m, neck carried forward at ~30-35 deg, head ~0.55 m pitched down,
# stout limbs (upper fore ~0.27 m wide), short drooping tail ~0.5 m.
SPEC = q.Spec(
    name="MacraucheniaPatachonica",
    leg_f=0.95, leg_h=0.92, length=1.55, girth=(0.33, 0.42), belly=1.2,
    hump=0.12, hump_y=-0.30,
    leg_r=(0.12, 0.12), leg_taper=0.55, foot="hoof", foot_r=1.15, stride=0.22,
    neck_len=1.00, neck_angle=33, neck_r=(0.31, 0.13),
    head_len=0.50, head_r=(0.11, 0.14), snout_r=(0.075, 0.095), head_pitch=30, jaw=1.15,
    ears="point", ear_size=0.08,
    trunk_len=0.17, trunk_r=0.05, trunk_curl=0.25,
    tail_len=0.50, tail_r=0.05, tail_tuft=0.05, tail_droop=0.9,
    coat=(0.62, 0.48, 0.33), dark=(0.42, 0.31, 0.20), pale=(0.85, 0.77, 0.63),
    shag=0.002, voxel=0.026, max_tris=7600,
)

if __name__ == "__main__":
    q.main(SPEC)
