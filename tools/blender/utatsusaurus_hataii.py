"""
Procedural Utatsusaurus hataii (Early Triassic basal ichthyopterygian, ~2.5-3 m) for the map (Swim style).

One of the earliest ichthyosaur relatives: a long, slim, eel-like body with a broad skull, a gently tapering snout with small blunt teeth, small paddles and a long low tail fin.
Built with the shared ichthyosaur recipe (nh_ichthyosaur.py). Colours are speculative.
Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/utatsusaurus_hataii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Utatsusaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ichthyosaur as ich  # noqa: E402

SPEC = ich.IchthyosaurSpec(
    name="Utatsusaurus",
    voxel=0.008, max_tris=10000,
    snout_len=0.24, snout_r=0.028, snout_tip_r=0.008,
    eye_r=0.022, head_h=0.065, head_w=0.060,
    body_h=0.095, belly_k=1.10, body_w=0.085, y_max=-0.10, rear_k=0.78,
    y_ped=0.84, ped_h=0.032, ped_w=0.016,
    tail_bend=4.0, y_bend=0.70,
    fore=(-0.38, 0.17, 0.07), fore_shape=0.25, fore_droop=40.0, fore_sweep=48.0,
    hind=(0.12, 0.15, 0.06), hind_shape=0.25, hind_droop=40.0, hind_sweep=48.0,
    dorsal=None,
    fluke_up=0.06, fluke_down=0.08, fluke_sweep=0.14, fluke_chord=0.06, fluke_lunate=0.02,
    back=(0.15, 0.17, 0.18), flank=(0.34, 0.36, 0.36), belly=(0.82, 0.80, 0.72),
    fin=(0.14, 0.16, 0.17), mottle=(0.22, 0.24, 0.25), mottle_k=0.28,
    shade_line=-0.15, ring=(0.62, 0.58, 0.46), ring_plates=11,
    section_n=2.0, foil_fins=True, fin_thick=0.18, fin_curve=0.45, fin_res=(18, 10),
)


def build():
    return ich.build(SPEC)


if __name__ == "__main__":
    nh.run(build, "Utatsusaurus", background=(0.05, 0.18, 0.24),
           views=((35, 25), (-90, 4), (90, 4), (30, 62), (180, -40)))
