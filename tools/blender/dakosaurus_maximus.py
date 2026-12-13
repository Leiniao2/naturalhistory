"""
Procedural Dakosaurus maximus (Late Jurassic metriorhynchid, Europe) for map colonies.

A big marine crocodyliform, about 4-5 m long, nicknamed "Godzilla": unlike its slender-
snouted relatives it had a short, deep, broad-based snout armed with large, serrated,
blade-like teeth, making it a top predator that could cut up large prey. Smooth,
armourless streamlined body, paddle limbs and a downturned tail with a fluke. Dark
brown-grey back with darker blotches and a pale belly. Built with nh_jur_marine. Faces -Y,
pivot at the body centre.

Usage:
  blender --background --python tools/blender/dakosaurus_maximus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Dakosaurus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_marine as mr  # noqa: E402
import math  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

# (root (x, y, z), length, chord, sweep deg, droop deg): small fore paddles, larger hind paddles
FLIPPERS = [((0.12, -0.22, -0.07), 0.22, 0.1, 40, 15), ((0.1, 0.3, -0.06), 0.33, 0.13, 50, 15)]


def paddle(root, length, chord, sweep, droop, sx, thick=0.012):
    """Leaf-shaped paddle: broad near the root, swept trailing edge, rounded tip (not a spike)."""
    n = 12
    lead = [(length * u, -chord * 0.5 * math.sqrt(max(0.0, 1 - u ** 2.6))) for u in (i / n for i in range(n + 1))]
    trail = [(length * u, chord * 0.5 * math.sqrt(max(0.0, 1 - u ** 1.8)) * (1 + 0.25 * math.sin(u * math.pi)))
             for u in (i / n for i in range(n - 1, 0, -1))]
    bm = nh.flat_panel([(x, y, 0.0) for x, y in lead + trail], thickness=thick)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    m = Matrix.Rotation(math.radians(-sweep), 4, "Z") @ Matrix.Rotation(math.radians(-droop), 4, "Y")
    if sx < 0:
        m = Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ m
    nh.transform(bm, m)
    nh.transform(bm, Matrix.Translation(Vector((sx * root[0], root[1], root[2]))))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def extras(spine):
    fused, crisp = [], []
    for root, ln, ch, sw, dr in FLIPPERS:
        for sx in (1, -1):
            fused.append((nh.ellipsoid((sx * root[0] * 0.8, root[1] + ch * 0.05, root[2]), (ch * 0.35, ch * 0.45, ch * 0.18), subdivisions=2), (0.5,) * 3))
            crisp.append((paddle(root, ln, ch, sw, dr, sx), PAINT))
    return fused, crisp

PAINT = kit.paint(back=(0.24, 0.21, 0.18), flank=(0.42, 0.37, 0.31), belly=(0.84, 0.80, 0.72),
                  spots=(0.14, 0.12, 0.10), spot_scale=7.0, spot_amt=0.5)

SPEC = mr.Spec(
    name="Dakosaurus",
    # slim, long-tailed metriorhynchid (Fraas 1902 neotype skeletal, Young et al. 2012): trunk
    # depth ~0.12 of length, skull ~0.18, a short neck behind the deep skull, tail ~0.45
    rows=[(0, 1.0, -0.09, 0, 0), (0, 0.93, -0.06, 0.012, 0.016), (0, 0.78, -0.02, 0.028, 0.036), (0, 0.55, 0.0, 0.05, 0.06),
          (0, 0.3, 0.0, 0.085, 0.09), (0, 0.05, 0.0, 0.115, 0.11), (0, -0.2, 0.0, 0.12, 0.115), (0, -0.38, 0.01, 0.095, 0.09),
          (0, -0.5, 0.025, 0.072, 0.075), (0, -0.6, 0.025, 0.085, 0.085), (0, -0.7, 0.015, 0.068, 0.07),
          (0, -0.78, 0.005, 0.05, 0.054), (0, -0.83, 0.0, 0.026, 0.032), (0, -0.85, 0.0, 0, 0)],
    paint=PAINT,
    extras=extras,
    tail_fin=[(0.8, -0.03), (0.96, 0.1), (0.99, 0.08), (1.0, -0.09), (0.98, -0.27), (0.93, -0.25), (0.86, -0.08)],
    teeth=[(-0.62, -0.81, 7, lambda t: 0.05 - 0.025 * t, -0.01, 0.005, 0.035)],
    eye=(0.06, -0.58, 0.075), eye_r=0.016,
    jaw_line=(-0.55, -0.84, -0.01, 0.06),
)

if __name__ == "__main__":
    nh.run(lambda: mr.build(SPEC), "Dakosaurus", **mr.PREVIEW)
