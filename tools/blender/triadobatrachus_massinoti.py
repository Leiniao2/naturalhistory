"""
Procedural Triadobatrachus massinoti (Early Triassic, ~250 Ma, Madagascar), the earliest known
proto-frog, for map colonies (Ground style).

About 10 cm long and halfway to a frog: the broad, flat, round-snouted frog head with big eyes,
but a longer body than any frog (14 vertebrae against a frog's 9 or fewer), a short stub of a
tail still present, and hind legs only a little longer than the forelegs. It could not leap: it
crawled and swam, kicking with both hind legs together. Colours unknown: olive-brown above with
darker blotches, pale below.
Built with nh_car_tetrapod. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/triadobatrachus_massinoti.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Triadobatrachus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402
from mathutils import Vector  # noqa: E402

SPEC = tp.Spec(
    name="Triadobatrachus",
    head_len=0.17, head_w=0.12, head_h=0.042, snout=0.42,
    neck_len=0.012, neck_r=0.09,
    trunk_len=0.35, trunk_r=0.105, trunk_h=0.70,
    tail_len=0.065, tail_r=0.035, tail_fin=1.0, tail_curve=0.0,
    leg_r=0.02, front=(0.085, 0.08), hind=(0.13, 0.12), foot=0.068, toes=5,
    back=(0.30, 0.30, 0.16), flank=(0.42, 0.40, 0.24), belly=(0.84, 0.80, 0.62),
    pattern="blotches", pattern_col=(0.12, 0.11, 0.05), pattern_scale=1.8,
    head_col=(0.32, 0.31, 0.17), iris=(0.82, 0.62, 0.20), eye_r=0.022, eye_at=0.58, eye_up=0.95, teeth=0,
    voxel=0.006, max_tris=5000,
)



def _interp(key, s):
    return tp._interp(key, s)


def frog_rx(self, s):
    """Half-width along the spine: a broad, round-snouted frog skull widest at the jaw joints,
    a barely-there neck and an oval trunk swelling mid-body and narrowing to the pelvis
    (the builder's default keeps the trunk the same width throughout: slab-sided from above)."""
    p = self.sp
    W, T, H = p.head_w, p.trunk_r, p.head_len
    key = [(0.0, W * 0.30), (H * 0.12, W * 0.58), (H * 0.40, W * 0.84), (H * 0.80, W * 1.0), (H, W * 0.92),
           (self.s_head + p.neck_len * 0.5, W * 0.82),
           (self.s_neck + p.trunk_len * 0.10, T * 0.86), (self.s_neck + p.trunk_len * 0.45, T * 1.04),
           (self.s_neck + p.trunk_len * 0.80, T * 0.82), (self.s_trunk, T * 0.55),
           (self.s_trunk + p.tail_len * 0.3, p.tail_r), (self.s_end * 0.999, 0.004), (self.s_end, 0.001)]
    return _interp(key, s)


def frog_rz(self, s):
    """Height: a flat, wedge-shaped head rising to the braincase; the trunk deepest mid-body."""
    p = self.sp
    rx = frog_rx(self, s)
    key = [(0.0, 0.55), (p.head_len * 0.5, 0.42), (p.head_len, 0.50), (self.s_head + p.neck_len * 0.5, 0.62),
           (self.s_neck + p.trunk_len * 0.45, p.trunk_h), (self.s_trunk, 0.75),
           (self.s_trunk + p.tail_len * 0.3, 0.9), (self.s_end, 0.9)]
    return rx * _interp(key, s)


_legs = tp.legs


def frog_legs(sp, spine):
    """Hind legs folded frog-fashion at rest (knee forward and out, heel back beside the hip,
    toes pointing forward-out) instead of the builder's salamander stance; forelegs unchanged."""
    out = []
    for rt, kn, ft, fwd, lr, hind in _legs(sp, spine):
        if hind:
            sx = 1 if rt.x > 0 else -1
            up, lo = sp.hind
            kn = rt + Vector((sx * up * 0.85, -up * 0.42, up * 0.05))
            ft = Vector((kn.x + sx * lo * 0.12, kn.y + lo * 0.80, lr * 0.5))
            fwd = Vector((sx * 0.75, -1.0, 0.0)).normalized()
        out.append((rt, kn, ft, fwd, lr, hind))
    return out


if __name__ == "__main__":
    tp.legs = frog_legs
    tp.Spine.rx = frog_rx      # local to this run: other nh_car_tetrapod users are untouched
    tp.Spine.rz = frog_rz
    tp.run(SPEC)
