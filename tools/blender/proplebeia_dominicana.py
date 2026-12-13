"""
Procedural Proplebeia dominicana (Early Miocene Dominican amber, about 18 million years old; a
stingless bee) for map colonies (Swarm style).

A tiny, stocky stingless bee about 4 mm long: a broad dark head with large eyes and elbowed
antennae, a rounded, hairy, dark brown thorax, a short, rounded gaster with pale bands, and
broad hind legs carrying lumps of pollen or sticky tree resin in their baskets; clear, see-through
wings (nh_model.WING_ALPHA) with the weak, reduced venation of stingless bees (Meliponini, laid
by hand as apis_mellifera's): strong veins only in the basal half, a large stigma, the marginal
cell open at its end and the submarginal cells barely marked; the outer half of the wing bare.
Built with nh_b3_insects_fossil_kit.hymenopteran.
Faces -Y, pivot at the body centre.

Output: Assets/Resources/Models/Species/Proplebeia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402
import apis_mellifera as bee  # noqa: E402

VEIN, VEIN_FINE = (0.30, 0.24, 0.16), (0.52, 0.48, 0.40)
# Stingless bee forewing (Meliponini), in wing lengths as apis_mellifera's: the costa and
# subcosta+radius strong to a large stigma; the marginal cell beyond weakly outlined and open at
# its end (Rs fades out); the basal, medial and cubital cells closed, the first submarginal and
# discal cells only faintly marked, M and Cu fading out at mid-wing.
FORE = [
    ([(0.0, 0.035), (0.15, 0.018), (0.30, 0.008), (0.40, 0.004)], 1.4),             # costa
    ([(0.01, 0.050), (0.15, 0.037), (0.30, 0.024), (0.40, 0.012), (0.43, 0.006)], 1.2),  # Sc + R
    ([(0.55, 0.004), (0.66, 0.008), (0.74, 0.020)], 0.45),                           # R1 (marginal cell, front)
    ([(0.47, 0.025), (0.56, 0.050), (0.66, 0.060), (0.74, 0.058)], 0.45),            # Rs
    ([(0.74, 0.058), (0.80, 0.050)], 0.2),                                           # Rs fading out: the cell open
    ([(0.015, 0.075), (0.12, 0.108), (0.24, 0.145)], 1.0),                           # M + Cu
    ([(0.24, 0.145), (0.27, 0.110), (0.30, 0.080)], 0.85),                           # basal vein
    ([(0.30, 0.080), (0.32, 0.048), (0.34, 0.022)], 0.7),                            # Rs, 1st part
    ([(0.30, 0.080), (0.40, 0.098), (0.48, 0.112)], 0.6),                            # Rs + M
    ([(0.48, 0.112), (0.58, 0.130), (0.66, 0.142)], 0.25),                           # M, faint
    ([(0.50, 0.033), (0.49, 0.075), (0.48, 0.112)], 0.25),                           # 1rs-m, faint
    ([(0.24, 0.145), (0.33, 0.190), (0.44, 0.214), (0.52, 0.226)], 0.6),             # Cu
    ([(0.52, 0.226), (0.62, 0.240)], 0.2),                                           # Cu fading out
    ([(0.52, 0.119), (0.52, 0.172), (0.52, 0.226)], 0.25),                           # 1m-cu, faint
    ([(0.03, 0.095), (0.15, 0.150), (0.27, 0.205)], 0.6),                            # anal vein
    ([(0.285, 0.170), (0.27, 0.205)], 0.5),                                          # cu-a
]
STIGMA = [(0.380, 0.008), (0.430, 0.001), (0.530, 0.002), (0.540, 0.010), (0.500, 0.024), (0.420, 0.020)]
HIND = [  # hindwing: barely any veins - the front margin, a short closed cell at the base
    ([(0.0, 0.034), (0.20, 0.024), (0.40, 0.012), (0.50, 0.005)], 0.9),              # C + Sc + R
    ([(0.36, 0.018), (0.48, 0.045), (0.58, 0.055)], 0.25),                           # Rs, faint
    ([(0.012, 0.068), (0.15, 0.098), (0.28, 0.125)], 0.7),                           # M + Cu
    ([(0.28, 0.125), (0.31, 0.070), (0.34, 0.020)], 0.4),                            # basal vein
    ([(0.28, 0.125), (0.42, 0.145)], 0.25),                                          # M, faint
    ([(0.28, 0.125), (0.38, 0.170)], 0.25),                                          # Cu, faint
    ([(0.03, 0.090), (0.13, 0.150)], 0.4),                                           # anal vein
]

P = dict(
    head_r=0.075, thorax_r=0.095, gaster_r=0.10, gaster_len=0.25, g_start=0.9, rings=5,
    head=(0.12, 0.09, 0.06), thorax=(0.26, 0.18, 0.10), gaster=(0.20, 0.13, 0.07), band=(0.62, 0.48, 0.26),
    eye=(0.05, 0.04, 0.03), antenna=(0.12, 0.09, 0.06), ant_len=0.22, ant_curl=0.4,
    leg=(0.20, 0.14, 0.08), leg_r=0.012, pollen=(0.86, 0.62, 0.18),
    fore=(0.55, 0.19, -0.05), hind=(0.42, 0.14, 0.10),
    fore_col=k.hymen_wing((0.78, 0.76, 0.70), (0.30, 0.24, 0.16), (0.20, 0.14, 0.08)),
    hind_col=k.hymen_wing((0.80, 0.78, 0.72), (0.30, 0.24, 0.16), (0.80, 0.78, 0.72)),
    clear=True, vein=VEIN, vein_w=0.0020,
    fore_laid=dict(outline=bee.APIS_FORE_OUTLINE, lines=FORE, stigma=STIGMA, membrane=(0.78, 0.76, 0.70),
                   vein=VEIN, vein_fine=VEIN_FINE, stigma_col=(0.20, 0.14, 0.08), vein_w=0.0045),
    hind_laid=dict(outline=bee.APIS_HIND_OUTLINE, lines=HIND, hamuli=(0.46, 0.56, 6), membrane=(0.80, 0.78, 0.72),
                   vein=VEIN, vein_fine=VEIN_FINE, vein_w=0.0045),
    voxel=0.008,
)

if __name__ == "__main__":
    nh.run(lambda: k.hymenopteran("Proplebeia", P), "Proplebeia", background=(0.36, 0.26, 0.10),
           views=((35, 30), (0, 80), (-90, 8)))
