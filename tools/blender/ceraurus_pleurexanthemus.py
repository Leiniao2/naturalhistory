"""
Procedural Ceraurus pleurexanthemus (Middle-Late Ordovician cheirurid trilobite of New
York and Ontario, famous from the Walcott-Rust Quarry where its legs are preserved) for
map colonies (Swim style).

A cheirurid: a strongly vaulted glabella that widens forward, cut by three pairs of
lateral furrows; small eyes; long genal spines curving back; eleven thoracic segments
whose pleurae end in short, backward-curving spine tips; and a small pygidium bearing a
pair of long spines. Warm brown shell with paler tubercles (colour conjectural).
Built with nh_ord_trilobite.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/ceraurus_pleurexanthemus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CeraurusPleurexanthemus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402

def pygidial_spines(mb, body):
    """Ceraurus' one pair of long pygidial spines: they leave the small pygidium, bow outward
    and curve back, the tips converging a little (lyre-shaped), about 0.3 of the body length."""
    s = body.s
    y = body.y_pyg + (body.y_back - body.y_pyg) * 0.35
    for sx in (-1, 1):
        x = sx * body.half_width(y) * 0.6
        base = (x, y, body.height(x, y) * 0.5)
        tip = (sx * 0.20, body.y_back + 0.42, -0.02)
        mb.add(tri.curved_spine(base, tip, 0.03, (sx * 0.09, -0.02, 0.0)), s.shell)


SPEC = tri.Spec(
    name="CeraurusPleurexanthemus",
    length=1.4, segments=11, ceph_frac=0.30, pyg_frac=0.08,
    ceph_w=0.46, thorax_w=0.33, thorax_w_back=0.22, pyg_w=0.18,
    ceph_p=1.8, ceph_q=2.2, pyg_p=1.6, pyg_q=1.6,
    dome=0.15, axis_frac=0.42, axis_h=0.09, pyg_axis=0.7, pyg_ribs=2,
    glab_w=0.36, glab_front=1.45, glab_len=0.95, glab_h=0.22, glab_furrows=3,
    eye_size=0.6, eye_x=0.55, eye_y=0.5, eye_h=0.04,
    genal_spine=0.55, genal_spread=0.0, genal_r=0.04, genal_curve=0.20,
    pleural_spine=0.20, pleural_grow=0.03, pleural_back=0.62, pleural_r=0.03, pleural_curve=0.16,
    extras=pygidial_spines, border=0.1, rows_seg=4, cols=34,
    shell=(0.52, 0.32, 0.18), shell_light=(0.74, 0.54, 0.34),
    axis=(0.78, 0.56, 0.34), groove=(0.20, 0.11, 0.06), under=(0.44, 0.30, 0.20),
)

if __name__ == "__main__":
    nh.run(lambda: tri.build(SPEC), SPEC.name, **tri.VIEWS)
