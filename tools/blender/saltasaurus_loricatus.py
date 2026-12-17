"""
Procedural Saltasaurus loricatus (Late Cretaceous armoured titanosaur, Lecho Formation,
Salta, Argentina, early Maastrichtian ~70 Ma) for map colonies.

A small, stocky titanosaur: 8.5 m and 2.5 t (Paul 2010) to 12.8 m and 6.9 t (Henderson). A
relatively short neck of shortened vertebrae raised forward, an extremely wide belly between
wide-set, short, stout pillar legs (wide-gauge titanosaur stance, short hands and feet, no
thumb claw), a short broad-snouted titanosaur skull and a medium, tapering tail. The back,
flanks and tail base are armoured: oval bony plates up to ~12 cm long set in a continuous
mosaic of small (~7 mm) ossicles. Sandy brown with darker plates and a pale belly (colour
unknown).
Built with nh_sauropod (dossier: tools/dossiers/animals/saltasaurus_loricatus.md); the
large plates are added through the builder's crisp hook, the ossicle mosaic is the skin's
tubercles and the baked scales. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/saltasaurus_loricatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Saltasaurus.fbx
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_sauropod as sp  # noqa: E402

K = 0.2          # rows are in metres; the builder's detail sizes suit a ~19-unit-scale animal
PLATE = (0.34, 0.26, 0.17)

# (y, z, half width, half height above, half height below) in metres, tail tip -> skull
SPINE_M = [
    (6.70, 0.62, 0.0, 0.0, 0.0),
    (6.55, 0.66, 0.018, 0.018, 0.018),
    (6.00, 0.86, 0.04, 0.045, 0.045),
    (5.30, 1.12, 0.075, 0.085, 0.085),
    (4.60, 1.38, 0.12, 0.13, 0.13),
    (4.00, 1.58, 0.18, 0.19, 0.19),
    (3.40, 1.76, 0.28, 0.27, 0.28),
    (2.80, 1.88, 0.48, 0.34, 0.40),    # tail base
    (2.20, 1.92, 0.80, 0.36, 0.62),    # hips, the ilia flaring wide
    (1.50, 1.90, 0.92, 0.42, 0.80),    # extremely wide, deep belly
    (0.70, 1.92, 0.88, 0.45, 0.78),
    (0.00, 1.98, 0.70, 0.44, 0.62),    # shoulders
    (-0.40, 2.08, 0.45, 0.36, 0.44),
    (-0.70, 2.22, 0.33, 0.28, 0.32),   # neck base
    (-1.10, 2.48, 0.25, 0.22, 0.24),
    (-1.55, 2.74, 0.20, 0.18, 0.19),   # short neck raised forward
    (-2.00, 2.95, 0.16, 0.15, 0.16),
    (-2.40, 3.07, 0.13, 0.125, 0.135),
    (-2.62, 3.10, 0.11, 0.11, 0.12),   # back of the skull
]

# titanosaur skull: deep at the back, the nasal region raised, a short broad rounded snout
HEAD_M = [
    (0.0, 0.0, 0.10, 0.11, 0.11),
    (-0.07, 0.01, 0.11, 0.125, 0.10),
    (-0.17, 0.01, 0.10, 0.11, 0.09),
    (-0.27, -0.015, 0.09, 0.075, 0.08),
    (-0.35, -0.025, 0.085, 0.055, 0.065),
    (-0.39, -0.03, 0.065, 0.038, 0.048),
    (-0.41, -0.03, 0.0, 0.0, 0.0),
]

# wide-gauge stance (Wilson & Carrano 1999: titanosaur femora angled outward with bevelled knee
# condyles, the humeri flared; trackways put the feet well out from the midline): outward
# offset of each leg joint in metres, top -> sole. Femur/humerus ~12 deg out, shin/forearm ~5 deg.
HIND_SPLAY_M = [0.0, 0.08, 0.17, 0.21, 0.23, 0.24]
FORE_SPLAY_M = [0.0, 0.09, 0.19, 0.25, 0.28, 0.29]


def k(rows):
    return [tuple(v * K for v in r) for r in rows]


def make():
    return sp.Spec(
        name="Saltasaurus", spine=k(SPINE_M), head=k(HEAD_M), head_pitch=25,
        head_extras=[(-0.026, 0.016, 0.019, 0.014, 0.008, 0)],   # brow over the orbits
        hind=sp.Leg(0.58 * K, 2.2 * K, k([(0.0, 1.80, 0.36), (-0.04, 1.40, 0.31), (-0.08, 0.98, 0.25),
                                          (-0.04, 0.60, 0.21), (0.0, 0.28, 0.195), (-0.04, 0.08, 0.21)]),
                    muscle=tuple(v * K for v in (-0.12, 0.0, 1.62, 0.18, 0.46, 0.46)),
                    splay=[v * K for v in HIND_SPLAY_M]),
        fore=sp.Leg(0.56 * K, 0.05 * K, k([(0.0, 1.85, 0.31), (0.02, 1.45, 0.27), (0.04, 1.00, 0.22),
                                           (0.02, 0.58, 0.185), (0.0, 0.27, 0.17), (-0.01, 0.08, 0.185)]),
                    front=True, muscle=tuple(v * K for v in (-0.12, 0.0, 1.75, 0.16, 0.40, 0.42)),
                    splay=[v * K for v in FORE_SPLAY_M]),
        stride=0.035, thumb_claw=False, claw_len=0.03,
        eye=(0.30, 0.86, 0.30, 0.0055), nostril=(0.62, 0.38, 0.75, 0.0045),
        neck_base_y=-0.70 * K, tubercle=0.0022, pebble=0.0012, mouth_groove=0.0018,
        back=(0.44, 0.34, 0.23), flank=(0.60, 0.50, 0.36), belly=(0.84, 0.78, 0.64), band=(0.30, 0.23, 0.15),
        band_freq=0.0, mottle=0.3,
        voxel=0.0036, max_tris=14000,
        crisp=lambda mb, spec, ctx, tree: plates(mb, spec, tree),   # the bony plates
    )


def plates(mb, spec, tree):
    """Oval bony plates (up to ~12 cm) scattered in loose rows over the back, flanks and tail base."""
    rnd = random.Random(11)
    y0, y1 = spec.fore.y - 0.05 * K, spec.hind.y + 1.4 * K
    for row_a in (0.25, 0.55, 0.85, 1.15):          # angle from the top of the back, each side
        n = int(14 - 3 * row_a * 2)
        for i in range(n):
            y = y0 + (y1 - y0) * (i + 0.5 + rnd.uniform(-0.3, 0.3)) / n
            z, hw, ht, hb = sp.sample_rows(spec.spine, y)
            for sx in (1, -1):
                a = row_a + rnd.uniform(-0.1, 0.1)
                d = Vector((sx * math.sin(a), 0.0, math.cos(a)))
                o = Vector((0.0, y, z)) + d * 1.0
                hit = tree.ray_cast(o, -d, 2.0)
                if hit[0] is None:
                    continue
                p, nrm = hit[0], hit[1]
                r = (0.045 + 0.025 * rnd.random()) * K * (1.0 - 0.25 * (row_a > 1.0))
                bm = nh.uv_ellipsoid((0, 0, 0), (r, r * 1.3, r * 0.45), segments=8, rings=5)
                rot = nrm.to_track_quat("Z", "Y").to_matrix().to_4x4()
                nh.transform(bm, Matrix.Translation(p + nrm * r * 0.05) @ rot)
                mb.add(bm, PLATE)


if __name__ == "__main__":
    sp.run(make, "Saltasaurus")
