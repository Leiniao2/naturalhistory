"""
Procedural Cymbospondylus youngorum (Middle Triassic giant ichthyosaur, ~17 m) for the
map (Swim style).

A colossal early ichthyosaur from the 246-million-year-old Fossil Hill Member of
Nevada, described in 2021: its skull alone was about 2 metres long, and it reached
whale size less than three million years after the first ichthyosaurs appeared. Unlike
later ichthyosaurs it was long and slender, almost eel-like, with a long tail lacking a
strong tail bend and only a low fin at its end, no tall dorsal fin, small flippers, and
a long, narrow snout full of conical teeth for seizing squid-like animals and fish.
Built with the shared ichthyosaur recipe (nh_ichthyosaur.py). Countershaded dark
brown-grey with mottling (speculative). Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/cymbospondylus_youngorum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Cymbospondylus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ichthyosaur as ich  # noqa: E402

# Sleek build (2026-12-13, model-iterate "Not boxy"; the recipe of shonisaurus_sikanniensis.py through
# nh_ichthyosaur's opt-in fields): elliptical sections (section_n=2), foil flippers and fluke lobes
# (foil_fins). Cymbospondylus shape (Sander et al. 2021; Wikipedia): a long, slender trunk
# (depth/length ~0.11), a big skull (~2 m of ~17 m, ~0.12), small flippers (the hind ones smaller),
# no dorsal fin, and a long, gradually tapering tail with a weak bend ending in a low fin whose
# vertebra-supported lower lobe is the larger.
SPEC = ich.IchthyosaurSpec(
    name="Cymbospondylus",
    voxel=0.009, max_tris=16000,
    snout_len=0.17, snout_r=0.032, snout_tip_r=0.008,
    eye_r=0.022, head_h=0.058, head_w=0.052,
    body_h=0.118, belly_k=1.20, body_w=0.098, y_max=-0.28, rear_k=0.60,
    y_ped=0.86, ped_h=0.020, ped_w=0.014,
    tail_bend=8.0, y_bend=0.70,
    fore=(-0.50, 0.24, 0.080), fore_shape=0.28, fore_droop=46.0, fore_sweep=42.0,
    hind=(0.08, 0.17, 0.062), hind_shape=0.28, hind_droop=48.0, hind_sweep=46.0,
    dorsal=None,
    fluke_up=0.050, fluke_down=0.100, fluke_sweep=0.14, fluke_chord=0.05, fluke_lunate=0.03,
    back=(0.20, 0.17, 0.14), flank=(0.44, 0.39, 0.33), belly=(0.86, 0.82, 0.74),
    fin=(0.15, 0.12, 0.10), mottle=(0.30, 0.25, 0.20), mottle_k=0.50,
    shade_line=-0.25, ring=(0.72, 0.66, 0.52), ring_plates=12,
    section_n=2.0, foil_fins=True, fin_thick=0.18, fin_curve=0.5, fin_res=(20, 10),
)


def build():
    return ich.build(SPEC)


if __name__ == "__main__":
    nh.run(build, "Cymbospondylus", background=(0.05, 0.18, 0.24), views=((35, 25), (-90, 4), (90, 4), (30, 62), (180, -40)))
