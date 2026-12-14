"""
Procedural Mixosaurus cornalianus (Middle Triassic mixosaurid ichthyosaur, ~1 m) for the
map (Swim style).

A small, common ichthyosaur of the Anisian-Ladinian seas of Monte San Giorgio (about 242
million years ago), and one of the first known with a tall, triangular dorsal fin, as
soft-tissue outlines show. A slim body, a long, narrow, toothed snout, big eyes, front
flippers clearly larger than the hind ones, and a tail with a distinct downward bend
carrying a lower lobe and a smaller, fleshy upper lobe, half-way between the eel-like
early ichthyosaurs and the tuna-shaped later ones. Built with the shared ichthyosaur
recipe (nh_ichthyosaur.py). Countershaded blue-grey (speculative).
Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/mixosaurus_cornalianus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mixosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ichthyosaur as ich  # noqa: E402

# Sleek build (2026-12-13, model-iterate "Not boxy"; the recipe of shonisaurus_sikanniensis.py through
# nh_ichthyosaur's opt-in fields): elliptical sections (section_n=2), foil flippers and fluke lobes
# (foil_fins). Mixosaurus shape (Renesto et al. 2020 soft-tissue outline; Wikipedia skeletal): a slim
# spindle trunk (depth/length ~0.16), big skull (~0.22 of length) with a long narrow snout and a large
# eye; a tall, back-raked dorsal fin over mid-trunk; broad forefins (~0.13 L), small hindfins (~0.08 L);
# a long tail ending in a LOW fin: a bone-supported lower lobe and a small fleshy upper flag, not the
# full crescent of later ichthyosaurs.
SPEC = ich.IchthyosaurSpec(
    name="Mixosaurus",
    voxel=0.010, max_tris=8000,
    snout_len=0.30, snout_r=0.030, snout_tip_r=0.006,
    eye_r=0.046, head_h=0.080, head_w=0.066,
    body_h=0.145, belly_k=1.22, body_w=0.120, y_max=-0.22, rear_k=0.60,
    y_ped=0.84, ped_h=0.022, ped_w=0.015,
    tail_bend=14.0, y_bend=0.72,
    fore=(-0.42, 0.33, 0.105), fore_shape=0.30, fore_droop=34.0, fore_sweep=40.0,
    hind=(0.10, 0.20, 0.068), hind_shape=0.28, hind_droop=38.0, hind_sweep=46.0,
    dorsal=(-0.06, 0.18, 0.30), dorsal_rake=0.55,
    fluke_up=0.08, fluke_down=0.12, fluke_sweep=0.17, fluke_chord=0.05, fluke_lunate=0.02,
    back=(0.16, 0.20, 0.26), flank=(0.40, 0.46, 0.52), belly=(0.88, 0.88, 0.84),
    fin=(0.12, 0.15, 0.20), mottle=(0.26, 0.30, 0.36), mottle_k=0.35,
    shade_line=-0.10, ring=(0.75, 0.70, 0.55), ring_plates=13,
    section_n=2.0, foil_fins=True, fin_thick=0.18, fin_curve=0.45, fin_res=(16, 9),
)


def build():
    return ich.build(SPEC)


if __name__ == "__main__":
    nh.run(build, "Mixosaurus", background=(0.05, 0.18, 0.24), views=((35, 25), (-90, 4), (90, 4), (30, 62), (180, -40)))
