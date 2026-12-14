"""
Procedural Dicynodon lacerticeps (Late Permian dicynodont, ~1.2 m) for map colonies.

The 'two dog-tooth' anomodont that names the whole group: a stout, barrel-bodied, short-
tailed plant eater with a short, high head ending in a sharp horny beak, and a single pair
of tusks pointing down from the upper jaw. Strong forelimbs held out to the side, hind
limbs more upright. Earthy brown with a darker beak and paler belly.
Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/dicynodon_lacerticeps.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Dicynodon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_per_tetra as pt  # noqa: E402

BEAK = (0.15, 0.12, 0.09)


def fused(b, spec):
    dz = spec.head[0][1] - HEAD[0][1]      # follow spec.drop

    def o(c, r, col, **kw):
        b.add(pt.oriented((c[0], c[1], c[2] + dz), r, **kw), col)
    for sx in (1, -1):
        # zygomatic arches flaring out behind the eyes: the widest part of the skull
        o((sx * 0.120, -0.440, 0.290), (0.040, 0.075, 0.045), spec.flank, roll=sx * 10)
        # supraorbital rim over the eye
        o((sx * 0.072, -0.525, 0.378), (0.030, 0.036, 0.020), spec.flank)
        # caniniform process carrying the tusk, bulging down at the side of the beak
        o((sx * 0.050, -0.598, 0.235), (0.028, 0.034, 0.042), spec.flank)
    o((0.0, -0.420, 0.392), (0.028, 0.075, 0.026), spec.flank)     # intertemporal ridge
    o((0.0, -0.655, 0.228), (0.032, 0.028, 0.046), BEAK)            # hooked upper beak tip
    o((0.0, -0.585, 0.205), (0.068, 0.070, 0.034), spec.flank)      # lower jaw / chin
    o((0.0, -0.630, 0.205), (0.040, 0.030, 0.026), BEAK)            # lower beak


def paint(co, n, c):
    beak = nh.smoothstep(-0.628, -0.652, co.y) * nh.smoothstep(0.275, 0.25, co.z)
    return nh.lerp(c, BEAK, beak)


# skull ~0.22 of the length, broad behind (temporal openings, flaring arches), with a short,
# deep, beaked snout (DB24 restoration; Owen's holotype skull; FMNH/AMNH dicynodont mounts)
HEAD = [
    (-0.36, 0.295, 0.11, 0.105),
    (-0.44, 0.31, 0.135, 0.105),
    (-0.50, 0.31, 0.13, 0.10),
    (-0.56, 0.295, 0.085, 0.094),
    (-0.61, 0.275, 0.058, 0.084),
    (-0.645, 0.25, 0.036, 0.068),
    (-0.662, 0.235, 0.0, 0.0),
]

SPEC = pt.Spec(
    name="Dicynodon",
    # stout barrel, back highest over the hips/mid-trunk, short tapering tail (~0.12 L)
    torso=[
        (-0.40, 0.255, 0.11, 0.11),
        (-0.30, 0.25, 0.16, 0.15),
        (-0.10, 0.24, 0.21, 0.16),
        (0.12, 0.245, 0.205, 0.16),
        (0.30, 0.23, 0.16, 0.135),
        (0.41, 0.205, 0.09, 0.082),
        (0.50, 0.175, 0.045, 0.042),
        (0.58, 0.15, 0.018, 0.018),
        (0.61, 0.145, 0.0, 0.0),
    ],
    head=HEAD,
    head_power=2.5,
    fangs=[(0.058, -0.600, 0.215, 0.062, 0.013, -0.010)],
    fore=pt.Limb(y=-0.22, z=0.17, x=0.16, upper=0.12, lower=0.12, sprawl=0.85, r=0.048, muscle=1.2,
                 foot=(0.048, 0.050, 0.016), toe_len=0.032, toe_r=0.011, claw=1.2, toe_yaw=18),
    hind=pt.Limb(y=0.27, z=0.18, x=0.13, upper=0.12, lower=0.13, sprawl=0.5, r=0.054, muscle=1.2,
                 foot=(0.045, 0.056, 0.016), toe_len=0.032, toe_r=0.011, claw=0.9),
    eye=(0.090, -0.530, 0.345, 0.015), brow=1.0, eye_sink=0.55, eye_col=(0.30, 0.22, 0.10), nostril=(0.035, -0.625, 0.30),
    back=(0.40, 0.31, 0.21), flank=(0.56, 0.45, 0.32), belly=(0.82, 0.75, 0.60), mark=(0.28, 0.21, 0.14),
    pattern="mottle", pattern_freq=8.0, pattern_amount=0.3, paint=paint,
    fused=fused, voxel=0.007, max_tris=11000,
)

if __name__ == "__main__":
    pt.main(SPEC)
