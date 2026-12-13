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
HW = 0.42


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
    # thin marginal bands (photos: together ~8-10 % of the half-width)
    if d < 0.022:
        return WHITE
    if d < 0.05:
        return GREY
    if d < 0.09:
        return ORANGE
    return BLACK


PROFILE = [(0.0, 0.12), (0.035, 0.50), (0.12, 0.86), (0.35, 1.0), (0.6, 0.96), (0.8, 0.78), (0.93, 0.42), (1.0, 0.10)]

SPEC = fw.Spec(
    half_width=HW,
    profile=PROFILE,
    top=0.15, belly=0.03, dome=1.7,
    thick_profile=[(0.0, 0.5), (0.2, 1.0), (0.8, 1.0), (1.0, 0.6)],
    rings=100, sides_top=48, sides_belly=12, mottle=0.04,
    ruffle_amp=0.0, ruffle_freq=7.5, ruffle_power=5.0,
    paint=paint,
    deform=lambda t, xr, top, p: _ruffle(t, xr, p),
)


def _ruffle(t, xr, p):
    """Many small ruffles, out of phase on the two sides, that also wave the outline in plan."""
    ph = 1.3 if xr >= 0 else 2.9
    e = abs(xr) ** 6 * nh.smoothstep(0.03, 0.12, t)
    a = t * 11.0 * math.tau + ph + 0.8 * math.sin(t * 5.0)
    return p + Vector((math.copysign(0.028, xr) * math.sin(a + 1.4) * e, 0, 0.032 * math.sin(a) * e))


def pseudotentacle(f, sd):
    """Ear-like fold of the front margin: a thin, upright, pointed flap."""
    base = f.point(0.04, sd * 0.55, True) - Vector((0, 0, 0.01))
    tip = base + Vector((sd * 0.05, -0.07, 0.14))
    pts = [base + (tip - base) * k / 4 + Vector((0, -0.012 * math.sin(k / 4 * math.pi), 0)) for k in range(5)]
    rad = [0.064, 0.058, 0.044, 0.024, 0.0]
    return nh.tube(pts, rad, sides=12, scale_xy=(1.0, 0.30))


def build():
    f = fw.Flat(SPEC)
    mb = nh.MeshBuilder()
    mb.add(f.body(), None)
    for sd in (-1, 1):
        tb = pseudotentacle(f, sd)
        base_z = f.point(0.035, sd * 0.55, True).z
        mb.add(tb, lambda co, n, z0=base_z: nh.lerp(nh.lerp(BLACK, ORANGE, nh.smoothstep(0.07, 0.10, co.z - z0)), WHITE, nh.smoothstep(0.11, 0.135, co.z - z0)))
    return mb.to_object("HancocksFlatworm", roughness=0.85)


if __name__ == "__main__":
    nh.run(build, "HancocksFlatworm", background=(0.05, 0.18, 0.24),
           views=((35, 35), (0, 90), (-20, 15)))
