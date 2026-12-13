"""
Procedural Akmonistion zangerli (Early Carboniferous of Bearsden, Scotland, a stethacanthid
shark about 60-70 cm long) for map colonies (Swim style).

A stocky shark with a blunt snout, big eyes and a nearly symmetrical crescent tail, carrying
its trademark: a tall dorsal spine topped by a flat, anvil-shaped "brush" whose upper surface,
like the top of the head, bristles with enlarged tooth-like denticles. Dark grey-brown above,
pale below. Built with nh_car_fish. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/akmonistion_zangerli.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Akmonistion.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
from mathutils import Vector  # noqa: E402

DENTICLE = (0.80, 0.78, 0.70)
BRUSH = (0.18, 0.17, 0.17)


def brush(sp):
    parts = [nh.tube([(0, -0.12, 0.08), (0, -0.13, 0.2), (0, -0.12, 0.27)], [0.028, 0.024, 0.03], sides=10)]
    # anvil: flat-topped block wider fore-aft than the spine, overhanging forward
    parts.append(nh.uv_ellipsoid((0, -0.14, 0.30), (0.035, 0.10, 0.045), 16, 10,
                                 deform=lambda v: 1.0 - 0.25 * max(0.0, v.z) ** 4))
    return parts


def denticles(sp, tree):
    out = []
    for i in range(7):
        for j in range(3):
            y = -0.22 + i * 0.025
            x = (j - 1) * 0.018
            loc, nrm, _i, _d = tree.ray_cast(Vector((x, y, 1.0)), Vector((0, 0, -1)))
            if loc is not None and loc.z > 0.25:
                out.append((nh.tube([loc - nrm * 0.002, loc + Vector((0, -0.006, 0.016))], [0.006, 0.0], sides=4),
                            DENTICLE))
    for i in range(4):
        for j in range(2):
            y = -0.50 + i * 0.03
            x = (j - 0.5) * 0.03
            loc, nrm, _i, _d = tree.ray_cast(Vector((x, y, 1.0)), Vector((0, 0, -1)))
            if loc is not None:
                out.append((nh.tube([loc - nrm * 0.002, loc + nrm * 0.012], [0.005, 0.0], sides=4), DENTICLE))
    return out


# ---------------------------------------------------------------- Akmonistion's own build
# brush() and denticles() above are kept unchanged: stethacanthus_altonensis.py imports
# denticles(). Akmonistion now uses k_brush / k_denticles / k_fins (Coates & Sequeira 2001
# lateral profile, AkmonistionRenderComposite): a fusiform shark, depth ~0.15 of total length;
# the spine-brush complex rises over the pectoral girdle as a broad, back-swept fin-like base
# that narrows and then flares into a long, flat-topped brush (top ~0.17 of body length, about
# one body depth above the back) crowned with enlarged denticles, more denticles capping the
# head; broad swept pectorals, small pelvics, a small second dorsal, no anal fin; a large,
# near-symmetrical crescent tail (span ~0.28 of length).

import nh_foil as nf  # noqa: E402
from mathutils import noise  # noqa: E402

K_FIN = (0.20, 0.19, 0.19)


def k_brush(sp):
    # vertical span so the top stays level; the leading edge slopes back, the trailing edge is
    # concave, and the top flares fore and aft into the brush
    parts = [nf.foil((0, -0.31, 0.055), (0, 1, 0), (0, 0, 1.0),
                     [(0.0, 0.0, 0.18), (0.06, 0.02, 0.16), (0.12, 0.04, 0.14), (0.16, 0.04, 0.17),
                      (0.19, 0.035, 0.24), (0.20, 0.035, 0.255)], 0.05, rows=18, nc=8, th_min=0.026)]
    # the flat top of the brush, slightly convex, as wide as the base is thick
    parts.append(nh.uv_ellipsoid((0, -0.165, 0.252), (0.034, 0.115, 0.020), 20, 10,
                                 deform=lambda v: 1.0 - 0.3 * max(0.0, -v.z)))
    return parts


def k_denticles(sp, tree):
    out = []
    # brush top: dense rows of hooked, back-pointing denticles
    for i in range(12):
        for j in range(3):
            y = -0.265 + i * 0.018 + (j % 2) * 0.006
            x = (j - 1) * 0.017
            loc, nrm, _i, _d = tree.ray_cast(Vector((x, y, 1.0)), Vector((0, 0, -1)))
            if loc is not None and loc.z > 0.235:
                out.append((nh.tube([loc - nrm * 0.002, loc + Vector((0, 0.004, 0.012)),
                                     loc + Vector((0, 0.010, 0.016))], [0.0055, 0.003, 0.0], sides=5), DENTICLE))
    # head cap
    for i in range(5):
        for j in range(3):
            y = -0.53 + i * 0.024
            x = (j - 1) * 0.022
            loc, nrm, _i, _d = tree.ray_cast(Vector((x, y, 1.0)), Vector((0, 0, -1)))
            if loc is not None:
                out.append((nh.tube([loc - nrm * 0.002, loc + nrm * 0.010], [0.0045, 0.0], sides=4), DENTICLE))
    return out


def k_fin_paint(co, n):
    k = 0.9 + 0.2 * (0.5 + 0.5 * noise.noise(co * 50.0))
    c = nh.lerp(K_FIN, (0.70, 0.69, 0.66), 0.5 * nh.smoothstep(0.0, -0.8, n.z))
    return (c[0] * k, c[1] * k, c[2] * k)


def k_fins(sp, tree):
    out = []
    for sx in (-1, 1):
        # broad pectorals swept back and down, rounded tips
        out.append(nf.foil((sx * 0.065, -0.30, -0.055), (0, 1, 0), (sx * 0.75, 0.30, -0.55),
                           [(0.0, -0.01, 0.11), (0.06, 0.01, 0.11), (0.11, 0.04, 0.105), (0.15, 0.07, 0.10),
                            (0.165, 0.085, 0.098)], 0.020, rows=14, th_min=0.004))
        # small pelvics
        out.append(nf.foil((sx * 0.035, 0.12, -0.055), (0, 1, 0), (sx * 0.6, 0.25, -0.75),
                           [(0.0, -0.005, 0.07), (0.035, 0.01, 0.065), (0.06, 0.03, 0.06), (0.068, 0.045, 0.058)],
                           0.014, rows=10, th_min=0.003))
    # small, back-swept second dorsal
    out.append(nf.foil((0, 0.17, 0.045), (0, 1, 0), (0, 0.35, 1.0),
                       [(0.0, -0.01, 0.085), (0.035, 0.02, 0.075), (0.058, 0.05, 0.07), (0.066, 0.06, 0.068)],
                       0.015, rows=8, th_min=0.003))
    # crescent tail: upper lobe a little longer than the lower, both tapering to rounded points
    out.append(nf.foil((0, 0.45, 0.02), (0, 1, 0), (0, 0.62, 0.78),
                       [(0.0, -0.05, 0.09), (0.07, -0.012, 0.07), (0.15, 0.025, 0.062), (0.22, 0.055, 0.066),
                        (0.255, 0.072, 0.074)], 0.026, rows=16, th_min=0.003))
    out.append(nf.foil((0, 0.46, 0.0), (0, 1, 0), (0, 0.58, -0.81),
                       [(0.0, -0.045, 0.075), (0.06, -0.012, 0.06), (0.12, 0.016, 0.052), (0.17, 0.034, 0.052),
                        (0.19, 0.044, 0.055)], 0.024, rows=12, th_min=0.003))
    return [(bm, k_fin_paint) for bm in out]


SPEC = cf.Spec(
    name="Akmonistion",
    mid=[(-0.6, -0.012), (0.25, 0.0), (0.52, 0.02)],
    height=[(-0.6, 0.0), (-0.59, 0.035), (-0.52, 0.066), (-0.32, 0.090), (-0.10, 0.088), (0.15, 0.058),
            (0.35, 0.032), (0.46, 0.022), (0.52, 0.0)],
    width=[(-0.6, 0.0), (-0.59, 0.035), (-0.52, 0.062), (-0.32, 0.080), (-0.10, 0.075), (0.15, 0.046),
           (0.35, 0.024), (0.46, 0.018), (0.52, 0.0)],
    y1=0.52,
    fins=[],
    fused_extra=[k_brush],
    back=(0.22, 0.21, 0.21), flank=(0.36, 0.35, 0.34), belly=(0.84, 0.82, 0.76),
    fin_col=K_FIN, pattern="none",
    eye=(-0.49, 0.03, 0.025), iris=(0.55, 0.55, 0.35), gills=5, gill_y=-0.38,
    voxel=0.0055, max_tris=10000,
    extra=[k_denticles, k_fins],
)

if __name__ == "__main__":
    cf.body = nf.egg_body(egg=0.03, flat=0.92)   # this run only: round egg sections, not a squarish superellipse
    cf.run(SPEC)
