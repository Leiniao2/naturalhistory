"""
Procedural Palaeoniscum freieslebeni (Late Permian ray-finned fish, ~30 cm) for map colonies.

The classic fossil fish of the Kupferschiefer / Marl Slate sea: a spindle-shaped body
covered in shiny, diamond-shaped (ganoid) scales, a large eye far forward, a wide mouth
with small sharp teeth, a single dorsal fin facing the anal fin and a deeply forked,
strongly upturned tail. Dark steel-blue back, silvery flanks, rhombic scale lattice.
Built with nh_car_fish. Faces -Y, pivot at the body centre (Swim style).

Usage:
  blender --background --python tools/blender/palaeoniscum_freieslebeni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Palaeoniscum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_b2_carboniferous_fish as bf  # noqa: E402
import nh_foil as nf  # noqa: E402
from mathutils import Vector  # noqa: E402

cf.body = nf.egg_body(egg=0.0)   # local: elliptical sections instead of the squarish superellipse

# paired fins: aerofoil leaves (root on the right flank, span direction, span, root chord)
PAIRED = [((0.055, -0.40, -0.075), (0.60, 0.55, -0.45), 0.15, 0.075),    # pectoral, low behind the head
          ((0.040, -0.02, -0.105), (0.45, 0.60, -0.60), 0.10, 0.060)]    # pelvic, ahead of the dorsal


def paired(sp):
    out = []
    for root, span, L, chord in PAIRED:
        for sx in (-1, 1):
            o = Vector((sx * root[0], root[1], root[2]))
            S = Vector((sx * span[0], span[1], span[2]))
            st = [(L * u, 0.012 * u, chord * (1.0 - u) ** 0.7 + 0.008) for u in (0.0, 0.25, 0.5, 0.75, 0.92, 1.0)]
            out.append(nf.foil(o, Vector((0, 1, -0.1)), S, st, 0.012, rows=10, nc=7, th_min=0.002))
    return out


def details(sp, tree):
    # long oblique gape running back under the eye (palaeoniscoid jaw)
    return bf.mouth_line(sp, tree, -0.598, -0.46, -0.010, -0.045, r=0.0045)


# Proportions after Zittel's restoration (FMIB 51722) and Kupferschiefer specimens: fusiform,
# max depth ~1/4.5 of standard length near the pectoral-pelvic midpoint, head ~1/5, big eye far
# forward, dorsal fin at mid-length over/just behind the pelvics, anal fin opposite the rear of
# the dorsal, a deeply forked heterocercal tail with the scaled body running into the upper lobe.
SPEC = cf.Spec(
    name="Palaeoniscum",
    y1=0.62,
    mid=[(-0.6, 0.0), (0.18, 0.0), (0.36, 0.025), (0.50, 0.075), (0.62, 0.13)],
    height=[(-0.6, 0.0), (-0.588, 0.040), (-0.55, 0.075), (-0.45, 0.108), (-0.25, 0.128), (-0.05, 0.122),
            (0.15, 0.092), (0.30, 0.050), (0.40, 0.030), (0.52, 0.014), (0.62, 0.0)],
    width=[(-0.6, 0.0), (-0.588, 0.034), (-0.55, 0.058), (-0.45, 0.072), (-0.25, 0.078), (-0.05, 0.068),
           (0.15, 0.048), (0.30, 0.026), (0.40, 0.016), (0.52, 0.008), (0.62, 0.0)],
    fins=[
        # dorsal: swept, with a concave trailing edge
        ("mid", [(-0.03, 0.110), (0.05, 0.205), (0.09, 0.205), (0.085, 0.180), (0.11, 0.125), (0.17, 0.080),
                 (0.10, 0.070)]),
        # anal
        ("mid", [(0.10, -0.085), (0.17, -0.170), (0.21, -0.172), (0.205, -0.150), (0.23, -0.095), (0.27, -0.050),
                 (0.18, -0.050)]),
        # deeply forked heterocercal tail: long upper lobe on the body axis, shorter lower lobe
        ("mid", [(0.34, 0.040), (0.46, 0.090), (0.58, 0.150), (0.70, 0.215), (0.68, 0.190), (0.58, 0.110),
                 (0.52, 0.045), (0.58, -0.050), (0.66, -0.140), (0.63, -0.140), (0.52, -0.085), (0.42, -0.040),
                 (0.32, 0.0)]),
    ],
    fin_th=0.008,
    fused_extra=[paired],
    back=(0.16, 0.22, 0.32), flank=(0.62, 0.66, 0.70), belly=(0.90, 0.90, 0.86),
    fin_col=(0.30, 0.34, 0.40), pattern="none",
    eye=(-0.515, 0.030, 0.018), iris=(0.85, 0.80, 0.55), gills=0,
    teeth=6, tooth_len=0.007, mouth_y=(-0.592, -0.48), mouth_z=-0.025,
    voxel=0.0045, max_tris=12000,
    extra=[details],
)

_base_paint = cf.make_paint


def make_paint(sp):
    base = _base_paint(sp)

    def paint(co, n):
        c = base(co, n)
        h, w = max(cf.interp(sp.height, co.y), 1e-3), max(cf.interp(sp.width, co.y), 1e-3)
        if abs(co.z - cf.zmid(sp, co.y)) > h * 1.15 or abs(co.x) > w * 1.25 or co.y < -0.45:
            return c
        # rhombic ganoid scale lattice: two families of diagonal lines
        a = (co.y * 28 + co.z * 28) % 1.0
        b = (co.y * 28 - co.z * 28) % 1.0
        line = max(nh.smoothstep(0.80, 0.93, a), nh.smoothstep(0.80, 0.93, b))
        return nh.lerp(c, tuple(x * 0.55 for x in c), line)
    return paint


cf.make_paint = make_paint

if __name__ == "__main__":
    cf.run(SPEC)
