"""
Procedural Shankouclava shankouense (Chengjiang stem tunicate, Lower Cambrian, a few cm).

A small vase-shaped animal fixed to the sea floor by a short basal holdfast, its body
wrapped in a tough outer tunic: a bulbous lower body narrowing into a cylindrical upper
stalk, with a large oral (incurrent) siphon at the very top and a smaller atrial
(excurrent) siphon part-way down one side. The tunic is translucent dull cream with
darker internal shading where the pharyngeal basket would show through. Fixed: pivot
on the seabed, faces -Y.

Output: Assets/Resources/Models/Species/ShankouclavaShankouense.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector  # noqa: E402

TUNIC = (0.82, 0.78, 0.64)
TUNIC_DARK = (0.56, 0.52, 0.42)
INSIDE = (0.46, 0.34, 0.32)
SIPHON = (0.70, 0.64, 0.50)
HOLDFAST = (0.60, 0.54, 0.40)


def body_r(z):
    """Radius profile: bulbous base widening then narrowing into the siphon stalk."""
    if z < 0.1:
        return 0.02 + 0.5 * z
    if z < 0.55:
        u = (z - 0.1) / 0.45
        return 0.07 + 0.045 * math.sin(math.pi * u)
    u = (z - 0.55) / 0.45
    return 0.095 - 0.055 * u


def build():
    mb = nh.MeshBuilder()
    n = 28
    zs = [0.02 + i / n * 0.86 for i in range(n + 1)]
    pts = [(0.0, 0.0, z) for z in zs]
    radii = [body_r(z) for z in zs]
    mb.add(nh.tube(pts, radii, sides=18, cap_start=True, cap_end=False),
           lambda co, nrm: nh.lerp(TUNIC, TUNIC_DARK, 0.45 * nh.smoothstep(-0.4, 0.5, nrm.z) + 0.2 * nh.smoothstep(0.2, 0.9, 1 - co.z)))
    # basal holdfast disc
    mb.add(nh.uv_ellipsoid((0, 0, 0.012), (0.05, 0.05, 0.014), segments=14, rings=5), HOLDFAST)
    # oral siphon at the top: a short flared tube with a dark, pleated rim
    top = zs[-1]
    r0 = radii[-1]
    sip = [(0, 0, top), (0, 0, top + 0.05), (0, 0, top + 0.095)]
    mb.add(nh.tube(sip, [r0 * 0.85, r0, r0 * 1.12], sides=16, cap_start=False, cap_end=False), TUNIC)
    mb.add(nh.uv_ellipsoid((0, 0, top + 0.093), (r0 * 1.1, r0 * 1.1, 0.012), segments=16, rings=4), INSIDE)
    # atrial siphon on one side, a third of the way up
    az = zs[int(n * 0.55)]
    ar = body_r(az)
    base = Vector((0, -ar * 0.9, az))
    tip = base + Vector((0, -0.07, 0.03))
    mb.add(nh.tube([base, base.lerp(tip, 0.5), tip], [0.028, 0.026, 0.03], sides=12, cap_start=False), SIPHON)
    mb.add(nh.uv_ellipsoid(tuple(tip), (0.028, 0.028, 0.008), segments=12, rings=4), INSIDE)
    return ec.ground(mb.to_object("ShankouclavaShankouense", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "ShankouclavaShankouense", fixed=True)
