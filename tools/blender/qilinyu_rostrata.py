"""
Procedural Qilinyu rostrata (late Silurian placoderm about 20 cm long from the Kuanti
Formation of Qujing, Yunnan, China, about 423 million years old) for map colonies.

Like its neighbour Entelognathus it combined a box-like placoderm head and trunk shield
with bony-fish-like marginal jaw bones, but its snout was drawn out into a short,
pointed rostrum overhanging the mouth (rostrata = "beaked"). Small high eyes, a flat
underside, pectoral fins, a dorsal fin behind the armour, a scaled body and a
heterocercal tail. Warm tan with dark sutures.
Built with nh_sil_fish.py. Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/qilinyu_rostrata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/QilinyuRostrata.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sil_fish as sf  # noqa: E402

SPEC = sf.Spec(
    name="QilinyuRostrata",
    # narrow, low head tapering into the rostrum, rising to a deep trunk shield with a high
    # median dorsal (Zhu et al. 2016 lateral + dorsal armour diagrams); tapering scaled body
    rows=[(-0.72, 0.02, 0.02, 0.015, -0.03), (-0.66, 0.08, 0.045, 0.040, -0.025), (-0.54, 0.13, 0.085, 0.070, -0.015),
          (-0.36, 0.18, 0.140, 0.095, -0.005), (-0.16, 0.19, 0.190, 0.115, 0.005), (0.05, 0.12, 0.150, 0.100, 0.02),
          (0.30, 0.065, 0.095, 0.068, 0.045), (0.55, 0.03, 0.038, 0.030, 0.10), (0.80, 0.004, 0.006, 0.005, 0.20)],
    power=2.4, skin="scales", stations=32, around=18,
    armour_res=2.0, suture_width=0.012,
    armour=(-0.10, [(-0.68, 0.0), (-0.60, 0.35), (-0.50, 0.0), (-0.44, 0.40), (-0.34, 0.0), (-0.58, 1.0),
                    (-0.44, 1.1), (-0.26, 0.45), (-0.20, 0.0), (-0.26, 1.2), (-0.54, 2.2), (-0.26, 2.5)]),
    rostrum=0.09,
    tail="hetero", tail_y0=0.32, tail_main=0.12, tail_minor=0.03,
    spines=[(-0.20, -0.55, (0.05, 0.09, -0.012), 0.011)],   # spinal plates at the trunk-shield corners
    median=[(-0.02, 0.14, 0.085, 1, 0.8), (0.26, 0.38, 0.06, -1, 0.7)],
    paired=[(-0.28, -0.16, -0.6, 0.15, 1.0, 0.3, 0.8), (0.12, 0.20, -1.2, 0.06, 0.6, 0.6, 0.9)],
    eye_y=-0.56, eye_a=0.8, eye_r=0.024, eye_look=(0.7, -0.3, 0.6), mouth=(-0.70, -0.52, 0.4),
    back=(0.38, 0.30, 0.20), flank=(0.60, 0.50, 0.36), belly=(0.84, 0.78, 0.64), blotch=(0.26, 0.20, 0.13),
    bone=(0.66, 0.56, 0.40), suture=(0.22, 0.15, 0.09), blotch_amount=0.15,
)

LENGTH_M = 0.20   # sizeCm 20


def build():
    obj = sf.build(SPEC)
    vs = obj.data.vertices
    ys = [v.co.y for v in vs]
    k = LENGTH_M / (max(ys) - min(ys))
    for v in vs:
        v.co *= k
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, **sf.PREVIEW)
