"""
Procedural Echinochimaera meltoni (Early Carboniferous, Serpukhovian Bear Gulch Limestone of
Montana, a small chimaeroid fish; males up to about 15 cm long, females about half that) for
map colonies (Swim style).

A ratfish-like holocephalan, modelled as the spiny adult male (Lund 1977; holotype and
Commons restoration "Echinochimaera meltoni pair"): a big, deep, blunt head with a steep
forehead and a huge eye under a bony rim, the body tapering to a long thin tail that ends in a
small paddle (a low dorsal fold and a deeper ventral lobe); a tall raked spine at the front of
the first dorsal fin just behind the head, a tall fan-shaped second dorsal at mid-body, broad
wing-like pectoral fins swept back from low on the flank and small pelvics. Males carry a
crown of short spikes on the head and a row of denticles along the back. All fins are
aerofoils with rounded tips (nh_foil.foil); the trunk has egg cross-sections
(nh_foil.egg_body, set only while this script runs). Warm brown with dark spots, pale belly
(colour inferred from living ratfish).

Built with nh_car_fish. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/echinochimaera_meltoni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Echinochimaera.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_foil as nf  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SPINE = (0.86, 0.80, 0.66)
FIN = (0.36, 0.27, 0.19)
FIN_EDGE = (0.62, 0.52, 0.40)
RIM = (0.24, 0.17, 0.11)

MID = [(-0.6, -0.045), (-0.52, -0.015), (-0.38, 0.0), (0.6, 0.012)]
HEIGHT = [(-0.6, 0.0), (-0.597, 0.040), (-0.58, 0.082), (-0.54, 0.122), (-0.47, 0.145), (-0.38, 0.148),
          (-0.26, 0.128), (-0.12, 0.094), (0.02, 0.064), (0.16, 0.038), (0.32, 0.018), (0.48, 0.009),
          (0.6, 0.002)]
WIDTH = [(-0.6, 0.0), (-0.597, 0.036), (-0.57, 0.070), (-0.50, 0.096), (-0.40, 0.100), (-0.26, 0.084),
         (-0.12, 0.062), (0.02, 0.042), (0.16, 0.025), (0.32, 0.013), (0.48, 0.007), (0.6, 0.002)]


def top(y):
    return cf.interp(MID, y) + cf.interp(HEIGHT, y)


def bottom(y):
    return cf.interp(MID, y) - cf.interp(HEIGHT, y)


def fin_paint(co, n):
    k = 0.88 + 0.24 * (0.5 + 0.5 * noise.noise(co * 45.0))
    ray = 0.5 + 0.5 * noise.noise(Vector((co.x * 8.0, co.y * 90.0, co.z * 8.0)))
    c = nh.lerp(FIN, FIN_EDGE, 0.35 * ray)
    return tuple(min(1.0, v * k) for v in c)


def fins(sp, tree):
    out = []
    up = Vector((0, 0, 1))
    # first dorsal: membrane behind the tall spine, raked back
    out.append(nf.foil(Vector((0, -0.335, top(-0.335) - 0.02)), (0, 1, 0), (0, 0.42, 1),
                       [(0.0, 0.0, 0.10), (0.06, 0.003, 0.125), (0.13, 0.008, 0.145), (0.20, 0.014, 0.150),
                        (0.245, 0.024, 0.140), (0.27, 0.045, 0.120), (0.278, 0.06, 0.105)], 0.014, rows=12, th_min=0.004))
    # second dorsal: tall fan at mid-body
    out.append(nf.foil(Vector((0, -0.13, top(-0.13) - 0.02)), (0, 1, 0), (0, 0.38, 1),
                       [(0.0, 0.0, 0.15), (0.05, 0.008, 0.16), (0.10, 0.025, 0.165), (0.15, 0.05, 0.155),
                        (0.18, 0.075, 0.14), (0.195, 0.095, 0.125), (0.20, 0.105, 0.117)], 0.012, rows=12, th_min=0.004))
    # tail paddle: low dorsal fold and a deeper ventral lobe on the thin tail
    out.append(nf.foil(Vector((0, 0.36, top(0.36) - 0.008)), (0, 1, 0), up,
                       [(0.0, 0.0, 0.24), (0.018, 0.05, 0.235), (0.032, 0.11, 0.225), (0.04, 0.16, 0.215),
                        (0.044, 0.18, 0.205)], 0.008, rows=8, th_min=0.003))
    out.append(nf.foil(Vector((0, 0.30, bottom(0.30) + 0.008)), (0, 1, 0), (0, 0.15, -1),
                       [(0.0, 0.0, 0.30), (0.03, 0.04, 0.29), (0.055, 0.10, 0.27), (0.068, 0.16, 0.25),
                        (0.072, 0.19, 0.235)], 0.010, rows=8, th_min=0.003))
    for sx in (-1, 1):
        # broad wing-like pectorals, low on the flank behind the head, swept back
        out.append(nf.foil(Vector((sx * 0.085, -0.37, cf.interp(MID, -0.37) - 0.075)), (0, 1, 0.12),
                           (sx * 0.80, 0.42, -0.45),
                           [(0.0, 0.0, 0.17), (0.06, -0.012, 0.20), (0.12, -0.005, 0.205), (0.18, 0.02, 0.19),
                            (0.225, 0.05, 0.165), (0.255, 0.08, 0.14), (0.272, 0.10, 0.125), (0.28, 0.11, 0.118)], 0.022, rows=14, th_min=0.005))
        # small pelvics mid-ventral
        out.append(nf.foil(Vector((sx * 0.035, -0.03, bottom(-0.03) + 0.012)), (0, 1, 0.1), (sx * 0.55, 0.40, -0.73),
                           [(0.0, 0.0, 0.07), (0.035, 0.0, 0.075), (0.07, 0.02, 0.06), (0.09, 0.035, 0.045),
                            (0.097, 0.042, 0.038)], 0.012, rows=8, th_min=0.004))
    return [(bm, fin_paint) for bm in out]


def spine(sp, tree):
    """Tall, slightly curved first dorsal spine along the fin's leading edge."""
    y0 = -0.34
    z0 = top(y0) - 0.02
    d = Vector((0, 0.42, 1)).normalized()
    pts = [Vector((0, y0, z0)) + d * t + Vector((0, 0.012 * t * t / 0.09, 0)) for t in (0.0, 0.1, 0.2, 0.30)]
    return [(nh.tube(pts, [0.014, 0.011, 0.007, 0.0], sides=8), SPINE)]


