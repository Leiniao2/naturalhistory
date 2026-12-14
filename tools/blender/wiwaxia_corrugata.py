"""
Procedural low-poly Wiwaxia corrugata (Burgess Shale scaly, spined mollusc relative).

An oval, slug-like animal with a flat sole, its back shingled with rows of
small, overlapping, ribbed scale-like sclerites, and two rows of long, slightly
curved, blade-like spines (about eleven a side) rising up and out in a V along
the back. Spines and sclerites are dark amber-bronze with paler ribs; the
sole is pale. Faces -Y, pivot at the body centre (Swim, a slow seafloor grazer).

Output: Assets/Resources/Models/Species/Wiwaxia.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

BODY = (0.46, 0.32, 0.20)
SOLE = (0.80, 0.68, 0.56)
SCALE = (0.62, 0.44, 0.22)
SCALE_RIB = (0.82, 0.66, 0.38)
SPINE = (0.52, 0.36, 0.18)
SPINE_TIP = (0.86, 0.70, 0.42)

L, W, H = 0.45, 0.21, 0.24


def surface(u, v):
    """u along the body (-1..1), v around the back (-1 left .. 1 right): point on the dome."""
    a = v * math.pi / 2
    w = W * math.sqrt(max(0.0, 1 - u * u)) + 0.01
    return Vector((math.sin(a) * w, u * L, math.cos(a) * H * math.sqrt(max(0.0, 1 - u * u)) * 1.0)), a


def build():
    mb = nh.MeshBuilder()
    body = nh.uv_ellipsoid((0, 0, 0), (W, L, H), segments=18, rings=10)
    for v in body.verts:
        if v.co.z < 0:
            v.co.z *= 0.2
    mb.add(body, lambda co, n: nh.lerp(SOLE, BODY, nh.smoothstep(-0.5, 0.2, n.z)))
    # sclerites: rows of small overlapping ribbed scales
    # (imbricated: each overlaps the one behind it, tilted up at the front edge)
    for i in range(15):
        u = -0.92 + 1.84 * i / 14
        nj = 9 if abs(u) < 0.75 else 7
        for j in range(nj):
            v = -0.97 + 1.94 * j / (nj - 1) + (0.08 if i % 2 else 0.0) * (1 if j < nj - 1 else 0)
            p, a = surface(u, v)
            sc = nh.uv_ellipsoid((0, 0, 0), (0.034, 0.068, 0.008), segments=8, rings=4)
            nh.transform(sc, Matrix.Translation((0, -0.02, 0)))
            nh.transform(sc, Matrix.Rotation(math.radians(-14), 4, "X"))
            nh.transform(sc, Matrix.Rotation(a, 4, "Y"))
            nh.transform(sc, Matrix.Translation(p + Vector((0, 0, 0.006))))
            mb.add(sc, lambda co, n, p=p: nh.lerp(SCALE, SCALE_RIB,
                                                   nh.smoothstep(0.4, 1.0, math.cos((co.x - p.x) * 120.0) * 0.5 + 0.5)))
    # two rows of tall, broad, lanceolate spines (about 11 a side), flat faces sideways,
    # sweeping back and diverging in a V; longest at mid-back
    n = 11
    for i in range(n):
        u = -0.62 + 1.3 * i / (n - 1)
        for s in (-1, 1):
            p, _ = surface(u, s * 0.36)
            ln = 0.30 + 0.22 * math.sin(math.pi * (i + 0.7) / (n + 0.4))
            back = 0.12 + 0.25 * i / (n - 1)
            d = Vector((s * 0.42, back, 0.86)).normalized()
            wd = 0.027 + 0.010 * math.sin(math.pi * (i + 0.5) / n)
            outline = [(0, -wd * 0.55, 0), (ln * 0.25, -wd, 0), (ln * 0.6, -wd * 0.8, 0), (ln * 0.88, -wd * 0.35, 0),
                       (ln, 0, 0), (ln * 0.88, wd * 0.3, 0), (ln * 0.6, wd * 0.7, 0), (ln * 0.25, wd * 0.85, 0),
                       (0, wd * 0.5, 0)]
            blade = nh.flat_panel(outline, thickness=0.008)
            # blade +X along d, its flat face facing sideways (seen broad in side view)
            side = Vector((1, 0, 0)) if s > 0 else Vector((-1, 0, 0))
            yax = d.cross(side).normalized()
            zax = d.cross(yax).normalized()
            m = Matrix((d, yax, zax)).transposed().to_4x4()
            nh.transform(blade, m)
            nh.transform(blade, Matrix.Translation(p - d * 0.03))
            mb.add(blade, lambda co, n, p=p, ln=ln: nh.lerp(SPINE, SPINE_TIP,
                                                             nh.smoothstep(0.3, 1.0, (co - p).length / ln)),
                   smooth=False)
    return ec.centre(mb.to_object("Wiwaxia", roughness=0.4))


if __name__ == "__main__":
    ec.export(build, "Wiwaxia")
