"""
Procedural Chasmataspis laurencii (Middle Ordovician, Darriwilian chasmataspidid, Tennessee, the oldest
known member of its group) for map colonies (Swim style).

A small horseshoe-crab-like chelicerate a few centimetres long: a broad, semicircular
head shield with small eyes on top; behind it a short, wide "buckler" of three fused
segments, then a narrow, tapering tail of nine ring-like segments ending in a short spine.
Walking legs with a few spines splay out under the head shield. Sandy brown with a darker
buckler. Built with nh_sil_eurypterid.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/chasmataspis_laurencii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ChasmataspisLaurencii.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402

L = eu.LegSpec

SPEC = eu.Spec(
    name="ChasmataspisLaurencii",
    y_front=-0.72, y_pro=-0.22, pro_wf=0.32, pro_wb=0.32, pro_round=1.0, pro_h=0.07,
    pre_len=0.30, pre_w=[0.31, 0.29, 0.20], pre_h=0.06,
    post_len=0.62, post_w=[0.120, 0.118, 0.115, 0.111, 0.106, 0.100, 0.094, 0.087, 0.080],
    post_round=0.7, telson="spike", telson_len=0.46, telson_w=0.034,
    eye="tubercle", eye_y=0.35, eye_size=0.9, chelicera="small",
    legs=[L(0.20, 0.20, -50, 1, 0.03, 0.020), L(0.38, 0.24, -25, 1, 0.03, 0.021),
          L(0.56, 0.26, 0, 1, 0.03, 0.022), L(0.72, 0.27, 25, 1, 0.03, 0.022),
          L(0.86, 0.24, 45, 0, 0.0, 0.024)],
    shell=(0.52, 0.40, 0.24), shell_dark=(0.32, 0.22, 0.12), rim=(0.74, 0.62, 0.42),
    under=(0.66, 0.56, 0.40), leg=(0.56, 0.44, 0.28), leg_dark=(0.36, 0.26, 0.15), spine=(0.80, 0.70, 0.50),
    tubercles=0.3,
)



def build():
    """eu.build() plus the short, pointed genal spines of the carapace (Wikipedia; Dunlop et al.
    2004 reconstruction), added to its MeshBuilder just before it becomes an object."""
    orig = nh.MeshBuilder.to_object

    def to_object(self, name, roughness=0.6):
        for sx in (-1, 1):
            base = (sx * (SPEC.pro_wb - 0.03), SPEC.y_pro - 0.06, 0.004)
            tip = (sx * (SPEC.pro_wb + 0.02), SPEC.y_pro + 0.10, -0.004)
            mid = (sx * (SPEC.pro_wb + 0.005), SPEC.y_pro + 0.02, 0.002)
            self.add(nh.tube([base, mid, tip], [0.022, 0.014, 0.0], sides=8, scale_xy=(1.0, 0.5)), SPEC.shell)
        return orig(self, name, roughness)

    nh.MeshBuilder.to_object = to_object
    try:
        return eu.build(SPEC)
    finally:
        nh.MeshBuilder.to_object = orig


if __name__ == "__main__":
    nh.run(build, SPEC.name, **eu.VIEWS)
