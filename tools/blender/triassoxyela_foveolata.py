"""
Procedural Triassoxyela foveolata (Middle-Late Triassic Madygen Formation, Kyrgyzstan; a
xyelid sawfly, among the oldest Hymenoptera) for map colonies (Swarm style).

A small sawfly with no wasp waist: a dark head with long antennae thickened at the base, a
broad orange-brown thorax joined straight onto a stout, banded abdomen ending in a short
saw-like ovipositor, and four clear, see-through wings (nh_model.WING_ALPHA) with the rich,
irregular vein net of the xyelids (nh_venation) and a solid dark stigma on the forewing. Built with nh_b3_insects_fossil_kit.hymenopteran. Faces -Y, pivot at the body centre.

Output: Assets/Resources/Models/Species/Triassoxyela.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402

P = dict(
    head_r=0.055, thorax_r=0.065, gaster_r=0.07, gaster_len=0.40, g_start=1.0, rings=7,
    head=(0.14, 0.10, 0.07), thorax=(0.62, 0.38, 0.16), gaster=(0.55, 0.33, 0.14), band=(0.20, 0.13, 0.08),
    antenna=(0.12, 0.09, 0.06), ant_len=0.30, ant_curl=0.25, ant_beads=True, mandibles=True,
    leg=(0.62, 0.48, 0.25), ovipositor=0.07,
    fore=(0.62, 0.20, -0.08), hind=(0.50, 0.15, 0.16),
    fore_col=k.hymen_wing((0.66, 0.62, 0.50), (0.35, 0.25, 0.14), (0.12, 0.08, 0.05)),
    hind_col=k.hymen_wing((0.72, 0.68, 0.56), (0.35, 0.25, 0.14), (0.72, 0.68, 0.56)),
    clear=True, vein=(0.24, 0.16, 0.09), vein_w=0.0020,
    fore_ven=dict(preset="sparse", n_long=7, forks=0.5, cross=0.10),
    hind_ven=dict(preset="sparse", n_long=5, forks=0.4, cross=0.13),
)

if __name__ == "__main__":
    nh.run(lambda: k.hymenopteran("Triassoxyela", P), "Triassoxyela", background=(0.20, 0.28, 0.18),
           views=((35, 30), (0, 80), (-90, 8)))