def spikes(sp, tree):
    """Male armament: a crown of short spikes on the head and a denticle row along the back."""
    out = []
    head = [(-0.54, 0.03, 0.030), (-0.50, 0.045, 0.036), (-0.46, 0.05, 0.036), (-0.42, 0.04, 0.030)]
    for y, x, L in head:
        for sx in (-1, 1):
            loc, nrm, _i, _d = tree.ray_cast(Vector((sx * x, y, 1.0)), Vector((0, 0, -1)))
            if loc is None:
                continue
            d = (nrm + Vector((sx * 0.25, 0.45, 0.4))).normalized()
            out.append((nh.tube([loc - nrm * 0.004, loc + d * L * 0.6, loc + d * L],
                                [0.008, 0.004, 0.0], sides=6), SPINE))
    for i in range(16):
        y = -0.30 + i * 0.04
        if -0.15 < y < 0.07 or y > 0.34:
            continue
        loc, nrm, _i, _d = tree.ray_cast(Vector((0, y, 1.0)), Vector((0, 0, -1)))
        if loc is None:
            continue
        L = 0.022 if y < 0 else 0.016
        d = (nrm + Vector((0, 0.9, 0))).normalized()
        out.append((nh.tube([loc - nrm * 0.003, loc + d * L], [0.006, 0.0], sides=5), SPINE))
    return out


def eyes(sp, tree):
    """Huge eyes set into the head under a bony rim (not goggles)."""
    out = []
    ey, ez, er = -0.465, 0.045, 0.046
    for sx in (-1, 1):
        z = cf.interp(MID, ey) + ez
        loc, nrm, _i, _d = tree.ray_cast(Vector((sx * 1.0, ey, z)), Vector((-sx, 0, 0)))
        if loc is None:
            continue
        look = Vector((sx, -0.15, 0.12)).normalized()
        c = loc - look * er * 0.62

        def eye_col(co, n, c=c, lk=look):
            k = (co - c).normalized().dot(lk)
            return cf.PUPIL if k > 0.86 else ((0.45, 0.62, 0.52) if k > 0.72 else (0.06, 0.06, 0.06))
        out.append((nh.ellipsoid(c, (er, er, er), subdivisions=3), eye_col))
        # bony orbital rim, a flattened ring around the eye
        ring = []
        side = look.cross(Vector((0, 0, 1))).normalized()
        upv = side.cross(look).normalized()
        import math
        for k in range(17):
            a = k / 16 * math.tau
            ring.append(c + look * er * 0.32 + (side * math.cos(a) + upv * math.sin(a)) * er * 0.86)
        out.append((nh.tube(ring, [0.009] * len(ring), sides=6), RIM))
    return out


cf.body = nf.egg_body(egg=-0.06)

SPEC = cf.Spec(
    name="Echinochimaera",
    mid=MID, height=HEIGHT, width=WIDTH,
    fins=[],
    back=(0.36, 0.26, 0.17), flank=(0.52, 0.40, 0.27), belly=(0.86, 0.80, 0.68),
    fin_col=FIN, pattern="spots", pattern_col=(0.19, 0.13, 0.08), pattern_scale=0.8,
    eye=(-0.465, 0.045, 0.0005), iris=(0.45, 0.62, 0.52), gills=0,
    teeth=0, voxel=0.0045, max_tris=5200,
    fused_extra=[],
    extra=[fins, spine, spikes, eyes],
)

if __name__ == "__main__":
    cf.run(SPEC)
