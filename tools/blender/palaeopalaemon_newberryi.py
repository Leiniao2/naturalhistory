"""
Procedural Palaeopalaemon newberryi (Late Devonian, Ohio / Iowa) for map colonies.

The oldest known decapod crustacean: a small, lobster-like shrimp about 6 cm long with a
dorsoventrally flattened, ridged carapace, a short rostrum, a straight segmented abdomen ending in
a tail fan, and a first pair of slender, elongated claws (chelae) held forward. Brownish
olive with darker abdominal bands. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/palaeopalaemon_newberryi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Palaeopalaemon.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.46, 0.40, 0.24)
BAND = (0.26, 0.20, 0.12)
BELLY = (0.80, 0.70, 0.50)
LEG = (0.62, 0.50, 0.32)
CLAW = (0.70, 0.30, 0.16)


def body_col(co, n):
    c = BODY
    # pleon tergite bands (6 pleomeres from y = 0.02 to 0.38)
    if co.y > 0.02 and co.y < 0.38 and ((co.y - 0.02) % 0.06) > 0.053:
        c = BAND
    # cervical groove across the carapace
    if -0.13 < co.y < -0.11:
        c = BAND
    return nh.lerp(BELLY, c, nh.smoothstep(-0.6, 0.2, n.z))


def claw(mb, sx, base):
    """First pereiopod: long and chelate, much longer than pereiopods 2-5 (Treatise R 8F)."""
    kn = base + Vector((sx * 0.07, -0.05, -0.02))
    wr = kn + Vector((sx * 0.015, -0.15, 0.005))
    mb.add(kit.limb([base, kn, wr], [0.011, 0.011, 0.012], sides=8), LEG)
    palm_end = wr + Vector((0, -0.11, 0.0))
    mb.add(kit.limb([wr, wr + Vector((0, -0.05, 0)), palm_end], [0.015, 0.019, 0.016], sides=10), CLAW)
    mb.add(nh.tube([palm_end + Vector((sx * 0.006, 0, 0.003)), palm_end + Vector((sx * 0.004, -0.06, 0.004)), palm_end + Vector((sx * 0.0, -0.10, 0.003))], [0.009, 0.006, 0.0], sides=6), CLAW)
    mb.add(nh.tube([palm_end + Vector((-sx * 0.006, 0, -0.003)), palm_end + Vector((-sx * 0.004, -0.055, -0.004)), palm_end + Vector((-sx * 0.001, -0.09, -0.003))], [0.008, 0.005, 0.0], sides=6), CLAW)


def build():
    # Carapace dorsoventrally flattened (Treatise R 8F: width/height ~1.4), parallel-sided;
    # straight pleon of 6 pleomeres tapering to a long triangular telson.
    rows = [(0, -0.31, 0.030, 0.014, 0.012), (0, -0.29, 0.031, 0.060, 0.042), (0, -0.24, 0.032, 0.080, 0.054),
            (0, -0.14, 0.032, 0.088, 0.060), (0, -0.04, 0.031, 0.088, 0.060), (0, 0.01, 0.030, 0.084, 0.058)]
    # pleon: each pleomere swells slightly at its hind margin, so the segments read in outline
    for i in range(6):
        y0 = 0.02 + i * 0.06
        k = 1.0 - i * 0.085
        z = 0.029 - i * 0.0035
        rows.append((0, y0 + 0.012, z, 0.074 * k, 0.054 * k))
        rows.append((0, y0 + 0.050, z - 0.001, 0.080 * k, 0.058 * k))
    rows.append((0, 0.395, 0.008, 0.030, 0.020))
    spine = kit.Spine(rows, steps=3)
    parts = [spine.mesh(sides=22, power=2.0)]
    # median dorsal ridge + two lateral carinae on the carapace
    parts.append(nh.tube([(0, -0.30, 0.070), (0, -0.20, 0.090), (0, -0.05, 0.090), (0, 0.01, 0.086)], [0.004, 0.005, 0.005, 0.003], sides=6))
    for sx in (1, -1):
        parts.append(nh.tube([(sx * 0.045, -0.27, 0.068), (sx * 0.058, -0.16, 0.080), (sx * 0.060, -0.03, 0.077)], [0.002, 0.004, 0.002], sides=5))
    body = kit.fuse_parts(parts, 0.0045, 9000)
    mb = nh.MeshBuilder()
    mb.add(body, body_col)
    # short, simple rostrum
    mb.add(nh.tube([(0, -0.29, 0.068), (0, -0.34, 0.062), (0, -0.375, 0.054)], [0.010, 0.006, 0.0], sides=6), BODY)
    # tail fan: long triangular telson + broad oval uropods (exopod without diaeresis)
    mb.add(nh.flat_panel([(0, 0.37, 0.010), (0.022, 0.39, 0.008), (0.014, 0.46, 0.003), (0.004, 0.52, 0.0), (-0.004, 0.52, 0.0), (-0.014, 0.46, 0.003), (-0.022, 0.39, 0.008)], 0.007), BAND)
    for sx in (1, -1):
        out = [(sx * 0.014, 0.385, 0.007), (sx * 0.045, 0.405, 0.006), (sx * 0.072, 0.445, 0.004), (sx * 0.080, 0.48, 0.002),
               (sx * 0.070, 0.505, 0.0), (sx * 0.050, 0.50, 0.001), (sx * 0.028, 0.47, 0.004), (sx * 0.016, 0.43, 0.006)]
        mb.add(nh.flat_panel(out, 0.006), BODY)
        # endopod
        mb.add(nh.flat_panel([(sx * 0.016, 0.39, 0.009), (sx * 0.034, 0.42, 0.008), (sx * 0.040, 0.47, 0.006), (sx * 0.030, 0.495, 0.005), (sx * 0.020, 0.47, 0.007)], 0.005), BODY)
    # antennae: broad triangular scaphocerite + long flagellum sweeping forward then back
    for sx in (1, -1):
        mb.add(nh.flat_panel([(sx * 0.030, -0.29, 0.042), (sx * 0.062, -0.30, 0.040), (sx * 0.058, -0.36, 0.040), (sx * 0.040, -0.40, 0.041), (sx * 0.028, -0.33, 0.042)], 0.005), BODY)
        pts = [(sx * 0.035, -0.29, 0.034), (sx * 0.07, -0.40, 0.040), (sx * 0.12, -0.52, 0.040), (sx * 0.20, -0.58, 0.035), (sx * 0.30, -0.56, 0.028), (sx * 0.38, -0.44, 0.022)]
        mb.add(kit.limb(pts, [0.006, 0.005, 0.004, 0.003, 0.002, 0.001], sides=5, steps=4), LEG)
        # antennule: two short flagella
        for d in (0.0, 0.012):
            mb.add(nh.tube([(sx * 0.014, -0.30, 0.050), (sx * (0.022 + d), -0.37, 0.054), (sx * (0.04 + d * 2), -0.44, 0.052)], [0.004, 0.003, 0.0005], sides=4), LEG)
        claw(mb, sx, Vector((sx * 0.055, -0.21, 0.000)))
    # pereiopods 2-5: slender, pseudochelate walking legs
    for i, y in enumerate((-0.15, -0.10, -0.05, 0.00)):
        for sx in (1, -1):
            b = Vector((sx * 0.060, y, -0.005))
            kn = b + Vector((sx * 0.065, -0.01 + i * 0.008, 0.025))
            ft = kn + Vector((sx * 0.035, -0.02 + i * 0.015, -0.085))
            mb.add(kit.limb([b, kn, ft], [0.0075, 0.0055, 0.002], sides=6), LEG)
    # pleopods
    for y in (0.08, 0.14, 0.20, 0.26, 0.32):
        for sx in (1, -1):
            b = Vector((sx * 0.022, y, -0.012))
            mb.add(nh.tube([b, b + Vector((sx * 0.010, 0.02, -0.03))], [0.006, 0.002], sides=4), LEG)
    kit.eyes(mb, (0.030, -0.295, 0.064), 0.013, iris=(0.1, 0.08, 0.07), pupil=(0.02, 0.02, 0.02))
    return kit.finish(mb, "Palaeopalaemon", pivot="center", roughness=0.45)


if __name__ == "__main__":
    nh.run(build, "Palaeopalaemon", background=(0.04, 0.10, 0.13), views=((35, 30), (-90, 5), (0, 89)))
