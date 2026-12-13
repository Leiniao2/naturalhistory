"""
Procedural Sacabambaspis janvieri (Middle Ordovician arandaspid, Anzaldo Formation,
Bolivia; about 25-35 cm long) for map colonies (Swim style).

A jawless armoured fish: a deep, rounded head armour of a big oval dorsal and ventral
shield joined at the sides by a row of many small, narrow branchial plates; tiny eyes
set at the very front of the head and facing forward like headlights, with a pair of
pineal openings between them; a small terminal mouth; a slender body covered in long,
narrow scales; and a tail of an upper and a lower web with a long median lobe between
them. No paired fins. Built with nh_ord_agnathan.py (colour conjectural).

Usage:
  blender --background --python tools/blender/sacabambaspis_janvieri.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SacabambaspisJanvieri.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ord_agnathan as ag  # noqa: E402

import math  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_early_fish as ef  # noqa: E402

SPEC = ag.Spec(
    name="SacabambaspisJanvieri",
    # flattened, broad head armour (front view about 1.6x wider than deep), long slender
    # laterally compressed trunk
    rows=((-0.80, 0.03, 0.02, 0.02, 0.0), (-0.775, 0.13, 0.065, 0.05, 0.0), (-0.68, 0.20, 0.11, 0.08, 0.0),
          (-0.50, 0.225, 0.14, 0.10, 0.0), (-0.28, 0.20, 0.135, 0.10, 0.0), (-0.05, 0.14, 0.115, 0.088, 0.0),
          (0.25, 0.08, 0.09, 0.068, 0.0), (0.48, 0.045, 0.058, 0.045, 0.0), (0.68, 0.014, 0.02, 0.016, 0.0)),
    # head shield ~10 x 8 cm on a ~35 cm animal (Wikipedia): 0.29 of length, W/L 0.8
    shield_end=-0.20, suture_z=-0.03, trunk_end=0.62, tail="arandaspid", tail_len=0.60, tail_h=0.22,
    eye_y=-0.765, eye_a=0.3, eye_r=0.02, eye_look=(0.3, -1.0, 0.1), pineal=True,
    gills=16, gill_y=(-0.46, -0.24), gill_a=-0.18, branchial_plates=True, tubercles="ridges",
    shield=(0.52, 0.50, 0.46), shield_dark=(0.28, 0.27, 0.25), tubercle=(0.66, 0.64, 0.58),
    back=(0.32, 0.31, 0.29), flank=(0.46, 0.44, 0.40), belly=(0.72, 0.70, 0.64),
)


def build(s=SPEC):
    """ag.build_ostracoderm with the Sacabambaspis face: no polka-dot tubercles (the real
    ornament is fine, oak-leaf tubercles -> faint ridges), a wide terminal mouth with a fan of
    small oral plates on the lower lip, eyes at the very front."""
    prof = ef.Profile(list(s.rows), power=s.power)
    mb = nh.MeshBuilder()

    def shield_col(co, n):
        u, v = prof.rel(co)
        rel_z = co.z - prof.CZ(co.y)
        c = nh.lerp(s.shield, s.shield_dark, 0.2 + 0.25 * ef.mottle(co, 7.0))
        if rel_z < s.suture_z:
            c = nh.lerp(c, s.belly, 0.45)
        r = 0.5 + 0.5 * math.sin(math.atan2(rel_z, co.x) * 40.0 + co.y * 6.0)
        c = nh.lerp(c, s.tubercle, 0.3 * nh.smoothstep(0.65, 0.95, r))
        c = nh.lerp(c, s.shield_dark, 0.9 * math.exp(-((rel_z - s.suture_z) / 0.008) ** 2))
        c = nh.lerp(c, s.shield_dark, 0.8 * nh.smoothstep(s.shield_end - 0.03, s.shield_end, co.y))
        return c

    ef.head_shell(mb, prof, s.shield_end, shield_col, ny=26, na=32, grow=0.005)

    def scale_col(co, u, v):
        c = ef.countershade(v, s.back, s.flank, s.belly)
        r = 0.5 + 0.5 * math.sin(math.atan2(co.z - prof.CZ(co.y), co.x) * 18.0)
        return nh.lerp(c, s.fin_edge, 0.2 * r)

    ef.scale_shell(mb, prof, s.shield_end - 0.04, s.trunk_end, 34, 16, scale_col, lift=0.003,
                   shade=0.3, fade_y=(s.trunk_end - 0.2, s.trunk_end))
    for sx in (1, -1):  # row of small branchial plates low on each side
        for i in range(s.gills):
            y = s.gill_y[0] + (s.gill_y[1] - s.gill_y[0]) * i / max(1, s.gills - 1)
            p = prof.point(y, s.gill_a, 0.003)
            p.x *= sx
            mb.add(nh.uv_ellipsoid(tuple(p), (0.006, 0.016, 0.03), 8, 5),
                   lambda co, nn: nh.lerp(s.shield, s.shield_dark, 0.5))
    ef.surface_eye(mb, prof, s.eye_y, s.eye_a, s.eye_r, s.eye_look, sink=0.5,
                   iris=(0.55, 0.50, 0.32), rim=(0.15, 0.12, 0.10))
    for sx in (1, -1):  # paired pineal openings
        p = prof.point(s.eye_y + 0.04, math.pi / 2 - 0.12, 0.002)
        p.x *= sx
        mb.add(nh.uv_ellipsoid(tuple(p), (0.010, 0.010, 0.004), 6, 4), s.gill_col)
    # wide terminal mouth across the snout, below the eyes
    y0 = prof.y0
    zc = prof.CZ(y0) - 0.012
    mb.add(nh.uv_ellipsoid((0, y0 + 0.012, zc), (0.085, 0.016, 0.024), 14, 6), s.gill_col)
    # fan of slender oral plates on the lower lip
    for k in range(11):
        t = (k - 5) / 5.0
        x = 0.075 * t
        base = Vector((x, y0 + 0.02 + 0.03 * t * t, zc - 0.016))
        tip = base + Vector((0.01 * t, 0.05, -0.028 + 0.012 * t * t))
        mb.add(nh.tube([base, tip], [0.007, 0.004], sides=4), nh.lerp(s.shield, s.shield_dark, 0.3))
    _tail(mb, prof, s)
    return ag._finish(mb, s.name)


def _tail(mb, prof, s):
    """Arandaspid tail: a swept-back upper and lower lobe (each a tapering triangle with a
    rounded tip) either side of a long, slender median lobe that runs out beyond them."""
    rays = ef.ray_color(s.fin, s.ray, s.fin_edge, 8)
    y_start = s.trunk_end - 0.12
    n = ef.ray_cols(8)
    span = s.tail_len * 0.78
    for sign, hmax in ((1, s.tail_h), (-1, s.tail_h * 0.9)):
        axis, edge = [], []
        for i in range(n):
            u = i / (n - 1)
            y = y_start + span * u
            zc = prof.CZ(min(y, prof.y1))
            h = hmax * math.sin(math.pi * min(1.0, u)) ** 1.4 * (0.35 + 0.65 * u) + 0.004
            axis.append((0, y, zc))
            edge.append((0, y + 0.9 * h, zc + sign * h))
        ef.caudal_web(mb, axis, edge, rays, rows=3)
    # median lobe: slender tube with a narrow fringe, running ~35% past the lobes
    pts = [Vector((0, y_start + s.tail_len * t, prof.CZ(min(y_start + s.tail_len * t, prof.y1))))
           for t in (0.0, 0.4, 0.8, 1.05, 1.3)]
    mb.add(nh.tube(pts, [0.02, 0.014, 0.009, 0.006, 0.0], sides=6, scale_xy=(0.7, 1.0)), s.flank)
    for sign in (1, -1):
        axis, edge = [], []
        for i in range(n):
            u = i / (n - 1)
            y = y_start + s.tail_len * (0.75 + 0.55 * u)
            zc = prof.CZ(min(y, prof.y1))
            h = 0.022 * math.sin(math.pi * u) + 0.002
            axis.append((0, y, zc))
            edge.append((0, y + 0.5 * h, zc + sign * h))
        ef.caudal_web(mb, axis, edge, rays, rows=2)


if __name__ == "__main__":
    nh.run(build, SPEC.name, **ag.PREVIEW)
