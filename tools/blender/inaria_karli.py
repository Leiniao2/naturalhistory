"""
Procedural Inaria karli (Ediacaran possible cnidarian) for the map, Fixed style.

A soft, onion-shaped sac (in life half sunk in the sand): a broad bulb divided into a few rounded lobes
by vertical grooves, narrowing into a slim, tubular neck with an opening at the top, like a
simple sea anemone. Two individuals; translucent pinkish cream with darker grooves.
Pivot at the base (z = 0), faces -Y.

Output: Assets/Resources/Models/Species/Inaria.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b2_ediacaran_plan as ep  # noqa: E402

BODY = (0.92, 0.76, 0.70)
GROOVE = (0.62, 0.42, 0.40)
NECK = (0.86, 0.66, 0.62)
MOUTH = (0.30, 0.16, 0.16)
LOBES = 8      # "strongly lobate in mature specimens" (Gehling 1988); restorations show 7-10


def smax(a, b, k=0.06):
    h = max(0.0, min(1.0, 0.5 + 0.5 * (a - b) / k))
    return b + (a - b) * h + k * h * (1.0 - h) * 0.5


def sac(H, R):
    """Garlic-bulb / conical-flask sac: a broad lobed bulb narrowing smoothly into a tapering,
    slightly bent tube (the erect pharynx) with the opening at the top."""
    def radius(t, lobe):
        # bulb: an ellipse in profile, rounded into the (half-buried) base
        e = (t - 0.27) / 0.30
        bulb = math.sqrt(max(0.0, 1.0 - e * e)) * (0.82 + 0.18 * lobe ** 0.6)
        # tube: tapers from 0.42 R where it leaves the bulb to 0.17 R at the rim
        f = max(0.0, (t - 0.30) / 0.70)
        tube = (0.44 - 0.27 * f ** 0.8) * (0.95 + 0.05 * lobe)
        return R * smax(bulb, tube, 0.10)

    def shape(u, v):
        th = u * math.tau
        lobe = 0.5 + 0.5 * math.cos(th * LOBES)
        if v < 0.95:
            t = v / 0.95
            return radius(t, lobe), H * t
        t = (v - 0.95) / 0.05                     # lip rolls in to the opening
        return R * 0.17 * (1.0 - 0.55 * t), H * (1.0 - 0.03 * t)

    def color(u, v, co):
        th = u * math.tau
        g = (0.5 - 0.5 * math.cos(th * LOBES)) ** 4 * (1.0 - 0.6 * nh.smoothstep(0.45, 0.8, v))
        c = nh.lerp(BODY, NECK, nh.smoothstep(0.45, 0.7, v))
        c = nh.lerp(c, GROOVE, g * 0.8)
        c = nh.lerp(c, MOUTH, nh.smoothstep(0.95, 0.99, v))
        return ep.mottle(c, co, 0.05)

    bm, vcol = ep.lathe(48, 48, shape, color)
    # the tube leans and bends a little to one side, as in the restorations
    for v in bm.verts:
        k = max(0.0, v.co.z / H - 0.45) / 0.55
        v.co.x += 0.16 * H * k * k
    return bm, vcol


def build():
    mb = nh.MeshBuilder()
    for x, y, H, R, yaw in [(-0.05, 0.05, 1.1, 0.42, 0), (0.42, -0.25, 0.65, 0.25, 140)]:
        p = sac(H, R)
        ep.place(p[0], x, y, yaw, z=-0.06 * H)
        ep.add(mb, p)
    return ep.finish(mb, "Inaria")


if __name__ == "__main__":
    ep.export(build, "Inaria")
