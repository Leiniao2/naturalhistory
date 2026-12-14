"""
Procedural Namalia villiersiensis (Ediacaran petalonamid) for the map, Fixed style.

Small, upright inverted cones with a blunt apex, partly buried in the sand (cut flat at
the sea-floor level; no sand or mat modelled, only the animals), their walls folded into
27-40 lengthwise ridges (tube-like modules) from apex to the open oval top.
A cluster of four. Sandy grey-tan with darker chamber seams. Pivot at the base (z = 0),
faces -Y.

Output: Assets/Resources/Models/Species/Namalia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

CELL = (0.84, 0.66, 0.48)
SEAM = (0.46, 0.36, 0.26)
RIM = (0.92, 0.80, 0.64)
INSIDE = (0.22, 0.17, 0.13)
RIDGES = 30         # 27-40 longitudinal corrugated ridges (Germs 1968, via Wikipedia)


def cup(H, R, bend=0.12, ridges=RIDGES):
    """An inverted cone with a blunt, rounded apex, widening to an oval open top; the wall is
    folded into lengthwise ridges (tube-like modules) running from the apex to the rim."""
    def ridge(u):
        return abs(math.cos(u * math.pi * ridges))   # 1 at ridge crest, 0 in the groove

    def prof(t):
        # blunt apex: rounded tip in the first 12%, then a convex, bag-like cone
        tip = math.sin(math.pi * 0.5 * min(1.0, t / 0.12))
        return max(0.04, (0.06 + 0.94 * t ** 0.62) * (0.35 + 0.65 * tip))

    def shape(u, v):
        th = u * math.tau
        oval = 1 - 0.18 * math.cos(th) ** 2
        if v <= 0.88:
            t = v / 0.88
            g = 1 + 0.08 * (ridge(u) - 0.5) * min(1.0, t * 5)
            return R * prof(t) * g * oval, H * t
        # rolled rim, then the inside wall down into the cup, kept inside the outer wall
        t = (v - 0.88) / 0.12
        zt = 1 - 0.3 * t
        return R * prof(zt) * (1.0 - 0.1 * nh.smoothstep(0.0, 0.3, t)) * oval, H * (zt + 0.015 * math.sin(math.pi * min(1, t * 3)))

    def color(u, v, co):
        if v > 0.885:
            return nh.lerp(RIM, INSIDE, nh.smoothstep(0.90, 0.95, v))
        return ep.mottle(nh.lerp(SEAM, CELL, ridge(u) ** 0.5), co)

    bm, vcol = ep.lathe(22, ridges * 2, shape, color)
    # gentle banana bend seen in the fossils
    for vtx in bm.verts:
        vtx.co.x += bend * H * (vtx.co.z / H) ** 2
    return bm, vcol


def build():
    mb = nh.MeshBuilder()
    # opening ~0.45-0.6 of the height; the apex sits partly in the sand (cut at z = 0)
    for x, y, H, R, yaw, lean in [(0, 0.05, 1.0, 0.27, 0, 6), (0.42, -0.18, 0.72, 0.2, 140, -12),
                                  (-0.4, -0.12, 0.62, 0.18, 250, 12), (0.08, 0.46, 0.5, 0.15, 60, 9)]:
        p = cup(H, R)
        ep.place(p[0], x, y, yaw, lean, z=-0.12 * H)
        ep.add(mb, p)
    return ep.finish(mb, "Namalia")


if __name__ == "__main__":
    ep.export(build, "Namalia")
