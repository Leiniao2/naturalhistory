"""
Procedural Petrolacosaurus kansensis (Late Carboniferous of Kansas, the earliest known
diapsid reptile, about 40 cm long) for map colonies (Ground style).

A slender, long-legged lizard-like reptile: small pointed head with big eyes, a long
neck, a slim trunk and a very long whip-like tail; brown back with paler dorsolateral
stripes. Built with nh_car_tetrapod. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/petrolacosaurus_kansensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Petrolacosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402

SPEC = tp.Spec(
    name="Petrolacosaurus",
    # Reisz 1977/1981: skull ~45 mm, 7 long cervicals, limbs 135 / 165 mm on a ~40 cm animal
    head_len=0.125, head_w=0.026, head_h=0.019, snout=0.3,
    neck_len=0.15, neck_r=0.016,
    trunk_len=0.27, trunk_r=0.043, trunk_h=0.82,
    tail_len=0.62, tail_r=0.018, tail_curve=0.18,
    leg_r=0.0105, front=(0.115, 0.105), hind=(0.135, 0.125), foot=0.056,
    back=(0.36, 0.26, 0.15), flank=(0.52, 0.42, 0.28), belly=(0.84, 0.77, 0.6),
    pattern="stripes", pattern_col=(0.72, 0.62, 0.40),
    head_col=(0.40, 0.30, 0.18), eye_r=0.0095, eye_at=0.58, teeth=6, tooth_len=0.004,
    voxel=0.0036, max_tris=8000,
)

def _legs(sp, spine):
    """Semi-sprawling araeoscelid legs (local to this species): elbows point back and out,
    knees forward and out, upper segments angled down rather than held level, so the long
    limbs read as a lizard's, not a spider's."""
    from mathutils import Vector
    out = []
    for hind in (False, True):
        s = spine.s_neck + sp.trunk_len * (0.1 if not hind else 0.92)
        root = spine.at(s).copy()
        r = spine.rx(s)
        up_len, lo_len = sp.hind if hind else sp.front
        lr = sp.leg_r * (1.15 if hind else 1.0)
        for sx in (-1, 1):
            gait = sx * (1 if hind else -1) * 0.18
            rt = root + Vector((sx * r * 0.55, 0, -spine.rz(s) * 0.35))
            back = 0.35 if not hind else -0.30     # elbow back (+y), knee forward (-y)
            kn = rt + Vector((sx * up_len * 0.78, up_len * (back - gait), -up_len * 0.45))
            ft = Vector((kn.x + sx * lo_len * 0.18, kn.y - lo_len * (0.25 if hind else 0.12) - gait * lo_len,
                         lr * 0.5))
            fwd = Vector((sx * (0.45 if hind else 0.3), -1.0, 0)).normalized()
            out.append((rt, kn, ft, fwd, lr, hind))
    return out


if __name__ == "__main__":
    tp.legs = _legs
    tp.run(SPEC)
