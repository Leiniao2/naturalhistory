"""
Procedural Xiushanosteus mirabilis (a tiny placoderm, about 3 cm long, from the early
Silurian (Telychian, about 436 million years ago) Huixingshao Formation of Chongqing,
China, described in 2023) for map colonies.

One of the oldest complete jawed fishes: a short, broad head shield and a long trunk
shield of bony plates boxing in the front half of the body, a short blunt snout with the
eyes set high on the sides, a stout pectoral spine at the corner of the trunk shield,
and a scaly trunk behind with a single dorsal fin and an upturned (heterocercal) tail.
Painted grey-brown armour with dark plate sutures. Built with nh_sil_fish.py.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/xiushanosteus_mirabilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/XiushanosteusMirabilis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sil_fish as sf  # noqa: E402

SPEC = sf.Spec(
    name="XiushanosteusMirabilis",
    # narrow pointed head, armour box widest at the spinal corners, long slim scaly trunk
    rows=[(-0.80, 0.010, 0.010, 0.010, -0.01), (-0.75, 0.040, 0.034, 0.030, -0.012),
          (-0.66, 0.080, 0.066, 0.054, -0.010), (-0.54, 0.112, 0.090, 0.072, -0.004),
          (-0.42, 0.134, 0.102, 0.080, 0.000), (-0.33, 0.146, 0.104, 0.082, 0.004),
          (-0.22, 0.088, 0.090, 0.068, 0.008), (0.00, 0.068, 0.074, 0.056, 0.014),
          (0.20, 0.048, 0.054, 0.042, 0.026), (0.40, 0.028, 0.032, 0.026, 0.050),
          (0.60, 0.014, 0.016, 0.013, 0.090), (0.80, 0.003, 0.004, 0.003, 0.140)],
    power=lambda y: 2.6 if y < -0.28 else 2.1, skin="scales", stations=40, around=18, head_back=-0.29,
    armour=(-0.29, [(-0.74, 0.0), (-0.66, 0.0), (-0.57, 0.0), (-0.47, 0.0), (-0.38, 0.0),
                    (-0.66, 0.55), (-0.56, 0.6), (-0.46, 0.55), (-0.36, 0.6),
                    (-0.68, 1.2), (-0.56, 1.3), (-0.42, 1.25), (-0.34, 1.6),
                    (-0.40, 2.1), (-0.34, 2.5), (-0.36, 3.1)]),
    armour_res=2.0, suture_width=0.012,
    spines=[(-0.33, -0.10, (0.13, 0.15, -0.03), 0.013)],
    tail="hetero", tail_y0=0.36, tail_main=0.24, tail_minor=0.07,
    median=[(-0.08, 0.04, 0.085, 1, 0.7), (0.18, 0.30, 0.07, 1, 0.7)],
    paired=[(-0.31, -0.24, -0.9, 0.07, 0.6, 0.6, 0.9), (0.08, 0.15, -1.2, 0.05, 0.6, 0.6, 0.9)],
    eye_y=-0.66, eye_a=0.85, eye_r=0.022, eye_look=(0.6, -0.3, 0.7), mouth=(-0.79, -0.66, 0.35),
    back=(0.30, 0.26, 0.22), flank=(0.52, 0.46, 0.38), belly=(0.82, 0.78, 0.68), blotch=(0.20, 0.17, 0.14),
    bone=(0.62, 0.56, 0.46), suture=(0.16, 0.12, 0.09),
    fin=(0.40, 0.35, 0.28), fin_edge=(0.70, 0.64, 0.52), ray=(0.22, 0.18, 0.14),
)


if __name__ == "__main__":
    nh.run(lambda: sf.build(SPEC), SPEC.name, **sf.PREVIEW)
