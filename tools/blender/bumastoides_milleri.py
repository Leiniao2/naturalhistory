"""
Procedural Bumastoides milleri (Late Ordovician illaenid trilobite of eastern North America)
for map colonies (Swim style).

A smooth, rounded "bumastid" trilobite that lived dug into the sea floor: a near-oval shield
whose head and tail shields are almost featureless, very strongly vaulted, with the furrows
effaced so the three lobes barely show, ten short thoracic segments, a big semicircular
pygidium and small eyes set far back on the head. Its fore part is dusted with sediment where
it sat in its burrow. Built with nh_ord_trilobite.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/bumastoides_milleri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/BumastoidesMilleri.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402

SPEC = tri.Spec(
    name="BumastoidesMilleri",
    length=1.4, segments=10, ceph_frac=0.38, pyg_frac=0.36,
    ceph_w=0.50, thorax_w=0.49, thorax_w_back=0.485, pyg_w=0.50,
    ceph_p=2.0, ceph_q=2.0, pyg_p=2.2, pyg_q=2.0,
    dome=0.56, axis_frac=0.50, axis_h=0.03, pyg_axis=0.2, pyg_ribs=0,
    glab_w=0.40, glab_front=1.0, glab_len=0.7, glab_h=0.015,
    eye_size=0.6, eye_x=0.74, eye_y=0.22, eye_h=0.045, eye=(0.30, 0.23, 0.16),
    border=0.03, antenna=0.12, legs=False,
    rows_ceph=26, rows_seg=5, rows_pyg=20, cols=44,
    shell=(0.52, 0.40, 0.28), shell_light=(0.74, 0.62, 0.46),
    axis=(0.48, 0.36, 0.25), groove=(0.34, 0.25, 0.17), under=(0.42, 0.34, 0.26),
)

class BumastBody(tri.Body):
    """Species-only relief: an elliptical (not gothic-arch) cross-section and an arched side
    profile highest at the back of the cephalon, so the strongly vaulted shield reads as a
    round dome from the front and side, plus deeper axial furrows on the thorax."""

    def envelope(self, y):
        L = self.s.length / 2
        y0 = -0.10 * L
        v = (y - y0) / (L + y0) if y < y0 else (y - y0) / (L - y0)
        return max(0.0, 1.0 - abs(v) ** 2.6) ** 0.5

    def height(self, x, y):
        w = self.half_width(y)
        u = min(1.0, abs(x) / w)
        q = max(0.0, 1.0 - u ** 2)
        h = super().height(x, y) + self.s.dome * self.envelope(y) * (q ** 0.5 - q ** 0.7)
        aw = self.axis_width(y)
        if aw > 0:
            h -= 0.022 * math.exp(-((abs(x) - aw * 1.08) / 0.03) ** 2) * (1.0 if y < self.y_pyg else 0.4)
        return h


SPEC.body_class = BumastBody

if __name__ == "__main__":
    nh.run(lambda: tri.build(SPEC), SPEC.name, **tri.VIEWS)
