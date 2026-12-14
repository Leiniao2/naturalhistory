"""
Procedural Elginia mirabilis (Late Permian pareiasaur, ~60 cm) for map colonies.

A small, spectacularly horned pareiasaur from the Elgin sandstones of Scotland: a compact,
barrel-shaped, armoured body studded with bony knobs, short stout limbs and a short tail,
and a broad head crowned with a ring of long, pointed bony horns and spikes - a pair of
large horns sweeping back from the skull roof and rows of shorter spikes on the cheeks and
over the eyes. Sandy grey-brown with pale bone-coloured horns and knobs.
Built with nh_per_tetra, body after the reworked Scutosaurus. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/elginia_mirabilis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Elginia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_per_tetra as pt  # noqa: E402
from mathutils import Vector as V  # noqa: E402

# Proportions (dossier tools/dossiers/animals/elginia_mirabilis.md): a typical pareiasaur body
# (broad barrel, low belly, short conical tail ~0.2 L) like the reworked Scutosaurus, but with a
# skull ~0.17 L that is triangular from above - broadest across the back of the cheeks, short
# snout - crowned by the most elaborate horn set of any pareiasaur (Newton 1893 plates): long
# supratemporal horns sweeping back and out, backward spines along the squamosal and
# quadratojugal margins, three horns on each orbit rim, paired parietal/frontal horns and a
# median boss, and spines on the jugal, maxilla and nasals.
BONE = (0.58, 0.53, 0.42)        # osteoderm bosses a little paler than the skin
HORN = (0.70, 0.64, 0.50)        # horn sheaths (grooved, keratin-covered: Wikipedia) paler still
TORSO = [
    (-0.36, 0.38, 0.11, 0.11),
    (-0.29, 0.385, 0.21, 0.17),
    (-0.14, 0.39, 0.285, 0.215),
    (0.06, 0.39, 0.30, 0.22),
    (0.26, 0.38, 0.275, 0.20),
    (0.42, 0.345, 0.17, 0.13),
    (0.53, 0.29, 0.085, 0.068),
    (0.64, 0.245, 0.038, 0.032),
    (0.72, 0.22, 0.0, 0.0),
]
HEAD = [
    (-0.33, 0.40, 0.15, 0.12),
    (-0.40, 0.39, 0.165, 0.12),
    (-0.47, 0.38, 0.14, 0.105),
    (-0.53, 0.37, 0.105, 0.088),
    (-0.58, 0.36, 0.07, 0.068),
    (-0.61, 0.355, 0.042, 0.045),
    (-0.622, 0.352, 0.0, 0.0),
]
DROP = 0.04


def fused(b, spec):
    dz = spec.head[0][1] - HEAD[0][1]      # follow spec.drop

    def spike(pts, r):
        b.add(pt.nh.tube([V(p) + V((0, 0, dz)) for p in pts], [r] + [r * (1 - k / (len(pts) - 1)) ** 0.8 * 0.9
                                                              for k in range(1, len(pts))], sides=10), HORN)

    def boss(c, r):
        b.add(pt.oriented((c[0], c[1], c[2] + dz), (r, r, r * 0.7)), BONE)

    for sx in (1, -1):
        # supratemporal horns: the longest, from the back corner of the skull roof, curving
        # back, out and a little up (about 0.4 of the skull length beyond the skull)
        spike([(sx * 0.125, -0.36, 0.50), (sx * 0.20, -0.35, 0.525), (sx * 0.28, -0.325, 0.56),
               (sx * 0.345, -0.275, 0.60)], 0.030)
        # squamosal / quadratojugal spines along the back of the cheek, pointing back and out
        for z, ln, r in ((0.45, 0.065, 0.018), (0.39, 0.075, 0.020), (0.33, 0.06, 0.018)):
            spike([(sx * 0.15, -0.37, z), (sx * (0.17 + ln * 0.5), -0.37 + ln * 0.6, z - 0.01),
                   (sx * (0.17 + ln * 0.8), -0.37 + ln, z - 0.02)], r)
        # jugal spine below and behind the eye, out and down
        spike([(sx * 0.15, -0.47, 0.33), (sx * 0.19, -0.46, 0.305), (sx * 0.215, -0.45, 0.285)], 0.017)
        # three horns on the upper orbit rim, short and pointing up and out
        for y, ln in ((-0.505, 0.030), (-0.475, 0.040), (-0.445, 0.032)):
            spike([(sx * 0.115, y, 0.475), (sx * (0.13 + ln * 0.4), y + 0.004, 0.475 + ln * 0.7),
                   (sx * (0.14 + ln * 0.6), y + 0.008, 0.475 + ln)], 0.012)
        # frontal and two pairs of parietal horns on the skull roof, pointing up and back
        for x, y, ln in ((0.05, -0.47, 0.030), (0.065, -0.41, 0.038), (0.09, -0.37, 0.034)):
            spike([(sx * x, y, 0.505), (sx * (x + 0.006), y + ln * 0.4, 0.505 + ln * 0.7),
                   (sx * (x + 0.01), y + ln * 0.7, 0.505 + ln)], 0.011)
        # maxillary and nasal spines on the short snout
        spike([(sx * 0.075, -0.56, 0.37), (sx * 0.10, -0.565, 0.355), (sx * 0.115, -0.565, 0.345)], 0.011)
        spike([(sx * 0.03, -0.585, 0.42), (sx * 0.036, -0.59, 0.44), (sx * 0.04, -0.592, 0.452)], 0.009)
        # rugose bosses: cheek and lower jaw
        boss((sx * 0.14, -0.42, 0.40), 0.026)
        boss((sx * 0.10, -0.49, 0.30), 0.020)
    boss((0.0, -0.40, 0.52), 0.024)        # median parietal boss
    spike([(0.0, -0.39, 0.53), (0.0, -0.375, 0.555), (0.0, -0.365, 0.566)], 0.012)
    # osteoderms: dense staggered field of bossed plates over the back and upper flanks
    for i in range(18):
        y = -0.31 + i * 0.05
        z, hw, hh, _x = pt.rows_at(spec.torso, y)
        if hw < 0.05:
            continue
        for k in range(9):
            t = -0.8 + 1.6 * k / 8 + (0.09 if i % 2 else 0.0)
            if abs(t) > 0.86:
                continue
            ang = t * 1.45
            x = hw * math.sin(ang)
            zz = z + hh * math.cos(ang) - 0.004
            nrm = V((math.sin(ang) / max(hw, 1e-3), 0, math.cos(ang) / max(hh, 1e-3))).normalized()
            big = abs(t) < 0.3
            r = (0.028 if big else 0.022) * (0.75 + 0.25 * min(1.0, hw / 0.25))
            c = V((x, y, zz))
            b.add(pt.oriented(c, (r, r, r * 0.7), roll=-math.degrees(math.atan2(nrm.x, nrm.z))), BONE)
            if big:
                b.add(pt.cone(c + nrm * r * 0.4, c + nrm * r * 1.4, r * 0.42, sides=8), BONE)


SPEC = pt.Spec(
    name="Elginia",
    torso=TORSO, head=HEAD, head_power=2.6,
    fore=pt.Limb(y=-0.19, z=0.28, x=0.23, upper=0.14, lower=0.18, sprawl=0.65, r=0.075, muscle=1.2,
                 foot=(0.060, 0.062, 0.022), toe_len=0.03, toe_r=0.014, claw=0.7, toe_yaw=18),
    hind=pt.Limb(y=0.27, z=0.28, x=0.20, upper=0.15, lower=0.19, sprawl=0.5, r=0.082, muscle=1.25,
                 foot=(0.062, 0.070, 0.022), toe_len=0.03, toe_r=0.015, claw=0.7, toe_yaw=14),
    eye=(0.125, -0.475, 0.44, 0.017), brow=1.1, eye_sink=0.6, nostril=(0.03, -0.615, 0.385),
    back=(0.40, 0.36, 0.28), flank=(0.52, 0.47, 0.36), belly=(0.70, 0.64, 0.50), mark=(0.27, 0.23, 0.17),
    pattern="mottle", pattern_freq=7.0, pattern_amount=0.3,
    fused=fused, voxel=0.0065, max_tris=16000, scale_bumps=1.5, drop=DROP,
    marks=[(HORN, pt.nh.IVORY_ALPHA)],     # horn sheaths: ivory-like, not skin
)

if __name__ == "__main__":
    pt.main(SPEC)
