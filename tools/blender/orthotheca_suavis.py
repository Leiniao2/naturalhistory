"""
Procedural Orthotheca suavis (Ordovician-Silurian orthothecid hyolith, a few cm).

A long-ranging hyolith genus (Cambrian-Early Devonian): a straight, slightly flattened
conical shell covered in fine longitudinal ridges (lirae), closed at the front by a
domed operculum. Unlike Haplophrentis, Orthotheca has no pair of propping spines
(helens); it most likely lay flat or part-buried on the sea floor, feeding with a small
crown of tentacles peeking from under the raised lid. Pale buff shell with darker ridges.
Fixed: pivot on the seabed, faces -Y.

Output: Assets/Resources/Models/Species/OrthothecaSuavis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

SHELL = (0.80, 0.72, 0.56)
RIDGE = (0.58, 0.50, 0.36)
LID = (0.76, 0.66, 0.50)
LID_LINE = (0.52, 0.44, 0.30)
TENT = (0.72, 0.36, 0.42)

L = 0.82
AP_R = 0.13


def build():
    mb = nh.MeshBuilder()
    n = 32
    y0 = -0.38
    pts = [(0, y0 + L * i / n, 0.13 - 0.1 * i / n) for i in range(n + 1)]
    radii = [AP_R * (1 - i / n) ** 0.92 for i in range(n + 1)]
    radii[-1] = 0.0
    cone = nh.tube(pts, radii, sides=22, scale_xy=(1.0, 0.72), cap_start=True)
    for v in cone.verts:
        i = min(n, max(0, round((v.co.y - y0) / L * n)))
        zc = pts[i][2]
        r = max(radii[i], 1e-4)
        dz = (v.co.z - zc) / r
        if dz < -0.3:
            v.co.z = zc + r * (-0.3 - 0.2 * (-dz - 0.3))

    def ridge_col(co, nrm):
        ang = math.atan2(nrm.z, nrm.x)
        band = 0.5 + 0.5 * math.cos(ang * 16)
        return nh.lerp(SHELL, RIDGE, 0.4 * nh.smoothstep(0.55, 1.0, band))

    mb.add(cone, ridge_col)
    # domed operculum, propped open slightly (no helens to prop it: it gapes a little on the mud)
    lid = nh.uv_ellipsoid((0, 0, 0), (AP_R * 1.05, 0.09, AP_R * 0.9), segments=22, rings=10)
    for v in lid.verts:
        if v.co.y > 0:
            v.co.y *= 0.2

    def lid_col(co, nrm):
        d = math.hypot(co.x, co.z + AP_R * 0.5)
        return nh.lerp(LID, LID_LINE, 0.55 * nh.smoothstep(0.75, 1.0, 0.5 + 0.5 * math.cos(d / 0.02 * math.tau)))

    nh.transform(lid, Matrix.Translation((0, 0, AP_R * 0.5)))
    nh.transform(lid, Matrix.Rotation(math.radians(-14), 4, "X"))
    nh.transform(lid, Matrix.Translation((0, y0 - 0.006, 0.13 - AP_R * 0.5)))
    mb.add(lid, lid_col)
    # small tentacle crown peeking from under the lid
    c0 = Vector((0, y0 - 0.02, 0.13 - AP_R * 0.3))
    for k in range(10):
        a = math.radians(200 + 140 * k / 9)
        out = Vector((math.cos(a), 0, math.sin(a)))
        base = c0 + out * AP_R * 0.5
        mid = base + Vector((0, -0.04, 0)) + out * 0.03
        tip = mid + Vector((0, -0.025, 0.02)) + out * 0.02
        mb.add(nh.tube(kit.curve(base, mid, tip, 4), [0.008, 0.006, 0.004, 0.0], sides=5), TENT)
    return ec.ground(mb.to_object("OrthothecaSuavis", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "OrthothecaSuavis", fixed=True)
