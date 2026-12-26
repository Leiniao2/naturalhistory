"""
Procedural Palaeeudyptes klekowskii, the "colossus penguin" (La Meseta Formation, Seymour
Island, Antarctica, late Eocene, ~37-34 Ma) for map colonies.

The largest penguin known, up to 2 m long and some 115 kg, almost twice the height of its
smaller congener Palaeeudyptes antarcticus: a heavy-bodied giant with a long, powerful,
dagger-like bill and long, strong flippers built for deep, fast pursuit diving after fish
and squid. Known from an unusually complete skeleton, the most complete fossil penguin
found in Antarctica. Plumage unknown.
Built with the upright-penguin loft in anthropornis_nordenskjoeldi.py.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/palaeeudyptes_klekowskii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PalaeeudyptesKlekowskii.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anthropornis_nordenskjoeldi as ap  # noqa: E402

SPEC = ap.Upright(
    name="PalaeeudyptesKlekowskii",
    height=2.00, girth=1.18, belly=1.12, neck=1.10, head=1.0, bill=0.175, bill_depth=0.72,
    flipper=0.37, elbow=7.0,
    back=(0.08, 0.09, 0.12), white=(0.95, 0.94, 0.90), bill_col=(0.14, 0.12, 0.11),
    foot_col=(0.28, 0.24, 0.22), swim=True,
)

if __name__ == "__main__":
    ap.main(SPEC)
