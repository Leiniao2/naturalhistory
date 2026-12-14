"""
Procedural Isoxys auritus (early Cambrian swimming arthropod, Chengjiang, ~3 cm).

A thin, laterally flattened, two-halved (bivalved) carapace, its hinge line along the back
drawn out into a long, straight spine at the front and another at the back; a pair of big,
round, stalked eyes bulging out in front, a pair of spiny grasping frontal limbs curling
down beneath them, and a fringe of small swimming legs and a short tail fan peeking out
under the shell. Pale amber carapace with a darker hinge and margin. Swim style: pivot at
the body centre, faces -Y.

Usage:
  blender --background --python tools/blender/isoxys_auritus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Isoxys.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_edicam as ec  # noqa: E402
import nh_edi_kit as kit  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

SHELL = (0.80, 0.62, 0.38)
MARGIN = (0.58, 0.40, 0.22)
HINGE = (0.46, 0.30, 0.14)
LEG = (0.88, 0.72, 0.56)
APP = (0.70, 0.44, 0.30)
EYE = (0.34, 0.20, 0.13)

L = 1.0      # carapace length between the spines
H = 0.45     # carapace depth (Isoxys carapace outlines: straight hinge, semi-elliptic venter)
W = 0.12     # half-width of the closed valves


def depth(y):
    u = min(1.0, abs(2 * y / L))
    return max(0.025, H * (1.0 - u ** 2.4) ** 0.6)


def carapace():
    """Two convex valves as one closed shell: straight dorsal hinge (z = 0), D-shaped side
    outline, lens-shaped cross-section."""
    bm = bmesh.new()
    N, M = 44, 32
    rings = []
    for i in range(N + 1):
        y = -L / 2 + L * i / N
        d = depth(y)
        e = (1.0 - min(1.0, abs(2 * y / L)) ** 2.4) ** 0.5
        ring = []
        for j in range(M):
            th = j / M * math.tau
            z = -d * (1 - math.cos(th)) / 2
            x = (0.006 + W * e) * math.sin(th) * (1.0 - 0.25 * ((1 - math.cos(th)) / 2) ** 3)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(M):
            k = (j + 1) % M
            bm.faces.new([r0[j], r0[k], r1[k], r1[j]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def col(co, n):
        d = depth(co.y)
        v = -co.z / d
        c = nh.lerp(SHELL, MARGIN, nh.smoothstep(0.86, 0.99, v) + nh.smoothstep(0.42, 0.5, abs(co.y)))
        # faint concentric growth/reticulation lines
        c = nh.lerp(c, MARGIN, 0.25 * nh.smoothstep(0.8, 1.0, 0.5 + 0.5 * math.cos(v * 9 * math.tau)))
        return nh.lerp(HINGE, c, nh.smoothstep(0.008, 0.03, abs(co.x)))

    return bm, col


def build():
    mb = nh.MeshBuilder()
    mb.add(*carapace())
    # anterior and posterior cardinal spines continuing the straight hinge line
    mb.add(ec.spike((0, -0.46, -0.01), (0, -0.78, 0.035), r=0.016, sides=6), HINGE)
    mb.add(ec.spike((0, 0.46, -0.01), (0, 0.72, 0.03), r=0.016, sides=6), HINGE)
    for s in (-1, 1):
        # large spherical eyes on short stalks under the anterior spine
        e0 = Vector((s * 0.02, -0.42, -0.1))
        e1 = Vector((s * 0.045, -0.5, -0.1))
        mb.add(nh.tube([e0, e1], [0.022, 0.02], sides=6), APP)
        mb.add(nh.ellipsoid(e1 + Vector((s * 0.012, -0.045, 0)), (0.048, 0.048, 0.048), subdivisions=3), EYE)
        # robust spiny frontal appendage, curving forward and down then hooked back
        b = Vector((s * 0.03, -0.42, -0.2))
        pts = kit.curve(b, b + Vector((s * 0.04, -0.2, -0.06)), b + Vector((s * 0.03, -0.14, -0.24)), 6)
        mb.add(nh.tube(pts, [0.022, 0.02, 0.018, 0.015, 0.012, 0.008, 0.0], sides=6), APP)
        for k in range(1, 6):
            p = pts[k]
            mb.add(ec.spike(p, p + Vector((-s * 0.012, 0.035, 0.02)), r=0.005, sides=3), LEG, smooth=False)
        # biramous trunk limbs just showing below the ventral gape
        for k in range(12):
            y = -0.3 + k * 0.055
            d = depth(y)
            p0 = Vector((s * 0.03, y, -d * 0.8))
            mb.add(ec.jointed_leg([p0, p0 + Vector((s * 0.02, 0.01, -d * 0.18)), p0 + Vector((s * 0.01, 0.03, -d * 0.28))],
                                  r0=0.008, r1=0.003, sides=4), LEG)
    for s in (-1, 1):
        f = ec.paddle(0.08, 0.025, n=8, taper=0.5, thickness=0.006)
        nh.transform(f, Matrix.Rotation(math.radians(70), 4, "Z"))
        ec.mirror(f, s)
        nh.transform(f, Matrix.Translation((s * 0.01, 0.42, -0.08)))
        mb.add(f, LEG, smooth=False)
    return ec.centre(mb.to_object("Isoxys", roughness=0.35))


if __name__ == "__main__":
    ec.export(build, "Isoxys")
