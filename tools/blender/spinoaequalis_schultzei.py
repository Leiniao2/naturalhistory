"""
Procedural Spinoaequalis schultzei (Late Carboniferous of Hamilton, Kansas, a small, mostly aquatic araeoscelid diapsid about 25 cm long) for map colonies (Swim style).

A slender lizard-like reptile, a Petrolacosaurus relative that took to the water: a small
pointed head, a slim body, thin limbs folded back, and a long, tall, laterally flattened tail
(tall neural and haemal spines make it a deep paddle); brown with dark bands across the tail.
Built with nh_car_tetrapod (+ nh_b2_carboniferous_tetra for the tail bands).
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/spinoaequalis_schultzei.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Spinoaequalis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402
import nh_b2_carboniferous_tetra as ct  # noqa: E402

# Proportions (tools/dossiers/animals/spinoaequalis_schultzei.md; deBraga & Reisz 1995, DB
# restoration "Spinoaequalis schultzei reconstruction"; Petrolacosaurus for the body): ~25-30 cm,
# small pointed lizard head ~0.10 of the length, moderately long neck, slim trunk, long slender
# araeoscelid limbs (shorter than Petrolacosaurus'), tail ~0.55 of the length, deepened by tall
# neural spines and haemal arches into a flattened paddle deepest in its first half and tapering
# to a thin tip (not a slab).
SPEC = tp.Spec(
    name="Spinoaequalis",
    head_len=0.105, head_w=0.026, head_h=0.020, snout=0.3,
    neck_len=0.08, neck_r=0.019,
    trunk_len=0.27, trunk_r=0.038, trunk_h=0.85,
    tail_len=0.62, tail_r=0.022, tail_fin=1.7, tail_curve=0.10,
    leg_r=0.0095, front=(0.075, 0.07), hind=(0.09, 0.085), foot=0.038, toes=5, swim=True,
    back=(0.34, 0.26, 0.15), flank=(0.52, 0.42, 0.27), belly=(0.82, 0.75, 0.58),
    pattern="none", pattern_col=(0.22, 0.15, 0.08),
    head_col=(0.38, 0.29, 0.17), eye_r=0.0095, eye_at=0.58, eye_up=0.45, teeth=6, tooth_len=0.003,
    voxel=0.0036, max_tris=8000,
)

FUSED = [ct.tail_fin(0.045, below=0.9, start=0.06, end=0.96, peak=0.3, thick=0.4)]
_BANDS = ct.tail_bands((0.20, 0.13, 0.07), period=0.08, duty=0.35, start=0.08)


def _bands_not_legs(base, sp, spine):
    """Tail bands (and belly shading) only on the tail itself, not on the limbs trailing beside it."""
    banded = _BANDS(base, sp, spine)

    def paint(co, n):
        s, q, _d = spine.nearest(co)
        return sp.flank if abs(co.x - q.x) > spine.rx(s) * 1.3 + 0.004 else banded(co, n)
    return paint


PAINT = [_bands_not_legs]



def _legs(sp, spine):
    """Swimming pose (local to this species): limbs tucked back along the flanks, feet trailing,
    as in swimming lizards that scull with the tail, instead of the builder's splayed swim legs."""
    from mathutils import Vector
    out = []
    for hind in (False, True):
        s = spine.s_neck + sp.trunk_len * (0.1 if not hind else 0.92)
        root = spine.at(s).copy()
        r = spine.rx(s)
        up_len, lo_len = sp.hind if hind else sp.front
        lr = sp.leg_r * (1.1 if hind else 1.0)
        for sx in (-1, 1):
            rt = root + Vector((sx * r * 0.7, 0, -spine.rz(s) * 0.4))
            kn = rt + Vector((sx * up_len * 0.50, up_len * 0.82, -up_len * 0.18))
            ft = kn + Vector((sx * lo_len * 0.18, lo_len * 0.95, -lo_len * 0.05))
            fwd = Vector((sx * 0.15, 1.0, 0)).normalized()
            out.append((rt, kn, ft, fwd, lr, hind))
    return out


if __name__ == "__main__":
    tp.legs = _legs  # only while this script runs
    ct.run(SPEC, fused=FUSED, paint=PAINT)
