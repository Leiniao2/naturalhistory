"""
Procedural Dalmanites limulurus (mid-Silurian phacopid trilobite from the Rochester Shale
of New York, about 6 cm long) for map colonies.

A broad cephalon with long backswept genal spines, a forward-widening glabella and big,
tall schizochroal eyes made of separate lenses; eleven thoracic segments with pointed
pleural tips; a triangular pygidium with many ribs ending in a long tail spine (mucro).
Dark brown. Built with nh_ord_trilobite.py (arched DalmanitesBody).
Faces -Y, pivot at the body centre (Swim style, like the other trilobites).

Usage:
  blender --background --python tools/blender/dalmanites_limulurus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/DalmanitesLimulurus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402

ARCH = 0.11


SPEC = tri.Spec(
    name="DalmanitesLimulurus",
    length=1.6, segments=11, ceph_frac=0.29, pyg_frac=0.30,
    ceph_w=0.50, thorax_w=0.47, thorax_w_back=0.34, pyg_w=0.33,
    ceph_p=1.8, ceph_q=1.6, pyg_p=1.25, pyg_q=1.0,
    dome=0.07, axis_frac=0.28, axis_h=0.08, pyg_axis=0.85, pyg_ribs=10,
    glab_w=0.22, glab_front=1.7, glab_len=0.9, glab_h=0.10, glab_furrows=3,
    eye_size=1.4, eye_x=0.50, eye_y=0.50, eye_h=0.06,
    genal_spine=0.32, genal_spread=0.04, genal_curve=0.05,
    pyg_spines=[(0.0, 0.36, 0.0)],
    border=0.10, rows_seg=4, cols=36, rows_ceph=22, rows_pyg=16,
    vault=ARCH, eye_tower=(0.055, 0.085, 0.075),   # arched pleurae + schizochroal eye towers (builder opt-ins)
    shell=(0.36, 0.30, 0.24), shell_light=(0.58, 0.50, 0.42),
    axis=(0.44, 0.37, 0.30), groove=(0.13, 0.10, 0.08), under=(0.36, 0.30, 0.24),
)

if __name__ == "__main__":
    nh.run(lambda: tri.build(SPEC), SPEC.name, **tri.VIEWS)
