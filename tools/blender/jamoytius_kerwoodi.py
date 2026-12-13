"""
Procedural Jamoytius kerwoodi (early Silurian jawless fish about 17 cm long from
Lesmahagow, Scotland) for map colonies.

A slender, eel-like, lightly built fish with a soft, almost scaleless body marked by
W-shaped muscle bands (myomeres); a long fin fold along each flank, a low dorsal fold,
a ring-shaped mouth at the front of the head, round eyes, a row of gill openings and a
hypocercal tail. Possibly an anaspid relative, possibly closer to lampreys. Pale
greenish-grey.
Built with nh_sil_fish.py. Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/jamoytius_kerwoodi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/JamoytiusKerwoodi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sil_fish as sf  # noqa: E402

SPEC = sf.Spec(
    name="JamoytiusKerwoodi",
    rows=[(-0.80, 0.012, 0.014, 0.014, -0.005), (-0.76, 0.045, 0.05, 0.05, 0.0), (-0.66, 0.065, 0.085, 0.075, 0.0),
          (-0.40, 0.072, 0.110, 0.095, 0.0), (-0.05, 0.068, 0.110, 0.095, -0.005), (0.25, 0.052, 0.085, 0.072, -0.015),
          (0.50, 0.032, 0.050, 0.045, -0.04), (0.80, 0.004, 0.006, 0.006, -0.09)],
    power=2.0, skin="smooth", head_back=-0.60, myomeres=22,
    tail="hypo", tail_y0=0.45, tail_main=0.14, tail_minor=0.04,
    # Sansom et al. 2010: the old lateral fin folds are taphonomic body-wall folds; dorsal and anal
    # fins in the rear third (as in Euphanerops); 10+ branchial openings; subterminal round mouth.
    median=[(0.14, 0.38, 0.06, 1, 0.45), (0.22, 0.40, 0.04, -1, 0.4)],
    gills=(-0.60, -0.36, 11, -0.15, 0.010),
    eye_y=-0.70, eye_a=0.25, eye_r=0.033, mouth=(-0.80, -0.76, -0.45),
    back=(0.30, 0.24, 0.15), flank=(0.52, 0.40, 0.25), belly=(0.80, 0.72, 0.55), blotch=(0.22, 0.16, 0.10),
    blotch_amount=0.35, fin=(0.50, 0.40, 0.27), fin_edge=(0.72, 0.62, 0.45), ray=(0.34, 0.26, 0.17),
)

if __name__ == "__main__":
    nh.run(lambda: sf.build(SPEC), SPEC.name, **sf.PREVIEW)
