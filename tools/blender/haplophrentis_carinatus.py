"""
Procedural Haplophrentis carinatus (Burgess Shale hyolith, a few cm).

A long, slightly flattened cone-shaped shell with a keel along its top, lying on the
seabed with its open end forward; the aperture is closed by a domed lid (operculum),
from under which a pair of long, curved, flattened spines (the helens) sweep out
sideways and back to prop the shell up off the mud, and a short fringe of feeding
tentacles peeks out. Banded tan shell, darker lid. Fixed: pivot on the seabed, faces -Y.

Output: Assets/Resources/Models/Species/Haplophrentis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

SHELL = (0.84, 0.62, 0.38)
BAND = (0.64, 0.44, 0.24)
LID = (0.80, 0.58, 0.34)
LID_LINE = (0.56, 0.38, 0.20)
HELEN = (0.78, 0.66, 0.50)
HELEN_RING = (0.52, 0.42, 0.30)
TENT = (0.80, 0.34, 0.48)

L = 1.0            # shell length (aperture at y = -0.42)
AP_R = 0.18        # aperture radius (aperture width / length ~0.36; Moysiuk et al. 2017 fig.)


def build():
    """Moysiuk, Smith & Caron 2017 (Nature 541:394) reconstruction and Burgess Shale fossils: a
    straight conical shell with a dorsal keel and flattened venter, a domed operculum with
    concentric growth lines, a pair of curved, ringed helens propping the aperture up, and a
    horseshoe lophophore of ~12 tentacles showing under the raised lid."""
    mb = nh.MeshBuilder()
    n = 36
    y0 = -0.42
    pts = [(0, y0 + L * i / n, 0.19 - 0.16 * i / n) for i in range(n + 1)]
    radii = [AP_R * (1 - i / n) ** 0.95 for i in range(n + 1)]
    radii[-1] = 0.0
    cone = nh.tube(pts, radii, sides=24, scale_xy=(1.0, 0.8), cap_start=True)
    for v in cone.verts:
        i = min(n, max(0, round((v.co.y - y0) / L * n)))
        zc = pts[i][2]
        r = max(radii[i], 1e-4)
        dz = (v.co.z - zc) / r
        if dz < -0.35:            # flattened venter
            v.co.z = zc + r * (-0.35 - 0.25 * (-dz - 0.35))
        if dz > 0.6:              # dorsal keel (carina)
            v.co.z += r * 0.10 * max(0.0, 1 - abs(v.co.x) / (0.3 * r)) * min(1.0, (dz - 0.6) / 0.2)
    mb.add(cone, kit.ringed(SHELL, BAND, period=0.056, sharp=0.3, axis=1))
    # domed operculum, raised ~20 degrees
    lid = nh.uv_ellipsoid((0, 0, 0), (AP_R * 1.08, 0.12, AP_R * 0.95), segments=24, rings=12)
    for v in lid.verts:
        if v.co.y > 0:
            v.co.y *= 0.15

    def lid_col(co, nrm):
        d = math.hypot(co.x, co.z + AP_R * 0.5)
        return nh.lerp(LID, LID_LINE, 0.6 * nh.smoothstep(0.75, 1.0, 0.5 + 0.5 * math.cos(d / 0.022 * math.tau)))

    nh.transform(lid, Matrix.Translation((0, 0, AP_R * 0.5)))
    nh.transform(lid, Matrix.Rotation(math.radians(-28), 4, "X"))
    nh.transform(lid, Matrix.Translation((0, y0 - 0.01, 0.19 - AP_R * 0.5)))
    lid.verts.ensure_lookup_table()
    mb.add(lid, lid_col)
    # helens: stiff, curved, ringed rods from the aperture sides, sweeping out, down and back
    for s in (-1, 1):
        b = Vector((s * AP_R * 0.95, y0 - 0.01, 0.13))
        hp = kit.curve(b, b + Vector((s * 0.26, -0.06, -0.02)), b + Vector((s * 0.2, 0.22, -0.14)), 10)

        def h_col(co, nrm):
            return nh.lerp(HELEN, HELEN_RING, nh.smoothstep(0.6, 1.0, 0.5 + 0.5 * math.cos((co.y + abs(co.x)) / 0.025 * math.tau)))

        mb.add(nh.tube(hp, [0.026, 0.025, 0.024, 0.022, 0.02, 0.018, 0.016, 0.013, 0.01, 0.006, 0.0], sides=7), h_col)
    # horseshoe lophophore: ~12 short tentacles fanning out under the raised lid (lower arc)
    c0 = Vector((0, y0 - 0.03, 0.19 - AP_R * 0.35))
    for k in range(12):
        a = math.radians(195 + 150 * k / 11)
        out = Vector((math.cos(a), 0, math.sin(a)))
        base = c0 + out * AP_R * 0.55
        mid = base + Vector((0, -0.06, 0)) + out * 0.05
        tip = mid + Vector((0, -0.04, 0.03)) + out * 0.03
        mb.add(nh.tube(kit.curve(base, mid, tip, 5), [0.011, 0.01, 0.009, 0.007, 0.005, 0.0], sides=5), TENT)
    return ec.ground(mb.to_object("Haplophrentis", roughness=0.45))


if __name__ == "__main__":
    ec.export(build, "Haplophrentis", fixed=True)
