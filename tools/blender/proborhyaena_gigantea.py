"""
Procedural Proborhyaena gigantea (Late Oligocene, Deseadan, Bolivia and Uruguay)
for map colonies: the largest sparassodont known, a bear-sized meat-eating
marsupial relative, about 2 m long.
A heavy, deep-chested predator with massive jaws (bone-cracking cheek teeth and
long canines), a broad bear-like head on a thick neck, stocky plantigrade legs
and a short, thick tail. Dark grizzled brown coat.

Rebuilt (model-iterate, 2026-12-28) with borhyaena_tuberata.build_sparassodont instead of
nh_neo_quad (tube snout, bead eyes, sausage trunk): only the skull and jaws are known (Wikipedia
skull reconstruction after Ameghino 1897 / Babot et al. 2002: a long, very deep and broad skull with
huge canines and a deep mandible), so the body follows the bigger borhyaenoids (Arctodictis,
Borhyaena) scaled up: a deep, heavy trunk on stout plantigrade legs, a thick neck, a big broad head
with a deep muzzle, small eyes, short rounded ears and a short thick tail. Soft parts and colour are
inferred (Tasmanian devil). Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/proborhyaena_gigantea.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ProborhyaenaGigantea.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import borhyaena_tuberata as bt  # noqa: E402

SPEC = dict(bt.SPEC,
    name="ProborhyaenaGigantea",
    body=[
        (-0.47, 0.41, 0.08, 0.08, 0.08),
        (-0.41, 0.40, 0.15, 0.15, 0.17),
        (-0.30, 0.395, 0.185, 0.17, 0.205),     # deep, heavy chest
        (-0.12, 0.395, 0.19, 0.16, 0.20),
        (0.06, 0.40, 0.175, 0.15, 0.17),
        (0.20, 0.405, 0.17, 0.14, 0.155),
        (0.30, 0.40, 0.15, 0.12, 0.135),        # croup
        (0.37, 0.39, 0.09, 0.075, 0.09),
        (0.395, 0.39, 0.03, 0.03, 0.03),
    ],
    shoulder=(0.13, -0.35, 0.40), elbow=(0.135, -0.29, 0.24), wrist_z=0.06,
    hip=(0.125, 0.24, 0.41), knee=(0.14, 0.17, 0.24), hock=(0.13, 0.31, 0.09),
    fore_r=(0.095, 0.08, 0.066, 0.05), hind_r=(0.115, 0.088, 0.06, 0.045), paw=0.068, stride=0.07,
    neck=[(-0.40, 0.45), (-0.47, 0.47), (-0.53, 0.475)], neck_r=[0.15, 0.125, 0.10],
    head_o=(-0.585, 0.485), head=0.58, muzzle=0.08, ear=1.0, crest=1.3,
    tail=[(0, 0.37, 0.42), (0, 0.45, 0.37), (0.01, 0.52, 0.30), (0.02, 0.56, 0.23)],  # hangs in a smooth arc
    tail_r=[0.06, 0.048, 0.035, 0.024],
    coat=(0.34, 0.27, 0.20), dark=(0.20, 0.16, 0.11), pale=(0.50, 0.43, 0.33),
    max_tris=11000,
)

if __name__ == "__main__":
    nh.run(lambda: bt.build_sparassodont(SPEC), SPEC["name"], ground=(0.55, 0.52, 0.40))
