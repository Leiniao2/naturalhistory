"""
Procedural Astraspis desiderata (Late Ordovician astraspid, Harding Sandstone, Colorado;
about 13-15 cm long) for map colonies (Swim style).

A jawless armoured fish whose head armour is a mosaic of small polygonal plates, each
capped with shiny, star-shaped tubercles of enameloid (the name means "star shield");
eyes set at the sides of the head; eight separate gill openings in a row on each side
behind them; no paired fins; a body of thick rhombic scales and a tail whose axis bends
down. Dark armour with pale tubercles (colour conjectural). Built with nh_ord_agnathan.py.

Usage:
  blender --background --python tools/blender/astraspis_desiderata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/AstraspisDesiderata.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_agnathan as ag  # noqa: E402

import math  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
import nh_early_fish as ef  # noqa: E402

SPEC = ag.Spec(
    name="AstraspisDesiderata",
    rows=((-0.80, 0.02, 0.02, 0.02, 0.0), (-0.74, 0.08, 0.07, 0.05, 0.0), (-0.58, 0.14, 0.13, 0.085, 0.0),
          (-0.36, 0.16, 0.15, 0.10, 0.0), (-0.10, 0.14, 0.13, 0.09, 0.0), (0.16, 0.10, 0.10, 0.07, 0.0),
          (0.40, 0.06, 0.06, 0.045, 0.0), (0.58, 0.03, 0.032, 0.025, 0.0), (0.72, 0.012, 0.014, 0.012, 0.0)),
    shield_end=-0.10, suture_z=-0.03, trunk_end=0.60, tail="hypocercal", tail_len=0.42, tail_h=0.17,
    eye_y=-0.62, eye_a=0.22, eye_r=0.032, eye_look=(1.0, -0.3, 0.2), pineal=False,
    gills=8, gill_y=(-0.40, -0.16), gill_a=-0.06, branchial_plates=False, tubercles="stars",
    shield=(0.34, 0.37, 0.38), shield_dark=(0.15, 0.17, 0.18), tubercle=(0.80, 0.82, 0.78),
    back=(0.22, 0.24, 0.25), flank=(0.36, 0.37, 0.37), belly=(0.62, 0.60, 0.56),
    fin=(0.32, 0.31, 0.32), fin_edge=(0.52, 0.50, 0.48), ray=(0.18, 0.18, 0.19),
)

TESS = 14.0   # tesserae per unit length (polygonal plates ~0.07 across, ~1/10 head length)


def _cell(co):
    """Voronoi over jittered 3D cells: (distance to the nearest centre, gap to the second
    nearest -> plate border, offset vector to the nearest centre)."""
    p = co * TESS
    base = Vector((math.floor(p.x), math.floor(p.y), math.floor(p.z)))
    d1, d2, best = 9.0, 9.0, None
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = base + Vector((dx, dy, dz))
                j = Vector((noise.noise(c * 0.731 + Vector((3.1, 0, 0))), noise.noise(c * 0.731 + Vector((0, 7.7, 0))),
                            noise.noise(c * 0.731 + Vector((0, 0, 1.9)))))
                q = c + Vector((0.5, 0.5, 0.5)) + 0.7 * j
                d = (p - q).length
                if d < d1:
                    d2, d1, best = d1, d, q - p
                elif d < d2:
                    d2 = d
    return d1, d2 - d1, best


def build(s=SPEC):
    """ag.build_ostracoderm with an Astraspis head armour: a mosaic of small polygonal
    tesserae (dark sutures), each capped by a pale star-shaped tubercle, instead of rows of
    big white dots; larger lateral eyes; 8 round gill openings."""
    prof = ef.Profile(list(s.rows), power=s.power)
    mb = nh.MeshBuilder()

    def shield_col(co, n):
        rel_z = co.z - prof.CZ(co.y)
        c = nh.lerp(s.shield, s.shield_dark, 0.15 + 0.25 * ef.mottle(co, 6.0))
        if rel_z < s.suture_z:
            c = nh.lerp(c, s.belly, 0.35)
        d1, gap, off = _cell(co)
        # star tubercle: 6 rays around the plate centre
        a = math.atan2(off.z, off.y if abs(co.x) > 0.6 * prof.W(co.y) else off.x)
        lim = 0.20 + 0.14 * max(0.0, math.cos(a * 6))
        c = nh.lerp(c, s.tubercle, 0.85 * (1.0 - nh.smoothstep(lim * 0.75, lim, d1)))
        c = nh.lerp(c, s.shield_dark, 0.8 * (1.0 - nh.smoothstep(0.03, 0.09, gap)))
        c = nh.lerp(c, s.shield_dark, 0.7 * nh.smoothstep(s.shield_end - 0.03, s.shield_end, co.y))
        return c

    ef.head_shell(mb, prof, s.shield_end, shield_col, ny=56, na=60, grow=0.005)

    def scale_col(co, u, v):
        c = ef.countershade(v, s.back, s.flank, s.belly)
        return nh.lerp(c, s.tubercle, 0.12 * ef.mottle(co, 20.0))

    ef.scale_shell(mb, prof, s.shield_end - 0.04, s.trunk_end, 30, 18, scale_col, lift=0.004,
                   shade=0.3, fade_y=(s.trunk_end - 0.2, s.trunk_end))
    for sx in (1, -1):  # eight separate round gill openings in a row
        for i in range(s.gills):
            y = s.gill_y[0] + (s.gill_y[1] - s.gill_y[0]) * i / max(1, s.gills - 1)
            p = prof.point(y, s.gill_a, 0.003)
            p.x *= sx
            mb.add(nh.uv_ellipsoid(tuple(p), (0.006, 0.011, 0.013), 8, 5), s.gill_col)
    ef.surface_eye(mb, prof, s.eye_y, s.eye_a, s.eye_r, s.eye_look, sink=0.45,
                   iris=(0.55, 0.50, 0.32), rim=(0.15, 0.12, 0.10))
    y0 = prof.y0
    mb.add(nh.uv_ellipsoid((0, y0 + 0.03, prof.CZ(y0 + 0.03) - prof.HB(y0 + 0.03) * 0.5),
                           (0.035, 0.012, 0.01), 8, 5), s.gill_col)
    ag._tail(mb, prof, s)
    return ag._finish(mb, s.name)


if __name__ == "__main__":
    nh.run(build, SPEC.name, **ag.PREVIEW)
