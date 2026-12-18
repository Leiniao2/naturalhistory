"""
Procedural Nasutitermes triodiae (cathedral termite, northern Australia) for map colonies:
the termite itself rather than its mound (the old mound model is cathedral_termites.py).

A nasute soldier, the caste the genus is named for: a pale, soft, cockroach-like body
broadly joined to a banded abdomen, and a round orange-brown head drawn out in front into
a long dark pointed snout (the nasus) that squirts sticky defensive glue; its mandibles
are reduced to tiny stubs, and like all termites it has no eyes to speak of. Built with
nh_ant.py (termites are not ants, but share the worker layout). Faces -Y, pivot on the
ground.

Usage:
  blender --background --python tools/blender/cathedral_termite.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CathedralTermite.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_ant  # noqa: E402
import nh_model as nh  # noqa: E402

HEAD = (0.30, 0.14, 0.06)
NASUS = (0.20, 0.09, 0.04)
BODY = (0.86, 0.60, 0.28)
BAND = (0.66, 0.40, 0.16)
LEG = (0.90, 0.74, 0.46)

PARAMS = dict(
    head_w=0.120, head_l=0.120, head_h=0.090, head_heart=0.0, head_pitch=-4.0,
    eye_r=0.005, eye_y=-0.10,
    mandible=0.30, mandible_teeth=0,
    scape=0.05, funiculus=0.26, fun_segs=12, club_segs=0, ant_r=0.009,
    scape_dir=(0.6, -0.7, 0.35), fun_dir=(0.45, -0.85, 0.05), fun_dir2=(0.55, -0.75, -0.25),
    base=0.085, knee_rise=0.06,
    meso_len=0.19, meso_h=0.095, meso_w=1.85, groove=0.04, legs=0.72,
    meso_profile=((0.0, 0.70), (0.15, 0.95), (0.33, 0.80), (0.5, 0.90), (0.66, 0.80), (0.82, 0.92), (1.0, 0.70)),
    waist="hidden",
    gaster_l=0.27, gaster_w=0.15, gaster_h=0.095, gaster_tilt=2.0, gaster_bands=7,
    sting=False,
    head_col=HEAD, meso_col=BODY, waist_col=BODY, gaster_col=BODY, band_col=BAND,
    leg_col=LEG, antenna_col=(0.72, 0.52, 0.30), mandible_col=NASUS,
    gloss=0.35,
)


def nasus(ant):
    """The soldier's snout: a tapering cone from the front of the head, tilted a little up."""
    l, h = ant.p["head_l"], ant.p["head_h"]
    # photos (CSIRO 2043, Commons 8371245976): the head is a pear, its round capsule drawn
    # smoothly into a cone that reaches about 0.65 head widths beyond the capsule
    pts = [ant.head_point(q) for q in ((0.0, -l * 0.30, h * 0.10),
                                       (0.0, -l * 0.95, h * 0.22),
                                       (0.0, -l * 1.45, h * 0.34),
                                       (0.0, -l * 1.90, h * 0.44),
                                       (0.0, -l * 2.30, h * 0.50))]
    ant.mb.add(nh.tube(pts, [0.072, 0.050, 0.028, 0.013, 0.003], sides=12), nh_ant.shade(NASUS, 0.5))


# Caste forms (species.json forms), at true size beside the 5 mm soldier:
# the worker (the majority in the field: soft, pale, round head with chewing mandibles, no nasus),
# and the physogastric queen (an ex-alate: small brown head and thorax with wing stubs, the
# abdomen swollen into a pale sausage several times the body length, crossed by the brown
# tergite plates left far apart; about 2-2.5 cm in Nasutitermes).
WORKER = dict(PARAMS, head_w=0.105, head_l=0.105, head_h=0.085, head_pitch=10.0,
              mandible=0.75, mandible_teeth=3, head_col=(0.86, 0.70, 0.44), mandible_col=(0.45, 0.25, 0.10),
              meso_col=(0.92, 0.84, 0.66), waist_col=(0.92, 0.84, 0.66), gaster_col=(0.90, 0.80, 0.62),
              band_col=(0.78, 0.64, 0.44), leg_col=(0.92, 0.84, 0.66), antenna_col=(0.85, 0.72, 0.50),
              gaster_l=0.25, gaster_w=0.15, gaster_h=0.10)
QUEEN = dict(PARAMS, head_w=0.105, head_l=0.100, head_h=0.075, eye_r=0.025, eye_y=-0.05,
             mandible=0.6, mandible_teeth=2, head_col=(0.30, 0.18, 0.09), mandible_col=(0.25, 0.12, 0.05),
             meso_col=(0.36, 0.22, 0.11), waist_col=(0.80, 0.72, 0.58), leg_col=(0.62, 0.46, 0.26),
             antenna_col=(0.50, 0.34, 0.18),
             gaster_l=1.05, gaster_w=0.33, gaster_h=0.27, gaster_tilt=0.0, gaster_bands=11,
             gaster_col=(0.93, 0.88, 0.76), band_col=(0.55, 0.36, 0.18), scale=1.6)


if __name__ == "__main__":
    if "--worker" in sys.argv:
        nh_ant.run(WORKER, "CathedralTermiteWorker")
    elif "--queen" in sys.argv:
        nh_ant.run(QUEEN, "CathedralTermiteQueen")
    else:
        nh_ant.run(PARAMS, "CathedralTermite", extra=nasus)
