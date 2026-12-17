"""
Procedural Callichimaera perplexa (mid-Cretaceous raninoidan crab, Colombia), the
"platypus of crabs", for map colonies (Swim style).

A quarter-sized (about 3 cm) swimming crab with a larva-like mix of features: a long,
narrow, slightly flattened carapace, a pair of huge, bulging compound eyes with no
sockets to shelter them, slender open claws, two long leg pairs whose last segments are flat leaf-shaped
paddles for swimming, two small rear leg pairs raised over the back, and a short pleon
partly exposed behind the carapace. Orange-red shell with a paler underside, dark eyes (colours
conjectural).
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/callichimaera_perplexa.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Callichimaera.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402

SHELL = (0.80, 0.36, 0.18)
SHELL_DARK = (0.55, 0.20, 0.10)
UNDER = (0.95, 0.78, 0.62)
LEG = (0.86, 0.48, 0.26)
EYE = (0.06, 0.05, 0.06)
EYE_SHEEN = (0.35, 0.32, 0.38)


def shell_col(co, n):
    c = nh.lerp(UNDER, SHELL, nh.smoothstep(-0.4, 0.3, n.z))
    return cc.mottle(nh.lerp(c, SHELL_DARK, 0.3 * nh.smoothstep(0.7, 1.0, n.z)), co, 0.12, 20.0)


def build():
    parts = []
    # carapace: ovate and fusiform, broadest behind the middle, narrowing to a small front
    # between the eyes (Luque et al. 2019 reconstruction); a little domed; front at -Y
    rows = [(0.26, 0.0, 0.0, 0.0), (0.24, 0.0, 0.07, 0.035), (0.17, 0.0, 0.135, 0.062), (0.06, 0.0, 0.155, 0.072),
            (-0.07, 0.0, 0.14, 0.068), (-0.20, 0.0, 0.105, 0.055), (-0.30, 0.0, 0.07, 0.04), (-0.35, -0.005, 0.045, 0.025),
            (-0.37, -0.005, 0.0, 0.0)]
    parts.append(cc.axis(rows, sides=24, power=2.2))
    # pleon: short, partly exposed behind the carapace and curving down and under
    for k in range(4):
        parts.append(nh.ellipsoid((0, 0.22 + 0.04 * k, -0.035 - 0.022 * k), (0.06 - 0.01 * k, 0.03, 0.016), subdivisions=2))
    body = cc.fuse([(p, SHELL) for p in parts], voxel=0.007, smooth=3, max_tris=5000)
    mb = nh.MeshBuilder()
    mb.add(body, shell_col)
    eye_dir = Vector((-0.3, -0.6, 0.6)).normalized()
    for sx in (1, -1):
        # the huge, unprotected compound eyes on short stalks, under the narrow front (no orbits):
        # glossy dark cornea with an amber rim
        c = Vector((sx * 0.075, -0.40, -0.005))
        mb.add(nh.tube([(sx * 0.03, -0.33, -0.005), c], [0.028, 0.03], sides=10), LEG)
        ec = c + Vector((sx * 0.015, -0.035, 0.0))

        def eye_col(co, n, ec=ec):
            fwd = (Vector(co) - ec).normalized().dot(Vector((sx * 0.5, -0.85, 0.1)).normalized())
            base = nh.lerp((0.50, 0.30, 0.12), EYE, nh.smoothstep(0.25, 0.75, fwd))
            return nh.lerp(base, EYE_SHEEN, max(0.0, n.dot(eye_dir)) ** 6 * 0.8)
        mb.add(nh.ellipsoid(tuple(ec), (0.055, 0.058, 0.052), subdivisions=3), eye_col)
        # antennae
        mb.add(nh.tube([(sx * 0.015, -0.38, 0.0), (sx * 0.04, -0.50, 0.01), (sx * 0.08, -0.60, 0.03)],
                       [0.007, 0.004, 0.0], sides=5), LEG)
        # chelipeds: slender arm, a narrow palm and long, slender, gently curved fingers held open
        sh = Vector((sx * 0.10, -0.24, -0.03))
        el = sh + Vector((sx * 0.11, -0.05, -0.005))
        wr = el + Vector((-sx * 0.02, -0.13, 0.01))
        mb.add(cc.limb([sh, el, wr], [0.02, 0.019, 0.022], sides=10), LEG)
        palm_end = wr + Vector((0, -0.07, 0))
        mb.add(cc.limb([wr, wr.lerp(palm_end, 0.5), palm_end], [0.022, 0.028, 0.022], sides=10, flat=(1.0, 0.7)), LEG)
        for d, bend in ((0.012, 1), (-0.012, -1)):
            b = palm_end + Vector((sx * d, 0, 0))
            m = b + Vector((sx * bend * 0.025, -0.05, 0))
            t = b + Vector((sx * bend * 0.005, -0.10, 0))
            mb.add(cc.curved_cone(b, m, t, 0.011, sides=6), SHELL_DARK)
        # P2-P3: long swimming legs whose last two segments are flattened into leaf-shaped
        # paddles (aerofoil section: lens outline, flattened 1 : 0.22)
        for k, (y, L, w) in enumerate(((-0.10, 0.44, 0.045), (0.03, 0.46, 0.05))):
            base = Vector((sx * 0.13, y, -0.03))
            knee = base + Vector((sx * L * 0.42, 0.02 + 0.04 * k, 0.0))
            wrist = base + Vector((sx * L * 0.62, 0.05 + 0.06 * k, -0.01))
            tip = base + Vector((sx * L, 0.12 + 0.09 * k, -0.015))
            # every segment flattened (fossil: broad, flat merus, carpus, propodus, dactylus)
            mb.add(cc.limb([base, base.lerp(knee, 0.5), knee, wrist], [0.02, 0.026, 0.024, 0.022], sides=10,
                           flat=(1.0, 0.35)), LEG)
            pts = [wrist + (tip - wrist) * t for t in (0.0, 0.2, 0.45, 0.7, 0.9, 1.0)]
            mb.add(cc.limb(pts, [0.022, w * 0.85, w, w * 0.85, w * 0.45, 0.004], sides=12, flat=(1.0, 0.22)), LEG)
        # P4-P5: small, slender rear legs raised up and back
        for k, (y, L) in enumerate(((0.13, 0.20), (0.20, 0.16))):
            base = Vector((sx * 0.11, y, 0.0))
            knee = base + Vector((sx * L * 0.5, 0.03, 0.05))
            tip = base + Vector((sx * L * 0.8, 0.10, 0.07))
            mb.add(cc.limb([base, knee, tip], [0.012, 0.01, 0.002], sides=6), LEG)
    obj = mb.to_object("Callichimaera", roughness=0.5)
    cc.centre(obj)
    cc.bounds_report(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "Callichimaera", background=(0.05, 0.16, 0.22), views=((35, 25), (0, 80), (-90, 8)), size=640)
