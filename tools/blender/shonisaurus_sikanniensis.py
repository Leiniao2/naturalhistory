"""
Procedural Shonisaurus sikanniensis (Late Triassic shastasaurid ichthyosaur, reassigned
to Shastasaurus in 2011) for the map (Swim style).

The longest marine reptile known from a reasonably complete skeleton, about 21 m, from
the middle Norian Pardonet Formation of British Columbia. Very slender (a ribcage under 2 m
deep for over 7 m between the flippers): a spindle-shaped trunk deepest just behind the
forefins, a small skull with a short, toothless, tapering snout, a modest eye with its
sclerotic ring, long narrow fore- and hindfins of nearly equal length, no dorsal fin, and a
long tail with a weak tail bend ending in a small fluke whose upper lobe is less developed.
(Dossier: tools/dossiers/animals/shonisaurus_sikanniensis.md.)

Built with the shared ichthyosaur recipe (nh_ichthyosaur.py) and its opt-in sleek build (see
the comment above SPEC): an elliptical lofted body fused into one surface, separate lofted foil
flippers and a two-lobed crescent foil fluke (nh_model.MeshBuilder.fuse for the body), then
repainted with countershading (dark blue-slate back, a faint darker flank band, a
pale belly) and light mottling. Colours are speculative. Crisp eyes, sclerotic plates
and nostrils on top.

Usage:
  blender --background --python tools/blender/shonisaurus_sikanniensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ShonisaurusSikanniensis.fbx
Pivot at the body centre, faces -Y, back up (+Z). About 2 units long.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ichthyosaur as ich  # noqa: E402

# Sleek-ichthyosaur recipe (2026-12-12, model-iterate "Not boxy"; reusable for S. popularis and other
# ichthyosaurs through nh_ichthyosaur's opt-in fields):
#  - section_n=2.0: a true elliptical cross-section (the default 2.2 superellipse gives shoulders);
#  - a spindle profile: deepest just behind the forefins (y_max), tapering to the tail stock from
#    there on (rear_k < 0.66), the skull lower than the trunk so the head runs into the body;
#  - foil_fins=True: flippers and fluke are separate lofted foils (foil_shell) instead of slabs fused
#    into the body. A voxel remesh fattens anything thinner than ~2 voxels, which made the old fins
#    thick square plates. Flipper: elliptical planform, slight bulge behind the root (fore_shape),
#    rounded tip trailing back (fin_curve), NACA 00xx section fin_thick thick at the root. Fluke:
#    two foil lobes swept back from the tail stock, convex leading edges (fluke_lunate) meeting
#    in a notch = a crescent; the lower lobe longer (tail bend into it).
SPEC = ich.IchthyosaurSpec(
    name="ShonisaurusSikanniensis",
    voxel=0.010, max_tris=16000,
    snout_len=0.24, snout_r=0.044, snout_tip_r=0.010,
    eye_r=0.016, head_h=0.060, head_w=0.054,
    body_h=0.128, belly_k=1.18, body_w=0.118, y_max=-0.16, rear_k=0.56,
    y_ped=0.74, ped_h=0.030, ped_w=0.020,
    tail_bend=12.0, y_bend=0.60,
    fore=(-0.46, 0.36, 0.075), fore_shape=0.22, fore_droop=36.0, fore_sweep=40.0,
    hind=(0.08, 0.30, 0.066), hind_shape=0.22, hind_droop=38.0, hind_sweep=44.0,
    dorsal=None,
    fluke_up=0.11, fluke_down=0.18, fluke_sweep=0.26, fluke_chord=0.05, fluke_lunate=0.08,
    back=(0.11, 0.15, 0.20), flank=(0.33, 0.39, 0.45), belly=(0.84, 0.86, 0.85),
    fin=(0.09, 0.12, 0.16), mottle=(0.20, 0.25, 0.31), mottle_k=0.25,
    stripe=(0.16, 0.20, 0.26), shade_line=-0.25, ring=(0.72, 0.70, 0.60), ring_plates=12,
    section_n=2.0, foil_fins=True, fin_thick=0.18, fin_curve=0.5, fin_res=(20, 10),
)


def build():
    return ich.build(SPEC)


if __name__ == "__main__":
    nh.run(build, "ShonisaurusSikanniensis", background=(0.05, 0.18, 0.24),
           views=((35, 25), (-90, 4), (90, 4), (30, 62), (180, -40)))
