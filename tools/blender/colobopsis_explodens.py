"""
Procedural yellow goo exploding ant minor worker (Colobopsis explodens) walking, for map
colonies.

A small Bornean formicine carpenter ant (Camponotini, minor worker about 0.6 cm): a
glossy reddish-brown, rather rectangular head with moderate eyes and short toothed
mandibles; 12-segmented elbowed antennae without a club; an evenly convex reddish-brown
mesosoma with only a faint metanotal groove and no spines; a one-segmented waist (an
upright formicine petiole scale); and a swollen, glossy, dark brown gaster (ZooKeys 751
Fig. 5 / Commons "Colobopsis explodens minor worker": the yellow goo is only seen when it
bursts; the old amber-yellow gaster was wrong, fixed 2026-12-17) with narrow tergite margins and no sting (formicines have an acidopore). Six
reddish-brown legs, knees above the body line. Built with tools/blender/nh_ant.py.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/colobopsis_explodens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ColobopsisExplodens.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ant  # noqa: E402

HEAD = (0.42, 0.15, 0.06)
BODY = (0.48, 0.19, 0.07)
LEG = (0.50, 0.24, 0.10)
GOO = (0.30, 0.15, 0.08)        # dark brown gaster (photos)
GOO_TIP = (0.24, 0.12, 0.06)
BAND = (0.18, 0.09, 0.05)

PARAMS = dict(
    head_w=0.115, head_l=0.130, head_h=0.082, head_heart=0.10,
    eye_r=0.026, eye_y=-0.05, mandible=0.95, mandible_teeth=5,
    scape=0.21, funiculus=0.28, fun_segs=11, club_segs=0, ant_r=0.010,
    meso_len=0.36, meso_h=0.135, meso_w=0.92, groove=0.10,
    meso_profile=((0.0, 0.50), (0.12, 0.92), (0.30, 1.00), (0.50, 0.94), (0.64, 0.84),
                  (0.78, 0.78), (0.90, 0.68), (1.0, 0.42)),
    waist="scale", pet_h=0.052, pet_w=0.036,
    gaster_l=0.27, gaster_w=0.175, gaster_h=0.150, gaster_tilt=5.0, gaster_bands=4,
    sting=False,
    legs=1.10, knee_rise=0.10, leg_r=0.012,
    head_col=HEAD, meso_col=BODY, waist_col=BODY, gaster_col=GOO, gaster_tip=GOO_TIP,
    tip_start=0.55, band_col=BAND,
    leg_col=LEG, antenna_col=LEG, mandible_col=(0.30, 0.10, 0.04),
    gloss=0.60,
)

def plug(ant):
    """The major's head front is cut off flat into a round, dark, rough disc (phragmosis:
    it plugs the nest entrance with it)."""
    import nh_model as nh
    from mathutils import Vector
    p = ant.p
    c0 = ant.head_point((0.0, -p["head_l"] * 0.78, p["head_h"] * 0.05))
    c1 = ant.head_point((0.0, -p["head_l"] * 0.98, p["head_h"] * 0.05))
    disc = nh.tube([c0, c1], [p["head_w"] * 0.82, p["head_w"] * 0.80], sides=20)
    for v in disc.verts:  # the disc is a little taller than wide, like the real plug
        v.co.z = c0.z + (v.co.z - c0.z) * 0.85
    ant.mb.add(disc, nh_ant.shade((0.16, 0.07, 0.035), 0.2))


if __name__ == "__main__":
    if "--major" in sys.argv:  # caste form: the phragmotic major, about 1.3x the minor
        nh_ant.run(dict(PARAMS, head_w=0.150, head_l=0.165, head_h=0.115, head_heart=0.0, eye_y=0.05,
                        mandible=0.55, scape=0.17, funiculus=0.24, scale=1.3),
                   "ColobopsisExplodensMajor", extra=plug)
    elif "--queen" in sys.argv:  # caste form (species.json forms): queen about 8 mm beside a 4.5 mm minor worker
        nh_ant.run(nh_ant.queen(PARAMS, 1.7), "ColobopsisExplodensQueen")
    else:
        nh_ant.run(PARAMS, "ColobopsisExplodens")
