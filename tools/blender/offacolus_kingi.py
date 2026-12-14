"""
Procedural Offacolus kingi (mid-Silurian chelicerate from the Herefordshire
Lagerstaette, England, about 5 mm long) for map colonies (Swim style).

A tiny early relative of horseshoe crabs and sea scorpions: a broad, horseshoe-shaped
head shield, almost as wide as long, with a small median eye mound; under it a ring of
short legs splaying out beyond the margin; a short, tapering opisthosoma of a few broad
segments and three narrow ones, ending in a slender spine-like telson. Pale orange-
brown. Built with nh_sil_eurypterid.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/offacolus_kingi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/OffacolusKingi.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sil_eurypterid as eu  # noqa: E402

L = eu.LegSpec
SPEC = eu.Spec(
    name="OffacolusKingi",
    # big, high-vaulted horseshoe shield; short broad opisthosoma tapering smoothly; long thin telson
    y_front=-0.55, y_pro=-0.02, pro_wf=0.34, pro_wb=0.35, pro_round=0.6, pro_h=0.20, seg_smooth=1.0,
    pre_len=0.44, pre_w=[0.35, 0.33, 0.30, 0.26, 0.21, 0.15], pre_h=0.11,
    post_len=0.08, post_w=[0.10, 0.08], post_round=0.8,
    telson="spike", telson_len=0.55, telson_w=0.022,
    eye="tubercle", eye_y=0.30, eye_size=0.8, chelicera="small",
    # appendages crowd forward under the shield; the front ones end in setose exopod fans
    legs=[L(0.12, 0.24, -75, 2, 0.03, 0.017, paddle=0.07), L(0.24, 0.25, -60, 2, 0.03, 0.017, paddle=0.07),
          L(0.36, 0.25, -45, 2, 0.03, 0.017, paddle=0.07), L(0.48, 0.24, -30, 2, 0.03, 0.017, paddle=0.07),
          L(0.60, 0.22, -15, 2, 0.03, 0.017)],
    shell=(0.50, 0.44, 0.30), shell_dark=(0.34, 0.26, 0.20), rim=(0.62, 0.40, 0.40),
    under=(0.78, 0.62, 0.50), leg=(0.86, 0.68, 0.54), leg_dark=(0.56, 0.40, 0.30),
)


def build():
    """eu.build, then slope the front of the head shield down into a vaulted dome (the builder's
    shield is nearly as high at the front edge as at the middle)."""
    obj = eu.build(SPEC)
    zs = [v.co.z for v in obj.data.vertices]
    zmid = 0.5 * (min(zs) + max(zs))
    ys = [v.co.y for v in obj.data.vertices]
    y0 = min(ys)
    for v in obj.data.vertices:
        c = v.co
        if c.z > zmid and abs(c.x) < 0.36:
            f = 0.35 + 0.65 * nh.smoothstep(0.0, 0.45, (c.y - y0))
            c.z = zmid + (c.z - zmid) * f
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, **eu.VIEWS)
