"""
Procedural Neivamyrmex ectopus worker (a New World army ant known from Miocene
Dominican amber, about 20-16 million years ago, the first fossil army ant
described) walking, for map colonies.

An ecitonine army ant worker: a long, parallel-sided head with only tiny
vestigial eyes (army ants hunt blind, by scent), strong curved mandibles,
short elbowed antennae with 12 segments and no club; a slim mesosoma without
spines; a two-segmented waist (petiole and postpetiole); a smooth oval gaster
with a sting. Uniform glossy reddish-brown, darker on the head and mandibles.
Built with tools/blender/nh_ant.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/neivamyrmex_ectopus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/NeivamyrmexEctopus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ant  # noqa: E402

BODY = (0.40, 0.17, 0.07)
HEAD = (0.33, 0.14, 0.06)
LEG = (0.46, 0.22, 0.10)
GASTER = (0.42, 0.19, 0.08)

# Proportions from AntWeb N. nigrescens worker CASENT0102766 (profile + dorsal, scale bars)
# and Wilson 1985 (holotype HW 0.62, HL 0.72, SL 0.53 mm): head subrectangular, as deep as
# long, sides parallel, occiput concave; short triangular mandibles; flat-topped mesosoma
# about 1.6x head length; big rounded petiole and postpetiole nodes; small oval gaster.
PARAMS = dict(
    head_w=0.096, head_l=0.114, head_h=0.100, head_pitch=14.0, head_z=0.100, neck=0.92,
    head_heart=0.65, head_lobes=0.70,
    eye_r=0.0055, eye_y=-0.25,
    mandible=0.80, mandible_teeth=3,
    scape=0.135, funiculus=0.19, fun_segs=11, club_segs=0, ant_r=0.0115,
    scape_dir=(0.85, -0.45, 0.30),
    meso_len=0.34, meso_h=0.135, meso_w=0.78, groove=0.10,
    meso_profile=((0.0, 0.55), (0.12, 0.94), (0.30, 1.00), (0.55, 0.96), (0.70, 0.93),
                  (0.84, 0.90), (0.94, 0.78), (1.0, 0.45)),
    waist="two", pet_h=0.050, pet_w=0.038, post_w=0.048,
    gaster_l=0.096, gaster_w=0.098, gaster_h=0.080, gaster_tilt=12.0, gaster_bands=0,
    sting=True,
    legs=0.92, knee_rise=0.10, leg_r=0.0125,
    head_col=HEAD, meso_col=BODY, waist_col=BODY, gaster_col=GASTER,
    band_col=(0.30, 0.13, 0.06),
    leg_col=LEG, antenna_col=LEG, mandible_col=(0.26, 0.10, 0.04),
    gloss=0.5,
)

if __name__ == "__main__":
    nh_ant.run(PARAMS, "NeivamyrmexEctopus")
