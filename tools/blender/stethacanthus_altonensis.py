"""
Procedural Stethacanthus altonensis (Early Carboniferous seas of North America,
a stethacanthid shark about 70 cm to 1 m long) for map colonies (Swim style).

The "ironing-board shark": a stout shark with a blunt snout, big eyes and a near-symmetrical
crescent tail, whose first dorsal fin is turned into a tall spine topped by a broad, flat,
forward-tilted brush; the flat top of the brush and the top of the head are studded with
enlarged tooth-like denticles. Blue-grey above, pale below, the brush darker.
Shares the denticle helper with akmonistion_zangerli.py; built with nh_car_fish.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/stethacanthus_altonensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Stethacanthus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_foil as nf  # noqa: E402
import akmonistion_zangerli as ak  # noqa: E402
from mathutils import noise  # noqa: E402

FIN = (0.20, 0.23, 0.27)

# Proportions from the Bogdanov restoration (Stethacanthus1DB), the Akmonistion lateral profile
# (Coates & Sequeira 2001) and the Wikipedia description: a stout, blunt-snouted shark; the
# spine-brush complex rises over the pectoral girdle, narrow at the base and widening upward
# into an anvil whose flat, denticle-studded top is about as long as the body is deep and is
# tilted slightly forward; complex height ~0.7 x body depth; pectorals broad with a trailing
# whip (adult males); low-angle, near-symmetrical heterocercal tail.
cf.body = nf.egg_body(egg=0.03, flat=0.92)   # local: round egg sections, not a squarish superellipse


def brush(sp):
    # anvil: narrow, laterally thick base on the back widening upward, top chord long and swept forward
    parts = [nf.foil((0, -0.09, 0.07), (0, 1, 0), (0, -0.1, 1.0),
                     [(0.0, -0.10, 0.10), (0.05, -0.09, 0.085), (0.09, -0.085, 0.05), (0.13, -0.11, 0.035),
                      (0.16, -0.14, 0.045), (0.175, -0.15, 0.055)], 0.06, rows=18, nc=8, th_min=0.03)]
    # the flat "ironing-board" top, a little broader than the anvil, gently domed
    parts.append(nh.uv_ellipsoid((0, -0.14, 0.258), (0.05, 0.115, 0.018), 20, 10,
                                 deform=lambda v: 1.0 - 0.25 * max(0.0, -v.z)))
    return parts


def fins(sp, tree):
    out = []
    for sx in (-1, 1):
        # broad pectorals, swept back and down, with a trailing whip off the rear corner (males)
        out.append(nf.foil((sx * 0.07, -0.31, -0.065), (0, 1, 0), (sx * 0.72, 0.25, -0.62),
                           [(0.0, -0.01, 0.12), (0.07, 0.01, 0.12), (0.13, 0.04, 0.11), (0.17, 0.07, 0.11),
                            (0.185, 0.085, 0.105)], 0.022, rows=14, th_min=0.004))
        out.append(nf.foil((sx * 0.04, 0.10, -0.07), (0, 1, 0), (sx * 0.6, 0.2, -0.75),
                           [(0.0, -0.005, 0.08), (0.04, 0.01, 0.075), (0.07, 0.035, 0.07), (0.08, 0.05, 0.065)],
                           0.016, rows=10, th_min=0.003))
        whip = [(sx * (0.07 + 0.72 * 0.17), -0.31 + 0.25 * 0.17 + 0.105, -0.065 - 0.62 * 0.17),
                (sx * 0.17, -0.06, -0.17), (sx * 0.14, 0.06, -0.16), (sx * 0.11, 0.15, -0.14)]
        out.append(nh.tube(whip, [0.006, 0.004, 0.003, 0.001], sides=6))
    # small second dorsal and anal fin
    out.append(nf.foil((0, 0.22, 0.045), (0, 1, 0), (0, 0.3, 1.0),
                       [(0.0, -0.01, 0.09), (0.04, 0.02, 0.08), (0.065, 0.05, 0.075), (0.072, 0.06, 0.072)],
                       0.016, rows=8, th_min=0.003))
    # low-angle heterocercal tail: upper lobe a little longer than the lower
    out.append(nf.foil((0, 0.49, 0.02), (0, 1, 0), (0, 0.65, 0.76),
                       [(0.0, -0.05, 0.08), (0.07, -0.015, 0.065), (0.15, 0.02, 0.06), (0.22, 0.05, 0.065),
                        (0.26, 0.068, 0.072)], 0.024, rows=16, th_min=0.003))
    out.append(nf.foil((0, 0.50, 0.0), (0, 1, 0), (0, 0.6, -0.8),
                       [(0.0, -0.04, 0.065), (0.06, -0.012, 0.055), (0.12, 0.015, 0.05), (0.16, 0.03, 0.05),
                        (0.175, 0.04, 0.052)], 0.022, rows=12, th_min=0.003))
    return out


def fin_paint(co, n):
    k = 0.9 + 0.2 * (0.5 + 0.5 * noise.noise(co * 50.0))
    c = nh.lerp(FIN, (0.70, 0.70, 0.68), 0.5 * nh.smoothstep(0.0, -0.8, n.z))
    return (c[0] * k, c[1] * k, c[2] * k)


def fin_parts(sp, tree):
    return [(bm, fin_paint) for bm in fins(sp, tree)]


SPEC = cf.Spec(
    name="Stethacanthus",
    mid=[(-0.6, -0.01), (0.25, 0.0), (0.55, 0.02)],
    height=[(-0.6, 0.0), (-0.59, 0.04), (-0.52, 0.08), (-0.30, 0.115), (-0.05, 0.11), (0.2, 0.065),
            (0.40, 0.035), (0.50, 0.024), (0.55, 0.0)],
    width=[(-0.6, 0.0), (-0.59, 0.04), (-0.52, 0.075), (-0.30, 0.10), (-0.05, 0.09), (0.2, 0.05),
           (0.40, 0.026), (0.50, 0.02), (0.55, 0.0)],
    y1=0.55,
    fins=[],
    fused_extra=[brush],
    back=(0.24, 0.28, 0.33), flank=(0.40, 0.45, 0.50), belly=(0.86, 0.86, 0.82),
    fin_col=(0.20, 0.23, 0.27), pattern="none",
    eye=(-0.49, 0.03, 0.026), iris=(0.60, 0.62, 0.40), gills=5, gill_y=-0.38,
    voxel=0.0055, max_tris=10000,
    extra=[ak.denticles, fin_parts],
)

if __name__ == "__main__":
    cf.run(SPEC)
