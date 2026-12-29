"""
Procedural Dinofelis barlowi (Pliocene to Early Pleistocene, southern and eastern Africa) for map
colonies.

A "false sabre-tooth" (Metailurini): jaguar- to lion-sized (SH ~0.7-0.8 m, ~70-120 kg), robust,
with powerful forelimbs, a fairly level back only a little higher at the withers, a long tail, and
a jaguar-like head: a rounder, shorter-muzzled skull than the true sabre-tooths, with flattened,
moderately long upper canines that only just clear the chin. Coat unknown: restorations (e.g.
Turner & Antón; Bogdanov) give a spotted or blotched pattern on a tawny ground; that is used.

Built with nh_sabretooth.py and the finer head/face rework installed from homotherium_latidens.py
(almond eyes under the brow, whisker pads, nose leather, small rounded ears, finer head remesh),
with a shorter neck and muzzle. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dinofelis_barlowi.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/DinofelisBarlowi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_sabretooth as st  # noqa: E402
import homotherium_latidens as ho  # noqa: E402

SPEC = st.Spec(
    name="DinofelisBarlowi",
    withers=0.88, croup=0.80, length=1.10, girth=0.98,
    fore=1.10, hind=0.96, paw=1.0, neck=0.98, head=0.90, head_z=0.05, muzzle=-0.02,
    sabre=0.085, sabre_depth=0.03, sabre_flat=0.5,
    # a long, low-hanging tail with the tip lifted (jaguar/leopard-like)
    tail=((0, 0.0, 0.0), (0, 0.14, -0.06), (0.02, 0.28, -0.20), (0.05, 0.38, -0.38), (0.08, 0.42, -0.52),
          (0.11, 0.41, -0.60)),
    tail_r=(0.052, 0.044, 0.037, 0.033, 0.030, 0.028), max_tris=15000,
    coat=(0.66, 0.52, 0.34), coat_dark=(0.52, 0.39, 0.24), pale=(0.86, 0.79, 0.64),
    spots=1.0, spot=(0.17, 0.11, 0.06), tail_tip=0.5,
)
NECK_FWD = 0.05

if __name__ == "__main__":
    ho.install(NECK_FWD, dict(SABRE_RAISE=-0.02))
    st.main(SPEC, ground=(0.48, 0.47, 0.30))
