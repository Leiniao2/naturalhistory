"""
Procedural Proplebeia dominicana (Early Miocene Dominican amber, about 18 million years old; a
stingless bee) for map colonies (Swarm style).

A tiny, stocky stingless bee about 4 mm long: a broad dark head with large eyes and elbowed
antennae, a rounded, hairy, dark brown thorax, a short, rounded gaster with pale bands, and
broad hind legs carrying lumps of pollen or sticky tree resin in their baskets; clear, see-through
wings (nh_model.WING_ALPHA) with the weak, reduced venation of stingless bees (a few veins
near the front, nh_venation "sparse") and a solid dark stigma. Built with nh_b3_insects_fossil_kit.hymenopteran.
Faces -Y, pivot at the body centre.

Output: Assets/Resources/Models/Species/Proplebeia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402

P = dict(
    head_r=0.075, thorax_r=0.095, gaster_r=0.10, gaster_len=0.25, g_start=0.9, rings=5,
    head=(0.12, 0.09, 0.06), thorax=(0.26, 0.18, 0.10), gaster=(0.20, 0.13, 0.07), band=(0.62, 0.48, 0.26),
    eye=(0.05, 0.04, 0.03), antenna=(0.12, 0.09, 0.06), ant_len=0.22, ant_curl=0.4,
    leg=(0.20, 0.14, 0.08), leg_r=0.012, pollen=(0.86, 0.62, 0.18),
    fore=(0.55, 0.19, -0.05), hind=(0.42, 0.14, 0.10),
    fore_col=k.hymen_wing((0.78, 0.76, 0.70), (0.30, 0.24, 0.16), (0.20, 0.14, 0.08)),
    hind_col=k.hymen_wing((0.80, 0.78, 0.72), (0.30, 0.24, 0.16), (0.80, 0.78, 0.72)),
    clear=True, vein=(0.30, 0.24, 0.16), vein_w=0.0020,
    fore_ven=dict(preset="sparse", n_long=4, cross=0.22), hind_ven=dict(preset="sparse", n_long=3, cross=0.3),
    voxel=0.008,
)

if __name__ == "__main__":
    nh.run(lambda: k.hymenopteran("Proplebeia", P), "Proplebeia", background=(0.36, 0.26, 0.10),
           views=((35, 30), (0, 80), (-90, 8)))
