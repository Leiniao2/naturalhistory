"""
Procedural Lithomantis carbonarius (Late Carboniferous coal measures of Ayrshire, Scotland; a
palaeodictyopteran insect, the "stone mantis") for map colonies (Swarm style).

A beaked insect with two pairs of long, broad wings held flat out: a see-through, dusky brown
smoky membrane crossed by paler bands, with a dense, irregular archaic vein net (many
forking long veins, uneven crossveins, small cells), a pair of large, rounded prothoracic winglets in front of them, a slim ringed
body with a short sucking beak and two long cerci. Built with nh_car_palaeodicty.
Faces -Y, pivot at the body centre (flier).

Output: Assets/Resources/Models/Species/Lithomantis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_palaeodicty as pd  # noqa: E402

SPEC = pd.Spec(
    name="Lithomantis",
    span=1.0, chord=0.24, hind_chord=0.28, body_len=0.62, body_r=0.042, winglet=0.20, cerci=0.55,
    body=(0.16, 0.11, 0.07), body_mark=(0.42, 0.30, 0.16),
    wing=(0.36, 0.28, 0.20), wing_root=(0.20, 0.13, 0.08), mark=(0.80, 0.76, 0.64),
    pattern="bands", bands=(0.42, 0.72), vein=(0.11, 0.08, 0.05),
    clear=True,
    venation=dict(preset="net", n_long=10, forks=0.8, cross=0.028, open_cells=2.6, depth=2),
)

if __name__ == "__main__":
    pd.run(SPEC)
