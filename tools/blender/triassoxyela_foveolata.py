"""
Procedural Triassoxyela foveolata (Middle-Late Triassic Madygen Formation, Kyrgyzstan; a
xyelid sawfly, among the oldest Hymenoptera) for map colonies (Swarm style).

A small sawfly with no wasp waist: a dark head with long antennae thickened at the base, a
broad orange-brown thorax joined straight onto a stout, banded abdomen ending in a short
saw-like ovipositor, and four clear, see-through wings (nh_model.WING_ALPHA) with the full,
primitive vein plan of the xyelids (laid by hand as apis_mellifera's) and a solid dark stigma on
the forewing. Built with nh_b3_insects_fossil_kit.hymenopteran. Faces -Y, pivot at the body centre.

Output: Assets/Resources/Models/Species/Triassoxyela.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402
import apis_mellifera as bee  # noqa: E402
from mathutils import Vector  # noqa: E402

VEIN, VEIN_FINE = (0.24, 0.16, 0.09), (0.36, 0.27, 0.16)
# Xyelid forewing (Xyelidae), in wing lengths as apis_mellifera's: the most complete venation of
# any hymenopteran, its veins running right out to the margin. A free subcosta ending on the costa
# before the stigma; the radius to a long stigma, R1 beyond it to near the tip; the radial sector
# leaving the radius well before the stigma and forking into two branches (Rs1, Rs2), the mark
# of the family; crossveins (2r-rs, 1rs-m, 2rs-m) closing three submarginal cells; M forked to the
# margin, Cu and the anal vein to the hind margin, joined by 1m-cu, 2m-cu and cu-a.
FORE_OUTLINE = [
    (0.0, 0.035), (0.10, 0.020), (0.30, 0.008), (0.50, 0.0), (0.70, 0.0), (0.85, 0.012), (0.94, 0.036),
    (0.985, 0.070), (0.998, 0.110), (0.98, 0.155), (0.93, 0.200), (0.85, 0.240), (0.74, 0.268),
    (0.62, 0.282), (0.50, 0.280), (0.39, 0.262), (0.28, 0.228), (0.19, 0.188), (0.11, 0.146),
    (0.05, 0.110), (0.015, 0.082), (0.0, 0.060),
]
FORE = [
    ([(0.0, 0.035), (0.20, 0.015), (0.40, 0.005), (0.55, 0.002)], 1.4),             # costa
    ([(0.01, 0.045), (0.15, 0.032), (0.28, 0.016), (0.34, 0.007)], 0.7),             # Sc (free)
    ([(0.01, 0.055), (0.18, 0.045), (0.35, 0.030), (0.50, 0.016), (0.56, 0.010)], 1.2),  # R
    ([(0.68, 0.004), (0.80, 0.009), (0.90, 0.024), (0.955, 0.046)], 0.8),            # R1, to the margin
    ([(0.36, 0.030), (0.46, 0.055), (0.58, 0.068), (0.70, 0.072)], 0.8),             # Rs
    ([(0.70, 0.072), (0.82, 0.064), (0.92, 0.060), (0.985, 0.075)], 0.7),            # Rs1
    ([(0.70, 0.072), (0.84, 0.098), (0.93, 0.120), (0.985, 0.135)], 0.7),            # Rs2
    ([(0.62, 0.015), (0.625, 0.045), (0.63, 0.069)], 0.55),                          # 2r-rs
    ([(0.015, 0.075), (0.12, 0.105), (0.24, 0.135)], 1.0),                           # M + Cu
    ([(0.24, 0.135), (0.30, 0.100), (0.37, 0.068)], 0.85),                           # basal vein (M)
    ([(0.37, 0.068), (0.385, 0.052), (0.40, 0.040)], 0.8),                           # Rs + M
    ([(0.37, 0.068), (0.50, 0.095), (0.62, 0.115)], 0.75),                           # M
    ([(0.62, 0.115), (0.78, 0.140), (0.90, 0.165), (0.965, 0.182)], 0.65),           # M1+2, to the margin
    ([(0.62, 0.115), (0.72, 0.165), (0.80, 0.212), (0.84, 0.238)], 0.65),            # M3+4, to the margin
    ([(0.50, 0.061), (0.50, 0.078), (0.50, 0.095)], 0.55),                           # 1rs-m
    ([(0.745, 0.071), (0.742, 0.100), (0.74, 0.134)], 0.55),                         # 2rs-m
    ([(0.24, 0.135), (0.36, 0.175), (0.50, 0.200), (0.62, 0.215), (0.70, 0.255)], 0.75),  # Cu, to the margin
    ([(0.48, 0.092), (0.48, 0.145), (0.48, 0.197)], 0.55),                           # 1m-cu
    ([(0.66, 0.135), (0.66, 0.185), (0.66, 0.232)], 0.55),                           # 2m-cu
    ([(0.03, 0.090), (0.15, 0.145), (0.30, 0.200), (0.42, 0.250)], 0.7),             # anal vein, to the margin
    ([(0.27, 0.145), (0.275, 0.170), (0.28, 0.193)], 0.55),                          # cu-a
]
STIGMA = [(0.540, 0.008), (0.580, 0.001), (0.680, 0.002), (0.682, 0.010), (0.630, 0.021), (0.560, 0.017)]
HIND = [  # hindwing: the same plan, simpler; its veins also reach the margin
    ([(0.0, 0.034), (0.25, 0.020), (0.50, 0.008), (0.75, 0.006), (0.90, 0.030)], 1.0),  # C + Sc + R, R1
    ([(0.30, 0.025), (0.50, 0.055), (0.75, 0.075), (0.95, 0.090)], 0.65),            # Rs
    ([(0.012, 0.068), (0.15, 0.098), (0.28, 0.120)], 0.85),                          # M + Cu
    ([(0.28, 0.120), (0.31, 0.072), (0.34, 0.030)], 0.6),                            # basal vein
    ([(0.28, 0.120), (0.50, 0.140), (0.75, 0.165), (0.92, 0.185)], 0.6),             # M
    ([(0.50, 0.055), (0.51, 0.098), (0.52, 0.142)], 0.5),                            # rs-m
    ([(0.28, 0.120), (0.45, 0.170), (0.60, 0.235)], 0.55),                           # Cu
    ([(0.03, 0.090), (0.15, 0.150), (0.24, 0.200)], 0.5),                            # anal vein
]

P = dict(
    head_r=0.058, thorax_r=0.068, gaster_r=0.088, gaster_len=0.36, g_start=1.0, rings=7,
    head=(0.30, 0.18, 0.09), thorax=(0.62, 0.38, 0.16), gaster=(0.58, 0.36, 0.15), band=(0.36, 0.22, 0.11),
    antenna=(0.30, 0.20, 0.10), ant_len=0.34, ant_curl=0.25, ant_beads=False, mandibles=True,
    leg=(0.62, 0.48, 0.25), ovipositor=0.15,
    fore=(0.82, 0.26, -0.08), hind=(0.66, 0.20, 0.16),
    fore_col=k.hymen_wing((0.66, 0.62, 0.50), (0.35, 0.25, 0.14), (0.12, 0.08, 0.05)),
    hind_col=k.hymen_wing((0.72, 0.68, 0.56), (0.35, 0.25, 0.14), (0.72, 0.68, 0.56)),
    clear=True, vein=VEIN, vein_w=0.0020,
    fore_laid=dict(outline=FORE_OUTLINE, lines=FORE, stigma=STIGMA, membrane=(0.66, 0.62, 0.50), vein=VEIN,
                   vein_fine=VEIN_FINE, stigma_col=(0.12, 0.08, 0.05), vein_w=0.0042),
    hind_laid=dict(outline=bee.APIS_HIND_OUTLINE, lines=HIND, hamuli=(0.46, 0.58, 8), membrane=(0.72, 0.68, 0.56),
                   vein=VEIN, vein_fine=VEIN_FINE, vein_w=0.0045),
)

_thread_antenna = k.antenna


def xyelid_antenna(mb, root, direction, length, r, col, **kw):
    """A xyelid's antenna: the third segment long and thick (about 0.4 of the antenna), then a
    thin many-segmented flagellum. Swapped into the kit only while this script runs."""
    _thread_antenna(mb, root, direction, length, r, col, **kw)
    root, d = Vector(root), Vector(direction).normalized()
    curl = kw.get("curl", 0.25)
    pts = [root + d * length * t + Vector((0, 0, curl * length * t * t)) for t in (0.0, 0.06, 0.10, 0.25, 0.40, 0.42)]
    mb.add(nh.tube(pts, [r * 1.3, r * 1.1, r * 1.5, r * 1.7, r * 1.4, r * 0.6], sides=6), col)


_tapered_abdomen = k.abdomen


def blunt_abdomen(y0, y1, r0, r1, *a, **kw):
    """A sawfly's abdomen: a broad cylinder that rounds off bluntly (not a wasp's tapering cone)."""
    return _tapered_abdomen(y0, y1, r0, max(r1, r0 * 0.62), *a, **kw)


if __name__ == "__main__":
    k.antenna = xyelid_antenna
    k.abdomen = blunt_abdomen
    nh.run(lambda: k.hymenopteran("Triassoxyela", P), "Triassoxyela", background=(0.20, 0.28, 0.18),
           views=((35, 30), (0, 80), (-90, 8)))
