"""
Procedural Shunosaurus lii (Dashanpu sauropod, Lower Shaximiao Formation, Sichuan, China)
for map colonies.

A comparatively small, short-necked sauropod: 9.5 m and 3 t (Paul 2010), known from many
complete skeletons. Hips higher than the shoulders (forelimbs shorter), a deep barrel, a
short neck held forward and a little raised (comparable to dicraeosaurids), a modest,
fairly long low skull, and a long tail ending in a small bony club made of fused, swollen
caudals with two pairs of short conical spikes (osteoderms ~5 cm long). Thumb claw on the
hands, three outward claws on the feet. Olive-grey with dark mottled blotches over the back,
a pale belly and a bone-coloured club (colour unknown).
Built with nh_sauropod (dossier: tools/dossiers/animals/shunosaurus_lii.md); the club spikes
are added through the builder's crisp hook. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/shunosaurus_lii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Shunosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_sauropod as sp  # noqa: E402

K = 0.2          # rows are in metres; the builder's detail sizes suit a ~19-unit-scale animal
CLUB = (0.60, 0.55, 0.44)
SPIKE = (0.82, 0.76, 0.62)

# (y, z, half width, half height above, half height below) in metres, tail tip -> skull
SPINE_M = [
    (6.32, 0.95, 0.0, 0.0, 0.0),
    (6.24, 0.97, 0.05, 0.05, 0.05),
    (5.80, 1.08, 0.07, 0.08, 0.08),
    (5.20, 1.25, 0.10, 0.11, 0.11),
    (4.60, 1.48, 0.15, 0.17, 0.17),
    (4.00, 1.75, 0.22, 0.25, 0.26),
    (3.40, 2.03, 0.32, 0.31, 0.36),    # tail base; the tail is held off the ground
    (2.90, 2.17, 0.48, 0.32, 0.52),    # hips, the highest point of the back
    (2.30, 2.12, 0.58, 0.34, 0.72),
    (1.40, 2.02, 0.62, 0.40, 0.82),    # deep barrel
    (0.40, 1.95, 0.57, 0.42, 0.72),
    (0.00, 1.94, 0.50, 0.40, 0.58),    # shoulders, below the hips
    (-0.45, 2.00, 0.38, 0.32, 0.42),
    (-0.72, 2.12, 0.28, 0.26, 0.30),   # neck base
    (-1.08, 2.38, 0.21, 0.20, 0.23),
    (-1.46, 2.64, 0.17, 0.16, 0.18),   # short neck raised ~35 degrees
    (-1.84, 2.88, 0.14, 0.13, 0.15),
    (-2.18, 3.04, 0.12, 0.115, 0.13),
    (-2.42, 3.10, 0.105, 0.105, 0.115),  # back of the skull
]

# fairly long, low skull, rounded snout
HEAD_M = [
    (0.0, 0.0, 0.095, 0.11, 0.10),
    (-0.08, 0.01, 0.105, 0.12, 0.095),
    (-0.20, 0.0, 0.09, 0.085, 0.09),
    (-0.32, -0.02, 0.075, 0.06, 0.075),
    (-0.42, -0.03, 0.06, 0.045, 0.06),
    (-0.47, -0.03, 0.04, 0.028, 0.04),
    (-0.49, -0.03, 0.0, 0.0, 0.0),
]

CLUB_C = (0.0, 6.08, 1.02)            # centre of the club (metres)


def k(rows):
    return [tuple(v * K for v in r) for r in rows]


def kj(joints):
    return [tuple(v * K for v in j) for j in joints]


def make():
    s = sp.Spec(
        name="Shunosaurus", spine=k(SPINE_M), head=k(HEAD_M), head_pitch=26,
        head_extras=[(-0.01, -0.018, 0.019, 0.022, 0.012, 0)],      # deep jaw angle
        blobs=[(0.0, CLUB_C[1] * K, CLUB_C[2] * K, 0.17 * K, 0.34 * K, 0.15 * K, False)],  # the tail club
        hind=sp.Leg(0.37 * K, 2.9 * K, kj([(0.0, 2.15, 0.32), (-0.05, 1.65, 0.30), (-0.12, 1.10, 0.24),
                                           (-0.06, 0.66, 0.19), (0.0, 0.30, 0.17), (-0.05, 0.08, 0.19)]),
                    muscle=tuple(v * K for v in (-0.11, 0.0, 1.85, 0.16, 0.48, 0.50))),
        fore=sp.Leg(0.36 * K, 0.05 * K, kj([(0.0, 1.98, 0.27), (0.03, 1.55, 0.26), (0.06, 1.05, 0.21),
                                            (0.03, 0.60, 0.17), (0.0, 0.28, 0.155), (-0.02, 0.08, 0.17)]),
                    front=True, muscle=tuple(v * K for v in (-0.10, 0.0, 1.92, 0.14, 0.40, 0.46))),
        stride=0.035, thumb_claw=True, claw_len=0.035,
        eye=(0.30, 0.86, 0.30, 0.0055), nostril=(0.72, 0.55, 0.55, 0.0045),
        neck_base_y=-0.72 * K, tubercle=0.0012, pebble=0.0009, mouth_groove=0.0022,
        back=(0.30, 0.31, 0.22), flank=(0.47, 0.47, 0.36), belly=(0.84, 0.80, 0.66), band=(0.17, 0.18, 0.12),
        spot_scale=28.0, mottle=0.3, band_freq=0.0,
        voxel=0.0035, max_tris=17000,
    )
    cy = CLUB_C[1] * K

    def paint(co, n, c):
        return nh.lerp(c, CLUB, nh.smoothstep(cy - 0.09, cy - 0.05, co.y))
    s.paint = paint
    s.crisp = lambda mb, spec, ctx, tree: spikes(mb)   # the club spikes
    return s


def spikes(mb):
    """Two pairs of short conical spikes on the club, up and out (5 cm, drawn ~13 cm to read)."""
    cx, cy, cz = (v * K for v in CLUB_C)
    for dy in (-0.10 * K, 0.10 * K):
        for sx in (1, -1):
            base = Vector((sx * 0.11 * K, cy + dy, cz + 0.09 * K))
            d = Vector((sx * 0.75, 0.25, 0.65)).normalized()
            mb.add(sp.cone(base, base + d * 0.16 * K, 0.04 * K, 7), SPIKE, alpha=nh.HORN_ALPHA)


if __name__ == "__main__":
    sp.run(make, "Shunosaurus")
