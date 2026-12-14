"""
Procedural Elonichthys peltigerus (Late Carboniferous Mazon Creek of Illinois and Linton of
Ohio, a palaeoniscoid ray-finned fish about 15-20 cm long) for map colonies (Swim style).

A torpedo/spindle-shaped body armoured in thick, shiny rhombic ganoid scales (painted as a
fine diamond lattice of glossy scale rows), a large eye set far forward, a big oblique mouth
with small sharp teeth, a single dorsal fin set far back opposite the anal fin, and a
strongly heterocercal tail: the body sweeps up into the long upper lobe, with a shorter
lower lobe below. Dark olive back, bronze-gold flanks, silvery belly.
Fins are aerofoils with rounded tips (nh_foil.foil), the trunk has elliptical sections
(nh_foil.egg_body, set only while this script runs) and the eyes sit in the skull.
Built with nh_car_fish (paint wrapped with the scale lattice). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/elonichthys_peltigerus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Elonichthys.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_b2_carboniferous_fish as bf  # noqa: E402
import nh_foil as nf  # noqa: E402
from mathutils import Vector  # noqa: E402

def scaled_paint(sp):
    """Clean back/flank/belly gradient with a diamond lattice of ganoid scale rows (dark seams,
    glossy centres) over the body; the fins keep the plain fin colour."""

    def paint(co, n):
        h = max(cf.interp(sp.height, co.y), 1e-3)
        w = max(cf.interp(sp.width, co.y), 1e-3)
        z = co.z - cf.zmid(sp, co.y)
        up = z / h
        if abs(z) > h * 1.12 or abs(co.x) > w * 1.2:
            return sp.fin_col
        c = nh.lerp(sp.flank, sp.back, nh.smoothstep(0.15, 0.7, up))
        c = nh.lerp(c, sp.belly, nh.smoothstep(-0.15, -0.6, up))
        if co.y < -0.47:  # head: smooth enamelled bones, no scale rows
            return c
        p = 0.058
        u = ((co.y * 0.7 + z) / p) % 1.0
        v = ((co.y * 0.7 - z) / p) % 1.0
        seam = max(nh.smoothstep(0.14, 0.0, min(u, 1 - u)), nh.smoothstep(0.14, 0.0, min(v, 1 - v)))
        glow = max(0.0, 1.0 - 4.0 * ((u - 0.5) ** 2 + (v - 0.5) ** 2))
        c = tuple(min(1.0, ch * (1.0 + 0.22 * glow)) for ch in c)
        return nh.lerp(c, (c[0] * 0.40, c[1] * 0.36, c[2] * 0.28), 0.8 * seam)
    return paint


cf.make_paint = scaled_paint


MID = [(-0.6, -0.012), (-0.5, 0.0), (0.15, 0.0), (0.35, 0.03), (0.6, 0.15)]
HEIGHT = [(-0.6, 0.0), (-0.596, 0.022), (-0.57, 0.048), (-0.50, 0.085), (-0.42, 0.108), (-0.32, 0.125), (-0.1, 0.122),
          (0.12, 0.088), (0.30, 0.045), (0.42, 0.026), (0.6, 0.004)]
WIDTH = [(-0.6, 0.0), (-0.596, 0.018), (-0.57, 0.036), (-0.50, 0.056), (-0.42, 0.068), (-0.32, 0.072), (-0.1, 0.066),
         (0.12, 0.046), (0.30, 0.025), (0.42, 0.015), (0.6, 0.003)]
FIN = (0.30, 0.28, 0.17)
FIN_EDGE = (0.55, 0.48, 0.30)
RAY = (0.16, 0.15, 0.09)


def top(y):
    return cf.interp(MID, y) + cf.interp(HEIGHT, y)


def bottom(y):
    return cf.interp(MID, y) - cf.interp(HEIGHT, y)


def fin_paint(co, n):
    """Fine dark fin rays on an olive-bronze web, paler towards the edge."""
    import math
    ray = 0.5 + 0.5 * math.sin((co.y * 0.6 + co.z) * 260.0 + co.x * 40.0)
    c = nh.lerp(FIN, FIN_EDGE, 0.25 + 0.25 * (abs(co.z) + abs(co.x)) / 0.25)
    return nh.lerp(c, RAY, 0.45 * nh.smoothstep(0.6, 0.95, ray))


def fins(sp, tree):
    """Palaeoniscoid fin set as aerofoils with rounded tips (nh_foil.foil): one swept dorsal
    far back, the anal opposite and a little behind it, a strongly heterocercal tail (the
    scaled axis turns up into a slim upper lobe edged by a fringe of fulcral scales, with a
    deep back-swept lower lobe), pectorals low behind the operculum and small pelvics."""
    out = []
    out.append(nf.foil(Vector((0, 0.07, top(0.07) - 0.012)), (0, 1, 0), (0, 0.55, 1),
                       [(0.0, 0.0, 0.16), (0.05, 0.012, 0.15), (0.10, 0.045, 0.125), (0.135, 0.085, 0.105),
                        (0.15, 0.105, 0.10), (0.155, 0.112, 0.102)], 0.014, rows=10, th_min=0.004))
    out.append(nf.foil(Vector((0, 0.13, bottom(0.13) + 0.012)), (0, 1, 0), (0, 0.55, -1),
                       [(0.0, 0.0, 0.17), (0.04, 0.012, 0.16), (0.08, 0.04, 0.13), (0.11, 0.075, 0.11),
                        (0.125, 0.095, 0.105), (0.13, 0.102, 0.106)], 0.014, rows=10, th_min=0.004))
    # caudal web: root along the underside of the upturned axis, deep back-swept lower lobe,
    # concave (forked) trailing edge running up to the tip of the upper lobe
    y0 = 0.32
    root = Vector((0, y0, bottom(y0) + 0.008))
    out.append(nf.foil(root, (0, 1, 0.56), (0, 0.38, -1),
                       [(0.0, 0.0, 0.31), (0.05, 0.035, 0.285), (0.10, 0.075, 0.24), (0.15, 0.12, 0.205),
                        (0.19, 0.165, 0.20), (0.215, 0.195, 0.212), (0.225, 0.21, 0.222)], 0.016, rows=14,
                       th_min=0.004))
    for sx in (-1, 1):
        out.append(nf.foil(Vector((sx * 0.052, -0.42, cf.interp(MID, -0.42) - 0.075)), (0, 1, 0.1),
                           (sx * 0.62, 0.60, -0.50),
                           [(0.0, 0.0, 0.065), (0.04, -0.006, 0.078), (0.09, 0.008, 0.072), (0.13, 0.035, 0.058),
                            (0.15, 0.05, 0.05), (0.155, 0.054, 0.049)], 0.012, rows=10, th_min=0.004))
        out.append(nf.foil(Vector((sx * 0.032, -0.06, bottom(-0.06) + 0.012)), (0, 1, 0.05), (sx * 0.45, 0.4, -0.8),
                           [(0.0, 0.0, 0.08), (0.03, 0.002, 0.08), (0.06, 0.02, 0.065), (0.08, 0.035, 0.052),
                            (0.085, 0.04, 0.05)], 0.010, rows=8, th_min=0.004))
    return [(bm, fin_paint) for bm in out]


def eyes(sp, tree):
    """Large eyes set far forward, sunk into the skull (not goggles)."""
    out = []
    ey, ez, er = -0.525, 0.028, 0.034
    for sx in (-1, 1):
        z = cf.interp(MID, ey) + ez
        loc, nrm, _i, _d = tree.ray_cast(Vector((sx * 1.0, ey, z)), Vector((-sx, 0, 0)))
        if loc is None:
            continue
        look = Vector((sx, -0.2, 0.08)).normalized()
        c = loc - look * er * 0.62

        def eye_col(co, n, c=c, lk=look):
            k = (co - c).normalized().dot(lk)
            return cf.PUPIL if k > 0.88 else ((0.80, 0.66, 0.34) if k > 0.80 else (0.10, 0.09, 0.06))
        out.append((nh.ellipsoid(c, (er, er, er), subdivisions=3), eye_col))
    return out


def details(sp, tree):
    return bf.mouth_line(sp, tree, -0.598, -0.47, -0.018, -0.05, r=0.004)


cf.body = nf.egg_body(egg=0.0)

SPEC = cf.Spec(
    name="Elonichthys",
    mid=MID, height=HEIGHT, width=WIDTH,
    fins=[],
    voxel=0.0045, max_tris=6500,
    back=(0.20, 0.22, 0.12), flank=(0.66, 0.50, 0.22), belly=(0.86, 0.86, 0.82),
    fin_col=FIN, pattern="none",
    eye=(-0.525, 0.028, 0.0005), iris=(0.85, 0.70, 0.30), gills=0,
    teeth=9, tooth_len=0.010, mouth_y=(-0.59, -0.48), mouth_z=-0.035,
    extra=[details, fins, eyes],
)

if __name__ == "__main__":
    cf.run(SPEC)
