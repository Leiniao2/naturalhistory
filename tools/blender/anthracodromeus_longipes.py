"""
Procedural Anthracodromeus longipes (Late Carboniferous of Ohio, a small long-limbed early reptile
about 15-20 cm long, the oldest known climbing amniote) for map colonies (Ground style): a
protorothyridid lizard shape - a pointed head ~0.12 of the length with big eyes, a short neck, a
lizard-wide egg-sectioned trunk, sprawling legs with very long feet (pes as long as the rest of the
leg, Mann et al. 2021) and long toes ending in big hooked claws, a tail ~0.5 of the length;
bronze-brown with pale dorsolateral stripes (inferred). Pivot on the ground.
Built with nh_car_tetrapod (legs and toes replaced locally while this script runs). Faces -Y.

Usage:
  blender --background --python tools/blender/anthracodromeus_longipes.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Anthracodromeus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402

import dataclasses  # noqa: E402
import math  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402

# Proportions (Carroll & Baird 1972; Mann et al. 2021 CM 81532; Paleothyris/Hylonomus as relatives):
# total ~15-20 cm, skull ~0.12 of length, tail ~0.5, a lizard-like trunk ~0.08 of length wide,
# stylopod ~= zeugopod, pes as long as both together, recurved hooked unguals.
SPEC = tp.Spec(
    name="Anthracodromeus",
    head_len=0.15, head_w=0.040, head_h=0.028, snout=0.36,
    neck_len=0.055, neck_r=0.026,
    trunk_len=0.40, trunk_r=0.053, trunk_h=0.80,
    tail_len=0.60, tail_r=0.032, tail_curve=0.16,
    leg_r=0.010, front=(0.078, 0.074), hind=(0.090, 0.086), foot=0.078, body_z=0.066,
    back=(0.34, 0.24, 0.12), flank=(0.50, 0.38, 0.20), belly=(0.86, 0.78, 0.58),
    pattern="stripes", pattern_col=(0.82, 0.70, 0.42),
    head_col=(0.30, 0.22, 0.12), iris=(0.85, 0.55, 0.10), eye_r=0.011, eye_at=0.6, teeth=6, tooth_len=0.004,
    voxel=0.0036, max_tris=8000,
)
CLAW = (0.09, 0.07, 0.05)


def _legs(sp, spine):
    """Sprawling climbing-lizard legs (local): upper segments out and a little down, elbows back,
    knees forward, belly carried low; long feet splayed out."""
    out = []
    for hind in (False, True):
        s = spine.s_neck + sp.trunk_len * (0.1 if not hind else 0.93)
        root = spine.at(s).copy()
        r = spine.rx(s)
        up_len, lo_len = sp.hind if hind else sp.front
        lr = sp.leg_r * (1.15 if hind else 1.0)
        for sx in (-1, 1):
            gait = sx * (1 if hind else -1) * 0.22
            rt = root + Vector((sx * r * 0.6, 0, -spine.rz(s) * 0.35))
            back = 0.28 if not hind else -0.25
            kn = rt + Vector((sx * up_len * 0.88, up_len * (back - gait), up_len * 0.04))
            ft = Vector((kn.x + sx * lo_len * 0.32, kn.y - lo_len * (0.22 if hind else 0.10) - gait * lo_len,
                         lr * 0.5))
            fwd = Vector((sx * (0.55 if hind else 0.4), -1.0, 0)).normalized()
            out.append((rt, kn, ft, fwd, lr, hind))
    return out


_orig_details = tp.details


def _details(sp, spine, tree):
    """Builder eyes/teeth, then long slender toes (4th longest) with big hooked claws."""
    out = _orig_details(dataclasses.replace(sp, toes=0), spine, tree)
    for rt, kn, ft, fwd, r, hind in tp.legs(sp, spine):
        side = Vector((-fwd.y, fwd.x, 0.0))
        base = Vector((ft.x, ft.y, 0.0)) + fwd * r * 0.5
        lens = (0.45, 0.66, 0.84, 1.0, 0.62) if hind else (0.5, 0.72, 0.9, 1.0, 0.7)
        for k in range(5):
            a = (k / 4 - 0.5) * 1.75
            d = (fwd * math.cos(a) - side * math.sin(a) * (1 if ft.x > 0 else -1)).normalized()
            L = sp.foot * lens[k] * (1.1 if hind else 0.85)
            p0 = base + Vector((0, 0, r * 0.45))
            p2 = base + d * L
            p2.z = r * 0.3
            tr = r * 0.30
            out.append((nh.tube([p0, (p0 + p2) / 2 + Vector((0, 0, r * 0.2)), p2], [tr, tr * 0.85, tr * 0.7],
                                sides=6), sp.flank))
            c1 = p2 + d * tr * 2.0 + Vector((0, 0, tr * 1.2))
            c2 = p2 + d * tr * 4.2 + Vector((0, 0, -tr * 0.8))
            out.append((nh.tube([p2, c1, c2], [tr * 1.0, tr * 0.65, 0.0], sides=5), CLAW))
    return out


if __name__ == "__main__":
    tp.legs = _legs
    tp.details = _details
    tp.run(SPEC)
