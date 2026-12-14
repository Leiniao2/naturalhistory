"""
Procedural Archimylacris acadica (Carboniferous roachoid, an early cockroach relative;
type species of the Archimylacridae, early Moscovian of Nova Scotia and New Brunswick)
for map colonies.

Built with nh_roachoid.py. A cockroach-like insect scuttling on the ground: a large
oval, shield-like pronotum covers the head, dark brown in the middle with a pale
translucent rim; behind it the two leathery forewings (tegmina) lie closed over the
abdomen as a low roof, bending down toward their rounded tips. The tegmina are
elongate-oval, about 2.5 times as long as wide (holotype reconstructed 24 x 12 mm,
reference specimen NBMG 21597 29 x 10 mm; Schneider et al. 2026, Atlantic Geoscience 62),
medium brown with a paler costal margin and a dense, striate venation: a pectinate
subcosta reaching about 63% of the wing length, a radius with many combed branches,
a forked media, an anterior cubitus whose branches fork again near the margin (at
least four terminal branches) and the arched claval furrow; the veins wander a little
and a fine net of uneven crossveins joins them. Long thin antennae, six spiny legs,
short beaded cerci just showing behind the wing tips.
Faces -Y, pivot on the ground (feet at z = 0).

Usage:
  blender --background --python tools/blender/archimylacris_acadica.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Archimylacris.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_roachoid as rc  # noqa: E402
from nh_roachoid import Vein  # noqa: E402

SPEC = rc.Spec(
    name="Archimylacris",
    wing_y0=-0.20, wing_len=0.80, wing_w=0.31, wing_cx=0.38, wing_narrow=0.36, wing_tip=2.2,
    wing_apex=-0.05, wing_droop=0.055, wing_arch=0.05, wing_roof=0.022,
    veins=[
        Vein((0.04, 0.84), 14, 6, -64, 4, 0.12, 0.85, bow=0.02, width=0.0038),          # Sc: ~63% of wing
        Vein((0.04, 0.68), 80, 6, 18, 70, 0.35, 0.92, bow=0.01, width=0.0044),          # R: combed branches
        Vein((0.04, 0.52), 106, 2, 88, 98, 0.55, 0.82, width=0.0040),                   # M
        Vein((0.06, 0.40), 164, 4, 118, 152, 0.30, 0.85, bow=-0.02, width=0.0038, twig=3.0),  # CuA
        Vein((0.02, 0.33), 196, bow=-0.10, width=0.0042),                               # CuP
        Vein((0.03, 0.22), 214, 3, 202, 228, 0.0, 0.0, bow=-0.05, width=0.0026),        # A
    ],
    vein_scale=0.9,
    decals=[("region", 0.06, 0.70, 0.90, 1.0, (0.62, 0.48, 0.30))],                    # paler costal margin
    wing_col=(0.46, 0.30, 0.15), wing_base_col=(0.30, 0.18, 0.09), vein_col=(0.17, 0.10, 0.05),
    wobble=0.014, net=0.040, seed=5,
    pron_y=-0.31, pron_rx=0.205, pron_ry=0.150, pron_dome=0.040, pron_front=2.0, pron_hind=2.4,
    pron_col=(0.30, 0.18, 0.09), pron_rim=(0.66, 0.52, 0.32), pron_rim_at=0.78,
    pron_mark="disc", pron_mark_col=(0.20, 0.12, 0.06),
    body_col=(0.24, 0.15, 0.08), abd_len=0.64, body_rx=0.15, abd_hh=0.032,
    antenna_len=0.66, antenna_curl=0.20,
    legs=((-0.25, (0.20, -0.06), (0.26, -0.17)),
          (-0.14, (0.24, 0.02), (0.37, 0.07)),
          (-0.03, (0.25, 0.14), (0.38, 0.38))),
    leg_col=(0.42, 0.26, 0.13), leg_dark=(0.22, 0.13, 0.06), leg_thick=1.2, spines=3,
    cerci_len=0.15,
)


if __name__ == "__main__":
    nh.run(lambda: rc.build(SPEC), "Archimylacris", ground=(0.30, 0.26, 0.18),
           views=((35, 30), (0, 80), (-90, 10)))
