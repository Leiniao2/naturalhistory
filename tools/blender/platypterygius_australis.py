"""
Procedural Platypterygius australis (Early-Late Cretaceous ophthalmosaurid ichthyosaur, ~7 m) for the map (Swim style).

One of the last ichthyosaurs: a robust, deep-bodied animal with a long, stout, toothed snout, broad paddle-like forefins made of several rows of bones, a dorsal fin and a crescent tail.
Built with the shared ichthyosaur recipe (nh_ichthyosaur.py). Colours are speculative.
Pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/platypterygius_australis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Platypterygius.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ichthyosaur as ich  # noqa: E402

SPEC = ich.IchthyosaurSpec(
    name="Platypterygius",
    voxel=0.012, max_tris=14000,
    snout_len=0.36, snout_r=0.040, snout_tip_r=0.008,
    eye_r=0.040, head_h=0.100, head_w=0.082,
    body_h=0.185, belly_k=1.12, body_w=0.150, y_max=-0.22, rear_k=0.60,
    y_ped=0.64, ped_h=0.030, ped_w=0.020,
    tail_bend=20.0, y_bend=0.50,
    fore=(-0.42, 0.42, 0.16), fore_shape=0.45, fore_droop=30.0, fore_sweep=36.0,
    hind=(0.10, 0.22, 0.10), hind_shape=0.35, hind_droop=34.0, hind_sweep=40.0,
    dorsal=(0.02, 0.15, 0.28), dorsal_rake=0.6,
    fluke_up=0.30, fluke_down=0.32, fluke_sweep=0.25, fluke_chord=0.08, fluke_lunate=0.13,
    back=(0.15, 0.16, 0.15), flank=(0.38, 0.38, 0.34), belly=(0.86, 0.84, 0.76),
    fin=(0.12, 0.12, 0.12), mottle=(0.24, 0.24, 0.22), mottle_k=0.30,
    shade_line=-0.20, ring=(0.55, 0.52, 0.42), ring_plates=14,
    section_n=2.0, foil_fins=True, fin_thick=0.18, fin_curve=0.45, fin_res=(18, 10),
)


def build():
    return ich.build(SPEC)


if __name__ == "__main__":
    nh.run(build, "Platypterygius", background=(0.05, 0.18, 0.24),
           views=((35, 25), (-90, 4), (90, 4), (30, 62), (180, -40)))
