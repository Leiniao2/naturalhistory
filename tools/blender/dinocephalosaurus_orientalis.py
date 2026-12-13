"""
Procedural Dinocephalosaurus orientalis (Middle Triassic archosauromorph, ~5 m).

A fully marine relative of Tanystropheus from Guizhou, China: a neck of over thirty long
vertebrae, longer than body and tail together, a small head with fang-like teeth, a short
body, a modest tail and flipper-like limbs. A fossil with an embryo shows it gave birth to
live young at sea. Built with nh_tri_tetrapod; painted olive-green with dark neck bands;
flipper blades are nh_foil aerofoils.
Faces -Y, pivot at the body centre (swimmer).

Output: Assets/Resources/Models/Species/Dinocephalosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402


import nh_foil as nf  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.35) / 0.65)
    return 0.07 * s * s


def bend(y):
    # a gentle S along the neck (more vertebrae than Tanystropheus: a more flexible neck)
    if y > -0.10:
        return 0.0
    return 0.025 * tt.math.sin((y + 0.10) * 6.5)


# Proportions from the Spiekman et al. 2024 skeletal of the complete skeleton IVPP V20295
# (Commons Dinocephalosaurus_(Skeletal_reconstruction), ~5 m with a diver for scale):
# skull 0.037 of the length, neck 0.43 (27+ slender cervicals: 0.023 L deep at the base,
# 0.013 mid, 0.009 behind the head), trunk 0.20 (0.047 L deep, broad ribcage), tail 0.33
# (deep base 0.031 L, tall spines and chevrons, laterally flattened). Fore and hind limbs
# about equal, ending in long flipper-like hands and feet (unlike Tanystropheus, whose
# forelimbs are small and whose feet are ordinary toes). Rows: (y, z, half-width, half-height[, x]).
AXIS = [
    (-1.000, 0.000, 0.003, 0.003, bend(-1.0)),
    (-0.985, 0.001, 0.008, 0.006, bend(-0.985)),
    (-0.965, 0.002, 0.012, 0.009, bend(-0.965)),
    (-0.945, 0.003, 0.016, 0.012, bend(-0.945)),
    (-0.930, 0.003, 0.015, 0.012, bend(-0.930)),
    (-0.915, 0.002, 0.0105, 0.010, bend(-0.915)),
    (-0.80, 0.001, 0.010, 0.010, bend(-0.80)),
    (-0.60, 0.000, 0.0125, 0.0125, bend(-0.60)),
    (-0.40, 0.000, 0.015, 0.015, bend(-0.40)),
    (-0.22, 0.000, 0.020, 0.020, bend(-0.22)),
    (-0.11, 0.000, 0.028, 0.026),
    (-0.04, 0.000, 0.044, 0.038),
    (0.06, 0.000, 0.060, 0.046),
    (0.18, 0.000, 0.060, 0.046),
    (0.28, 0.000, 0.050, 0.040),
    (0.36, 0.000, 0.030, 0.032, sway(0.36)),
    (0.50, 0.000, 0.019, 0.024, sway(0.50)),
    (0.68, 0.000, 0.012, 0.016, sway(0.68)),
    (0.86, 0.000, 0.006, 0.008, sway(0.86)),
    (1.00, 0.000, 0.0015, 0.002, sway(1.00)),
]

# upper arm / thigh only; the flipper blades are aerofoils added after the fuse (post)
FORE = tt.Limb(pts=[(0.045, -0.035, -0.020), (0.080, -0.005, -0.036), (0.105, 0.025, -0.042)],
               radii=[0.016, 0.012, 0.010], toes=0, claws=False)
HIND = tt.Limb(pts=[(0.040, 0.300, -0.018), (0.075, 0.330, -0.034), (0.100, 0.360, -0.040)],
               radii=[0.017, 0.013, 0.010], toes=0, claws=False)

# flipper blades: (root, span direction (x mirrored), span stations (v, le, te), thickness)
FLIPPERS = [
    ((0.100, 0.020, -0.041), (0.62, 0.76, -0.18),
     [(0.0, -0.010, 0.014), (0.03, -0.019, 0.023), (0.07, -0.017, 0.020), (0.105, -0.010, 0.012),
      (0.125, -0.003, 0.004)], 0.009),
    ((0.095, 0.355, -0.039), (0.55, 0.81, -0.18),
     [(0.0, -0.010, 0.014), (0.03, -0.020, 0.024), (0.08, -0.018, 0.021), (0.115, -0.010, 0.012),
      (0.135, -0.003, 0.004)], 0.009),
]


def add_flippers(mb, surf, spec):
    for root, span, st, th in FLIPPERS:
        for sx in (1, -1):
            bm = nf.foil((root[0] * sx, root[1], root[2]), (0, 1, 0), (span[0] * sx, span[1], span[2]),
                         st, th, rows=12, nc=9)
            mb.add(bm, lambda co, n: tt.paint(co, n, spec))


SPEC = tt.TetrapodSpec(
    name="Dinocephalosaurus",
    axis=AXIS,
    limbs=[FORE, HIND],
    sides=24,
    voxel=0.0050, max_tris=10000,
    pivot="centre",
    mouth=(-1.0, -0.935, -0.001, 0.001, 0.0025),
    teeth=(8, 0.011, 0.0024, -0.992, -0.945), lower_teeth=True,
    eyes=(-0.945, 0.009, 0.0060, (0.85, 0.65, 0.20), 0.009),
    # olive-green above, pale cream-green belly, darker neck bands (after Donnelly 2024; inferred)
    back=(0.24, 0.27, 0.15), flank=(0.48, 0.51, 0.32), belly=(0.86, 0.85, 0.68),
    pattern=("bands", (0.15, 0.17, 0.09), 40.0, 0.6, -0.915, -0.08),
    post=add_flippers,
)

if __name__ == "__main__":
    tt.run(SPEC)
