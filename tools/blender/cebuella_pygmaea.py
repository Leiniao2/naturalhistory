"""
Procedural Cebuella pygmaea (pygmy marmoset) (western Amazonia, living) for map colonies.

The smallest true monkey: head and body 12-15 cm, tail 17-23 cm (~1.5x the body), ~100 g.
A long, low, squirrel-like body on short limbs (the hind limbs longer, the rump carried above
the shoulders), claw-like nails on every digit but the big toe. The round head is ringed by a
thick mane of grizzled fur that hides the small ears; the short, flat face has large,
forward-facing brown eyes, a pale nose bar and muzzle, white cheek flecks. The coat is a fine
agouti mix of tawny-gold, grey and black above, warmer tawny-orange below; the tail is
faintly ringed with black.
Built with the primate kit in macaca_fuscata.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/cebuella_pygmaea.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CebuellaPygmaea.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
import macaca_fuscata as kit  # noqa: E402

COAT = (0.56, 0.47, 0.30)
BACK = (0.34, 0.31, 0.24)
BELLY = (0.74, 0.54, 0.28)
PALE = (0.80, 0.74, 0.60)
BLACK = (0.08, 0.06, 0.05)

TAIL = [(0, 0.35, 0.37), (0, 0.46, 0.33), (0, 0.59, 0.22), (0, 0.73, 0.11), (0, 0.91, 0.06),
        (0, 1.11, 0.05), (0, 1.31, 0.07), (0, 1.48, 0.12), (0, 1.59, 0.19)]


def paint(p, n, K, c):
    H = K.H
    q = H.local(p)
    # agouti grizzle: fine dark/light ticking over the back and mane
    tick = noise.noise(p * 70.0)
    c = nh.lerp(c, BLACK, 0.35 * nh.smoothstep(0.1, 0.6, tick) * nh.smoothstep(-0.2, 0.6, n.z))
    c = nh.lerp(c, PALE, 0.25 * nh.smoothstep(0.2, 0.7, -tick))
    # faint dark cross-bands over the lower back and rump
    if p.y > -0.05 and n.z > 0.2:
        band = 0.5 + 0.5 * math.sin(p.y * math.tau * 7.0 + noise.noise(p * 12.0) * 1.5)
        c = nh.lerp(c, BLACK, 0.35 * nh.smoothstep(0.65, 0.95, band) * nh.smoothstep(0.2, 0.7, n.z))
    # pale muzzle and the white bar up the nose between the eyes; white cheek flecks
    if q.y < -0.3:
        bar = nh.smoothstep(0.06, 0.03, abs(q.x)) * nh.smoothstep(0.2, 0.0, q.z) * nh.smoothstep(-0.3, -0.1, q.z)
        muz = nh.smoothstep(0.2, 0.1, math.hypot(q.x, (q.z + 0.2) * 1.3))
        c = nh.lerp(c, PALE, max(bar * 0.9, muz * 0.8))
    # dark bare skin round the eyes, pale flecks over them (the "eyebrows")
    for e, _g, sx in K.eyes:
        d = (p - e).length / (K.S["eye_r"] * H.k)
        c = nh.lerp(c, (0.16, 0.12, 0.10), 0.6 * nh.smoothstep(1.9, 1.3, d))
        qe = H.local(e)
        brow = math.hypot((q.x - qe.x) * 1.0, (q.z - qe.z - 0.15) * 1.8)
        c = nh.lerp(c, PALE, 0.75 * nh.smoothstep(0.09, 0.05, brow) * nh.smoothstep(0.0, -0.2, q.y))
    if -0.4 < q.y < 0.05 and -0.35 < q.z < 0.0:
        fleck = nh.smoothstep(0.07, 0.03, math.hypot(abs(q.x) - 0.33, q.z + 0.12))
        c = nh.lerp(c, PALE, 0.8 * fleck)
    # tail rings
    tp = K.tail_pts
    if tp and p.y > 0.45:
        best, bt = 1e9, 0.0
        m = len(tp) - 1
        for i in range(m):
            a, b = tp[i].xyz, tp[i + 1].xyz
            ab = b - a
            t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
            d = (p - (a + ab * t)).length
            if d < best:
                best, bt = d, (i + t) / m
        if best < 0.08 and bt > 0.08:
            ring = 0.5 + 0.5 * math.sin(bt * math.tau * 9.0)
            c = nh.lerp(c, BLACK, 0.55 * nh.smoothstep(0.55, 0.85, ring))
    return c


SPEC = dict(
    name="CebuellaPygmaea",
    body=[(-0.40, 0.39, 0.075, 0.065, 0.075, 0.5), (-0.31, 0.37, 0.13, 0.12, 0.13, 0.5),
          (-0.15, 0.375, 0.14, 0.13, 0.135, 0.5), (0.02, 0.385, 0.15, 0.13, 0.13, 0.45),
          (0.18, 0.40, 0.17, 0.135, 0.125, 0.45), (0.30, 0.395, 0.145, 0.11, 0.105, 0.5),
          (0.38, 0.38, 0.05, 0.045, 0.045, 0.5)],
    shoulder=(0.08, -0.27, 0.31), hip=(0.085, 0.23, 0.35),
    arm=(0.17, 0.17), hand=(0.11, 0.045), leg=(0.24, 0.23), foot=(0.18, 0.05),
    arm_r=(0.06, 0.048, 0.03), leg_r=(0.085, 0.06, 0.032),
    stride=0.06, wrist_up=0.12, heel_up=0.1,
    digit_r=0.0075, claws=True, nail=(0.16, 0.13, 0.11),
    neck=[(0, -0.34, 0.40), (0, -0.44, 0.46)], neck_r=(0.135, 0.13),
    head_c=(0, -0.56, 0.49), head=0.27, pitch=0.0,
    cran=(0.46, 0.5, 0.44), cran_c=(0, 0.05, 0.06),
    face_w=0.34, orbit=(0.125, -0.40, 0.07), eye_r=0.08, eye_sink=1.1, eye_fwd=0.95,
    brow=0.025, brow_z=0.13, iris=(0.62, 0.40, 0.14), sclera=(0.10, 0.07, 0.05),
    muzzle=(0.13, 0.08, 0.09), muzzle_c=(0, -0.41, -0.15),
    nose=(0.035, 0.022), nose_z=-0.02, nostril="plat",
    chin=(0.09, 0.06, 0.055), chin_c=(0, -0.40, -0.26),
    cheek=(0.14, 0.12, 0.13), cheek_c=(0.2, -0.28, -0.12),
    jaw_c=(0, -0.2, -0.26), jaw=(0.24, 0.26, 0.12),
    ruff=[((0.36, -0.08, -0.02), (0.20, 0.30, 0.40), 0.0),      # the mane round the face
          ((0.0, -0.02, 0.33), (0.40, 0.36, 0.18), -10.0),      # crown
          ((0.0, 0.25, -0.15), (0.40, 0.36, 0.38), 0.0),      # nape and throat
          ((0.0, 0.50, 0.02), (0.50, 0.50, 0.40), 25.0)],     # the mane running onto the shoulders
    tail=dict(pts=TAIL, r=[0.05, 0.045, 0.042, 0.04, 0.038, 0.036, 0.034, 0.032, 0.026]),
    fur=0.012, fur_freq=40.0,
    coat=COAT, back=BACK, belly=BELLY, belly_amt=0.7, hand_col=(0.22, 0.17, 0.12),
    face_col=(0.50, 0.38, 0.36), face_mask=(0.06, 0.07, -0.06, 0.95),
    paint=paint, voxel=0.0055, max_tris=9500,
)


def build():
    return kit.build_primate(SPEC)


if __name__ == "__main__":
    nh.run(build, "CebuellaPygmaea", ground=(0.34, 0.40, 0.24), views=((35, 20), (-90, 5), (150, 35)))
