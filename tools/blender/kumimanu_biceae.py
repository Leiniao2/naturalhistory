"""
Procedural Kumimanu biceae (New Zealand, late Paleocene, ~60-56 Ma) for map colonies.

One of the oldest and largest penguins: about 1.77 m tall and ~101 kg (Mayr et al. 2017),
already flightless and wing-propelled a few million years after the end-Cretaceous
extinction. Shown standing upright, heavier-bodied than Anthropornis (a fuller belly and
thicker neck), with a long, narrow bill (skull unknown: inferred from other early giant
penguins such as Waimanu and Icadyptes) and stiff aerofoil flippers with rounded tips.
Plumage: dark back and white front like living penguins (unknown).
Built with the upright-penguin loft in anthropornis_nordenskjoeldi.py.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/kumimanu_biceae.py -- [--render out.png]

Output: Assets/Resources/Models/Species/KumimanuBiceae.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anthropornis_nordenskjoeldi as ap  # noqa: E402

SPEC = ap.Upright(
    name="KumimanuBiceae",
    height=1.77, girth=1.14, belly=1.08, neck=1.12, head=1.05, bill=0.16, bill_depth=0.8,
    flipper=0.33, elbow=6.0,
    back=(0.11, 0.11, 0.13), white=(0.92, 0.91, 0.88), bill_col=(0.15, 0.13, 0.12),
    foot_col=(0.27, 0.23, 0.22), swim=True,
)

if __name__ == "__main__":
    ap.main(SPEC)
