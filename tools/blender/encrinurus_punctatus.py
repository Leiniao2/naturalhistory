"""
Procedural Encrinurus punctatus (mid-Silurian "strawberry-headed" trilobite from the
Wenlock Limestone of England and Gotland, about 5 cm long) for map colonies.

A cephalon and club-shaped glabella covered in coarse tubercles, small eyes raised on
short stalks, short genal spines, twelve thoracic segments with blunt pleural tips and
a long triangular pygidium whose axis carries many more rings than the pleural fields
have ribs. Reddish-tan. Built with nh_ord_trilobite.py (arched body, tubercle extras).
Faces -Y, pivot at the body centre (Swim style, like the other trilobites).

Usage:
  blender --background --python tools/blender/encrinurus_punctatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EncrinurusPunctatus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402

ARCH = 0.15


def tubercles(mb, body):
    """The 'strawberry' head: large round tubercles packed over the bulbous glabella, a few
    smaller ones on the fixed cheeks."""
    y0, y1 = body.y_front + 0.03, body.y_ceph - 0.03
    k = 0
    for j in range(13):
        y = y0 + (y1 - y0) * j / 12
        for i in range(-7, 8):
            x = i * 0.034 + (0.017 if j % 2 else 0.0)
            g = body.glabella(x, y)
            if g > 0.35:
                r = 0.017
            elif abs(x) < body.half_width(y) * 0.8 and (i + j) % 3 == 0 and j > 2:
                r = 0.011
            else:
                continue
            k += 1
            z = body.height(x, y)
            mb.add(nh.uv_ellipsoid((x, y, z + r * 0.35), (r, r, r * 0.8), 5, 3), SPEC.shell_light)


SPEC = tri.Spec(
    name="EncrinurusPunctatus",
    length=1.6, segments=12, ceph_frac=0.31, pyg_frac=0.30,
    ceph_w=0.47, thorax_w=0.45, thorax_w_back=0.33, pyg_w=0.31,
    ceph_p=2.2, ceph_q=1.8, pyg_p=1.3, pyg_q=1.1,
    dome=0.09, axis_frac=0.30, axis_h=0.10, pyg_axis=0.92, pyg_ribs=9,
    glab_w=0.26, glab_front=1.7, glab_len=0.95, glab_h=0.17, glab_furrows=2,
    eye_size=0.8, eye_x=0.58, eye_y=0.45, eye_h=0.03, eye_stalk=0.06,
    genal_spine=0.12, genal_spread=0.08,
    border=0.10, rows_seg=4, cols=36, rows_ceph=22, rows_pyg=16,
    vault=ARCH, extras=lambda mb, body: tubercles(mb, body),   # builder vault = arched pleurae
    shell=(0.52, 0.40, 0.30), shell_light=(0.72, 0.60, 0.46),
    axis=(0.58, 0.45, 0.33), groove=(0.20, 0.14, 0.10), under=(0.44, 0.34, 0.25),
)

if __name__ == "__main__":
    nh.run(lambda: tri.build(SPEC), SPEC.name, **tri.VIEWS)
