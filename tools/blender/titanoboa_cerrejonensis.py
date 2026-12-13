"""
Procedural Titanoboa cerrejonensis (middle-late Paleocene, ~60-58 Ma, Cerrejon
Formation, Colombia) for map colonies. Built with nh_pal_snake.py.

The largest snake known, a boid related to boas and anacondas, about 13 m long and
about 1 tonne, with a body up to ~0.75 m thick (popular accounts say 1 m). It lived in hot tropical
swamp-forest rivers and probably ate fish such as giant lungfish, and crocodile
relatives. Pattern: olive with dark boa-like saddles and side blotches and a pale
belly (colour unknown).
Dossier: tools/dossiers/animals/titanoboa_cerrejonensis.md.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/titanoboa_cerrejonensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TitanoboaCerrejonensis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_pal_snake as sn  # noqa: E402

SPEC = sn.Spec(
    name="TitanoboaCerrejonensis",
    # skull 40 cm on a 12.8 m snake (0.031 of length; Head et al. 2009/2013), head narrower than the
    # mid-body (~0.55, as in anacondas); body ~0.75 m thick (mass 730-1135 kg implies 0.5-0.6 m,
    # the popular figure is ~1 m), i.e. diameter ~0.058 of length
    length=2.4, girth=0.07, head_len=0.09, head_w=0.045, neck=0.55, tail=0.13,
    base=(0.36, 0.36, 0.20), saddle=(0.13, 0.12, 0.08), belly=(0.78, 0.74, 0.55),
    saddles=26, saddle_w=0.46, voxel=0.011, side_spots=0.7, head_col=(0.26, 0.25, 0.15),
    blotch=0.78,  # dorsal saddles fading on the flanks (not full rings from above)
)

if __name__ == "__main__":
    sn.main(SPEC)
