"""
Procedural Carolinites genacinaca (Early-Middle Ordovician telephinid trilobite, found
round the world) for map colonies (Swim style).

An open-water trilobite: a small cephalon almost taken over by two huge, bulging,
kidney-shaped compound eyes that wrap round its sides and gave it near all-round vision; a
narrow, swollen glabella between them, short genal spines, a thorax of thirteen narrow,
slightly spined segments and a small pygidium. Pale, translucent grey-tan, darker eyes
with a lattice of lenses. Built with nh_ord_trilobite.py (+ nh_dev_spiny extras). Faces -Y,
pivot at the body centre.

Usage:
  blender --background --python tools/blender/carolinites_genacinaca.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CarolinitesGenacinaca.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402
import nh_dev_spiny as sp  # noqa: E402

SPEC = tri.Spec(
    name="CarolinitesGenacinaca",
    length=1.5, segments=13, ceph_frac=0.30, pyg_frac=0.12,
    ceph_w=0.46, thorax_w=0.42, thorax_w_back=0.36, pyg_w=0.30,
    ceph_p=2.0, ceph_q=2.0,
    dome=0.08, axis_frac=0.32, axis_h=0.08, pyg_ribs=3,
    glab_w=0.30, glab_front=1.35, glab_len=0.95, glab_h=0.15, glab_furrows=0,
    eye_size=0.0, genal_spine=0.62, genal_spread=0.10, genal_r=0.032, genal_curve=0.14,
    pleural_spine=0.03, pleural_back=0.75, pleural_r=0.016,
    border=0.06, rows_seg=3, antenna=0.16,
    shell=(0.62, 0.56, 0.46), shell_light=(0.82, 0.77, 0.66),
    axis=(0.54, 0.46, 0.36), groove=(0.26, 0.22, 0.17), under=(0.55, 0.50, 0.42),
)


def extras(mb, body):
    # huge kidney-shaped eyes on the front corners of the cephalon, bulging out past the
    # margin and down below it (all-round vision; McCormick & Fortey 1998)
    y_eye = body.y_ceph - 0.48 * (body.y_ceph - body.y_front)
    for sx in (-1, 1):
        x = sx * body.half_width(y_eye) * 0.80
        c = (x, y_eye, body.height(x, y_eye) * 0.45)
        def col(co, n, sx=sx):
            # lattice of lenses on a dark eye
            k = 0.5 + 0.25 * (math.sin(co.y * 140) + math.sin((co.z + co.x * sx) * 140))
            base = (0.22, 0.20, 0.16) if n.x * sx > -0.2 else (0.30, 0.27, 0.22)
            return nh.lerp(base, (0.40, 0.36, 0.28), 0.6 * nh.smoothstep(0.7, 1.0, k))
        mb.add(nh.uv_ellipsoid(c, (0.13, 0.22, 0.14), 22, 14,
                               deform=lambda v, sx=sx: 1.0 - 0.12 * max(0.0, -v.x * sx)), col)
    # long pygidial (axial) spine, curving up and back
    z0 = body.height(0.0, body.y_back - 0.04)
    y0 = body.y_back - 0.06
    mb.add(nh.tube([(0, y0, z0), (0, y0 + 0.14, z0 + 0.03), (0, y0 + 0.28, z0 + 0.10), (0, y0 + 0.40, z0 + 0.20)],
                   [0.035, 0.026, 0.016, 0.0], sides=8), (0.62, 0.56, 0.46))


if __name__ == "__main__":
    nh.run(lambda: sp.build(SPEC, extras), SPEC.name, **tri.VIEWS)
