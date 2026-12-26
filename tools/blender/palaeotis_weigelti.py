"""
Procedural Palaeotis weigelti (Messel and Geiseltal, Germany, early-middle Eocene,
~48-45 Ma) for map colonies.

A flightless ground bird a little under 1 m tall, one of the earliest and most basal
members of the palaeognath lineage that today includes ostriches, rheas, emus, cassowaries,
kiwi and tinamous. Its exact place on that family tree is still debated: early studies
mistook it for an ostrich relative twice its real size. Shown as a plain, moderately built
ground forager with a short, slightly hooked bill and long running legs, in a mixed forest
and open habitat like the subtropical Eocene of Germany. Plumage unknown.
Built with nh_neo_bigbird.py, standing (stride 0). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/palaeotis_weigelti.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PalaeotisWeigelti.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_neo_bigbird as q  # noqa: E402

SPEC = q.Spec(
    name="PalaeotisWeigelti",
    hip=0.42, body=(0.11, 0.19, 0.12), body_tilt=8, leg_r=0.030,
    neck=((0, -0.14, 0.09), (0, -0.19, 0.23), (0, -0.20, 0.35)), neck_r=(0.034, 0.025, 0.020),
    head_r=0.028, beak_len=0.06, beak_h=0.028, hook=0.2, wing=0.0, tail=0.03,
    feather=(0.36, 0.31, 0.23), dark=(0.19, 0.16, 0.11), pale=(0.60, 0.54, 0.42),
    beak_col=(0.45, 0.38, 0.28), leg_col=(0.48, 0.42, 0.30),
    stride=0.0, shag=0.012, voxel=0.0065, max_tris=6500,
)

if __name__ == "__main__":
    q.main(SPEC)
