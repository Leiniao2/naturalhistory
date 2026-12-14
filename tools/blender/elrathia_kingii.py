"""
Procedural Elrathia kingii (middle Cambrian ptychopariid trilobite of the Wheeler Shale, Utah).

Small, broadly oval trilobite: wide semicircular cephalon with short genal points, a
small tapering glabella and small crescent eyes, thirteen short thoracic segments with
rounded pleural tips, and a tiny semicircular pygidium. Dark grey-brown shell.
Built with nh_ord_trilobite.py. Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Elrathia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_trilobite as tri  # noqa: E402

SPEC = tri.Spec(
    name="Elrathia",
    length=1.5, segments=13, ceph_frac=0.33, pyg_frac=0.12,
    ceph_w=0.60, thorax_w=0.55, thorax_w_back=0.40, pyg_w=0.33,
    ceph_p=2.0, ceph_q=2.0, pyg_p=2.0, pyg_q=2.0,
    dome=0.07, axis_frac=0.28, axis_h=0.09, pyg_axis=0.7, pyg_ribs=2,
    glab_w=0.24, glab_front=0.7, glab_len=0.72, glab_h=0.08, glab_furrows=2,
    eye_size=0.7, eye_x=0.5, eye_y=0.5,
    genal_spine=0.09, genal_spread=0.1, border=0.16, antenna=0.22, rows_seg=5,
    vault=0.05, vault_fulcrum=0.42,
    shell=(0.34, 0.31, 0.28), shell_light=(0.54, 0.49, 0.43),
    axis=(0.22, 0.19, 0.17), groove=(0.07, 0.06, 0.05), under=(0.40, 0.34, 0.28),
)

if __name__ == "__main__":
    nh.run(lambda: tri.build(SPEC), SPEC.name, **tri.VIEWS)
