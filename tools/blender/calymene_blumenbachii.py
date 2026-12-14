"""
Procedural Calymene blumenbachii (the "Dudley Bug", a mid-Silurian (Wenlock) trilobite
from the Wenlock Limestone of Dudley, England, about 6 cm long) for map colonies.

A semicircular cephalon without genal spines and a tall, bell-shaped glabella cut
into three pairs of rounded side lobes; small eyes on the cheeks; thirteen thoracic
segments with a strongly raised axis; a small rounded pygidium with six axial rings.
Grey-brown. Built with nh_ord_trilobite.py, with the strongly arched
CalymeneBody relief copied from flexicalymene_meeki.py (same family).
Faces -Y, pivot at the body centre (Swim style, like the other trilobites).

Usage:
  blender --background --python tools/blender/calymene_blumenbachii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CalymeneBlumenbachii.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402


class CalymeneBody(tri.Body):
    """Species-only relief: a strongly arched, trilobed shield. On top of the default dome, the
    pleural fields stay nearly level beside the axis and bend down steeply outside the fulcrum
    (about half-way out), and the cheeks fall away the same way, so the cross-section is a high
    rounded arch rather than a flat brim."""

    def height(self, x, y):
        h = super().height(x, y)  # includes the builder's vault (arched pleurae)
        if y < self.y_ceph:
            # deep axial furrow round the bell-shaped glabella and deeper lateral furrows
            # cutting it into three pairs of rounded lobes
            g = self.glabella(x, y)
            h -= 0.035 * math.exp(-((g - 0.45) / 0.3) ** 2) * (1.0 if g < 0.95 else 0.0)
            clen = (self.y_ceph - self.y_front) * self.s.glab_len
            t = (self.y_ceph - y) / clen
            if g > 0.05 and 0.1 < t < 0.8:
                f = t * (self.s.glab_furrows + 1.2)
                d = min(f - math.floor(f), 1 - (f - math.floor(f)))
                side = nh.smoothstep(0.3, 0.8, abs(x) / max(self.s.ceph_w * self.s.glab_w, 1e-3))
                h -= 0.065 * math.exp(-(d / 0.12) ** 2) * side * g   # deeper: Calymene's bulbous glabellar lobes
        return h


GENIC = 0.20

SPEC = tri.Spec(
    name="CalymeneBlumenbachii",
    length=1.6, segments=13, ceph_frac=0.30, pyg_frac=0.17,
    ceph_w=0.50, thorax_w=0.48, thorax_w_back=0.31, pyg_w=0.27,
    ceph_p=2.0, ceph_q=2.2, pyg_p=2.0, pyg_q=1.8,
    dome=0.10, axis_frac=0.36, axis_h=0.11, pyg_axis=0.85, pyg_ribs=5,
    glab_w=0.38, glab_front=0.68, glab_len=0.82, glab_h=0.17, glab_furrows=3,
    eye_size=0.6, eye_x=0.62, eye_y=0.5, eye_h=0.03,
    genal_spine=0.0, border=0.12, rows_seg=4, cols=36, rows_ceph=22,
    body_class=CalymeneBody, vault=GENIC, vault_fulcrum=0.45,
    shell=(0.34, 0.31, 0.27), shell_light=(0.54, 0.50, 0.44),
    axis=(0.46, 0.42, 0.36), groove=(0.16, 0.14, 0.11), under=(0.40, 0.36, 0.31),
)

if __name__ == "__main__":
    nh.run(lambda: tri.build(SPEC), SPEC.name, **tri.VIEWS)
