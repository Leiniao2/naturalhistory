"""
Procedural Cartorhynchus lenticarpus (Early Triassic ichthyosauriform, ~40 cm).

A tiny early relative of the ichthyosaurs from Anhui, China, about 248 million years old
(Motani et al. 2015): a short, blunt, constricted snout (it probably sucked in soft prey), a
big orbit, a short, stout, broad-ribbed trunk, large flippers with flexible wrists that may
have let it crawl ashore like a seal, and a long tapering tail without the later
ichthyosaurs' fish-like fin. Faces -Y, pivot at the body centre (swimmer).

Built (2026-12-13, model-iterate "Not boxy") with the sleek recipe of shonisaurus_sikanniensis.py
through nh_ichthyosaur's opt-in fields: an elliptical lofted body (section_n=2) and separate
foil flippers (foil_fins), but no dorsal fin and NO tail fluke (build() below skips it): the
tail simply tapers to a point. Colours are speculative (dark grey back, pale belly).

Output: Assets/Resources/Models/Species/Cartorhynchus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ichthyosaur as ich  # noqa: E402

# Proportions from the BMNHC mount and Motani et al. 2015 / N. Tamura restoration: skull ~0.16 of
# length with a short snout (~0.05 L), trunk depth ~0.14 L and about as wide as deep (broad, thick
# ribs), the deepest point well forward; tail ~0.5 L, tapering to a point; forefin ~0.17 L, a broad
# paddle curving back; hindfin ~0.12 L.
SPEC = ich.IchthyosaurSpec(
    name="Cartorhynchus",
    voxel=0.009, max_tris=7000,
    snout_len=0.11, snout_r=0.040, snout_tip_r=0.013,
    eye_r=0.050, head_h=0.088, head_w=0.082,
    body_h=0.128, belly_k=1.18, body_w=0.132, y_max=-0.36, rear_k=0.50,
    y_ped=0.96, ped_h=0.008, ped_w=0.007,
    tail_bend=0.0, y_bend=0.90,
    fore=(-0.48, 0.37, 0.125), fore_shape=0.42, fore_droop=26.0, fore_sweep=36.0,
    hind=(0.00, 0.27, 0.095), hind_shape=0.38, hind_droop=30.0, hind_sweep=42.0,
    dorsal=None,
    back=(0.18, 0.20, 0.24), flank=(0.38, 0.40, 0.44), belly=(0.86, 0.86, 0.82),
    fin=(0.14, 0.15, 0.19), mottle=(0.12, 0.13, 0.16), mottle_k=0.35,
    shade_line=-0.20, ring=(0.70, 0.66, 0.54), ring_plates=12,
    section_n=2.0, foil_fins=True, fin_thick=0.18, fin_curve=0.55, fin_res=(16, 9),
)


def build():
    shape = ich.Ichthyosaur(SPEC)
    grey = (0.5, 0.5, 0.5)
    parts = nh.MeshBuilder()
    parts.add(ich.loft(-1.0, SPEC.y_ped + 0.02, 140, 40, shape.section), grey)
    for sg in (-1, 1):
        parts.add(shape.orbit(sg), grey)
    fused = parts.fuse(voxel=SPEC.voxel, smooth=6, smooth_factor=0.5, max_tris=SPEC.max_tris)
    shape.groove_mouth(fused)
    mb = nh.MeshBuilder()
    mb.add(fused, shape.colour)
    for sg in (-1, 1):   # foil flippers as their own shells; no fluke (none in Cartorhynchus)
        mb.add(shape.flipper_foil(sg, SPEC.fore, SPEC.fore_shape, SPEC.fore_droop, SPEC.fore_sweep), SPEC.fin)
        mb.add(shape.flipper_foil(sg, SPEC.hind, SPEC.hind_shape, SPEC.hind_droop, SPEC.hind_sweep), SPEC.fin)
        shape.eye(mb, sg)
        shape.nostril(mb, sg)
    obj = mb.to_object(SPEC.name, roughness=0.45)
    ich.centre(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Cartorhynchus", background=(0.05, 0.18, 0.24),
           views=((35, 25), (-90, 4), (90, 4), (30, 62), (180, -40)))
