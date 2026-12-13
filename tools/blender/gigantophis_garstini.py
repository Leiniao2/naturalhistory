"""
Procedural Gigantophis garstini (late Eocene, ~40-34 Ma, Fayum, Egypt) for map
colonies. Built with nh_pal_snake.py.

A madtsoiid, member of an ancient extinct family of constricting snakes unrelated
to boas and pythons, now estimated at about 7 m long and long thought the largest snake
until Titanoboa was found. Known from vertebrae found near Egypt's Fayum lakes
in rocks laid down by rivers and coastal swamps. Pattern: dark brown with
narrow pale bands (colour unknown).
Dossier: tools/dossiers/animals/gigantophis_garstini.md.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/gigantophis_garstini.py -- [--render out.png]

Output: Assets/Resources/Models/Species/GigantophisGarstini.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_snake as sn  # noqa: E402

SPEC = sn.Spec(
    name="GigantophisGarstini",
    # madtsoiid: small, narrow head barely distinct from the neck (Wonambi, Vasuki restorations;
    # Wonambi skull ~0.03 of length), heavy body (wide vertebrae), short tail
    length=2.4, girth=0.07, head_len=0.085, head_w=0.042, neck=0.55, tail=0.12, voxel=0.011,
    base=(0.62, 0.52, 0.36), saddle=(0.24, 0.17, 0.11), belly=(0.82, 0.76, 0.62),
    saddles=26, saddle_w=0.72, side_spots=0.0, head_col=(0.24, 0.17, 0.11),
    blotch=0.78,  # dorsal saddles fading on the flanks, pale belly
)

if __name__ == "__main__":
    sn.main(SPEC, ground=(0.55, 0.50, 0.36))
