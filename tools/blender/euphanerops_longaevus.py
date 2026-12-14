"""
Procedural Euphanerops longaevus for the map: a late anaspid, a jawless fish from the Late
Devonian (Frasnian, about 380 million years ago) of Miguasha, Quebec; about 10-15 cm long.

Slender and eel-like, almost scaleless, with a small terminal mouth, small eyes, a
remarkably long row of about 30 gill openings stretching back along the body, a long
low fin fold along the belly (anal fin fold), a low dorsal fold and a hypocercal tail
whose body axis turns down into the lower lobe. Specimens with tiny fish inside are among
the earliest records of vertebrates eating other vertebrates.
Colours unknown: olive-brown back with faint muscle-block bands, pale belly.
Built with nh_sil_fish.py. Faces -Y, pivot at the body centre (Swim).

Usage:
  blender --background --python tools/blender/euphanerops_longaevus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Euphanerops.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sil_fish as sf  # noqa: E402

SPEC = sf.Spec(
    name="Euphanerops",
    rows=[(-0.80, 0.008, 0.010, 0.010, 0.0), (-0.76, 0.034, 0.038, 0.036, 0.0), (-0.66, 0.048, 0.056, 0.052, 0.0),
          (-0.40, 0.050, 0.062, 0.058, 0.0), (0.00, 0.046, 0.060, 0.056, -0.005), (0.30, 0.036, 0.048, 0.044, -0.015),
          (0.55, 0.022, 0.032, 0.030, -0.040), (0.80, 0.004, 0.006, 0.006, -0.095)],
    power=2.0, skin="smooth", head_back=-0.66, myomeres=26,
    tail="hypo", tail_y0=0.46, tail_main=0.15, tail_minor=0.04,
    median=[(0.00, 0.42, 0.025, 1, 0.3)],   # low dorsal fold; the ventral 'fold' is the paired anal fins (_anal_fins)
    gills=(-0.62, -0.05, 30, -0.35, 0.007),
    eye_y=-0.71, eye_a=0.35, eye_r=0.024, mouth=(-0.80, -0.775, 0.0),
    back=(0.34, 0.30, 0.18), flank=(0.56, 0.50, 0.34), belly=(0.86, 0.82, 0.68), blotch=(0.20, 0.17, 0.10),
    blotch_amount=0.25, fin=(0.50, 0.45, 0.32), fin_edge=(0.74, 0.70, 0.56), ray=(0.34, 0.30, 0.20),
    iris=(0.70, 0.58, 0.28),
)


def _anal_fins(mb, prof):
    """Paired, fan-shaped anal fins (Sansom et al. 2013, Biol. Lett. 9: 20130002): one on each
    side, ventrolateral on the rear half of the trunk, spreading down and out."""
    import nh_foil

    def col(co, n):
        t = min(1.0, max(0.0, (abs(co.x) - 0.03) / 0.07))
        return nh.lerp(SPEC.fin, SPEC.fin_edge, 0.6 * nh.smoothstep(0.5, 1.0, t))

    y0 = 0.10
    for sg in (1, -1):
        p = prof.point(y0 + 0.12, -0.95, -0.004)
        bm = nh_foil.foil((sg * abs(p.x) * 0.7, y0, p.z), (0, 1, 0), (sg * 0.75, 0.0, -0.66),
                          [(0.000, 0.00, 0.30), (0.030, 0.02, 0.31), (0.055, 0.06, 0.315),
                           (0.072, 0.12, 0.30), (0.080, 0.18, 0.27), (0.084, 0.22, 0.24)],
                          th=0.012, rows=10, nc=8, th_min=0.002)
        mb.add(bm, col)


def build():
    eye = sf.ef.surface_eye

    def eye_and_fins(mb, prof, *a, **k):
        _anal_fins(mb, prof)
        return eye(mb, prof, *a, **k)
    sf.ef.surface_eye = eye_and_fins
    try:
        return sf.build(SPEC)
    finally:
        sf.ef.surface_eye = eye


if __name__ == "__main__":
    nh.run(build, SPEC.name, **sf.PREVIEW)
