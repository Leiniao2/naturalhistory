"""
Procedural Gnathorhiza serrata (Early Permian lungfish, ~40 cm) for map colonies.

A small, eel-shaped lungfish of the seasonal ponds and streams of Texas and Oklahoma,
one of the first animals known to survive droughts sealed in a burrow in the mud: a long,
rounded body, a blunt head, slender, whip-like paired fins and a continuous fin fringe
round the pointed tail. Muddy olive-brown with dark speckles and a yellowish belly.
Built with nh_car_fish. Faces -Y, pivot at the body centre (Swim style).

Usage:
  blender --background --python tools/blender/gnathorhiza_serrata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Gnathorhiza.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_b2_carboniferous_fish as bf  # noqa: E402
import nh_foil as nf  # noqa: E402
from mathutils import Vector  # noqa: E402

cf.body = nf.egg_body(egg=-0.04)   # local: round egg sections instead of the squarish superellipse

FIN = (0.36, 0.30, 0.18)

# filamentous paired fins (as in Protopterus): root on the right flank, then a curve trailing
# back and down; (root, [offsets...], radii)
WHIPS = [((0.040, -0.43, -0.030), [(0.0, 0.0, 0.0), (0.035, 0.035, -0.022), (0.060, 0.090, -0.040),
                                   (0.072, 0.150, -0.050), (0.075, 0.200, -0.052)],
          [0.011, 0.007, 0.005, 0.003, 0.0012]),
         ((0.030, 0.10, -0.045), [(0.0, 0.0, 0.0), (0.025, 0.030, -0.020), (0.045, 0.075, -0.034),
                                  (0.055, 0.125, -0.042), (0.058, 0.165, -0.044)],
          [0.010, 0.006, 0.0045, 0.003, 0.0012])]


def whip_fins(sp, tree):
    out = []
    for root, offs, radii in WHIPS:
        for sx in (-1, 1):
            pts = [Vector((sx * (root[0] + d[0]), root[1] + d[1], root[2] + d[2])) for d in offs]
            out.append((nh.tube(pts, radii, sides=8), FIN))
    return out


def details(sp, tree):
    return bf.mouth_line(sp, tree, -0.596, -0.53, -0.012, -0.022, r=0.0035)


SPEC = cf.Spec(
    name="Gnathorhiza",
    y1=0.62,
    mid=[(-0.6, 0.0), (0.62, 0.0)],
    # deepest at mid-body (depth ~1/10 of length, DB restoration), rounded snout, long taper
    height=[(-0.6, 0.0), (-0.596, 0.016), (-0.575, 0.032), (-0.53, 0.046), (-0.42, 0.055), (-0.15, 0.062),
            (0.10, 0.060), (0.35, 0.044), (0.52, 0.020), (0.62, 0.0)],
    width=[(-0.6, 0.0), (-0.596, 0.020), (-0.575, 0.037), (-0.53, 0.050), (-0.42, 0.057), (-0.15, 0.058),
           (0.10, 0.052), (0.35, 0.034), (0.52, 0.014), (0.62, 0.0)],
    fins=[
        # one continuous fringe: dorsal rising gently from mid-body, round the pointed tail, anal below
        ("mid", [(-0.10, 0.052), (0.02, 0.080), (0.20, 0.094), (0.38, 0.084), (0.52, 0.056), (0.64, 0.022),
                 (0.71, 0.0), (0.64, -0.020), (0.52, -0.050), (0.42, -0.074), (0.32, -0.082),
                 (0.22, -0.064), (0.20, 0.0)]),
    ],
    fin_th=0.009,
    back=(0.28, 0.26, 0.16), flank=(0.46, 0.42, 0.26), belly=(0.82, 0.76, 0.48),
    fin_col=(0.34, 0.30, 0.18), pattern="spots", pattern_col=(0.16, 0.14, 0.08), pattern_scale=0.8,
    eye=(-0.535, 0.022, 0.009), iris=(0.70, 0.60, 0.30), gills=0,
    voxel=0.005, max_tris=8000,
    extra=[whip_fins, details],
)

if __name__ == "__main__":
    cf.run(SPEC)
