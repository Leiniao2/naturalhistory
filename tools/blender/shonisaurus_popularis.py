"""
Procedural Shonisaurus popularis (Late Triassic shastasaurid ichthyosaur) for the map
(Swim style).

A giant of about 15 m from the Late Triassic of Nevada, and a very different animal
from the later dolphin-shaped ichthyosaurs: a long, deep, rotund, almost whale-like
trunk, a long, narrow rostrum with a smooth (toothless) tip, a relatively small eye
with its sclerotic ring, four long, narrow flippers of nearly equal size (fore and
hind), only a small, low dorsal fin (its presence is uncertain), and a long tail with
just a gentle tail bend ending in a modest crescent fluke whose lower, bone-supported
lobe is the larger.

Built with the shared ichthyosaur recipe (nh_ichthyosaur.py): lofted body, flipper,
dorsal and fluke slabs fused into one seamless surface (nh_model.MeshBuilder.fuse),
then repainted with countershading (dark brown-grey back, warm grey flanks, pale
belly) and blotchy mottling. Colours are speculative. Crisp eyes, sclerotic plates and
nostrils on top.

Usage:
  blender --background --python tools/blender/shonisaurus_popularis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ShonisaurusPopularis.fbx
Pivot at the body centre, faces -Y, back up (+Z). About 2 units long.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ichthyosaur as ich  # noqa: E402

# Sleek build (2026-12-13, model-iterate "Not boxy"), the recipe of shonisaurus_sikanniensis.py with
# the S. popularis shape: a deeper spindle (depth/length ~0.19 vs ~0.15), deepest just behind the
# forefins; a long rostrum (skull ~2.75 m of ~15 m); long, narrow, near-equal fore and hind flippers;
# a small low dorsal fin (as in Ugueto's 2022 restoration for Kelley et al.; presence uncertain); a
# crescent fluke with the larger, bone-supported lower lobe. Elliptical sections (section_n=2), foil
# flippers and fluke lobes (foil_fins).
# Review round (2026-12-13): deeper, rotund trunk kept deep to the hips (~0.21-0.22 L, Tamura/Bogdanov and
# Ugueto 2022) and longer flippers hanging steeply (fore ~0.24 L, hind ~0.22 L true length), longer snout.
SPEC = ich.IchthyosaurSpec(
    name="ShonisaurusPopularis",
    voxel=0.010, max_tris=18000,
    snout_len=0.34, snout_r=0.040, snout_tip_r=0.008,
    eye_r=0.026, head_h=0.074, head_w=0.064,
    body_h=0.200, belly_k=1.30, body_w=0.176, y_max=-0.14, rear_k=0.84,
    y_ped=0.72, ped_h=0.030, ped_w=0.020,
    tail_bend=12.0, y_bend=0.58,
    fore=(-0.40, 0.48, 0.086), fore_shape=0.20, fore_droop=50.0, fore_sweep=34.0,
    hind=(0.12, 0.43, 0.080), hind_shape=0.20, hind_droop=50.0, hind_sweep=38.0,
    dorsal=(0.02, 0.055, 0.20), dorsal_rake=0.6,
    fluke_up=0.13, fluke_down=0.20, fluke_sweep=0.24, fluke_chord=0.05, fluke_lunate=0.08,
    back=(0.23, 0.18, 0.13), flank=(0.50, 0.42, 0.33), belly=(0.87, 0.81, 0.70),
    fin=(0.17, 0.13, 0.10), mottle=(0.33, 0.26, 0.19), mottle_k=0.45,
    shade_line=-0.30, ring=(0.74, 0.68, 0.54), ring_plates=12,
    section_n=2.0, foil_fins=True, fin_thick=0.18, fin_curve=0.5, fin_res=(20, 10),
)


def build():
    return ich.build(SPEC)


if __name__ == "__main__":
    nh.run(build, "ShonisaurusPopularis", background=(0.05, 0.18, 0.24),
           views=((35, 25), (-90, 4), (90, 4), (30, 62), (180, -40)))
