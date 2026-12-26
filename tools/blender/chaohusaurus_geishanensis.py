"""
Procedural Chaohusaurus geishanensis (Early Triassic basal ichthyosauriform, ~0.8 m) for the map (Swim style).

A lizard-like, eel-bodied early ichthyosaur with a long trunk, small paddles with five digits, no dorsal fin and a long, low tail fin; it swam by undulating its whole body.
Built with the shared ichthyosaur recipe (nh_ichthyosaur.py). Colours are speculative.
Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/chaohusaurus_geishanensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Chaohusaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ichthyosaur as ich  # noqa: E402

SPEC = ich.IchthyosaurSpec(
    name="Chaohusaurus",
    voxel=0.006, max_tris=9000,
    snout_len=0.16, snout_r=0.030, snout_tip_r=0.008,
    eye_r=0.026, head_h=0.065, head_w=0.055,
    body_h=0.090, belly_k=1.10, body_w=0.080, y_max=-0.05, rear_k=0.80,
    y_ped=0.80, ped_h=0.036, ped_w=0.020,
    tail_bend=3.0, y_bend=0.70,
    fore=(-0.36, 0.17, 0.065), fore_shape=0.25, fore_droop=40.0, fore_sweep=50.0,
    hind=(0.10, 0.15, 0.06), hind_shape=0.25, hind_droop=40.0, hind_sweep=50.0,
    dorsal=None,
    fluke_up=0.06, fluke_down=0.07, fluke_sweep=0.12, fluke_chord=0.06, fluke_lunate=0.02,
    back=(0.22, 0.20, 0.14), flank=(0.40, 0.37, 0.28), belly=(0.80, 0.77, 0.66),
    fin=(0.20, 0.18, 0.13), mottle=(0.30, 0.27, 0.19), mottle_k=0.30,
    shade_line=-0.10, ring=(0.60, 0.56, 0.42), ring_plates=11,
    section_n=2.0, foil_fins=True, fin_thick=0.18, fin_curve=0.45, fin_res=(18, 10),
)


def build():
    return ich.build(SPEC)


if __name__ == "__main__":
    nh.run(build, "Chaohusaurus", background=(0.05, 0.18, 0.24),
           views=((35, 25), (-90, 4), (90, 4), (30, 62), (180, -40)))
