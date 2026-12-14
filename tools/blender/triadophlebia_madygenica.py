"""
Procedural Triadophlebia madygenica (Middle-Late Triassic Madygen Formation, Kyrgyzstan; a
triadophlebiomorph, a stem relative of dragonflies) for map colonies (Swarm style).

A dragonfly-like hunter with a wingspan of about 7.5 cm: four long, narrow, stalked
(petiolate) clear wings (see-through, nh_model.WING_ALPHA) with a dense, irregular dark vein
net (nh_venation "odonata"), a solid dark wing-spot near each tip, a large
head with big compound eyes, a stout thorax and a long, slender, banded abdomen. Legs tucked
into a basket under the thorax. Faces -Y, pivot at the body centre (flier).

Output: Assets/Resources/Models/Species/Triadophlebia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_fossil_kit as k  # noqa: E402

BODY = (0.20, 0.30, 0.20)
BAND = (0.62, 0.55, 0.28)
DARK = (0.08, 0.08, 0.06)
EYE = (0.32, 0.18, 0.10)
WING = (0.70, 0.72, 0.68)        # faintly smoky glass
VEIN = (0.16, 0.16, 0.13)


def stigma(u, v):
    return k.gauss(u, v, 0.86, 0.06, 0.045, 0.13)


def wcol(u, v):
    c = nh.lerp(VEIN, WING, nh.smoothstep(0.0, 0.12, u))
    return nh.lerp(c, DARK, min(1.0, stigma(u, v) * 1.4))


VENATION = dict(preset="odonata", n_long=8, cross=0.034)


def petiolate(cmax):
    import math

    def fn(u):
        if u < 0.14:
            return cmax * (0.15 + 0.15 * u / 0.14)
        if u < 0.5:
            return cmax * (0.30 + 0.70 * math.sin((u - 0.14) / 0.36 * math.pi / 2))
        t = (u - 0.5) / 0.5
        return cmax * (0.15 + 0.85 * math.sqrt(max(0.0, 1 - t ** 2.5)))
    return fn


def build():
    mb = nh.MeshBuilder()
    parts = [
        (nh.ellipsoid((0, -0.352, 0.0), (0.050, 0.036, 0.042), 2), BODY),                      # head (face/frons; eyes wrap its sides)
        (nh.uv_ellipsoid((0, -0.22, 0.0), (0.050, 0.085, 0.060), 14, 10), k.shade(BODY)),       # thorax
    ] + k.abdomen(-0.14, 0.62, 0.032, 0.018, n=11, flat=1.0, cols=(BODY, BAND))
    k.segs(mb, parts, voxel=0.006, max_tris=3500)
    for s in (-1, 1):
        mb.add(nh.ellipsoid((s * 0.034, -0.335, 0.024), (0.036, 0.048, 0.046), 3), k.shade(EYE, 0.6, 6))  # big eyes, nearly meeting on top
        k.tube_col(mb, [(s * 0.012, 0.62, 0.0), (s * 0.03, 0.68, 0.01)], [0.008, 0.0], DARK, sides=4)  # appendages
    k.tucked_legs(mb, (-0.27, -0.23, -0.19), 0.025, -0.04, 0.05, 0.007, DARK, back=-0.03)
    for s in (-1, 1):
        for root, span, chord, lead, seed in (((0.035, -0.26, 0.03), 0.78, 0.12, -0.01, 1),
                                              ((0.035, -0.19, 0.03), 0.74, 0.13, 0.03, 2)):
            mb.add(k.wing(root, span, petiolate(chord), wcol, lead_fn=lambda u, d=lead: d * u, nu=24, nv=5, sx=s,
                          th=0.003, clear=True, venation=VENATION, seed=seed + (s > 0) * 2, vein_col=VEIN,
                          vein_w=0.0016, opaque=lambda u, v: stigma(u, v) - 0.5), smooth=False)
    return k.finish_flier(mb, "Triadophlebia", half_body=0.05)


if __name__ == "__main__":
    nh.run(build, "Triadophlebia", background=(0.20, 0.28, 0.18), views=((35, 30), (0, 80), (-90, 8)))
