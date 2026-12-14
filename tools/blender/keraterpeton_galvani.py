"""
Procedural Keraterpeton galvani (Late Carboniferous of Jarrow, Ireland, a nectridean lepospondyl about 30 cm long) for map colonies (Swim style).

A small newt-like aquatic lepospondyl: a short, rounded, flat head with the eyes far forward
and a pair of short, backward-pointing tabular horns at the rear corners of the skull (a
small-horned forerunner of Diplocaulus' boomerang head), a stout body, short limbs (hind
longer than fore) and a long, laterally flattened tail about two thirds of the total length, fringed with little spiny scales; greenish brown with a paler belly.
Built with nh_car_tetrapod (+ nh_b2_carboniferous_tetra for the horns).
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/keraterpeton_galvani.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Keraterpeton.fbx
"""

from mathutils import Vector

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402
import nh_b2_carboniferous_tetra as ct  # noqa: E402
import nh_model as nh  # noqa: E402

SPEC = tp.Spec(
    name="Keraterpeton",
    # Proportions (dossier; Wikipedia, Tamura 2021 restoration, Milner 1980 skull): skull short
    # and round, eyes far forward, short tabular horns at the rear corners sweeping back and a
    # little out; trunk about 1/3 and tail about 2/3 of total length, tail laterally flattened;
    # hind limbs longer than the forelimbs.
    head_len=0.10, head_w=0.066, head_h=0.024, snout=0.50,
    neck_len=0.02, neck_r=0.044,
    trunk_len=0.27, trunk_r=0.058, trunk_h=0.72,
    tail_len=0.74, tail_r=0.034, tail_fin=1.6, tail_curve=0.12,
    leg_r=0.011, front=(0.035, 0.03), hind=(0.05, 0.045), foot=0.03, toes=5, swim=True,
    back=(0.26, 0.27, 0.13), flank=(0.40, 0.38, 0.20), belly=(0.76, 0.72, 0.50),
    pattern="blotches", pattern_col=(0.17, 0.18, 0.08), pattern_scale=0.9,
    head_col=(0.28, 0.28, 0.14), eye_r=0.011, eye_at=0.30, eye_up=0.85, teeth=0,
    voxel=0.0045, max_tris=7000,
)

FIN = dict(start=0.0, end=0.98, peak=0.3)
FUSED = [ct.tabular_horns(0.06, 0.012, at=0.9, out=1.0, up=0.15, spread=0.8),
         ct.tail_fin(0.022, below=0.9, **FIN)]
PAINT = [ct.far_colour((0.22, 0.22, 0.11), dist=1.25, s_range=(0.0, 0.2))]


def tail_spines(sp, spine):
    """Little spiny scales along the top and bottom edges of the tail fin, pointing back."""
    out = []
    col = (0.18, 0.17, 0.09)
    n = 18
    for i in range(n):
        u = 0.06 + 0.84 * i / (n - 1)
        s = spine.s_trunk + sp.tail_len * u
        p = spine.at(s)
        h = ct.fin_height(0.022, u, **FIN)
        L = 0.008 * (1.0 - 0.5 * i / n)
        r = 0.0032 * (1 - 0.4 * i / n)
        for sz, depth in ((1, h), (-1, h * 0.9)):
            b = p + Vector((0, 0, sz * (depth - 0.004)))
            out.append((nh.tube([b, b + Vector((0, L * 0.9, sz * L * 0.45))], [r, 0.0], sides=4), col))
    return out


SPEC.extra.append(tail_spines)

if __name__ == "__main__":
    ct.run(SPEC, fused=FUSED, paint=PAINT)
