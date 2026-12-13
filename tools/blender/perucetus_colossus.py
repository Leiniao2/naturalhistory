"""
Procedural Perucetus colossus (Peru, middle Eocene, ~39 Ma) for map colonies:
a gigantic basilosaurid whale about 17-20 m long, maybe the heaviest animal ever.

Its bones were hugely thickened and dense (pachyostosis), ballast for a slow life
in shallow coastal water. Shown after the Bianucci et al. 2023 skeletal and life
restorations: a small head (its skull is unknown, so the head is a guess from its
relatives and no teeth are shown), a narrow neck region, a deep, round trunk deepest about
40 % back (depth ~0.24 of length), small flippers, tiny hind legs and a long tapering tail
ending in a fluke. Grey-brown back, paler belly. Built with nh_pal_whale.py (smooth
profile, 40-sided body). Dossier: tools/dossiers/animals/perucetus_colossus.md.
Faces -Y, pivot at the body centre (swimmer).

Usage:
  blender --background --python tools/blender/perucetus_colossus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PerucetusColossus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_whale as w  # noqa: E402

SPEC = w.Spec(
    name="PerucetusColossus",
    length=2.2, flat=1.05, head_end=0.09, teeth=0, tooth_len=0.012,
    # small head, a narrow neck region, the trunk deepest ~40 % back (depth ~0.24 of length),
    # then a long, gradually tapering tail to a narrow stock (Iofrida 2023 skeletal; Bianucci 2023)
    profile=((0.0, 0.015), (0.03, 0.045), (0.07, 0.075), (0.10, 0.10), (0.16, 0.17), (0.28, 0.25), (0.40, 0.265),
             (0.55, 0.245), (0.70, 0.18), (0.82, 0.11), (0.92, 0.055), (1.0, 0.03)),
    flipper=(0.18, 0.2, 0.07), hind=(0.66, 0.05, 0.015), fluke=0.26, sag=0.02,
    back=(0.30, 0.28, 0.26), belly=(0.68, 0.64, 0.58), mid=(0.46, 0.43, 0.39), pattern=0.25, eye_r=0.013,
    voxel=0.009, max_tris=16000, sides=40, rings=90, smooth_profile=True,
)

if __name__ == "__main__":
    w.main(SPEC)
