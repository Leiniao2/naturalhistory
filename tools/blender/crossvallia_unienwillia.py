"""
Procedural Crossvallia unienwillia (Cross Valley Formation, Seymour Island, Antarctica,
late Paleocene, ~56-60 Ma) for map colonies.

A mid-sized early giant penguin, about 1.4 m tall, known from leg bones showing unusually
large, strong feet set further back than in later penguins (closer to the proportions of a
diving loon than a modern, upright-waddling penguin), suggesting it still swam with more
effort from its feet, not just its flippers. One of the oldest known penguins from
Antarctica itself, showing penguins had already reached the far south within a few million
years of the end-Cretaceous extinction. Plumage unknown.
Built with the upright-penguin loft in anthropornis_nordenskjoeldi.py.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/crossvallia_unienwillia.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CrossvalliaUnienwillia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anthropornis_nordenskjoeldi as ap  # noqa: E402

SPEC = ap.Upright(
    name="CrossvalliaUnienwillia",
    height=1.40, girth=1.02, belly=1.00, neck=1.08, head=1.0, bill=0.16, bill_depth=0.74,
    flipper=0.31, elbow=6.0,
    back=(0.10, 0.10, 0.12), white=(0.92, 0.91, 0.87), bill_col=(0.16, 0.14, 0.13),
    foot_col=(0.32, 0.27, 0.24), swim=True,
)

if __name__ == "__main__":
    ap.main(SPEC)
