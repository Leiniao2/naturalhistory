"""
Procedural Hancock's flatworm (Pseudobiceros hancockanus) for map colonies (Swim style).

A polyclad flatworm of Indo-Pacific coral reefs, 5-8 cm long: a broad, oval, paper-thin body
with a frilly, ruffled margin that it ripples to swim, and at the front two ear-like pointed
pseudotentacles (folds of the margin) bordered with white. Velvety black back with, round the
whole margin, three bands from inside out: bright orange, a translucent grey, and a thin white
rim. Built with nh_b3_flatworms_flat.py.

Usage:
  blender --background --python tools/blender/pseudobiceros_hancockanus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HancocksFlatworm.fbx
Pivot at the body centre, faces -Y.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b3_flatworms_flat as fw  # noqa: E402

BLACK = (0.025, 0.025, 0.03)
ORANGE = (0.95, 0.42, 0.05)
GREY = (0.42, 0.42, 0.45)
WHITE = (0.95, 0.95, 0.93)
SOLE = (0.30, 0.28, 0.28)
HW = 0.48


def rim_distance(t, xr):
    """Rough distance from the margin in body half-widths (sides and the two ends)."""
    w = fw.interp(PROFILE, t)
    d_side = (1 - abs(xr)) * w
    d_end = min(t, 1 - t) * 1.8 / HW
    return min(d_side, d_end)


def paint(t, xr, top):
    d = rim_distance(t, xr)
    if not top:
        return nh.lerp(SOLE, WHITE, 1 - nh.smoothstep(0.02, 0.04, d))
    if d < 0.035:
        return WHITE
    if d < 0.085:
        return GREY
    if d < 0.17:
        return ORANGE
    return BLACK


PROFILE = [(0.0, 0.12), (0.035, 0.46), (0.12, 0.84), (0.35, 1.0), (0.65, 0.97), (0.88, 0.75), (1.0, 0.18)]

SPEC = fw.Spec(
    half_width=HW,
    profile=PROFILE,
    top=0.10, belly=0.03, dome=2.0,
    thick_profile=[(0.0, 0.5), (0.2, 1.0), (0.8, 1.0), (1.0, 0.6)],
    rings=100, sides_top=48, sides_belly=12, mottle=0.04,
    ruffle_amp=0.05, ruffle_freq=7.5, ruffle_power=5.0,
    paint=paint,
    deform=lambda t, xr, top, p: p + Vector((0, 0, 0.03 * math.sin(t * 17.0 + 1.3) * abs(xr) ** 6)),
)


def pseudotentacle(f, sd):
    base = f.point(0.045, sd * 0.62, True)
    tip = base + Vector((sd * 0.05, -0.09, 0.11))
    pts = [base + (tip - base) * k / 4 for k in range(5)]
    rad = [0.055, 0.048, 0.036, 0.02, 0.0]
    return nh.tube(pts, rad, sides=10)


def build():
    f = fw.Flat(SPEC)
    mb = nh.MeshBuilder()
    mb.add(f.body(), None)
    for sd in (-1, 1):
        tb = pseudotentacle(f, sd)
        base_z = f.point(0.035, sd * 0.55, True).z
        mb.add(tb, lambda co, n, z0=base_z: nh.lerp(BLACK, WHITE, nh.smoothstep(0.05, 0.09, co.z - z0)))
    return mb.to_object("HancocksFlatworm", roughness=0.85)


if __name__ == "__main__":
    nh.run(build, "HancocksFlatworm", background=(0.05, 0.18, 0.24),
           views=((35, 35), (0, 90), (-20, 15)))
