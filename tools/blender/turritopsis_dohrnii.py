"""
Procedural immortal jellyfish (Turritopsis dohrnii) for the map (Swim style).

A tiny, simple, near-transparent bell with a bright red stomach showing through the centre and
a dense ring of fine tentacles round the margin. Built on the shared round-bell medusa plan
(nh_vg2_medusa.py). Pivot at the body centre (mid-height of the bell).

Usage:
  blender --background --python tools/blender/turritopsis_dohrnii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ImmortalJellyfish.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_vg2_medusa as med  # noqa: E402

SPEC = med.MedusaSpec(
    seed=14,
    profile=[(0.0, 0.07), (0.03, 0.068), (0.06, 0.055), (0.085, 0.03), (0.095, 0.01), (0.10, 0.0)],
    bell_col=(0.88, 0.94, 0.96),
    bell_edge=(0.96, 0.99, 1.00),
    subumb_col=(0.70, 0.82, 0.86),
    gonads=False,
    margin_tent=(70, 0.045, 0.0017),
    trail_tent=(0, 0.0, 0.0),
    oral_arms=(4, 0.035, 0.010),
    oral_col=(0.80, 0.25, 0.22),
    manubrium_col=(0.78, 0.22, 0.20),
    roughness=0.3,
)


def build():
    obj = med.build(SPEC, "ImmortalJellyfish")
    # bright red stomach, visible through the transparent bell centre
    mesh = obj.data
    col = mesh.color_attributes.get("Col")
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            v = mesh.vertices[mesh.loops[li].vertex_index]
            r = (v.co.x ** 2 + v.co.y ** 2) ** 0.5
            if r < 0.03 and v.co.z > 0.01:
                col.data[li].color = (0.75, 0.18, 0.16, 1.0)
    return obj


if __name__ == "__main__":
    nh.run(build, "ImmortalJellyfish", background=(0.02, 0.10, 0.18), views=((30, 25), (0, 75), (-90, 8)))
