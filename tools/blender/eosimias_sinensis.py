"""
Procedural Eosimias sinensis (Shanxi / Jiangsu, China, middle Eocene, ~45 Ma) for map colonies.

A tiny early anthropoid (Eosimiidae) of ~70-140 g, pygmy-marmoset-sized, known from lower jaws,
teeth and referred ankle bones (calcaneus / talus of anthropoid build: an arboreal quadruped
that walked and ran along branches, a leaper only occasionally). Reconstructed here as a
small, long-bodied, long-tailed primate on short, nearly equal limbs, with a short-faced,
rounded head: a short muzzle with a deep, short lower jaw (vertical spatulate incisors, big
canines), medium forward-facing eyes (no hint of the huge nocturnal orbits of tarsiers),
and small rounded ears that stand clear of the fur (no marmoset mane). Coat unknown:
grey-brown agouti above, paler buff below (inferred from small living arboreal primates).
Built with the primate kit in macaca_fuscata.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/eosimias_sinensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EosimiasSinensis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import noise  # noqa: E402
import macaca_fuscata as kit  # noqa: E402

COAT = (0.50, 0.46, 0.40)
BACK = (0.36, 0.33, 0.29)
BELLY = (0.76, 0.68, 0.54)
DARK = (0.12, 0.09, 0.07)
EAR = (0.36, 0.28, 0.24)

TAIL = [(0, 0.33, 0.41), (0, 0.44, 0.353), (0, 0.57, 0.247), (0, 0.72, 0.15), (0, 0.9, 0.11),
        (0, 1.09, 0.11), (0, 1.27, 0.14), (0, 1.41, 0.19)]


def paint(p, n, K, c):
    H = K.H
    q = H.local(p)
    tick = noise.noise(p * 70.0)
    c = nh.lerp(c, DARK, 0.25 * nh.smoothstep(0.15, 0.6, tick) * nh.smoothstep(-0.2, 0.6, n.z))
    # darker skin round the eyes, pale chin and lips
    for e, _g, sx in K.eyes:
        d = (p - e).length / (K.S["eye_r"] * H.k)
        c = nh.lerp(c, (0.18, 0.13, 0.10), 0.6 * nh.smoothstep(1.9, 1.3, d))
    # paler buff cheeks and throat round the dark muzzle (after the Bogdanov restoration)
    side = nh.smoothstep(-0.1, -0.3, q.y) * nh.smoothstep(0.05, -0.15, q.z)
    c = nh.lerp(c, BELLY, 0.55 * side)
    # tail darkening toward the tip
    if p.y > 0.9:
        c = nh.lerp(c, BACK, nh.smoothstep(0.9, 1.4, p.y) * 0.8)
    return c


SPEC = dict(
    name="EosimiasSinensis",
    body=[(-0.368, 0.42, 0.07, 0.06, 0.07, 0.5),
          (-0.285, 0.405, 0.12, 0.11, 0.12, 0.5),
          (-0.138, 0.405, 0.13, 0.12, 0.125, 0.5),
          (0.018, 0.41, 0.135, 0.12, 0.12, 0.45),
          (0.166, 0.42, 0.15, 0.12, 0.115, 0.45),
          (0.276, 0.415, 0.13, 0.1, 0.1, 0.5),
          (0.35, 0.405, 0.045, 0.04, 0.04, 0.5)],
    shoulder=(0.08, -0.25, 0.36), hip=(0.085, 0.22, 0.38),
    arm=(0.21, 0.20), hand=(0.11, 0.045), leg=(0.26, 0.25), foot=(0.19, 0.05),
    arm_r=(0.055, 0.045, 0.028), leg_r=(0.08, 0.055, 0.03),
    stride=0.07, wrist_up=0.12, heel_up=0.1,
    digit_r=0.0075, claws=False, nail=(0.30, 0.25, 0.20),
    neck=[(0, -0.31, 0.44), (0, -0.46, 0.52)], neck_r=(0.11, 0.095),
    head_c=(0, -0.53, 0.53), head=0.26, pitch=-4.0,
    cran=(0.44, 0.5, 0.41), cran_c=(0, 0.05, 0.05),
    face_w=0.34, orbit=(0.13, -0.39, 0.06), eye_r=0.075, eye_sink=1.1, eye_fwd=0.93,
    brow=0.045, brow_z=0.12, iris=(0.40, 0.25, 0.10), sclera=(0.10, 0.07, 0.05),
    muzzle=(0.14, 0.15, 0.11), muzzle_c=(0, -0.50, -0.16),
    nose=(0.035, 0.025), nose_z=-0.02, nostril="plat",
    chin=(0.10, 0.10, 0.07), chin_c=(0, -0.50, -0.27),
    cheek=(0.13, 0.12, 0.11), cheek_c=(0.19, -0.27, -0.13),
    jaw_c=(0, -0.22, -0.25), jaw=(0.23, 0.27, 0.12),
    ear=dict(c=(0.37, 0.08, 0.15), size=0.34, yaw=20, tilt=-8, cup=0.22, thick=0.06,
             outline=[(0.0, 0.0), (0.12, 0.08), (0.42, 0.42), (0.55, 0.75), (0.5, 0.95), (0.3, 1.0),
                      (0.12, 0.85), (0.02, 0.5)],
             col=EAR, inner=(0.55, 0.40, 0.36)),
    tail=dict(pts=TAIL, r=[0.055, 0.05, 0.048, 0.046, 0.044, 0.042, 0.04, 0.03]),
    fur=0.009, fur_freq=40.0,
    coat=COAT, back=BACK, belly=BELLY, belly_amt=0.75, hand_col=(0.30, 0.24, 0.20),
    face_col=(0.28, 0.24, 0.22), face_mask=(0.12, 0.10, -0.15, 0.95),
    paint=paint, voxel=0.0055, max_tris=7000,
)


def build():
    return kit.build_primate(SPEC)


if __name__ == "__main__":
    nh.run(build, "EosimiasSinensis", ground=(0.32, 0.40, 0.24), views=((35, 20), (-90, 5), (150, 35)))
