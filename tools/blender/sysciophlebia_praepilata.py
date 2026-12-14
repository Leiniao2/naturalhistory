"""
Procedural Sysciophlebia praepilata (latest Carboniferous spiloblattinid roachoid,
Commentry, France) for map colonies.

A small, neat roachoid (nh_roachoid.py) with the bold colour-patterned
forewings of its family, the Spiloblattinidae: each tegmen is pale cream with
separate dark chocolate maculae (spots and short dashes) along the vein branches,
a row of separate maculae along the costal border and a dark band either side of
the claval furrow (S. praepilata: forewing 3 cm, costal colouring in separate
maculae; Schneider 1982, cited in Insects 13:828, 2022); the exact layout is a
plausible stand-in. Narrow, elongate-oval tegmina (about 3.3 times as long as
wide), closed over the abdomen as a low roof, with a rounded apex, a combed subcosta and radius, a forked media and cubitus and the
arched claval furrow. The pronotum is a broad, rounded shield, dark
chocolate with a wide cream rim. Dark body, banded legs, long antennae and
short cerci.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/sysciophlebia_praepilata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Sysciophlebia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_roachoid as rc  # noqa: E402
from nh_roachoid import Vein  # noqa: E402

DARK = (0.17, 0.10, 0.05)


SPEC = rc.Spec(
    name="Sysciophlebia",
    wing_y0=-0.19, wing_len=0.72, wing_w=0.215, wing_cx=0.40, wing_narrow=0.36, wing_tip=2.0,
    wing_apex=-0.05, wing_droop=0.040, wing_arch=0.045, wing_roof=0.020,
    veins=[
        Vein((0.04, 0.82), -6, 8, -58, -10, 0.15, 0.85, bow=0.03, width=0.0034),   # ScP: long, combed
        Vein((0.04, 0.66), 72, 4, 14, 54, 0.45, 0.88, bow=0.02, width=0.0038),     # R
        Vein((0.04, 0.50), 100, 2, 84, 94, 0.60, 0.85, width=0.0034, twig=3.0),    # M: forks near margin
        Vein((0.06, 0.38), 158, 3, 124, 148, 0.35, 0.80, bow=-0.03, width=0.0032),  # CuA
        Vein((0.02, 0.32), 196, bow=-0.10, width=0.0036),                           # CuP
        Vein((0.03, 0.22), 214, 2, 204, 226, 0.0, 0.0, bow=-0.05, width=0.0024),    # A
    ],
    # spiloblattinid colour pattern: separate dark maculae (spots and short dashes) along the
    # vein branches, not confluent; the costal border a row of separate maculae (S. praepilata,
    # Schneider 1982 via Insects 13:828); CuP bordered by a dark band on each side.
    decals=[("stripe", [(u, 0.90), (u + 0.06, 0.95)], 0.008, 0.005, DARK) for u in (0.12, 0.22, 0.32, 0.42, 0.52, 0.62, 0.72)]
    + [("stripe", [(u, v), (u + 0.09, v + 0.04)], 0.0075, 0.004, DARK)
       for u, v in ((0.52, 0.72), (0.64, 0.68), (0.76, 0.62), (0.58, 0.55), (0.71, 0.50), (0.84, 0.46))]
    + [("stripe", [(u, v), (u + 0.10, v - 0.04)], 0.0075, 0.004, DARK)
       for u, v in ((0.36, 0.33), (0.50, 0.30), (0.64, 0.27), (0.78, 0.24))]
    + [("stripe", [(0.05, 0.27), (0.17, 0.20), (0.27, 0.12)], 0.010, 0.006, DARK),
       ("stripe", [(0.06, 0.15), (0.15, 0.09), (0.22, 0.04)], 0.009, 0.005, DARK)],
    wing_col=(0.82, 0.72, 0.50), wing_base_col=(0.60, 0.48, 0.30), vein_col=(0.30, 0.20, 0.10),
    wobble=0.014, net=0.040, seed=4,  # irregular veins and a fine net of uneven crossveins
    pron_y=-0.30, pron_rx=0.170, pron_ry=0.135, pron_dome=0.040, pron_front=2.0, pron_hind=2.2,
    pron_col=(0.20, 0.12, 0.06), pron_rim=(0.86, 0.76, 0.54), pron_rim_at=0.72,
    body_col=(0.16, 0.10, 0.05), body_band_col=(0.55, 0.44, 0.28), abd_len=0.70, body_rx=0.15,
    antenna_len=0.58,
    leg_col=(0.62, 0.50, 0.32), leg_dark=(0.20, 0.13, 0.07), leg_thick=0.95,
    cerci_len=0.16,
)


if __name__ == "__main__":
    nh.run(lambda: rc.build(SPEC), "Sysciophlebia", ground=(0.30, 0.26, 0.18),
           views=((35, 30), (0, 80), (-90, 10)))
