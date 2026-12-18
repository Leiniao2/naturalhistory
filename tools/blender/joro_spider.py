"""
Procedural Joro spider (Trichonephila clavata) for map colonies: the spider itself, standing
on its long legs (it used to be drawn hanging on its golden orb web).

A female: long yellow abdomen with blue-black cross bands, a red patch under the rear by
the spinnerets, a small dark cephalothorax, and eight long legs banded yellow and
blue-black. Built with nh_orbweaver.py. Faces -Y, pivot on the ground (Ground style).

Usage:
  blender --background --python tools/blender/joro_spider.py -- [--render out.png]

Output: Assets/Resources/Models/Species/JoroSpider.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_orbweaver  # noqa: E402

YELLOW = (0.98, 0.80, 0.12)
BLUE_BLACK = (0.06, 0.08, 0.16)
RED = (0.85, 0.12, 0.08)

# Proportions from side and dorsal photos (Commons, see tools/dossiers/animals/joro_spider.md):
# the abdomen is a fat cylinder about 2.2x as long as wide and 3x as long as deep, the
# carapace is covered in silvery-grey hair, the yellow abdomen has 4 clear blue-black cross
# bands, and the red patch sits low on the rear flanks.
PARAMS = dict(
    ceph_col=(0.14, 0.14, 0.16), ceph_top=(0.62, 0.62, 0.60),
    abd=(0.135, 0.30, 0.10), abd_lift=0.035, abd_res=(20, 40),
    abd_col=YELLOW, abd_dark=BLUE_BLACK, abd_stripes=3.5, abd_dark_frac=0.42,
    abd_mid=None, abd_tip=RED, abd_tip_from=0.35, abd_tip_nz=0.05,
    leg_light=YELLOW, leg_dark=BLUE_BLACK, leg_light_frac=0.40, leg_sides=8,
)

# The male (species.json forms "male"): body 0.7-1 cm against the female's 2-2.5 cm, slender,
# orange-brown with a darker carapace, a small cylindrical abdomen and long, plain brown legs
# that are relatively longer than the female's; often sits at the edge of her web.
MALE = dict(
    ceph=(0.085, 0.10, 0.055), abd=(0.075, 0.20, 0.065), abd_lift=0.02, abd_res=(16, 20),
    ceph_col=(0.40, 0.22, 0.10), ceph_top=None,
    abd_col=(0.70, 0.42, 0.18), abd_dark=(0.48, 0.26, 0.10), abd_stripes=0.0, abd_mid=None, abd_tip=None,
    leg_light=(0.62, 0.38, 0.16), leg_dark=(0.36, 0.20, 0.09), leg_light_frac=0.5, leg_sides=8,
    scale=0.38,
)

if __name__ == "__main__":
    if "--male" in sys.argv:
        nh_orbweaver.run(MALE, "JoroSpiderMale")
    else:
        nh_orbweaver.run(PARAMS, "JoroSpider")
