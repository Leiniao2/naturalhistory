"""
Procedural Ceratodus sturii (Late Triassic lungfish, ~1 m) for map colonies (Swim style).

A big lungfish of Triassic rivers and lakes, known mostly from its fan-shaped, ridged
tooth plates and parts of the skull (Lunz, Austria). The body follows its close living
relative, the Australian lungfish Neoceratodus: a long, heavy, slightly compressed body
with large round scales, deepest a little ahead of the middle; a small, low, flattened
head with a rounded snout, small eyes and a ventral mouth; broad, fleshy, leaf-shaped
paired fins (archipterygia, the pectorals larger); and the dorsal, tail and anal fins
merged into one fringe that starts at mid-back, widens over the tail and ends in a broad
spear-shaped (diphycercal) paddle. Olive-brown with dark blotches and a paler belly
(colour inferred from Neoceratodus). Built with nh_car_fish with round egg sections
(nh_foil.egg_body) and aerofoil paired fins (nh_foil.foil). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/ceratodus_sturii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Ceratodus.fbx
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

cf.body = nf.egg_body(egg=-0.05)   # local: round egg sections instead of the squarish superellipse
_make_paint = cf.make_paint


def _paint_fin_roots(sp):
    """Local: the fleshy paddle lobes take the fin colour, not the pale belly colour."""
    base = _make_paint(sp)
    fin = sp.fin_col or sp.back

    def paint(co, n):
        c = base(co, n)
        w = max(cf.interp(sp.width, co.y), 1e-3)
        k = nh.smoothstep(0.85, 1.05, abs(co.x) / w) * nh.smoothstep(-0.02, -0.06, co.z)
        return nh.lerp(c, fin, 0.8 * k)
    return paint


cf.make_paint = _paint_fin_roots

# Neoceratodus-like paddles: broad leaves, the pectoral ~0.14 L, the pelvic ~0.11 L
PADDLES = [((0.075, -0.36, -0.075), (0.55, 1.0, -0.35), 0.21, 0.050),
           ((0.050, 0.14, -0.080), (0.45, 1.0, -0.40), 0.16, 0.040)]


def _frame(axis):
    d = Vector(axis).normalized()
    across = d.cross(Vector((0, 0, 1))).cross(d)
    side = d.cross(Vector((0, 0, 1))).normalized()
    a = (side * 0.85 + across.normalized() * 0.5).normalized()
    return d, a


def paddles(sp):
    """Leaf-shaped archipterygial fins: a fringe panel round a fleshy tapering lobe."""
    out = []
    for root, axis, L, hw in PADDLES:
        for sx in (-1, 1):
            r = Vector((sx * root[0], root[1], root[2]))
            ax = Vector((sx * axis[0], axis[1], axis[2]))
            d, a = _frame(ax)
            st = []
            for i in range(9):            # broad leaf: widest ~40% out, rounded-pointed tip
                u = i / 8
                w = hw * math.sin(math.pi * min(1.0, 0.10 + u * 0.95)) ** 0.7 * (1.0 - 0.2 * u)
                st.append((L * u, -w, w))
            out.append(nf.foil(r, a, d, st, 0.018, rows=14, nc=8, th_min=0.002))
            out.append(nh.tube([r - d * 0.02, r + d * (L * 0.35), r + d * (L * 0.75), r + d * L],
                               [0.030, 0.020, 0.010, 0.002], sides=8))
    return out


def details(sp, tree):
    return (bf.mouth_line(sp, tree, -0.60, -0.52, -0.045, -0.05, r=0.004)
            + bf.dots(sp, tree, 24, (0.20, 0.18, 0.10), (-0.40, 0.50), (-0.2, 0.9), (0.012, 0.022),
                      flat=0.5))


SPEC = cf.Spec(
    name="Ceratodus",
    y0=-0.62, y1=0.64,
    mid=[(-0.62, -0.02), (-0.45, 0.0), (0.64, 0.0)],
    # deepest ~0.17 L a little ahead of mid-body; low flattened head; compressed tail
    height=[(-0.62, 0.0), (-0.61, 0.028), (-0.55, 0.055), (-0.45, 0.082), (-0.30, 0.105), (-0.10, 0.115),
            (0.10, 0.108), (0.30, 0.082), (0.48, 0.050), (0.60, 0.020), (0.64, 0.0)],
    width=[(-0.62, 0.0), (-0.61, 0.040), (-0.55, 0.068), (-0.45, 0.082), (-0.30, 0.090), (-0.10, 0.088),
           (0.10, 0.074), (0.30, 0.050), (0.48, 0.026), (0.60, 0.010), (0.64, 0.0)],
    fins=[
        # one continuous fringe: rises from mid-back, broad over the tail, spear-shaped paddle tip,
        # back along the belly to behind the vent
        ("mid", [(-0.04, 0.10), (0.10, 0.13), (0.28, 0.150), (0.46, 0.150), (0.60, 0.125), (0.72, 0.085),
                 (0.81, 0.040), (0.86, 0.0), (0.81, -0.036), (0.72, -0.075), (0.60, -0.108), (0.46, -0.122),
                 (0.34, -0.11), (0.26, -0.08), (0.22, 0.0)]),
    ],
    fin_th=0.014,
    fused_extra=[paddles],
    back=(0.24, 0.23, 0.13), flank=(0.44, 0.41, 0.25), belly=(0.84, 0.78, 0.60),
    fin_col=(0.32, 0.29, 0.18), pattern="mottle", pattern_col=(0.15, 0.14, 0.08), pattern_scale=1.0,
    eye=(-0.53, 0.030, 0.015), iris=(0.70, 0.60, 0.30), gills=0,
    voxel=0.007, max_tris=10000,
    extra=[details],
)

if __name__ == "__main__":
    cf.run(SPEC)
