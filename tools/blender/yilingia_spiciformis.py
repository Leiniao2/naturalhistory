"""
Procedural Yilingia spiciformis (late Ediacaran, Yangtze Gorges, China, ~550 Ma): a long,
narrow, segmented, trilobed animal. A raised central axis runs down the back; each of its
roughly fifty body units carries a pair of flat lateral lobes drawn out into backward-pointing
spiky tips ("spiciformis"); a blunt, rounded head unit at the front and a tapering tail.
Olive-brown with darker segment boundaries and paler lobe tips. Swim style (a mobile seafloor
crawler): pivot at the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/yilingia_spiciformis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Yilingia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

AXIS = (0.62, 0.50, 0.42)
AXIS_DARK = (0.40, 0.30, 0.25)
LOBE = (0.72, 0.58, 0.50)
TIP = (0.88, 0.76, 0.68)
BELLY = (0.80, 0.70, 0.62)
L = 0.27                      # up to 27 cm (Chen et al. 2019)
Y0, Y1, SEG = -L / 2, L / 2, 50
HALF_W = 0.0115               # total width incl. lateral lobes ~2.3 cm (fossils 1.5-3 cm)


def wiggle(y):
    return 0.006 * math.sin(y / L * math.tau * 0.9)


def taper(t):
    """Unit size along the body (t 0 front .. 1 back): smaller at both ends."""
    return min(1.0, 0.45 + 0.55 * t / 0.12) * min(1.0, 0.3 + 0.7 * (1 - t) / 0.3)


def width(t):
    return 0.0050 * taper(t)


def lobe_bm(ln, wd, th):
    """Backward-pointing leaf-shaped lateral lobe along +X from x = 0: rounded root, pointed tip,
    lens cross-section (not a slab)."""
    def deform(n):
        return 1.0
    bm = nh.uv_ellipsoid((ln / 2, 0, 0), (ln / 2, wd / 2, th), segments=10, rings=5)
    for v in bm.verts:
        u = v.co.x / ln                       # 0 root .. 1 tip
        v.co.y *= 1.0 - 0.55 * u * u          # narrows to a point
        v.co.y += wd * 0.25 * u * u           # tip curls back (+Y)
    return bm


def build():
    mb = nh.MeshBuilder()
    trunk = ec.segmented_trunk(Y0, Y1, SEG, width, flat=0.95, sides=10, tip=0.0006, pinch=0.82)
    for v in trunk.verts:
        v.co.x += wiggle(v.co.y)
    mb.add(trunk, ec.banded(AXIS, AXIS_DARK, BELLY, Y0, (Y1 - Y0) / SEG, amount=0.55))
    seg = (Y1 - Y0) / SEG
    for i in range(SEG):
        t = (i + 0.5) / SEG
        y = Y0 + (i + 0.35) * seg
        k = taper(t)
        ln = (HALF_W - 0.0030) * k / math.cos(math.radians(38))
        for s in (-1, 1):
            lobe = lobe_bm(ln, seg * 1.35 * k, 0.0017 * (0.5 + 0.5 * k))
            nh.transform(lobe, Matrix.Rotation(math.radians(14), 4, "Y"))     # tips droop to the bed
            nh.transform(lobe, Matrix.Rotation(math.radians(38), 4, "Z"))    # swept back (+Y)
            ec.mirror(lobe, s)
            nh.transform(lobe, Matrix.Translation((wiggle(y) + s * width(t) * 0.6, y, 0.0012 * k)))
            mb.add(lobe, lambda co, n, y=y: nh.lerp(nh.lerp(LOBE, TIP, nh.smoothstep(0.005, 0.011, abs(co.x - wiggle(y)))),
                                                    BELLY, nh.smoothstep(0.0, -0.6, n.z)))
    return ec.centre(mb.to_object("Yilingia", roughness=0.6))


if __name__ == "__main__":
    ec.export(build, "Yilingia")
