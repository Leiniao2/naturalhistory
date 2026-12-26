"""
Procedural fungus-farming ant worker (Cyphomyrmex rimosus) for map colonies.

One of the smallest and least conspicuous of the fungus-growing ants, barely 2 mm
long: a smooth, shiny amber-brown ant with no spines on its rounded mesosoma (unlike
its spiny leafcutter cousins), a small plain head and a small oval gaster. A lower
attine: it scavenges dead insects, insect droppings and other scraps of organic
matter to manure a small fungus garden in an underground cavity, rather than
cutting fresh leaves, and will feign death and lie motionless when disturbed.
Built with tools/blender/nh_ant.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/cyphomyrmex_rimosus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/FungusGardenAnt.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ant  # noqa: E402

AMBER = (0.46, 0.28, 0.10)
AMBER_DARK = (0.36, 0.20, 0.07)
LEG = (0.50, 0.33, 0.14)

PARAMS = dict(
    base=0.105,
    head_w=0.105, head_l=0.095, head_h=0.075, head_pitch=6.0, head_z=0.078, neck=0.86,
    head_heart=0.0, head_lobes=0.0, occipital_spines=0.0,
    eye_r=0.016, eye_y=-0.18, mandible=0.85, mandible_teeth=3,
    scape=0.18, funiculus=0.22, fun_segs=10, club_segs=2, ant_r=0.008,
    meso_len=0.30, meso_h=0.105, meso_w=0.95, groove=0.12,
    meso_profile=((0.0, 0.55), (0.14, 0.95), (0.30, 1.00), (0.50, 0.90), (0.66, 0.82),
                  (0.80, 0.74), (1.0, 0.45)),
    spines=(),
    waist="two", pet_h=0.038, pet_w=0.024, post_w=0.036,
    gaster_l=0.105, gaster_w=0.088, gaster_h=0.078, gaster_bands=0,
    sting=True,
    legs=1.05, knee_rise=0.09, leg_r=0.0095,
    head_col=AMBER, meso_col=AMBER, waist_col=AMBER, gaster_col=AMBER_DARK,
    leg_col=LEG, antenna_col=LEG, mandible_col=(0.30, 0.17, 0.07),
    gloss=0.55,
)


if __name__ == "__main__":
    nh_ant.run(PARAMS, "FungusGardenAnt", roughness=0.35)
