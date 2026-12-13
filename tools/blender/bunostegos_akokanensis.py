"""
Procedural Bunostegos akokanensis (Late Permian pareiasaur, ~2 m) for map colonies.

The "knobby-roofed" pareiasaur from the desert interior of Pangaea (today's Niger): a
cow-sized, heavily built plant-eater whose skull is covered with big, rounded bony knobs -
pairs over the snout and eyes and larger ones at the back and on the cheeks - with a deep,
armoured barrel body covered in osteoderms and, unusually for a pareiasaur, fairly upright
limbs carried under the body. Warm sandy-ochre with darker rust patches and pale knobs.
Built with nh_per_tetra. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/bunostegos_akokanensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Bunostegos.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402

KNOB = (0.68, 0.55, 0.38)        # bony knobs a little paler than the hide
# (y, z centre, half width, half height): a deep barrel held well off the ground on erect legs
# (belly clearance ~0.28 of back height), short conical tail
TORSO = [
    (-0.40, 0.50, 0.11, 0.12),
    (-0.32, 0.49, 0.20, 0.20),
    (-0.15, 0.47, 0.275, 0.265),
    (0.05, 0.465, 0.29, 0.27),
    (0.25, 0.455, 0.26, 0.235),
    (0.40, 0.43, 0.16, 0.14),
    (0.52, 0.39, 0.07, 0.065),
    (0.62, 0.35, 0.025, 0.025),
    (0.67, 0.34, 0.0, 0.0),
]
# a small, short pareiasaur skull carried low, crowned with big hemispherical knobs
HEAD = [
    (-0.38, 0.50, 0.13, 0.12),
    (-0.47, 0.50, 0.155, 0.125),
    (-0.56, 0.485, 0.14, 0.11),
    (-0.64, 0.46, 0.105, 0.09),
    (-0.69, 0.44, 0.07, 0.065),
    (-0.715, 0.43, 0.0, 0.0),
]


def fused(b, spec):
    def o(c, r):
        b.add(pt.oriented(c, r), KNOB)
    # skull knobs (Tsuji et al. 2013): 2-3 hemispherical bosses above and between the nostrils,
    # a laterally projecting supraorbital 'horn', a hemispherical supratemporal boss at each
    # back corner of the skull roof, plus cheek and jaw bosses
    o((0.0, -0.600, 0.565), (0.042, 0.045, 0.036))
    for sx in (1, -1):
        o((sx * 0.036, -0.648, 0.540), (0.036, 0.038, 0.030))
        o((sx * 0.155, -0.530, 0.570), (0.060, 0.046, 0.040))      # supraorbital horn
        o((sx * 0.190, -0.528, 0.572), (0.030, 0.032, 0.030))
        o((sx * 0.125, -0.395, 0.600), (0.052, 0.052, 0.046))      # supratemporal boss
        o((sx * 0.150, -0.470, 0.440), (0.048, 0.055, 0.048))      # cheek bosses
        o((sx * 0.130, -0.575, 0.425), (0.036, 0.040, 0.034))
        o((sx * 0.110, -0.520, 0.370), (0.030, 0.035, 0.028))      # jaw boss
    # osteoderm armour: a staggered field of low, flat-topped bony plates over the back and upper
    # flanks (fewer and larger than in Scutosaurus, no spines)
    for i in range(14):
        y = -0.32 + i * 0.06
        z, hw, hh, _x = pt.rows_at(spec.torso, y)
        if hw < 0.06:
            continue
        for k in range(7):
            t = -0.78 + 1.56 * k / 6 + (0.11 if i % 2 else 0.0)
            if abs(t) > 0.84:
                continue
            ang = t * 1.4
            x = hw * math.sin(ang)
            zz = z + hh * math.cos(ang) - 0.006
            r = 0.036 * (0.75 + 0.25 * min(1.0, hw / 0.25))
            b.add(pt.oriented((x, y, zz), (r, r * 1.05, r * 0.55), roll=-math.degrees(ang)), KNOB)
    for y in (0.48, 0.54, 0.60):
        z, hw, hh, _x = pt.rows_at(spec.torso, y)
        b.add(pt.oriented((0, y, z + hh - 0.004), (0.02, 0.024, 0.014)), KNOB)


def paint(co, n, c):
    from mathutils import noise
    v = noise.noise(co * 4.0 + pt.V((3, 1, 2)))
    return pt.nh.lerp(c, (0.48, 0.30, 0.17), 0.45 * pt.nh.smoothstep(0.2, 0.5, v))


SPEC = pt.Spec(
    name="Bunostegos",
    torso=TORSO,
    head=HEAD,
    head_power=2.6,
    # nearly erect limbs held under the body (Turner et al. 2015), unlike other pareiasaurs
    fore=pt.Limb(y=-0.21, z=0.40, x=0.20, upper=0.17, lower=0.22, sprawl=0.2, r=0.085, muscle=1.2,
                 foot=(0.06, 0.07, 0.026), toe_len=0.032, toe_r=0.016, claw=0.6),
    hind=pt.Limb(y=0.27, z=0.40, x=0.19, upper=0.18, lower=0.22, sprawl=0.15, r=0.092, muscle=1.25,
                 foot=(0.065, 0.08, 0.026), toe_len=0.032, toe_r=0.017, claw=0.6),
    eye=(0.125, -0.575, 0.515, 0.017), brow=1.0, eye_sink=0.55, nostril=(0.03, -0.705, 0.46),
    back=(0.52, 0.38, 0.24), flank=(0.66, 0.51, 0.33), belly=(0.80, 0.70, 0.54), mark=(0.40, 0.26, 0.16),
    pattern="none", paint=paint,
    fused=fused, voxel=0.0085, max_tris=14000, scale_bumps=1.5,
)

if __name__ == "__main__":
    pt.main(SPEC)
