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

PARAMS = dict(
    ceph_col=(0.14, 0.14, 0.16),
    abd_col=YELLOW, abd_dark=BLUE_BLACK, abd_stripes=3.0, abd_mid=BLUE_BLACK, abd_tip=RED,
    leg_light=YELLOW, leg_dark=BLUE_BLACK, leg_light_frac=0.45,
)

if __name__ == "__main__":
    nh_orbweaver.run(PARAMS, "JoroSpider")
