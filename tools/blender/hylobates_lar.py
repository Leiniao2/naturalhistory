"""
Procedural Hylobates lar (lar gibbon, white-handed gibbon) (Southeast Asia, living) for map
colonies.

A slender, tailless lesser ape of ~5-6 kg (head and body 42-58 cm) with very long arms (the
highest arm-to-leg ratio of any ape: arms ~1.4x head-body, legs ~0.85x), long hooked hands
and a grasping foot with a big, divergent toe. On the ground it walks upright on its legs
with the arms raised up and out for balance - the pose shown here. Dense, shaggy fur; the
buff (pale cream to tan) morph is shown (a dark brown-black morph occurs in both sexes);
both morphs have a bare black face completely ringed with white fur, and white hands and
feet. The round head has a short muzzle, forward-facing dark-brown eyes under a low brow,
and small ears hidden in the fur.
Built with the primate kit in macaca_fuscata.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/hylobates_lar.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HylobatesLar.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
import macaca_fuscata as kit  # noqa: E402

COAT = (0.80, 0.66, 0.46)
BACK = (0.70, 0.56, 0.38)
WHITE = (0.93, 0.91, 0.86)
FACE = (0.10, 0.085, 0.08)

# segment lengths in head-body lengths (Schultz; H. lar humerus ~24, radius ~27, hand ~14.5,
# femur ~20, tibia ~18, foot ~13 cm for HB ~45 cm)
ARM = (0.53, 0.58)
HAND = 0.31
LEG = (0.44, 0.40)
FOOT = 0.28

SHOULDER = (0.19, -0.06, 1.27)
HIP = (0.085, 0.05, 0.75)


def free_hand(b, K, wrist, d, side, length, width):
    """A long hooked hand reaching along d: palm, four long curled fingers, a short thumb."""
    S = K.S
    d = Vector(d).normalized()
    side = Vector(side).normalized()
    palm_end = wrist + d * length * 0.45
    b.add(kit.stube([wrist, palm_end], [width * 0.5, width * 0.55], steps=1, sides=12, scale_xy=(1.0, 0.55)),
          S["coat"])
    curl = d.cross(side).normalized()
    tips = []
    dr = S["digit_r"]
    for i in range(4):
        f = (i - 1.5) / 1.5
        base = palm_end + side * f * width * 0.4
        ln = length * 0.55 * (1.0 - 0.12 * abs(f))
        p1 = base + d * ln * 0.55
        p2 = p1 + (d * 0.6 + curl * 0.8).normalized() * ln * 0.35
        p3 = p2 + (-d * 0.2 + curl * 1.0).normalized() * ln * 0.18
        b.add(kit.stube([base, p1, p2, p3], [dr * 1.2, dr * 1.05, dr * 0.95, dr * 0.8], steps=2, sides=8), S["coat"])
        tips.append((p3, (p3 - p2).normalized()))
    tb = wrist + d * length * 0.15 - side * width * 0.45
    tt = tb + (d * 0.7 - side * 0.5).normalized() * length * 0.3
    b.add(kit.stube([tb, tt], [dr * 1.3, dr], steps=1, sides=8), S["coat"])
    tips.append((tt, (tt - tb).normalized()))
    K.feet.append(tips)
    K.ends.append(wrist + d * length * 0.5)


def pose(b, K):
    """Bipedal walk, arms raised up and out with the elbows a little bent."""
    S = K.S
    K.ends = []
    for sx in (-1, 1):
        st = 0.13 * (1 if sx < 0 else -1)            # left foot forward
        sh = Vector((sx * SHOULDER[0], SHOULDER[1], SHOULDER[2]))
        wrist = Vector((sx * 0.68, -0.02 + 0.05 * sx, 1.72))
        mid = K.limb(b, sh, wrist, ARM, (0.085, 0.07, 0.045), (sx * 0.6, 0.6, -0.5), None, True, sx)
        b.add(kit.oriented(sh + Vector((sx * 0.01, 0, 0.0)), (0.08, 0.08, 0.085)), S["coat"])   # deltoid
        d = (wrist - mid).normalized()
        d = (d + Vector((sx * 0.15, 0, 0))).normalized()
        free_hand(b, K, wrist, d, Vector((0, -1, 0)).cross(d) * sx, HAND, 0.07)
        hp = Vector((sx * HIP[0], HIP[1], HIP[2]))
        heel = 0.02 if st < 0 else 0.10
        ank = Vector((sx * 0.11, HIP[1] + st + FOOT * 0.25, 0.045 + heel))
        K.limb(b, hp, ank, LEG, (0.11, 0.075, 0.045), (0, -1, 0.1), None, False, sx)
        tips = K.hand_on_ground(b, ank, FOOT, 0.075, False, sx)
        K.feet.append(tips)
        K.ends.append(ank + Vector((0, -FOOT * 0.4, -0.03)))


def paint(p, n, K, c):
    # white hands and feet
    for e in K.ends:
        c = nh.lerp(c, WHITE, nh.smoothstep(0.22, 0.12, (p - e).length))
    # the bare face is widest across the eyes (a heart shape): dark band over the orbits
    q = K.H.local(p)
    if q.y < -0.2:
        e = (q.x / 0.27) ** 2 + ((q.z - 0.03) / 0.15) ** 2
        c = nh.lerp(c, FACE, nh.smoothstep(1.0, 0.75, e) * nh.smoothstep(-0.25, -0.33, q.y))
    # crown slightly darker, shaggy streaks
    s = noise.noise(Vector((p.x * 18, p.y * 18, p.z * 4)))
    c = nh.lerp(c, BACK, 0.35 * nh.smoothstep(0.0, 0.6, s))
    return c


SPEC = dict(
    name="HylobatesLar",
    # upright trunk, shoulders to pelvis: (y, z, half width, back, front, widest)
    body=[(-0.08, 1.37, 0.112, 0.081, 0.081, 0.5),
          (-0.07, 1.29, 0.207, 0.115, 0.115, 0.5),
          (-0.04, 1.15, 0.196, 0.127, 0.132, 0.5),
          (0.0, 1.0, 0.157, 0.115, 0.127, 0.5),
          (0.03, 0.86, 0.151, 0.103, 0.115, 0.5),
          (0.05, 0.75, 0.146, 0.103, 0.103, 0.5),
          (0.06, 0.66, 0.067, 0.057, 0.057, 0.5)],
    biped=True, arm_pose=pose,
    fingers=4, digit_r=0.014, claws=False, thumb=True, nail=(0.30, 0.27, 0.24),
    neck=[(0, -0.08, 1.33), (0, -0.12, 1.43)], neck_r=(0.10, 0.09),
    head_c=(0, -0.16, 1.54), head=0.28, pitch=-6.0,
    cran=(0.50, 0.52, 0.50), cran_c=(0, 0.06, 0.06),
    face_w=0.38, orbit=(0.13, -0.42, 0.02), eye_r=0.085, eye_sink=1.05, eye_fwd=0.97,
    brow=0.06, brow_z=0.13, iris=(0.30, 0.18, 0.08), sclera=(0.12, 0.08, 0.06),
    muzzle=(0.15, 0.08, 0.10), muzzle_c=(0, -0.42, -0.17),
    nose=(0.035, 0.025), nose_z=-0.03, nostril="cat",
    chin=(0.11, 0.07, 0.07), chin_c=(0, -0.43, -0.30),
    cheek=(0.14, 0.13, 0.13), cheek_c=(0.21, -0.30, -0.14),
    jaw_c=(0, -0.22, -0.27), jaw=(0.25, 0.28, 0.13),
    ruff=[((0.36, -0.08, -0.08), (0.20, 0.28, 0.40), 0.0),     # the white cheek fur
          ((0.0, -0.18, 0.30), (0.36, 0.24, 0.14), -15.0)],    # the brow band
    ear=None, tail=None,
    fur=0.02, fur_freq=22.0,
    coat=COAT, back=BACK, belly=(0.78, 0.66, 0.48), belly_amt=0.3,
    face_col=FACE, face_mask=(0.25, 0.31, -0.06, 0.95), ring=(WHITE, 0.16),
    paint=paint, voxel=0.0075, max_tris=7500,
)


def build():
    return kit.build_primate(SPEC)


if __name__ == "__main__":
    nh.run(build, "HylobatesLar", ground=(0.34, 0.40, 0.24), views=((35, 20), (-90, 5), (150, 35)))
