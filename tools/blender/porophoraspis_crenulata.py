"""
Procedural Porophoraspis crenulata (Middle Ordovician arandaspid, central Australia) for
map colonies (Swim style).

One of the oldest well-known armoured jawless fishes: a small, finless fish with a head
and chest enclosed in a broad, flattened box of bony plates, a dorsal and a ventral shield
ornamented with crenulated ridges and pierced by pores (hence the name), a long row of
little branchial plates along each flank, tiny eyes at the very front, and a scaly,
tapering tail ending in an arandaspid fin with a long middle lobe. Olive-grey shield,
paler belly. Built with nh_ord_agnathan.py. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/porophoraspis_crenulata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PorophoraspisCrenulata.fbx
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
    name="PorophoraspisCrenulata",
    # Known only from head-shield fragments (Ritchie & Gilbert-Tomlinson 1977); body restored
    # after its Stairway Sandstone relative Arandaspis: a flat dorsal shield over a deeper,
    # bulging ventral shield, oval from above, about a third of the length; slightly lower
    # and broader than Arandaspis.
    rows=((-0.80, 0.03, 0.02, 0.02, 0.0), (-0.775, 0.12, 0.055, 0.06, 0.0), (-0.68, 0.18, 0.09, 0.12, 0.0),
          (-0.50, 0.205, 0.11, 0.165, 0.0), (-0.32, 0.19, 0.115, 0.165, 0.0), (-0.16, 0.135, 0.105, 0.12, 0.0),
          (0.04, 0.07, 0.09, 0.08, 0.0), (0.26, 0.036, 0.056, 0.044, 0.0), (0.46, 0.016, 0.032, 0.022, 0.0),
          (0.62, 0.008, 0.014, 0.008, 0.0)),
    power=2.3, shield_end=-0.22, suture_z=-0.04, trunk_end=0.54, tail="arandaspid", tail_len=0.52, tail_h=0.22,
    eye_y=-0.765, eye_a=0.3, eye_r=0.018, eye_look=(0.3, -1.0, 0.1), pineal=True,
    gills=18, gill_y=(-0.50, -0.25), gill_a=-0.22, branchial_plates=True, tubercles="ridges",
    shield=(0.44, 0.46, 0.36), shield_dark=(0.22, 0.24, 0.17), tubercle=(0.70, 0.70, 0.56),
    back=(0.27, 0.29, 0.22), flank=(0.42, 0.44, 0.34), belly=(0.70, 0.70, 0.58),
    fin=(0.38, 0.40, 0.30), fin_edge=(0.60, 0.60, 0.48),
)


def build(s=SPEC):
    """ag.build_ostracoderm adapted: finer ridge ornament, a row of small rhombic branchial
    platelets on the shield join, long narrow trunk scales, small mouth, arandaspid tail."""
    prof = ef.Profile(list(s.rows), power=s.power)
    mb = nh.MeshBuilder()

    def shield_col(co, n):
        rel_z = co.z - prof.CZ(co.y)
        c = nh.lerp(s.shield, s.shield_dark, 0.2 + 0.25 * ef.mottle(co, 7.0))
        if rel_z < s.suture_z:
            c = nh.lerp(c, s.belly, 0.4)
        # crenulate ornament: close-set ridges running back from the snout, their edges
        # scalloped, with a pore in each groove between the crenulations (the name)
        ph = math.atan2(rel_z, co.x) * 48.0 + co.y * 4.0
        wob = 0.25 * math.sin(co.y * 140.0)
        r = 0.5 + 0.5 * math.sin(ph + wob)
        c = nh.lerp(c, s.tubercle, 0.45 * nh.smoothstep(0.65, 0.95, r))
        pore = (0.5 - 0.5 * math.sin(ph)) * (0.5 + 0.5 * math.sin(co.y * 140.0 + 1.6))
        c = nh.lerp(c, s.gill_col, 0.6 * nh.smoothstep(0.75, 0.95, pore))
        c = nh.lerp(c, s.shield_dark, 0.85 * math.exp(-((rel_z - s.suture_z) / 0.010) ** 2))
        c = nh.lerp(c, s.shield_dark, 0.7 * nh.smoothstep(s.shield_end - 0.03, s.shield_end, co.y))
        return c

    ef.head_shell(mb, prof, s.shield_end, shield_col, ny=44, na=52, grow=0.005)

    def scale_col(co, u, v):
        c = ef.countershade(v, s.back, s.flank, s.belly)
        r = 0.5 + 0.5 * math.sin(math.atan2(co.z - prof.CZ(co.y), co.x) * 22.0)
        return nh.lerp(c, s.fin_edge, 0.18 * r)

    # long, narrow scales: many stations around, few along
    ef.scale_shell(mb, prof, s.shield_end - 0.04, s.trunk_end, 30, 22, scale_col, lift=0.003,
                   shade=0.3, fade_y=(s.trunk_end - 0.2, s.trunk_end))
    for sx in (1, -1):  # row of small rhombic platelets on the dorsal/ventral shield join
        for i in range(s.gills):
            y = s.gill_y[0] + (s.gill_y[1] - s.gill_y[0]) * i / max(1, s.gills - 1)
            p = prof.point(y, s.gill_a, 0.003)
            p.x *= sx
            mb.add(nh.uv_ellipsoid(tuple(p), (0.006, 0.012, 0.018), 6, 4),
                   lambda co, nn: nh.lerp(s.shield, s.shield_dark, 0.55))
    ef.surface_eye(mb, prof, s.eye_y, s.eye_a, s.eye_r, s.eye_look, sink=0.5,
                   iris=(0.55, 0.50, 0.32), rim=(0.15, 0.12, 0.10))
    for sx in (1, -1):  # paired pineal (endolymphatic?) openings
        p = prof.point(s.eye_y + 0.05, math.pi / 2 - 0.10, 0.002)
        p.x *= sx
        mb.add(nh.uv_ellipsoid(tuple(p), (0.008, 0.008, 0.003), 6, 4), s.gill_col)
    y0 = prof.y0  # small terminal mouth slit under the snout
    mb.add(nh.uv_ellipsoid((0, y0 + 0.02, prof.CZ(y0) - 0.03), (0.05, 0.012, 0.012), 10, 5), s.gill_col)
    _tail(mb, prof, s)
    return ag._finish(mb, s.name)


def _tail(mb, prof, s):
    """Arandaspid tail (as arandaspis_prionotolepis / sacabambaspis_janvieri): a swept-back upper and lower
    lobe either side of a slender median lobe that runs out beyond them."""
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
    pts = [Vector((0, y_start + s.tail_len * t, prof.CZ(min(y_start + s.tail_len * t, prof.y1))))
           for t in (0.0, 0.4, 0.8, 1.05, 1.3)]
    mb.add(nh.tube(pts, [0.018, 0.013, 0.008, 0.005, 0.0], sides=6, scale_xy=(0.7, 1.0)), s.flank)
    for sign in (1, -1):
        axis, edge = [], []
        for i in range(n):
            u = i / (n - 1)
            y = y_start + s.tail_len * (0.75 + 0.55 * u)
            zc = prof.CZ(min(y, prof.y1))
            h = 0.02 * math.sin(math.pi * u) + 0.002
            axis.append((0, y, zc))
            edge.append((0, y + 0.5 * h, zc + sign * h))
        ef.caudal_web(mb, axis, edge, rays, rows=2)


if __name__ == "__main__":
    nh.run(build, SPEC.name, **ag.PREVIEW)
