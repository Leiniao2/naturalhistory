"""
Procedural Kairuku waitaki (Kokoamu Greensand, Waihao River, South Canterbury, New Zealand,
late Oligocene, ~27-26 Ma) for map colonies.

A slender, elegantly proportioned giant penguin, about 1.3 m tall standing (up to 1.5 m
stretched out swimming) and some 60 kg, with a longer, more slender bill and a narrower
body than most other giant fossil penguins ("spear-billed" in life reconstructions). Its
long flippers suggest an agile, efficient swimmer rather than a brute-force diver. Plumage
unknown.
Built with the upright-penguin loft in anthropornis_nordenskjoeldi.py.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/kairuku_waitaki.py -- [--render out.png]

Output: Assets/Resources/Models/Species/KairukuWaitaki.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anthropornis_nordenskjoeldi as ap  # noqa: E402

SPEC = ap.Upright(
    name="KairukuWaitaki",
    height=1.30, girth=0.88, belly=0.86, neck=1.05, head=0.92, bill=0.21, bill_depth=0.60,
    flipper=0.36, elbow=6.0,
    back=(0.11, 0.11, 0.13), white=(0.93, 0.92, 0.88), bill_col=(0.18, 0.15, 0.13),
    foot_col=(0.30, 0.26, 0.23), swim=True,
)

if __name__ == "__main__":
    ap.main(SPEC)
