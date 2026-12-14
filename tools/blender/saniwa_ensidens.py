"""
Procedural Saniwa ensidens (Eocene, ~50-46 Ma, North America and the Messel lake of Germany)
for map colonies. Built with nh_car_tetrapod.py.

An early monitor lizard (Varanidae) about 1.3 m long, much like a living monitor: a long,
narrow head with the nostrils set back, a long neck, a slim body on sprawling clawed legs
and a long, whip-like tail. Colour (unknown): olive-brown with pale cross-bands, cream belly.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/saniwa_ensidens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SaniwaEnsidens.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402

SPEC = tp.Spec(
    name="SaniwaEnsidens",
    head_len=0.14, head_w=0.028, head_h=0.025, snout=0.38,
    neck_len=0.14, neck_r=0.03,
    trunk_len=0.36, trunk_r=0.066, trunk_h=0.85,
    tail_len=1.12, tail_r=0.045, tail_curve=0.22,  # tail almost twice the body (Wikipedia; Rieppel & Grande 2007)
    # stout monitor limbs that lift the trunk clear of the ground (water monitor photos)
    leg_r=0.021, front=(0.08, 0.08), hind=(0.09, 0.085), foot=0.05,
    back=(0.26, 0.27, 0.16), flank=(0.38, 0.38, 0.24), belly=(0.80, 0.76, 0.58),
    pattern="bands", pattern_col=(0.72, 0.68, 0.48), pattern_scale=1.1,
    head_col=(0.30, 0.30, 0.19), iris=(0.70, 0.52, 0.18), eye_r=0.008, eye_at=0.62, eye_up=0.45,
    teeth=0, voxel=0.0045, max_tris=12000,
)

_parts = tp.parts


def parts(sp, spine):
    """A monitor's trunk is widest at mid-belly and narrows to the shoulders and hips: a soft
    egg-shaped belly over the straight loft tube (the plain tube also decimated into long flat
    triangles that lost the band pattern)."""
    ps = _parts(sp, spine)
    if sp is SPEC:
        s = spine.s_neck + sp.trunk_len * 0.5
        c = spine.at(s)
        ps.append(tp.nh.ellipsoid((c.x, c.y, c.z - sp.trunk_r * 0.12),
                                  (sp.trunk_r * 1.14, sp.trunk_len * 0.4, sp.trunk_r * 0.86), subdivisions=4))
    return ps


tp.parts = parts

if __name__ == "__main__":
    tp.run(SPEC)
