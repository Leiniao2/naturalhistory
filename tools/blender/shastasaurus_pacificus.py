"""
Procedural Shastasaurus pacificus (Late Triassic shastasaurid ichthyosaur, ~8 m) for the map (Swim style).

A very slim, long-bodied ichthyosaur with a short, narrow, toothless snout, small body depth for its length, and long, narrow flippers of nearly equal size front and back; it had no dorsal fin.
Built with the shared ichthyosaur recipe (nh_ichthyosaur.py). Colours are speculative.
Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/shastasaurus_pacificus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Shastasaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ichthyosaur as ich  # noqa: E402

SPEC = ich.IchthyosaurSpec(
    name="Shastasaurus",
    voxel=0.010, max_tris=14000,
    snout_len=0.20, snout_r=0.030, snout_tip_r=0.010,
    eye_r=0.020, head_h=0.058, head_w=0.050,
    body_h=0.095, belly_k=1.20, body_w=0.085, y_max=-0.10, rear_k=0.70,
    y_ped=0.80, ped_h=0.028, ped_w=0.018,
    tail_bend=9.0, y_bend=0.66,
    fore=(-0.42, 0.30, 0.060), fore_shape=0.18, fore_droop=36.0, fore_sweep=44.0,
    hind=(0.18, 0.28, 0.058), hind_shape=0.18, hind_droop=38.0, hind_sweep=46.0,
    dorsal=None,
    fluke_up=0.09, fluke_down=0.14, fluke_sweep=0.22, fluke_chord=0.05, fluke_lunate=0.06,
    back=(0.12, 0.14, 0.18), flank=(0.32, 0.36, 0.41), belly=(0.84, 0.85, 0.83),
    fin=(0.10, 0.12, 0.16), mottle=(0.20, 0.24, 0.30), mottle_k=0.25,
    shade_line=-0.22, ring=(0.70, 0.68, 0.58), ring_plates=12,
    section_n=2.0, foil_fins=True, fin_thick=0.18, fin_curve=0.45, fin_res=(18, 10),
)


def build():
    return ich.build(SPEC)


if __name__ == "__main__":
    nh.run(build, "Shastasaurus", background=(0.05, 0.18, 0.24),
           views=((35, 25), (-90, 4), (90, 4), (30, 62), (180, -40)))
