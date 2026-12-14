"""
Procedural Falcatus falcatus (Early Carboniferous Bear Gulch Limestone of Montana, a small
symmoriiform shark about 25-30 cm long) for map colonies (Swim style).

A small, big-eyed shark with a short rounded snout and a crescent-shaped tail; the male's
famous sword-shaped spine grows from the top of the shoulders and curves forward over the
head, its underside lined with denticles. Broad swept-back pectorals; tall near-symmetric crescent tail.
Grey-brown back with darker spots, pale belly. Built with nh_car_fish.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/falcatus_falcatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Falcatus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_foil as nf  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

FIN = (0.20, 0.24, 0.29)
DENT = (0.80, 0.74, 0.62)

# Proportions from the Australian Museum restoration (S. Wright), N. Tamura's restoration and
# the Bear Gulch male fossil (Falcatus_falcatus_01): a slim fusiform shark, body depth ~0.15 of
# total length, head ~0.22 TL with a huge eye (diameter ~0.06 TL); the male's flattened sickle
# spine (first dorsal spine) rises from over the pectoral girdle about one body depth and curves
# forward to end above the eye/snout, its forward part lined with denticles; tall, near-symmetric
# crescent tail; broad swept-back pectorals. Top and front views inferred from living sharks.
cf.body = nf.egg_body(egg=0.04, flat=0.9)   # local: round egg sections

SPINE_PTS = [(0, -0.27, 0.06), (0, -0.285, 0.14), (0, -0.32, 0.20), (0, -0.39, 0.235),
             (0, -0.47, 0.24), (0, -0.55, 0.225), (0, -0.62, 0.20)]


def sword(sp):
    bm = nh.tube(SPINE_PTS, [0.026, 0.022, 0.020, 0.018, 0.015, 0.011, 0.004], sides=12)
    for v in bm.verts:          # laterally flattened blade
        v.co.x *= 0.45
    return [bm]


def fins(sp, tree):
    out = []
    for sx in (-1, 1):
        out.append(nf.foil((sx * 0.06, -0.33, -0.05), (0, 1, 0), (sx * 0.75, 0.3, -0.6),
                           [(0.0, -0.01, 0.11), (0.06, 0.015, 0.11), (0.11, 0.045, 0.105), (0.15, 0.075, 0.10),
                            (0.165, 0.09, 0.10)], 0.018, rows=14, th_min=0.004))
        out.append(nf.foil((sx * 0.035, 0.10, -0.05), (0, 1, 0), (sx * 0.6, 0.25, -0.75),
                           [(0.0, -0.005, 0.07), (0.035, 0.01, 0.065), (0.06, 0.03, 0.06), (0.07, 0.045, 0.055)],
                           0.013, rows=10, th_min=0.003))
    # small second dorsal and anal fin
    out.append(nf.foil((0, 0.20, 0.035), (0, 1, 0), (0, 0.35, 1.0),
                       [(0.0, -0.01, 0.075), (0.035, 0.015, 0.07), (0.055, 0.04, 0.065), (0.062, 0.05, 0.062)],
                       0.013, rows=8, th_min=0.003))
    out.append(nf.foil((0, 0.26, -0.03), (0, 1, 0), (0, 0.4, -1.0),
                       [(0.0, -0.005, 0.05), (0.025, 0.012, 0.048), (0.04, 0.03, 0.045)],
                       0.010, rows=6, th_min=0.003))
    # tall crescent tail, upper lobe a little longer
    out.append(nf.foil((0, 0.40, 0.012), (0, 1, 0), (0, 0.62, 0.78),
                       [(0.0, -0.05, 0.08), (0.08, -0.005, 0.06), (0.18, 0.04, 0.055), (0.28, 0.08, 0.07),
                        (0.34, 0.105, 0.09)], 0.024, rows=16, th_min=0.003))
    out.append(nf.foil((0, 0.41, -0.005), (0, 1, 0), (0, 0.6, -0.8),
                       [(0.0, -0.045, 0.07), (0.07, -0.005, 0.055), (0.15, 0.03, 0.05), (0.23, 0.065, 0.065),
                        (0.28, 0.085, 0.08)], 0.022, rows=14, th_min=0.003))
    return out


def fin_paint(co, n):
    k = 0.9 + 0.2 * (0.5 + 0.5 * noise.noise(co * 50.0))
    c = nh.lerp(FIN, (0.70, 0.72, 0.72), 0.5 * nh.smoothstep(0.0, -0.8, n.z))
    return (c[0] * k, c[1] * k, c[2] * k)


def fin_parts(sp, tree):
    return [(bm, fin_paint) for bm in fins(sp, tree)]


def denticles(sp, tree):
    # brush of enlarged denticles along the top/front of the forward-curving part of the spine
    out = []
    a, b = Vector(SPINE_PTS[3]), Vector(SPINE_PTS[6])
    for i in range(9):
        p = a.lerp(b, i / 8.0)
        loc, nrm, _i, _d = tree.ray_cast(Vector((0, p.y, 1.0)), Vector((0, 0, -1)))
        if loc is None:
            continue
        for sx in (-1, 1):
            r = loc + Vector((sx * 0.004, 0, -0.002))
            out.append((nh.tube([r, r + Vector((sx * 0.004, -0.004, 0.014))], [0.0045, 0.0], sides=4), DENT))
    return out


SPEC = cf.Spec(
    name="Falcatus",
    mid=[(-0.6, -0.008), (-0.3, 0.0), (0.25, 0.0), (0.45, 0.012)],
    height=[(-0.6, 0.0), (-0.594, 0.016), (-0.565, 0.04), (-0.50, 0.064), (-0.36, 0.088), (-0.2, 0.09),
            (0.0, 0.07), (0.18, 0.042), (0.32, 0.022), (0.42, 0.018), (0.46, 0.0)],
    width=[(-0.6, 0.0), (-0.594, 0.014), (-0.565, 0.036), (-0.50, 0.058), (-0.36, 0.076), (-0.2, 0.074),
           (0.0, 0.056), (0.18, 0.031), (0.32, 0.017), (0.42, 0.014), (0.46, 0.0)],
    y1=0.46,
    fins=[],
    fused_extra=[sword],
    back=(0.22, 0.27, 0.32), flank=(0.40, 0.45, 0.50), belly=(0.86, 0.86, 0.82),
    fin_col=FIN, pattern="spots", pattern_col=(0.14, 0.16, 0.19), pattern_scale=1.4,
    eye=(-0.49, 0.022, 0.032), iris=(0.72, 0.68, 0.38), gills=5, gill_y=-0.40,
    teeth=6, tooth_len=0.010, mouth_y=(-0.57, -0.47), mouth_z=-0.045,
    voxel=0.005, max_tris=10000,
    extra=[denticles, fin_parts],
)

if __name__ == "__main__":
    cf.run(SPEC)
