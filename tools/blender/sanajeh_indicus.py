"""
Procedural Sanajeh indicus (Late Cretaceous snake, Lameta Formation, Gujarat, India) for
map colonies. Built on nh_pal_snake.py.

A stout, 3.5-metre primitive snake (related to the madtsoiids) with a broad,
blunt, relatively rigid head - it could not gape as wide as modern snakes - and a thick
body tapering to a short tail. It was found coiled around a sauropod egg beside a
hatchling. Pattern: dark olive-brown with rusty saddles, darker flank spots and a cream
belly (colours conjectural).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/sanajeh_indicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Sanajeh.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_snake as sn  # noqa: E402

SPEC = sn.Spec(
    # body ~0.15 m across on 3.5 m (about 2/3 the 15 cm sauropod eggs it coiled round, Wilson
    # et al. 2010 / ROM life sculpture); head distinct, longer than wide, broader than the neck
    name="Sanajeh",
    length=2.4, girth=0.052, head_len=0.12, head_w=0.058, neck=0.68, tail=0.14,
    base=(0.58, 0.50, 0.38), saddle=(0.24, 0.17, 0.11), belly=(0.86, 0.80, 0.64),
    saddles=18, saddle_w=0.36, side_spots=0.45, blotch=0.42, head_col=(0.40, 0.33, 0.24),
    voxel=0.011, max_tris=12000,
)

if __name__ == "__main__":
    sn.main(SPEC, ground=(0.62, 0.52, 0.36))
