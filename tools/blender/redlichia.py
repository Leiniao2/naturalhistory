"""
Procedural Redlichia rex (Cambrian redlichiid trilobite, Emu Bay Shale, up to ~25 cm).

Flat, long-oval trilobite about 1.5x longer than wide: a semicircular cephalon (~1/3 of the
length) with a forward-tapering, furrowed glabella, long crescent eyes and genal spines that
continue the border back and curve to near-parallel by the rear half of the thorax; fifteen
thoracic segments with short, backswept, gently sickle-curved pleural spines; an occipital spine and
tall axial spines on thoracic segments 4, 8 and 11 (after the life restorations); a tiny pygidium; antennae and leg tips.
Brownish-ochre with darker furrows. Built with nh_ord_trilobite.py (opt-in genal_curve /
pleural_curve). Faces -Y, pivot at the body centre (Swim style), seen mostly from above.

Sources: Holmes, Paterson & Garcia-Bellido 2020 (J. Syst. Palaeontol.) fossils SAM P54286;
Wikipedia "Redlichia" genus description. See tools/dossiers/animals/redlichia.md.

Usage:
  blender --background --python tools/blender/redlichia.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Redlichia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402

SPEC = tri.Spec(
    name="Redlichia",
    length=1.6, segments=15, ceph_frac=0.33, pyg_frac=0.035,
    ceph_w=0.53, thorax_w=0.47, thorax_w_back=0.22, pyg_w=0.08,
    ceph_p=2.2, ceph_q=1.8, pyg_p=1.5, pyg_q=1.5,
    dome=0.045, axis_frac=0.25, axis_h=0.08, pyg_axis=0.6, pyg_ribs=1,
    glab_w=0.27, glab_front=0.75, glab_len=0.88, glab_h=0.13, glab_furrows=3,
    eye_size=1.45, eye_x=0.42, eye_y=0.5,
    genal_spine=0.72, genal_spread=0.02, genal_r=0.034, genal_curve=0.05,
    pleural_spine=0.085, pleural_grow=0.06, pleural_back=0.95, pleural_r=0.02, pleural_curve=0.12,
    border=0.1, antenna=0.22, occipital_spine=0.3, rows_seg=3, rows_ceph=16,
    shell=(0.56, 0.38, 0.20), shell_light=(0.76, 0.58, 0.34),
    axis=(0.46, 0.28, 0.14), groove=(0.24, 0.14, 0.07), under=(0.42, 0.30, 0.18),
)

# Tall axial spines rising up and back from the thoracic axis, as in both independent life
# restorations (Katrina Kenny 2019 for Univ. Adelaide; Commons drawing), plus the genus'
# backward spine on the 11th segment: (segment, length, rise as a fraction of the length).
AXIAL_SPINES = [(4, 0.30, 0.75), (8, 0.26, 0.7), (11, 0.2, 0.45)]


def build():
    body = tri.Body(SPEC)
    orig = nh.MeshBuilder.to_object

    def with_axial_spine(self, name, **kw):
        for seg, ln, rise in AXIAL_SPINES:
            y = body.y_ceph + body.seg * (seg - 0.5)
            z = body.height(0.0, y)
            self.add(tri.spine((0, y - 0.02, z - 0.015), (0, y + ln * (1 - rise * 0.6), z + ln * rise),
                               0.022, flat=1.0), SPEC.shell)
        return orig(self, name, **kw)

    nh.MeshBuilder.to_object = with_axial_spine
    try:
        return tri.build(SPEC)
    finally:
        nh.MeshBuilder.to_object = orig


if __name__ == "__main__":
    nh.run(build, SPEC.name, **tri.VIEWS)
