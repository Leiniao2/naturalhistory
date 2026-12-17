"""
Procedural Lichnomesopsyche gloriae (late Middle Jurassic of Daohugou, Inner Mongolia; a
long-proboscid mesopsychid scorpionfly) for map colonies (Swarm style).

A scorpionfly about 2.8 cm long with a long, tube-like, hairy sucking proboscis hanging down
and forward from a small head with big eyes and thread antennae; a slim body and four long,
equal, rounded wings spread flat: a pale, see-through membrane (nh_model.WING_ALPHA) with solid
dark cross-bands and spots and the branching veins of a scorpionfly with scattered crossveins
(nh_venation). Legs tucked under the
thorax. Faces -Y, pivot at the body centre (flier).

Output: Assets/Resources/Models/Species/Lichnomesopsyche.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

BODY = (0.24, 0.18, 0.12)
RING = (0.40, 0.30, 0.18)
DARK = (0.10, 0.08, 0.06)
WING = (0.78, 0.74, 0.62)
MARK = (0.22, 0.15, 0.10)
VEIN = (0.20, 0.15, 0.10)
VENATION = dict(preset="net", n_long=8, forks=0.9, cross=0.055, open_cells=4.0, depth=1)


def mark(u, v):
    """Mesopsychid pattern (Lian et al. 2021 photos of L. daohugouensis; Ren et al. 2010): a dark
    pterostigma, small brown clouds round the crossveins and a ragged partial band near the
    apex -- not bold full-width bands. No eyespots are recorded for the genus."""
    du = 0.012 * noise.noise(Vector((u * 9.0, v * 7.0, 2.1)))  # ragged, uneven edges
    spots = [(0.80, 0.07, 0.08, 0.07, 1.4),                     # pterostigma
             (0.28, 0.30, 0.04, 0.10, 1.0), (0.40, 0.58, 0.04, 0.10, 1.0), (0.50, 0.20, 0.035, 0.09, 1.0),
             (0.58, 0.45, 0.04, 0.10, 1.0), (0.68, 0.70, 0.04, 0.08, 0.9), (0.18, 0.50, 0.045, 0.08, 0.9),
             (0.46, 0.40, 0.03, 0.30, 0.85),                     # ragged mid band
             (0.88, 0.42, 0.035, 0.30, 0.95)]                    # ragged band near the apex
    m = max(g * k.gauss(u + du, v, u0, v0, su, sv) for u0, v0, su, sv, g in spots)
    return min(1.0, m * 1.2)


def build():
    mb = nh.MeshBuilder()
    parts = [
        (nh.ellipsoid((0, -0.30, 0.0), (0.040, 0.040, 0.042), 2), BODY),
        (nh.uv_ellipsoid((0, -0.20, 0.0), (0.060, 0.085, 0.060), 16, 12), k.shade(BODY)),
    ] + k.abdomen(-0.13, 0.38, 0.056, 0.020, n=9, cols=(BODY, RING), taper_pow=1.6)
    k.segs(mb, parts, voxel=0.006, max_tris=3000)
    k.eyes(mb, 0.035, -0.315, 0.012, 0.022)
    # the long siphon proboscis, hanging down and curving forward, fringed with hairs
    pts = [(0, -0.33, -0.02), (0, -0.37, -0.09), (0, -0.40, -0.17), (0, -0.43, -0.24), (0, -0.47, -0.29)]
    k.tube_col(mb, pts, [0.011, 0.010, 0.009, 0.008, 0.004], k.shade(DARK, 0.4), sides=6)
    for i in range(1, 4):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        for j in range(3):
            p = a.lerp(b, j / 3)
            for s in (-1, 1):
                k.tube_col(mb, [p, p + Vector((s * 0.02, -0.006, -0.004))], [0.003, 0.0], DARK, sides=3)
    for s in (-1, 1):
        k.antenna(mb, (s * 0.015, -0.33, 0.03), (s * 0.35, -1.0, 0.3), 0.30, 0.005, DARK, curl=0.1)
        k.tube_col(mb, [(s * 0.008, 0.36, 0.0), (s * 0.03, 0.42, 0.01)], [0.006, 0.0], DARK, sides=4)  # cerci
    k.tucked_legs(mb, (-0.24, -0.20, -0.16), 0.025, -0.03, 0.045, 0.006, BODY)
    wc = k.veined(WING, (0.45, 0.36, 0.24), (0.35, 0.27, 0.18), MARK,
                  lambda u, v: nh.smoothstep(0.28, 0.56, mark(u, v)), edge=0.04)
    veined = dict(clear=True, venation=VENATION, vein_col=VEIN, vein_w=0.0016, th=0.0035, max_cross=80,
                  opaque=lambda u, v: mark(u, v) - 0.5)
    for s in (-1, 1):
        mb.add(k.wing((0.035, -0.245, 0.02), 0.72, k.round_chord(0.06, 0.225, 0.5, 0.35), wc,
                      lead_fn=lambda u: -0.04 * u, nu=20, nv=6, sx=s, seed=1 + 2 * (s > 0), **veined), smooth=False)
        mb.add(k.wing((0.035, -0.17, 0.015), 0.66, k.round_chord(0.07, 0.24, 0.45, 0.35), wc,
                      lead_fn=lambda u: 0.10 * u, nu=20, nv=6, sx=s, seed=2 + 2 * (s > 0), **veined), smooth=False)
    return k.finish_flier(mb, "Lichnomesopsyche", half_body=0.05)


if __name__ == "__main__":
    nh.run(build, "Lichnomesopsyche", background=(0.20, 0.28, 0.18), views=((35, 30), (0, 80), (-90, 8)))
