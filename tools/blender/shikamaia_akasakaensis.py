"""
Procedural Shikamaia akasakaensis (Middle Permian alatoconchid bivalve, ~1 m) for map colonies.

A giant, aberrant clam of the warm Tethyan carbonate platforms, first found in the Akasaka
Limestone of Japan. Following the reconstruction from 19 specimens (Isozaki & Aljinovic 2017,
Paleontological Research 21: Diagram_shikamaia_akasakaensis): a bamboo-leaf-shaped shell over
1 m long and only ~0.2 as wide, strongly compressed dorsoventrally, lying flat on the lime mud;
a well-raised dorsal crest over the body cavity in the front third (~0.13 of the length high),
with the wing-like valves turned up at the front, and a long, very thin, flat posterior flange
of the two valves. Cream-grey shell with concentric growth lines around the crest, a dark
commissure line, an olive mantle edge showing in the front gape.
Faces -Y (anterior), pivot on the sea floor (Fixed style).

Usage:
  blender --background --python tools/blender/shikamaia_akasakaensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Shikamaia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, Matrix, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_ord_echino as oe  # noqa: E402

SHELL = (0.90, 0.84, 0.70)
BAND = (0.58, 0.48, 0.36)
UMBO = (0.74, 0.66, 0.52)
LIP = (0.30, 0.26, 0.20)
MANTLE = (0.46, 0.42, 0.22)

LENGTH, HALF_W = 1.00, 0.105      # bamboo-leaf outline: width ~0.21 of length
CREST_T, CREST_H = 0.30, 0.125     # crest over the body cavity, front third
FLANGE = 0.012                     # posterior flange thickness (half, top side)


def crest(t):
    """Top height along the shell (t 0 = anterior tip .. 1 = posterior tip)."""
    hump = CREST_H * math.exp(-((t - CREST_T) / (0.15 if t < CREST_T else 0.20)) ** 2)
    return hump + FLANGE * (1.0 - 0.6 * t)


def half_w(t):
    return HALF_W * max(0.0, math.sin(math.pi * min(1.0, max(0.0, t)) ** 0.85)) ** 0.75


def build_shell(scale, at, yaw):
    bm = nh.uv_ellipsoid((0, 0, 0), (1, 1, 1), segments=48, rings=40)
    # y is the length axis: each vertex maps to (t along the length, s across, zt bottom..top)
    for v in bm.verts:
        x, y, z = v.co
        t = (y + 1.0) * 0.5
        r = math.sqrt(max(0.0, 1.0 - y * y))           # ellipsoid half-width at this y
        s = max(-1.0, min(1.0, x / r)) if r > 1e-6 else 0.0   # -1..1 across the shell
        w = half_w(t)
        zt = z / r if r > 1e-6 else 0.0                # -1..1 bottom..top
        top = crest(t)
        # cross-section: a raised hinge crest falling to thin wings; front wings turned up
        prof = (1.0 - abs(s) ** 1.6) ** 1.3
        up = 0.035 * (abs(s) ** 2) * math.exp(-((t - 0.12) / 0.16) ** 2)
        if zt >= 0:
            zz = top * prof * zt + 0.004 + up
        else:
            zz = 0.010 * prof * zt + 0.004 + up * 0.9   # nearly flat underside on the mud
        v.co = Vector((s * w, (t - 0.5) * LENGTH, zz))
    beak = Vector((0, (CREST_T - 0.5) * LENGTH, 0))

    def col(co, n):
        d = math.hypot(co.x / HALF_W * 0.35, (co.y - beak.y) / LENGTH)
        c = nh.lerp(SHELL, BAND, 0.45 * nh.smoothstep(0.6, 0.95, 0.5 + 0.5 * math.sin(d * 95)))   # fine growth lines
        c = nh.lerp(c, UMBO, nh.smoothstep(0.08, 0.02, d))
        # dark commissure along the shell margin
        t = co.y / LENGTH + 0.5
        edge = abs(co.x) / max(half_w(t), 1e-3)
        c = nh.lerp(c, LIP, nh.smoothstep(0.90, 0.99, edge) * nh.smoothstep(0.3, -0.2, n.z))
        k = 0.92 + 0.12 * noise.noise(co * 25)
        return tuple(x * k for x in c)
    m = Matrix.Translation(Vector(at)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(scale, 4)
    nh.transform(bm, m)
    parts = [(bm, col)]
    # mantle showing in the slight gape around the front of the crest
    pts = []
    for i in range(13):
        t = 0.06 + 0.40 * i / 12
        pts.append((m @ Vector((half_w(t) * 0.97, (t - 0.5) * LENGTH, 0.006 + 0.03 * math.exp(-((t - 0.12) / 0.16) ** 2) * 0.94, 1.0))).to_3d())
    for sx in (1, -1):
        q = [Vector((p.x, p.y, p.z)) for p in pts] if sx == 1 else [
            (m @ Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ m.inverted() @ p.to_4d()).to_3d() for p in pts]
        parts.append((nh.tube(q, [0.006 * scale] * len(q), sides=6), MANTLE))
    return parts


def build():
    mb = nh.MeshBuilder()
    for bm, col in build_shell(1.0, (0.0, 0.0, 0.0), math.radians(0)):
        mb.add(bm, col)
    for bm, col in build_shell(0.6, (0.32, 0.12, 0.0), math.radians(-20)):   # a younger shell alongside
        mb.add(bm, col)
    return oe._finish(mb, "Shikamaia", roughness=0.55)


if __name__ == "__main__":
    nh.run(build, "Shikamaia", ground=(0.62, 0.58, 0.48), views=((30, 30), (10, 75), (-100, 12)))
