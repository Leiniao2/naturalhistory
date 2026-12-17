"""
Procedural Nigersaurus taqueti (mid-Cretaceous rebbachisaurid sauropod, Elrhaz Formation,
Niger, Aptian-Albian ~115-105 Ma) for map colonies.

A small sauropod about 9 m long (Sereno et al. 2007) built for grazing: femur only ~1 m,
forelimbs about two-thirds the length of the hind limbs, so the back slopes down from the
hips to the shoulders; a short neck of 13 cervicals held low and angled down, and a light
skull ending in a broad, straight-edged, shovel-like muzzle wider than the rest of the head,
its front edge lined with hundreds of small teeth. A long, tapering tail. Grey-brown with
darker saddles, a paler underside and a light muzzle (colours conjectural).
Built with nh_sauropod (dossier: tools/dossiers/animals/nigersaurus_taqueti.md); the tooth
row is added through the builder's crisp hook. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/nigersaurus_taqueti.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Nigersaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_sauropod as sp  # noqa: E402

K = 0.2          # rows are in metres; the builder's detail sizes suit a ~19-unit-scale animal
TOOTH = (0.94, 0.91, 0.80)
MUZZLE = (0.74, 0.68, 0.56)

# (y, z, half width, half height above, half height below) in metres, tail tip -> skull
SPINE_M = [
    (6.00, 0.55, 0.0, 0.0, 0.0),
    (5.85, 0.60, 0.025, 0.025, 0.025),
    (5.30, 0.85, 0.05, 0.055, 0.055),
    (4.70, 1.18, 0.09, 0.10, 0.10),
    (4.10, 1.55, 0.15, 0.17, 0.17),
    (3.50, 1.88, 0.22, 0.26, 0.25),
    (2.90, 2.05, 0.30, 0.30, 0.32),    # tail base
    (2.35, 2.05, 0.47, 0.30, 0.48),    # hips, the highest point
    (1.70, 1.92, 0.50, 0.33, 0.62),
    (0.90, 1.72, 0.50, 0.36, 0.62),    # the back slopes down to the low shoulders
    (0.25, 1.58, 0.44, 0.34, 0.50),
    (0.00, 1.52, 0.44, 0.32, 0.44),    # shoulders
    (-0.40, 1.46, 0.30, 0.25, 0.30),
    (-0.70, 1.40, 0.22, 0.20, 0.22),   # neck base
    (-1.10, 1.30, 0.17, 0.16, 0.17),
    (-1.55, 1.17, 0.14, 0.13, 0.14),   # short neck held low, sloping down
    (-2.00, 1.02, 0.12, 0.11, 0.12),
    (-2.35, 0.91, 0.095, 0.10, 0.10),
    (-2.50, 0.86, 0.075, 0.085, 0.075),  # back of the skull
]

# light skull, narrow behind, widening into the broad straight-edged muzzle
HEAD_M = [
    (0.0, 0.0, 0.075, 0.085, 0.075),
    (-0.10, -0.01, 0.075, 0.075, 0.065),
    (-0.22, -0.03, 0.10, 0.05, 0.05),
    (-0.32, -0.045, 0.15, 0.042, 0.048),
    (-0.40, -0.05, 0.185, 0.042, 0.048),
    (-0.455, -0.05, 0.195, 0.040, 0.046),
    (-0.475, -0.05, 0.185, 0.032, 0.038),
    (-0.48, -0.05, 0.0, 0.0, 0.0),
]


def k(rows):
    return [tuple(v * K for v in r) for r in rows]


def make():
    s = sp.Spec(
        name="Nigersaurus", spine=k(SPINE_M), head=k(HEAD_M), head_pitch=42,
        hind=sp.Leg(0.31 * K, 2.3 * K, k([(0.0, 2.00, 0.27), (-0.04, 1.55, 0.25), (-0.10, 1.05, 0.20),
                                          (-0.05, 0.62, 0.16), (0.0, 0.28, 0.145), (-0.04, 0.07, 0.16)]),
                    muscle=tuple(v * K for v in (-0.10, 0.0, 1.75, 0.13, 0.44, 0.46))),
        fore=sp.Leg(0.31 * K, 0.0, k([(0.0, 1.45, 0.22), (0.02, 1.15, 0.21), (0.04, 0.80, 0.17),
                                      (0.02, 0.48, 0.14), (0.0, 0.22, 0.125), (-0.01, 0.07, 0.14)]),
                    front=True, muscle=tuple(v * K for v in (-0.09, 0.0, 1.40, 0.11, 0.36, 0.40))),
        stride=0.035, thumb_claw=True, claw_len=0.03,
        eye=(0.22, 0.80, 0.45, 0.0052), nostril=(0.30, 0.40, 0.90, 0.004),
        neck_base_y=-0.70 * K, tubercle=0.0011, pebble=0.0008, mouth_groove=0.0015, lip=0.1,
        back=(0.38, 0.33, 0.28), flank=(0.56, 0.50, 0.42), belly=(0.80, 0.76, 0.66), band=(0.24, 0.21, 0.18),
        band_freq=25.0, band_amt=0.5, mottle=0.2,
        voxel=0.0032, max_tris=17000,
    )
    ctx = sp.Ctx(s)
    L = -s.head[-1][0]
    inv = ctx.head_m.inverted()

    def paint(co, n, c):   # light muzzle
        if (co - ctx.skull).length < L * 1.3:
            f = -(inv @ co).y / L
            return nh.lerp(c, MUZZLE, 0.8 * nh.smoothstep(0.62, 0.82, f))
        return c
    s.paint = paint
    s.crisp = lambda mb, spec, ctx, tree: teeth(mb, spec, ctx)   # the muzzle tooth rows
    return s


def teeth(mb, spec, ctx):
    """The rows of small pencil teeth along the straight front edge of both jaws."""
    L = -spec.head[-1][0]
    dy, dz, hw, ht, hb = ctx.head_at(0.96)
    lip = dz - hb * spec.lip
    n = 22
    for i in range(n):
        x = (-1 + 2 * i / (n - 1)) * hw * 0.85
        y = -L * 0.985 + L * 0.03 * (abs(x) / hw) ** 2
        for base_z, tip_z in ((lip + hb * 0.25, lip - hb * 0.35), (lip - hb * 0.8, lip - hb * 0.15)):
            base = ctx.head_pt(x, y + L * 0.02, base_z)
            tip = ctx.head_pt(x, y - L * 0.06, tip_z)
            mb.add(sp.cone(base, tip, L * 0.014, 4), TOOTH, alpha=nh.HORN_ALPHA)


if __name__ == "__main__":
    sp.run(make, "Nigersaurus")
