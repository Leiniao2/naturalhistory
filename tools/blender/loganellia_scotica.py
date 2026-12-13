"""
Procedural Loganellia scotica (early-mid Silurian thelodont, a jawless fish about 12 cm long
known from complete specimens from Lesmahagow, Scotland) for map colonies.

A broad, flattened head and forebody with wide paired pectoral flaps; the body tapers
to a deeply forked, hypocercal tail; a single dorsal and an anal fin. The whole body is
covered in tiny, tooth-like scales (shagreen), a slit-like row of gill openings
underneath and a wide terminal mouth. Dark brownish-grey above, paler below.
Built with nh_sil_fish.py. Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/loganellia_scotica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LoganelliaScotica.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sil_fish as sf  # noqa: E402

SPEC = sf.Spec(
    name="LoganelliaScotica",
    # dorsoventrally flattened head/trunk, widest at the pectoral flaps (~0.30 L across with
    # the flaps, Märss & Ritchie 1998 restoration, NMS model), then a narrow tapering tail
    rows=[(-0.80, 0.03, 0.012, 0.012, 0.0), (-0.75, 0.13, 0.040, 0.030, 0.0), (-0.62, 0.20, 0.060, 0.040, 0.0),
          (-0.45, 0.22, 0.075, 0.048, 0.0), (-0.25, 0.16, 0.085, 0.058, 0.0), (0.05, 0.085, 0.080, 0.060, -0.01),
          (0.35, 0.048, 0.055, 0.045, -0.03), (0.60, 0.022, 0.030, 0.028, -0.06), (0.80, 0.004, 0.006, 0.006, -0.10)],
    power=2.2, skin="shagreen", head_back=-0.50,
    tail="fork", tail_y0=0.48, tail_main=0.20, tail_minor=0.0,
    median=[(0.05, 0.25, 0.09, 1, 0.8), (0.18, 0.34, 0.06, -1, 0.8)],
    paired=[(-0.50, -0.18, -0.15, 0.20, 1.0, 0.10, 0.75)],
    gills=(-0.50, -0.34, 7, -0.6, 0.012),
    eye_y=-0.66, eye_a=0.35, eye_r=0.026, mouth=(-0.80, -0.70, 0.2),
    back=(0.36, 0.30, 0.24), flank=(0.56, 0.48, 0.40), belly=(0.78, 0.74, 0.66), blotch=(0.18, 0.17, 0.15),
    fin=(0.36, 0.33, 0.30), fin_edge=(0.60, 0.56, 0.50), ray=(0.20, 0.18, 0.16),
)

if __name__ == "__main__":
    nh.run(lambda: sf.build(SPEC), SPEC.name, **sf.PREVIEW)
