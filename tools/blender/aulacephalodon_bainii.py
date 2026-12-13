"""
Procedural Aulacephalodon bainii (Late Permian dicynodont, ~2 m) for map colonies.

One of the largest Late Permian dicynodonts of the Karoo: a very broad, heavy skull with a
toothless horny beak, a pair of big downward tusks and large, rough bosses on top of the
snout (possibly used in shoving contests), on a massive, low barrel body with sprawling,
powerful forelimbs, more upright hind limbs and a short tail. Grey-brown hide with a dark
beak and pale bosses and tusks.
Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/aulacephalodon_bainii.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Aulacephalodon.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_per_tetra as pt  # noqa: E402

BEAK = (0.12, 0.10, 0.08)
BOSS = (0.58, 0.53, 0.43)       # rugose bone under thin skin: paler than the hide, not white


def fused(b, spec):
    dz = spec.head[0][1] - HEAD[0][1]      # follow spec.drop

    def o(c, r, col, **kw):
        b.add(pt.oriented((c[0], c[1], c[2] + dz), r, **kw), col)
    for sx in (1, -1):
        # huge rugose nasal bosses over the snout (adult male; Wikipedia, FMNH and NMNH skulls)
        o((sx * 0.068, -0.675, 0.535), (0.068, 0.080, 0.052), BOSS)
        o((sx * 0.040, -0.725, 0.500), (0.045, 0.050, 0.040), BOSS)
        # thick zygomatic arches flaring out behind the eyes - the widest part of the head
        o((sx * 0.200, -0.470, 0.455), (0.060, 0.110, 0.065), spec.flank, roll=sx * 10)
        # supraorbital rim and the raised temporal crest behind it
        o((sx * 0.105, -0.585, 0.590), (0.040, 0.050, 0.028), BOSS)
        o((sx * 0.050, -0.420, 0.625), (0.045, 0.090, 0.035), spec.flank)
        # caniniform process that carries the tusk, bulging down at the side of the beak
        o((sx * 0.090, -0.695, 0.385), (0.040, 0.050, 0.055), spec.flank)
    o((0.0, -0.785, 0.360), (0.050, 0.040, 0.055), BEAK)     # hooked beak tip
    o((0.0, -0.700, 0.325), (0.090, 0.090, 0.040), spec.flank)   # lower jaw / chin


def paint(co, n, c):
    beak = nh.smoothstep(-0.725, -0.765, co.y) * nh.smoothstep(0.47, 0.42, co.z)
    return nh.lerp(c, BEAK, beak)


# huge, broad, deep skull (~0.3 of the length), widest across the zygomatic arches
HEAD = [
    (-0.36, 0.48, 0.17, 0.14),
    (-0.44, 0.49, 0.215, 0.15),
    (-0.52, 0.49, 0.205, 0.145),
    (-0.60, 0.47, 0.160, 0.130),
    (-0.68, 0.44, 0.120, 0.115),
    (-0.74, 0.41, 0.085, 0.095),
    (-0.78, 0.385, 0.050, 0.065),
    (-0.795, 0.375, 0.0, 0.0),
]

SPEC = pt.Spec(
    name="Aulacephalodon",
    torso=[
        (-0.40, 0.42, 0.13, 0.13),
        (-0.30, 0.42, 0.23, 0.21),
        (-0.12, 0.43, 0.31, 0.26),
        (0.08, 0.43, 0.31, 0.255),
        (0.26, 0.41, 0.26, 0.22),
        (0.40, 0.37, 0.15, 0.13),
        (0.50, 0.33, 0.06, 0.06),
        (0.58, 0.30, 0.02, 0.02),
        (0.61, 0.29, 0.0, 0.0),
    ],
    head=HEAD,
    head_power=2.5,
    fangs=[(0.092, -0.700, 0.345, 0.11, 0.022, -0.02)],
    fore=pt.Limb(y=-0.20, z=0.30, x=0.25, upper=0.16, lower=0.20, sprawl=0.75, r=0.08, muscle=1.3,
                 foot=(0.072, 0.072, 0.024), toe_len=0.035, toe_r=0.017, claw=1.0, toe_yaw=18),
    hind=pt.Limb(y=0.26, z=0.30, x=0.21, upper=0.15, lower=0.21, sprawl=0.45, r=0.088, muscle=1.25,
                 foot=(0.068, 0.08, 0.024), toe_len=0.035, toe_r=0.017, claw=0.8),
    eye=(0.140, -0.590, 0.545, 0.016), brow=1.0, eye_sink=0.55, nostril=(0.05, -0.755, 0.455),
    back=(0.34, 0.31, 0.26), flank=(0.50, 0.46, 0.39), belly=(0.72, 0.67, 0.56), mark=(0.24, 0.22, 0.18),
    pattern="mottle", pattern_freq=6.0, pattern_amount=0.35, paint=paint,
    fused=fused, voxel=0.008, max_tris=14000, scale_bumps=1.3, drop=0.04,
    marks=[(BOSS, nh.IVORY_ALPHA)],        # the bosses: rough bone, not skin
)

if __name__ == "__main__":
    pt.main(SPEC)
