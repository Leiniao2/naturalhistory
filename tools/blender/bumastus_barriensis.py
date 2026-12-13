"""
Procedural Bumastus barriensis (a smooth, rounded illaenid trilobite, about 8-10 cm long,
from the Wenlock Limestone of Dudley and the Silurian reefs of England) for map
colonies.

The "smooth trilobite": its shell is so effaced that the head and tail shields are
almost featureless, highly vaulted domes, with no visible glabella or tail rings; big
crescent eyes far back on the head; a short thorax of ten segments with a very wide
axis; a large, rounded, smooth tail shield as big as the head. It lived nestled in the
reef, head and tail curled for protection. Built with nh_ord_trilobite.py like
Bumastoides milleri, with an elongate oval outline (width ~0.57 of length), a very wide
thoracic axis, and large eyes set far back on the cephalon.
Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/bumastus_barriensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BumastusBarriensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402

# Proportions: NHM London B. barriensis (Commons), Bumastus niagarensis drawing and B. ioxus
# (Wikipedia): elongate oval, width / length ~0.55-0.6; cephalon ~0.36 and pygidium ~0.36 of
# the length; strongly vaulted (height ~0.35 of length when outstretched); thoracic axis ~0.6
# of the thorax width with faint axial furrows; eyes crescentic, far back (just in front of
# the posterior margin) and well out on the cheeks.
SPEC = tri.Spec(
    name="BumastusBarriensis",
    length=1.5, segments=10, ceph_frac=0.36, pyg_frac=0.36,
    ceph_w=0.425, thorax_w=0.415, thorax_w_back=0.41, pyg_w=0.425,
    ceph_p=2.1, ceph_q=2.0, pyg_p=2.2, pyg_q=2.0,
    dome=0.50, axis_frac=0.60, axis_h=0.025, pyg_axis=0.15, pyg_ribs=0,
    glab_w=0.45, glab_front=1.0, glab_len=0.6, glab_h=0.010,
    eye_size=0.85, eye_x=0.76, eye_y=0.16, eye_h=0.05, eye=(0.28, 0.21, 0.14),
    border=0.025, antenna=0.12, legs=False,
    rows_ceph=26, rows_seg=5, rows_pyg=20, cols=44,
    shell=(0.62, 0.50, 0.36), shell_light=(0.82, 0.72, 0.56),
    axis=(0.56, 0.44, 0.31), groove=(0.34, 0.25, 0.17), under=(0.46, 0.37, 0.27),
)


class BumastusBody(tri.Body):
    """Elliptical cross-section and an arched side profile highest at the back of the
    cephalon (as in bumastoides_milleri.py), with faint axial furrows on the thorax only."""

    def envelope(self, y):
        L = self.s.length / 2
        y0 = -0.08 * L
        v = (y - y0) / (L + y0) if y < y0 else (y - y0) / (L - y0)
        return max(0.0, 1.0 - abs(v) ** 2.6) ** 0.5

    def height(self, x, y):
        w = self.half_width(y)
        u = min(1.0, abs(x) / w)
        q = max(0.0, 1.0 - u ** 2)
        h = super().height(x, y) + self.s.dome * self.envelope(y) * (q ** 0.5 - q ** 0.7)
        aw = self.axis_width(y)
        if aw > 0:
            h -= 0.016 * math.exp(-((abs(x) - aw * 1.05) / 0.03) ** 2) * (1.0 if y < self.y_pyg else 0.3)
        return h


SPEC.body_class = BumastusBody

if __name__ == "__main__":
    nh.run(lambda: tri.build(SPEC), SPEC.name, **tri.VIEWS)
