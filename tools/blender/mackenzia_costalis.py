"""
Procedural Mackenzia costalis (Burgess Shale sac-like stem anthozoan, ~15 cm).

After Walcott 1911 (pl. 13), Conway Morris 1993 and the USNM 83927 specimen: an upright,
elongate, soft, cucumber-like sac about 3.5 times as tall as wide, rounded at both ends, with
eight to ten longitudinal folds (costae) running down the body, sitting on a small basal disc
joined to the body by a short narrow stalk (specimens are found attached to brachiopod shells
and sponge-spicule mats). No tentacles are preserved, so none are modelled; the upper end
is a gently domed, slightly puckered terminus with a small opening. Olive-ochre with darker
folds. Fixed: pivot on the seabed.

Output: Assets/Resources/Models/Species/Mackenzia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.74, 0.66, 0.44)
RIB = (0.46, 0.40, 0.24)
TOP = (0.62, 0.52, 0.34)
DISC = (0.52, 0.46, 0.34)
MOUTH = (0.26, 0.20, 0.14)

H = 1.15
RIBS = 9


def radius(z):
    """Body radius at height z: basal disc, short stalk, long sac, domed top."""
    if z < 0.03:
        return 0.10
    if z < 0.09:
        return 0.10 - 0.045 * nh.smoothstep(0.03, 0.06, z)
    if z < 0.32:
        return 0.055 + 0.105 * math.sin(math.pi * 0.5 * (z - 0.09) / 0.23) ** 0.8
    if z < 0.95:
        return 0.16 + 0.008 * math.sin(math.pi * (z - 0.32) / 0.63)
    u = (z - 0.95) / (H - 0.95)
    return 0.16 * math.sqrt(max(0.0, 1 - u ** 2)) ** 0.9


def build():
    mb = nh.MeshBuilder()
    bm = bmesh.new()
    rings, segs = 40, 45
    grid = []
    for i in range(rings + 1):
        z = H * (i / rings) ** 1.0
        if i == rings:
            break
        r = max(radius(z), 0.004)
        bend = 0.03 * math.sin(math.pi * z / H)          # soft body, slight lean
        ring = []
        for k in range(segs):
            a = k / segs * math.tau + 0.12 * z           # costae twist a little
            body = z > 0.1
            fold = 1.0 + (0.07 * math.cos(RIBS * a) if body else 0.0)
            ring.append(bm.verts.new((bend + math.cos(a) * r * fold, math.sin(a) * r * fold * 0.95, z)))
        grid.append(ring)
    top = bm.verts.new((0.0, 0.0, H - 0.012))
    bot = bm.verts.new((0.0, 0.0, 0.0))
    for a_, b_ in zip(grid, grid[1:]):
        for k in range(segs):
            kk = (k + 1) % segs
            bm.faces.new([a_[k], a_[kk], b_[kk], b_[k]])
    for k in range(segs):
        kk = (k + 1) % segs
        bm.faces.new([bot, grid[0][kk], grid[0][k]])
        bm.faces.new([top, grid[-1][k], grid[-1][kk]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def col(co, n):
        z = co.z
        a = math.atan2(co.y, co.x - 0.03 * math.sin(math.pi * z / H)) - 0.12 * z
        c = nh.lerp(BODY, RIB, nh.smoothstep(-0.55, -0.95, math.cos(RIBS * a)) * 0.8)
        c = nh.lerp(c, TOP, nh.smoothstep(0.98, 1.12, z))
        c = nh.lerp(c, MOUTH, nh.smoothstep(H - 0.04, H - 0.01, z))
        return nh.lerp(DISC, c, nh.smoothstep(0.05, 0.12, z))
    mb.add(bm, col)
    return ec.ground(mb.to_object("Mackenzia", roughness=0.5))


if __name__ == "__main__":
    ec.export(build, "Mackenzia", fixed=True)
