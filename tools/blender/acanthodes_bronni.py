"""
Procedural Acanthodes bronni (Early Permian acanthodian, ~30 cm) for map colonies.

One of the last 'spiny sharks': a slim, streamlined fish with a big eye, a wide, toothless
mouth, a single small dorsal fin set far back, a strongly upturned (heterocercal) tail and
a stout spine in front of every fin - pectoral, pelvic, anal and dorsal. Covered in tiny
square scales: dark olive above, silvery-pale below.
Built with nh_car_fish. Faces -Y, pivot at the body centre (Swim style).

Usage:
  blender --background --python tools/blender/acanthodes_bronni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Acanthodes.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_b2_carboniferous_fish as bf  # noqa: E402
import nh_foil as nf  # noqa: E402
from mathutils import Vector  # noqa: E402

cf.body = nf.egg_body(egg=0.02)   # local: round sections instead of the squarish superellipse

SPINE = (0.78, 0.74, 0.62)
FIN = (0.30, 0.33, 0.28)

# paired fins: the spine is the leading edge, a swept web trails behind it to a rounded tip
# (root on the right flank, span direction, span length, root chord)
PAIRED = [((0.046, -0.40, -0.036), (0.55, 0.55, -0.40), 0.20, 0.085, 0.0075),   # pectoral (long spine)
          ((0.028, -0.02, -0.050), (0.40, 0.65, -0.55), 0.085, 0.045, 0.0055)]  # pelvic (small)


def paired(sp):
    out = []
    for root, span, L, chord, _r in PAIRED:
        for sx in (-1, 1):
            o = Vector((sx * root[0], root[1], root[2]))
            S = Vector((sx * span[0], span[1], span[2]))
            st = [(L * u, 0.0, chord * (1.0 - u) ** 0.8 + 0.006) for u in (0.0, 0.25, 0.5, 0.75, 0.92, 1.0)]
            out.append(nf.foil(o, Vector((0, 1, -0.1)), S, st, 0.010, rows=10, nc=7, th_min=0.002))
    return out


def spines(sp, tree):
    out = []
    # median spines: leading edges of the dorsal and anal fins
    for a, b, r in (((0, 0.13, 0.040), (0, 0.235, 0.118), 0.0065),
                    ((0, 0.10, -0.034), (0, 0.205, -0.104), 0.006)):
        out.append((nh.tube([Vector(a), Vector(a).lerp(Vector(b), 0.5), Vector(b)], [r, r * 0.6, 0.0], sides=7), SPINE))
    for root, span, L, _c, r in PAIRED:
        for sx in (-1, 1):
            o = Vector((sx * root[0], root[1], root[2]))
            S = Vector((sx * span[0], span[1], span[2])).normalized()
            out.append((nh.tube([o - S * 0.01, o + S * L * 0.5, o + S * (L + 0.012)], [r, r * 0.7, 0.0], sides=7), SPINE))
    return out


def details(sp, tree):
    # wide toothless gape and the arched edge of the hyoid gill cover
    return (bf.mouth_line(sp, tree, -0.597, -0.50, -0.012, -0.028, r=0.004)
            + bf.mouth_line(sp, tree, -0.44, -0.425, 0.030, -0.035, r=0.003))


SPEC = cf.Spec(
    name="Acanthodes",
    y1=0.64,
    # body axis runs up into the long upper tail lobe (heterocercal)
    mid=[(-0.6, 0.0), (0.22, 0.0), (0.40, 0.025), (0.52, 0.060), (0.64, 0.110)],
    height=[(-0.6, 0.0), (-0.585, 0.030), (-0.54, 0.052), (-0.40, 0.064), (-0.15, 0.062), (0.10, 0.048),
            (0.28, 0.030), (0.42, 0.017), (0.55, 0.009), (0.64, 0.0)],
    width=[(-0.6, 0.0), (-0.585, 0.032), (-0.54, 0.050), (-0.40, 0.056), (-0.15, 0.050), (0.10, 0.036),
           (0.28, 0.022), (0.42, 0.012), (0.55, 0.006), (0.64, 0.0)],
    fins=[
        # single dorsal fin far back behind its spine, concave trailing edge
        ("mid", [(0.13, 0.040), (0.235, 0.118), (0.245, 0.100), (0.255, 0.075), (0.29, 0.042), (0.30, 0.025),
                 (0.18, 0.020)]),
        # anal fin a little in front of it, below
        ("mid", [(0.10, -0.034), (0.205, -0.104), (0.215, -0.088), (0.225, -0.062), (0.26, -0.030), (0.27, -0.015),
                 (0.15, -0.015)]),
        # tail: big swept hypochordal (lower) lobe, notch, thin fringe along the upturned upper lobe
        ("mid", [(0.30, -0.012), (0.40, -0.045), (0.50, -0.085), (0.565, -0.112), (0.565, -0.095), (0.54, -0.045),
                 (0.55, 0.010), (0.60, 0.065), (0.655, 0.118), (0.62, 0.122), (0.54, 0.088), (0.45, 0.050),
                 (0.38, 0.032), (0.36, 0.0)]),
    ],
    fin_th=0.008,
    fused_extra=[paired],
    back=(0.24, 0.28, 0.24), flank=(0.55, 0.58, 0.55), belly=(0.86, 0.87, 0.84),
    fin_col=FIN, pattern="none",
    eye=(-0.515, 0.016, 0.022), iris=(0.82, 0.78, 0.55), gills=0,
    voxel=0.005, max_tris=8000,
    extra=[spines, details],
)

if __name__ == "__main__":
    cf.run(SPEC)
