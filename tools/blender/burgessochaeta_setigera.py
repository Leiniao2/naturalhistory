"""
Procedural low-poly Burgessochaeta setigera (Burgess Shale polychaete worm).

A slim, straight bristle worm of about two dozen segments (the map bends it as it
wriggles: mapUndulate); each segment
carries a pair of fleshy parapodia with two fan-shaped bundles of long, fine
chaetae (bristles) in narrow broom-like tufts swept slightly back; a small rounded head lobe
with a pair of long, thin tentacles held forward, close together. Ochre-pink body, pale golden bristles.
Faces -Y, pivot at the body centre (Swim).

Output: Assets/Resources/Models/Species/Burgessochaeta.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

BODY = (0.82, 0.54, 0.42)
BODY_DARK = (0.60, 0.36, 0.28)
BELLY = (0.92, 0.74, 0.62)
PARA = (0.86, 0.60, 0.48)
CHAETA = (0.96, 0.86, 0.58)

Y0, Y1, SEG = -0.5, 0.55, 24


def wave_x(y):
    return 0.0  # straight at rest: the bend comes from the wriggle on the map (mapUndulate)


def build():
    mb = nh.MeshBuilder()
    pts, radii = [], []
    n = SEG * 2
    for i in range(n + 1):
        y = Y0 + (Y1 - Y0) * i / n
        t = i / n
        pts.append((wave_x(y), y, 0.0))
        radii.append(0.035 * (1 - 0.6 * t ** 2) * (0.92 if i % 2 == 0 else 1.0))
    radii[-1] = 0.0
    mb.add(nh.tube(pts, radii, sides=8, scale_xy=(1.0, 0.75)),
           ec.banded(BODY, BODY_DARK, BELLY, Y0, (Y1 - Y0) / SEG, amount=0.6))
    mb.add(nh.uv_ellipsoid((wave_x(Y0), Y0 - 0.03, 0.0), (0.035, 0.04, 0.03), segments=10, rings=6), BODY)
    for i in range(SEG):
        t = (i + 0.5) / SEG
        y = Y0 + (Y1 - Y0) * t
        r = 0.035 * (1 - 0.6 * t ** 2)
        x0 = wave_x(y)
        dx = 0.0  # body direction (straight)
        for s in (-1, 1):
            root = Vector((x0 + s * r * 0.8, y, 0.0))
            tip = root + Vector((s * 0.045, 0.0, 0.0))
            mb.add(nh.tube([root, tip], [0.016, 0.01], sides=5), PARA)
            # two narrow broom-like tufts per parapodium (notopodial above, neuropodial below),
            # long and swept a little back, as in the fossils and the ROM reconstruction
            fwd = Vector((dx, 1.0, 0.0)).normalized()
            out = Vector((s * fwd.y, -s * fwd.x, 0.0))
            for lvl in (-1, 1):
                for k in range(6):
                    a = math.radians(-16 + 32 * k / 5)
                    d = (out * math.cos(a) + fwd * (math.sin(a) + 0.28) + Vector((0, 0, lvl * 0.3))).normalized()
                    L = 0.13 * (1 - 0.35 * t) * (0.85 + 0.15 * math.cos(k * 1.3))
                    mb.add(nh.tube([tip, tip + d * L], [0.003, 0.0], sides=3, cap_start=False),
                           CHAETA, smooth=False)
    for s in (-1, 1):
        b = Vector((wave_x(Y0) + s * 0.015, Y0 - 0.06, 0.01))
        mb.add(nh.tube([b, b + Vector((s * 0.012, -0.08, 0.015)), b + Vector((s * 0.03, -0.16, 0.01)),
                        b + Vector((s * 0.05, -0.22, -0.005))], [0.0055, 0.0045, 0.003, 0.0], sides=5), BODY)
    return ec.centre(mb.to_object("Burgessochaeta", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "Burgessochaeta")
