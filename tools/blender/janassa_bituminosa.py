"""
Procedural Janassa bituminosa (Late Permian petalodont, a relative of ratfish) for map colonies.

A strange, skate-like cartilaginous fish of the Kupferschiefer sea: a broad, flattened
body with huge, wing-like pectoral fins spread out to the sides, a short, blunt head with
eyes on top, a mouth full of rows of crushing tooth plates for shellfish, small pelvic
fins and a slim whip-like tail. Sandy brown above with darker spots, pale below.
Built with nh_car_fish (egg-section trunk, aerofoil disc fins from nh_foil). Faces -Y, pivot at the body centre (Swim style).

Usage:
  blender --background --python tools/blender/janassa_bituminosa.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Janassa.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_foil as nf  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

# Shape (dossier tools/dossiers/animals/janassa_bituminosa.md): a skate-like disc - huge rounded
# pectoral wings joined along the whole flattened trunk from just behind the short blunt head to
# the pelvic fins (Kupferschiefer body fossils, museum model Janassa.jpg, restoration
# Janassa_bituminosa.jpg), disc span ~0.75 L; rounded pelvic lobes behind it; a slim tail with two
# small rounded dorsal fins and a small caudal. The wings are aerofoils sunk into the body (no
# flat plates), and the trunk has true elliptical, flattened sections (local swaps below, used only
# while this script runs).
cf.body = nf.egg_body(egg=0.05, flat=0.8)


def wings(sp, tree=None):
    out = []
    for sx in (-1, 1):
        # pectoral: long base along the trunk, broad rounded outline, slightly drooping tip
        out.append(nf.foil((sx * 0.085, -0.47, -0.004), (0, 1, 0), (sx, 0, -0.06),
                           [(0.0, 0.0, 0.50), (0.08, 0.015, 0.49), (0.16, 0.05, 0.45), (0.23, 0.11, 0.39),
                            (0.28, 0.18, 0.32), (0.30, 0.235, 0.27)],
                           0.034, rows=16, nc=12, th_min=0.012))
        # pelvic: rounded lobe behind the disc
        out.append(nf.foil((sx * 0.035, 0.06, -0.012), (0, 1, 0), (sx, 0, -0.08),
                           [(0.0, 0.0, 0.13), (0.05, 0.01, 0.13), (0.09, 0.04, 0.11), (0.11, 0.07, 0.09)],
                           0.020, rows=8, nc=8, th_min=0.010))
    if tree is None:
        return out
    paint = make_paint(sp)
    return [(bm, paint) for bm in out]


_orig_paint = cf.make_paint


def make_paint(sp):
    """Body paint, but the disc and pelvics get the back colour and spots on top, belly below."""
    base = _orig_paint(sp)

    def paint(co, n):
        w = max(cf.interp(sp.width, co.y), 1e-3)
        if abs(co.x) <= w * 1.1:
            return base(co, n)
        top = nh.smoothstep(-0.25, 0.25, n.z)
        c = nh.lerp(sp.belly, nh.lerp(sp.flank, sp.back, nh.smoothstep(0.35, 0.05, abs(co.x))), top)
        spot = nh.smoothstep(0.38, 0.45, noise.noise(co * 32.0 / sp.pattern_scale)) * top
        c = nh.lerp(c, sp.pattern_col, spot)
        rim = nh.smoothstep(0.24, 0.31, abs(co.x)) * top * 0.35
        c = nh.lerp(c, sp.fin_col, rim)
        k = 0.93 + 0.14 * (0.5 + 0.5 * noise.noise(co * 40.0))
        return (c[0] * k, c[1] * k, c[2] * k)
    return paint


cf.make_paint = make_paint

SPEC = cf.Spec(
    name="Janassa",
    mid=[(-0.6, 0.0), (0.6, 0.0)],
    height=[(-0.6, 0.0), (-0.585, 0.022), (-0.54, 0.040), (-0.45, 0.052), (-0.25, 0.056), (-0.05, 0.048),
            (0.10, 0.032), (0.22, 0.020), (0.40, 0.012), (0.55, 0.006), (0.6, 0.0)],
    width=[(-0.6, 0.0), (-0.585, 0.040), (-0.54, 0.075), (-0.45, 0.100), (-0.25, 0.110), (-0.05, 0.092),
           (0.10, 0.055), (0.22, 0.030), (0.40, 0.016), (0.55, 0.008), (0.6, 0.0)],
    fins=[
        # two small rounded dorsals on the tail and a small caudal fringe
        ("mid", [(0.14, 0.025), (0.15, 0.045), (0.17, 0.058), (0.20, 0.060), (0.23, 0.045), (0.25, 0.018)]),
        ("mid", [(0.30, 0.012), (0.31, 0.030), (0.33, 0.040), (0.36, 0.038), (0.38, 0.020), (0.39, 0.008)]),
        ("mid", [(0.47, 0.004), (0.52, 0.020), (0.58, 0.016), (0.605, 0.0), (0.58, -0.012), (0.52, -0.014),
                 (0.47, -0.004)]),
    ],
    fin_th=0.010,
    back=(0.40, 0.33, 0.22), flank=(0.52, 0.44, 0.31), belly=(0.86, 0.82, 0.72),
    fin_col=(0.34, 0.27, 0.18), pattern="spots", pattern_col=(0.24, 0.18, 0.11), pattern_scale=0.9,
    eye=(-0.50, 0.040, 0.014), iris=(0.80, 0.72, 0.40), gills=0,
    teeth=6, tooth_len=0.006, mouth_y=(-0.592, -0.56), mouth_z=-0.022,
    voxel=0.0045, max_tris=6000,
    # wings as separate smooth aerofoils (roots sunk in the trunk), not voxel-fused: the remesh
    # chewed their thin trailing edges into a serrated rim
    extra=[wings],
)

if __name__ == "__main__":
    cf.run(SPEC)
