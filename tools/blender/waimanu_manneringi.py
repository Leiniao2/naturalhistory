"""
Procedural Waimanu manneringi (Waipara Greensand, New Zealand, early Paleocene, ~60-62 Ma)
for map colonies.

The oldest known penguin, living only a few million years after the end-Cretaceous
extinction: already flightless and wing-propelled, roughly the size of a living emperor
penguin but more lightly built, with a longer neck and a slender, spear-like bill still
closer to a loon's or diving-bird's than a modern penguin's stout one. Plumage unknown:
shown with simple dark-over-light countershading like living penguins.
Built with the upright-penguin loft in anthropornis_nordenskjoeldi.py.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/waimanu_manneringi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/WaimanuManneringi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anthropornis_nordenskjoeldi as ap  # noqa: E402

SPEC = ap.Upright(
    name="WaimanuManneringi",
    height=1.00, girth=0.82, belly=0.90, neck=1.15, head=0.95, bill=0.165, bill_depth=0.68,
    flipper=0.30, elbow=5.0,
    back=(0.15, 0.13, 0.10), white=(0.88, 0.85, 0.78), bill_col=(0.17, 0.14, 0.11),
    foot_col=(0.30, 0.25, 0.20), swim=True,
)

if __name__ == "__main__":
    ap.main(SPEC)
