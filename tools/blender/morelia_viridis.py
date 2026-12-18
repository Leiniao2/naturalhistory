"""
Procedural green tree python (Morelia viridis) for map colonies.

An arboreal python of the rainforests of New Guinea and Cape York, 1.5-2 m long, that rests
looped in coils over a branch with its head in the middle. A muscular, slightly compressed body,
a big, wedge-shaped head clearly wider than the thin neck, rows of heat-sensing pits along the
lips, and a long prehensile tail. Painted emerald green with a darker back and yellower flanks,
a broken line of white scales running down the spine (short dashes and flecks, never a clean
stripe) and a few scattered white flecks on the upper flanks, a pale yellow-green belly, and
pale yellow lips and chin. Crisp details: silvery grey-green eyes with vertical slit pupils,
the dark heat pits on the lips, nostrils and a dark forked tongue.
Built with nh_co_land_snake. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/morelia_viridis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MoreliaViridis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_co_land_quad as q  # noqa: E402
import nh_co_land_snake as sn  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

C = q.srgb
GREEN = C(0.22, 0.66, 0.12)       # emerald back
GREEN_DARK = C(0.13, 0.50, 0.10)
FLANK = C(0.45, 0.80, 0.18)       # yellower flanks
BELLY = C(0.82, 0.88, 0.48)
LIP = C(0.86, 0.90, 0.55)
WHITE = C(0.95, 0.97, 0.94)
PIT = C(0.10, 0.16, 0.06)

SPEC = sn.Spec(
    name="MoreliaViridis",
    length=2.2, girth=0.072, neck=0.42, neck_at=0.07, tail=0.15, tail_tip=0.10,
    head_len=0.17, head_w=0.072, head_h=0.042, snout=0.55, flat=1.05,
    eye_r=0.0145, eye_at=0.30, eye_col=(0.004, 0.004, 0.004), iris_col=C(0.62, 0.68, 0.58), slit=True,
    tongue_col=C(0.18, 0.12, 0.16), voxel=0.0125, sides=18,
)
H = SPEC.head_len / SPEC.length


def paint(co, n, u):
    up = n.z
    r = sn.radius(SPEC, u)
    c = nh.lerp(GREEN, GREEN_DARK, 0.5 + 0.5 * noise.noise(co * 9.0))
    c = nh.lerp(c, FLANK, nh.smoothstep(0.45, -0.1, up))
    if u < H * 1.05:
        # head: green above, pale yellow lips and chin
        c = nh.lerp(c, LIP, nh.smoothstep(-0.05, -0.45, up))
        return c
    c = nh.lerp(c, BELLY, nh.smoothstep(-0.35, -0.7, up))
    if up > 0.62:
        # broken white line down the spine: short dashes of one to three scales
        k = u * 70.0 + 0.5 * noise.noise(co * 6.0)
        cell = math.floor(k)
        keep = noise.noise(Vector((cell * 0.37, 1.3, 2.1)) * 3.0) > 0.12      # about one dash in three
        wide = 0.18 + 0.22 * max(0.0, noise.noise(Vector((cell * 0.61, 4.2, 0.7)) * 3.0))
        if keep and (k % 1.0) < 0.5 and abs(co.x) < r * wide and u < 0.93:
            return WHITE
    if 0.15 < up < 0.85 and u < 0.9:
        # scattered white flecks on the upper flanks
        d, pts = noise.voronoi(co * 34.0, distance_metric="DISTANCE", exponent=2.5)
        if noise.cell(pts[0]) > 0.94 and d[0] < 0.3:
            return WHITE
    return c


def extras(surf, hz):
    """Heat pits: a row of dark slits along the upper and lower lips."""
    out = []
    y0 = sn.head_y0(SPEC)
    for sx in (1, -1):
        for k in range(6):
            y = y0 + SPEC.head_len * (0.12 + 0.12 * k)
            for dz, sc in ((-0.18, 1.0), (-0.62, 0.8)):
                hit, nrm = surf.ray((sx * 0.3, y, hz + SPEC.head_h * dz), (-sx, 0, 0))
                if hit is not None and abs(hit.x) > SPEC.head_w * 0.3:
                    out.append((nh.ellipsoid(hit, (0.0035 * sc, 0.0055 * sc, 0.0045 * sc), 1), PIT))
    return out


if __name__ == "__main__":
    sn.main(SPEC, paint, extras, ground=(0.30, 0.25, 0.18), contrast=0.22, passes=1, roughness=0.35)
