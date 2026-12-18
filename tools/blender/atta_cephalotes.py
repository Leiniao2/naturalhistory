"""
Procedural leafcutter ant worker (Atta cephalotes) for map colonies.

A rusty reddish-brown, matte media worker on long legs: a broad heart-shaped head
(deeply notched behind, with a pair of occipital spines on the back lobes), small
eyes and strong toothed mandibles; long 11-segmented elbowed antennae; a spiny
mesosoma with three pairs of spines (pronotal, mesonotal and propodeal); a
two-segmented waist; and a small gaster with no visible sting. The ant only (no
carried leaf fragment).
Built with tools/blender/nh_ant.py.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/atta_cephalotes.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LeafcutterAnt.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ant  # noqa: E402

RUST = (0.50, 0.20, 0.07)
RUST_DARK = (0.40, 0.15, 0.055)
LEG = (0.54, 0.24, 0.09)

PARAMS = dict(
    base=0.15,
    head_w=0.160, head_l=0.135, head_h=0.090, head_pitch=-10.0, head_z=0.105, neck=1.02,
    head_heart=1.5, head_lobes=0.9, occipital_spines=0.055,
    eye_r=0.020, eye_y=-0.30, mandible=1.30, mandible_teeth=6,
    scape=0.26, funiculus=0.34, fun_segs=10, club_segs=0, ant_r=0.010,
    meso_len=0.38, meso_h=0.120, meso_w=0.85, groove=0.30,
    spines=((0.18, 0.075, (0.85, -0.35, 0.45)),     # pronotal: out and forward
            (0.44, 0.060, (0.35, 0.05, 1.0)),       # mesonotal: up
            (0.86, 0.075, (0.30, 0.65, 0.75))),     # propodeal: up and back
    waist="two", pet_h=0.048, pet_w=0.030, post_w=0.050,
    gaster_l=0.145, gaster_w=0.112, gaster_h=0.095, gaster_bands=0,
    sting=False,
    legs=1.35, knee_rise=0.12, leg_r=0.012,
    head_col=RUST, meso_col=RUST, waist_col=RUST, gaster_col=RUST_DARK,
    leg_col=LEG, antenna_col=LEG, mandible_col=(0.30, 0.11, 0.04),
    gloss=0.22,
)


if __name__ == "__main__":
    if "--soldier" in sys.argv:  # caste form: the major (soldier), ~16 mm beside a 10 mm media,
        # a huge heart-shaped head as wide as the gaster with big occipital spines and mandibles
        nh_ant.run(dict(PARAMS, head_w=0.30, head_l=0.25, head_h=0.17, head_heart=1.8, head_lobes=1.1,
                        occipital_spines=0.08, eye_r=0.022, mandible=1.15, scape=0.30, funiculus=0.36,
                        scale=1.45), "LeafcutterAntSoldier", roughness=0.6)
    elif "--queen" in sys.argv:  # caste form (species.json forms): queen about 20-22 mm beside a 10 mm media worker
        nh_ant.run(nh_ant.queen(PARAMS, 2.0), "LeafcutterAntQueen", roughness=0.6)
    else:
        nh_ant.run(PARAMS, "LeafcutterAnt", roughness=0.6)
