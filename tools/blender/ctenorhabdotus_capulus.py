"""
Procedural Ctenorhabdotus capulus (Burgess Shale comb jelly).

A translucent, bell- to egg-shaped comb jelly, mouth end down: twenty-four narrow rows
of comb plates (ctenes) run from the top pole down the body, shown as lines of small
iridescent rainbow-tinted plates; a small statocyst knob at the top pole and a wide oral
opening below. Glassy pale blue body. Float style: pivot at the body centre.

Output: Assets/Resources/Models/Species/Ctenorhabdotus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.62, 0.82, 0.90)
BODY_DEEP = (0.36, 0.58, 0.72)
MOUTH = (0.80, 0.46, 0.52)
RAINBOW = [(0.95, 0.40, 0.55), (0.98, 0.80, 0.35), (0.45, 0.95, 0.60), (0.40, 0.70, 1.00), (0.75, 0.45, 1.00)]


R, H = 0.34, 0.5      # barrel radius, half height (oral end at -H, aboral at +H)
ROWS = 24
CAPSULE = (0.92, 0.88, 0.74)
SKIRT = (0.70, 0.86, 0.92)


def radius(z):
    """Box-like barrel (Conway Morris & Collins 1996): flat oral and aboral ends, nearly
    parallel sides, slightly wider towards the oral end."""
    u = min(1.0, abs(z) / H)
    return R * (1.0 - u ** 7) ** (1.0 / 7.0) * (1.0 - 0.06 * z / H)


def build():
    mb = nh.MeshBuilder()
    n = 30
    zs = [-H + 2 * H * i / n for i in range(n + 1)]
    rad = [radius(z) for z in zs]
    rad[0] = rad[-1] = 0.0
    zs[0] += 0.004
    zs[-1] -= 0.004

    def body_col(co, nrm):
        a = math.atan2(co.y, co.x) / math.tau * ROWS
        c = nh.lerp(BODY_DEEP, BODY, nh.smoothstep(-0.5, 0.5, co.z / H))
        # pale canals beneath each comb row
        return nh.lerp(c, (0.86, 0.94, 0.96), 0.35 * nh.smoothstep(0.18, 0.0, abs(a - round(a))))

    mb.add(nh.tube([(0, 0, z) for z in zs], rad, sides=36), body_col)
    # 24 meridional comb rows, each a column of small transverse comb plates
    for k in range(ROWS):
        a = k / ROWS * math.tau
        ca, sa = math.cos(a), math.sin(a)
        zz = [-H * 0.8 + i * (1.6 * H / 36) for i in range(37)]
        pts = [(ca * (radius(z) + 0.002), sa * (radius(z) + 0.002), z) for z in zz]

        def comb_col(co, nrm, k=k):
            f = (co.z + 0.8 * H) / (1.6 * H / 18)
            band = nh.smoothstep(0.3, 0.9, 0.5 + 0.5 * math.cos(f * math.tau))
            iri = RAINBOW[int(f + k) % len(RAINBOW)]
            return nh.lerp((0.86, 0.94, 0.96), iri, 0.25 + 0.75 * band)

        rr = [0.012] * 37
        rr[0] = rr[-1] = 0.004
        mb.add(nh.tube(pts, rr, sides=4), comb_col)
    # oral skirt: a thin translucent collar flaring out and down around the mouth
    sk = []
    for i in range(6):
        u = i / 5
        sk.append(((0, 0, -H * 0.82 - 0.13 * u), radius(-H * 0.82) * (0.99 + 0.14 * u ** 1.3)))
    skirt = nh.tube([q for q, _ in sk], [r for _, r in sk], sides=48, cap_start=False, cap_end=False)
    mb.add(skirt, SKIRT)
    inner = nh.tube([q for q, _ in sk], [r - 0.012 for _, r in sk], sides=48, cap_start=False, cap_end=False)
    mb.add(inner, SKIRT)
    mb.add(nh.uv_ellipsoid((0, 0, -H + 0.004), (0.12, 0.12, 0.012), segments=16, rings=4), MOUTH)
    # apical capsule on the aboral end (reduced scleroctenophore skeleton)
    mb.add(nh.tube([(0, 0, H - 0.02), (0, 0, H + 0.03), (0, 0, H + 0.06), (0, 0, H + 0.075)],
                   [0.05, 0.055, 0.04, 0.0], sides=12), CAPSULE)
    return ec.centre(mb.to_object("Ctenorhabdotus", roughness=0.15))


if __name__ == "__main__":
    ec.export(build, "Ctenorhabdotus")
