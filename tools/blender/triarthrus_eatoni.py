"""
Procedural Triarthrus eatoni (Late Ordovician olenid trilobite, New York; famous for the
pyritized specimens of Beecher's Trilobite Bed that keep their legs and antennae) for map
colonies (Swim style).

A small, flat, rather parallel-sided trilobite: a semicircular cephalon with a long,
parallel-sided glabella crossed by three pairs of furrows, tiny eyes, short genal angles;
a long thorax of fourteen narrow segments and a tiny pygidium. The long antennae and the
paired legs that peek out all round are what made it famous. Brassy gold, like the pyrite
the fossils are preserved in. Built with nh_ord_trilobite.py. Faces -Y, pivot at the
body centre.

Usage:
  blender --background --python tools/blender/triarthrus_eatoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TriarthrusEatoni.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402
import nh_dev_spiny as sp  # noqa: E402

SPEC = tri.Spec(
    name="TriarthrusEatoni",
    length=1.6, segments=14, ceph_frac=0.25, pyg_frac=0.07,
    ceph_w=0.44, thorax_w=0.43, thorax_w_back=0.19, pyg_w=0.11,
    ceph_p=2.2, ceph_q=2.0, pyg_p=2.0, pyg_q=2.0,
    dome=0.07, axis_frac=0.33, axis_h=0.07, pyg_axis=0.8, pyg_ribs=2,
    glab_w=0.34, glab_front=0.9, glab_len=0.88, glab_h=0.09, glab_furrows=3,
    eye_size=0.45, eye_x=0.6, eye_y=0.55, eye_h=0.02,
    genal_spine=0.06, genal_spread=0.05, border=0.10, rows_seg=3, antenna=0.0, legs=False,
    shell=(0.50, 0.44, 0.36), shell_light=(0.70, 0.63, 0.52),
    axis=(0.56, 0.49, 0.40), groove=(0.24, 0.20, 0.16), under=(0.42, 0.36, 0.30),
    leg=(0.58, 0.44, 0.38),
)


def extras(mb, body):
    yf = body.y_front
    gold = (0.46, 0.38, 0.30)   # antennae (life colour, not the pyrite)
    for sx in (-1, 1):
        # long antennae reaching forward, close together, tips diverging (Beecher fossils, ref 3)
        pts = [(sx * 0.06, yf + 0.06, -0.02), (sx * 0.08, yf - 0.14, -0.014), (sx * 0.10, yf - 0.36, -0.006),
               (sx * 0.15, yf - 0.56, 0.0), (sx * 0.24, yf - 0.72, 0.004)]
        mb.add(nh.tube(pts, [0.016, 0.013, 0.010, 0.007, 0.0], sides=5), gold)
        # biramous legs fringing the shield (Beecher's pyritized specimens, refs 2-3):
        # a walking leg (endopod) and a feathery exopod shaft above it, both past the margin
        ys = [body.y_front + 0.10, body.y_front + 0.22, body.y_front + 0.32]
        ys += [body.y_ceph + body.seg * (k + 0.5) for k in range(SPEC.segments)]
        ys += [body.y_back - 0.08, body.y_back - 0.03]
        for i, y in enumerate(ys):
            w = body.half_width(y)
            g = 1.0 - 0.35 * i / len(ys)
            mb.add(nh.tube([(sx * (w - 0.10), y, -0.03), (sx * (w + 0.02), y + 0.02, -0.045),
                            (sx * (w + 0.09 * g), y + 0.06, -0.06)], [0.014, 0.011, 0.0], sides=4), SPEC.leg)
            mb.add(nh.tube([(sx * (w - 0.08), y - 0.01, -0.01), (sx * (w + 0.07 * g), y + 0.05, -0.02)],
                           [0.010, 0.0], sides=3, scale_xy=(1.0, 0.4)), nh.lerp(SPEC.leg, SPEC.under, 0.5))


if __name__ == "__main__":
    SPEC.extras = extras
    nh.run(lambda: tri.build(SPEC), SPEC.name, **tri.VIEWS)
