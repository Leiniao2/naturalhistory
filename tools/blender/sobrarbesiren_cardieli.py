"""
Procedural Sobrarbesiren cardieli (middle Eocene, ~47 Ma, Spain): a 2.7 m sea cow that still had all four limbs, hind legs shorter than the forelimbs, and a gently down-turned snout.

Rebuilt (model-iterate, 2026-12-28) with prorastomus_sirenoides.build_walker instead of nh_pal_quad
(box snout with a flat disc, lumpy trunk): after Díaz-Berenguer et al. 2018 (skeletal reconstruction
and skull figures on Wikipedia) and N. Tamura's 2021 life restoration - a heavy, deep barrel low to
the ground, short stout forelimbs and even shorter hind limbs (hip lower than the shoulder), a long
tail that flattens toward its end, a broad head with a gently down-turned snout, a two-lobed bristly
lip pad, small side eyes and nostrils high on the snout. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/sobrarbesiren_cardieli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SobrarbesirenCardieli.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import prorastomus_sirenoides as pr  # noqa: E402

SPEC = dict(pr.SPEC,
    name="SobrarbesirenCardieli",
    body=[
        (-0.62, 0.35, 0.095, 0.09, 0.095),
        (-0.52, 0.345, 0.15, 0.15, 0.16),
        (-0.38, 0.34, 0.20, 0.19, 0.205),     # shoulder; chest floor 0.135
        (-0.16, 0.335, 0.23, 0.20, 0.215),    # heavy, deep barrel (Tamura 2021)
        (0.06, 0.33, 0.225, 0.19, 0.205),
        (0.26, 0.315, 0.18, 0.15, 0.16),      # hip, lower than the shoulder
        (0.42, 0.295, 0.13, 0.105, 0.10),
        (0.62, 0.265, 0.10, 0.068, 0.065),
        (0.82, 0.23, 0.088, 0.04, 0.038),     # tail flattening toward its end (Tamura 2021)
        (0.96, 0.205, 0.072, 0.022, 0.022),
        (1.02, 0.195, 0.03, 0.01, 0.01),
    ],
    shoulder=(0.15, -0.38, 0.25), hip=(0.14, 0.25, 0.22),
    fore=(0.065, 0.052, 0.045), hind=(0.07, 0.05, 0.04),
    foot_r=0.06, stride=0.06, splay=0.035,
    cranium=(-0.70, 0.37), cranium_r=(0.10, 0.11, 0.095),
    snout=[(-0.70, 0.385), (-0.80, 0.375), (-0.88, 0.35), (-0.935, 0.315), (-0.955, 0.28)],
    snout_r=[0.088, 0.082, 0.072, 0.062, 0.055],
    lip=(0.048, 0.05, 0.044), lip_dx=0.036,
    eye=(-0.75, 0.385), eye_r=0.012,
    coat=(0.45, 0.44, 0.41), back=(0.33, 0.33, 0.31), pale=(0.66, 0.64, 0.60), lip_col=(0.55, 0.53, 0.49),
    max_tris=7800,
)

if __name__ == "__main__":
    nh.run(lambda: pr.build_walker(SPEC), SPEC["name"], ground=(0.55, 0.52, 0.40))
