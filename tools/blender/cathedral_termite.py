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

HEAD = (0.62, 0.34, 0.12)
NASUS = (0.36, 0.17, 0.06)
BODY = (0.90, 0.84, 0.70)
BAND = (0.74, 0.64, 0.48)
LEG = (0.88, 0.80, 0.64)

PARAMS = dict(
    head_w=0.120, head_l=0.120, head_h=0.090, head_heart=0.0, head_pitch=-4.0,
    eye_r=0.005, eye_y=-0.10,
    mandible=0.30, mandible_teeth=0,
    scape=0.05, funiculus=0.26, fun_segs=12, club_segs=0, ant_r=0.009,
    scape_dir=(0.6, -0.7, 0.35), fun_dir=(0.45, -0.85, 0.05), fun_dir2=(0.55, -0.75, -0.25),
    meso_len=0.28, meso_h=0.105, meso_w=1.3, groove=0.04, legs=0.85,
    meso_profile=((0.0, 0.60), (0.15, 0.95), (0.33, 0.80), (0.5, 0.90), (0.66, 0.80), (0.82, 0.92), (1.0, 0.70)),
    waist="hidden",
    gaster_l=0.27, gaster_w=0.14, gaster_h=0.095, gaster_tilt=2.0, gaster_bands=7,
    sting=False,
    head_col=HEAD, meso_col=BODY, waist_col=BODY, gaster_col=BODY, band_col=BAND,
    leg_col=LEG, antenna_col=(0.72, 0.52, 0.30), mandible_col=NASUS,
    gloss=0.35,
)


def nasus(ant):
    """The soldier's snout: a tapering cone from the front of the head, tilted a little up."""
    l, h = ant.p["head_l"], ant.p["head_h"]
    pts = [ant.head_point(q) for q in ((0.0, -l * 0.50, h * 0.30),
                                       (0.0, -l * 1.40, h * 0.38),
                                       (0.0, -l * 2.30, h * 0.50),
                                       (0.0, -l * 2.90, h * 0.58))]
    ant.mb.add(nh.tube(pts, [0.050, 0.030, 0.016, 0.004], sides=10), nh_ant.shade(NASUS, 0.5))


if __name__ == "__main__":
    nh_ant.run(PARAMS, "CathedralTermite", extra=nasus)
