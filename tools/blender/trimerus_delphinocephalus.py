"""
Procedural Trimerus delphinocephalus (a large homalonotid trilobite, up to about 25 cm
long, from mid-Silurian seas of North America and England) for map colonies.

A big, smooth, burrowing trilobite: a triangular head drawn out at the front into a
blunt, upturned snout (the "dolphin head" of its name), a low, faint, trapezoid glabella,
small eyes, a broad thorax of thirteen segments with a wide axis and low, rounded
pleurae, and a long, triangular tail shield ending in a point. Built with
nh_ord_trilobite.py. Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/trimerus_delphinocephalus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/TrimerusDelphinocephalus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402

# Homalonotid: elongate, strongly vaulted, weakly trilobed shell about 0.45 as wide as long;
# subtriangular cephalon ending in a blunt shovel snout, faint trapezoidal glabella, tiny eyes;
# 13 thoracic segments with a broad, low axis and rounded pleural tips; long triangular pygidium.
SPEC = tri.Spec(
    name="TrimerusDelphinocephalus",
    length=1.0, segments=13, ceph_frac=0.26, pyg_frac=0.27,
    ceph_w=0.235, thorax_w=0.235, thorax_w_back=0.20, pyg_w=0.195,
    ceph_p=1.6, ceph_q=1.4, pyg_p=1.15, pyg_q=1.05,
    dome=0.13, axis_frac=0.46, axis_h=0.018, pyg_axis=0.85, pyg_ribs=8,
    glab_w=0.50, glab_front=0.72, glab_len=0.72, glab_h=0.025, glab_furrows=0,
    eye_size=0.30, eye_x=0.62, eye_y=0.42, eye_h=0.02,
    border=0.07, rows_ceph=20, rows_seg=4, rows_pyg=16, cols=30, antenna=0.06,
    shell=(0.50, 0.44, 0.34), shell_light=(0.72, 0.66, 0.54), axis=(0.46, 0.40, 0.31),
    groove=(0.26, 0.22, 0.17), under=(0.40, 0.34, 0.26), leg=(0.55, 0.45, 0.32),
)

if __name__ == "__main__":
    nh.run(lambda: tri.build(SPEC), SPEC.name, **tri.VIEWS)
