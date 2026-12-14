"""
Procedural Henodus chelyops (Late Triassic cyamodontoid placodont, ~1 m) for map colonies
(Swim style).

A strange, turtle-like placodont from the Carnian lagoon deposits of Tübingen, Germany,
about 230 million years ago, and probably a brackish-water animal. Its body was covered
by a very flat, almost rectangular shell wider than it was long, made of a mosaic of
small bony plates, with the limbs and short tail poking out at the edges. The head was
box-shaped with a broad, square-fronted, nearly toothless snout that may have carried
horny plates or baleen-like structures for straining or grazing food. Built with the
shared Triassic tetrapod recipe (nh_tri_tetrapod.py) plus a crisp flat carapace with a
painted plate mosaic. Painted olive-brown with pale seams (speculative). Faces -Y, pivot
at the body centre.

Usage:
  blender --background --python tools/blender/henodus_chelyops.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Henodus.fbx
"""

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SHELL = (0.40, 0.36, 0.22)
SHELL_DARK = (0.24, 0.21, 0.13)
SEAM = (0.27, 0.24, 0.15)
SC = Vector((0.0, -0.06, 0.0))
# shell plan: wider than long (~1.36 : 1; Tuebingen mounts), a rounded rectangle with bulging
# sides and a shallow notch over the neck; low dome
RX, RY = 0.60, 0.44
NOTCH = (0.24, 0.07)   # half width, depth of the front (nuchal) notch

# (y, z, hw, hh): short box-shaped skull with a broad, square-fronted beak just ahead of the
# eyes, short neck into the shell, short tapering tail
AXIS = [
    (-0.76, 0.004, 0.080, 0.026),
    (-0.745, 0.006, 0.090, 0.036),
    (-0.70, 0.010, 0.094, 0.044),
    (-0.64, 0.012, 0.094, 0.048),
    (-0.58, 0.008, 0.084, 0.044),
    (-0.50, 0.004, 0.090, 0.044),
    (-0.40, 0.000, 0.200, 0.052),
    (-0.06, 0.000, 0.360, 0.062),
    (0.26, 0.000, 0.140, 0.044),
    (0.40, 0.000, 0.060, 0.034),
    (0.53, 0.000, 0.028, 0.020),
    (0.62, 0.000, 0.003, 0.003),
]

FORE = tt.Limb(pts=[(0.34, -0.30, -0.02), (0.50, -0.34, -0.03), (0.58, -0.37, -0.035)],
               radii=[0.050, 0.040, 0.032], paddle=(0.12, 0.062, 110, 0))
HIND = tt.Limb(pts=[(0.30, 0.18, -0.02), (0.46, 0.24, -0.03), (0.54, 0.28, -0.035)],
               radii=[0.050, 0.040, 0.032], paddle=(0.11, 0.058, 140, 0))

rng = random.Random(7)
CENTRES = [(rng.uniform(-RX, RX), rng.uniform(SC.y - RY, SC.y + RY)) for _ in range(140)]


def shell_col(co, n):
    c = nh.lerp(SHELL, SHELL_DARK, 0.45 * nh.smoothstep(-0.4, 0.6, noise.noise(Vector((co.x * 5.0, co.y * 5.0, 0.3)))))
    if co.z < SC.z - 0.005:
        c = nh.lerp(c, (0.78, 0.72, 0.56), 0.6)
    return nh.lerp(c, SEAM, 0.65 * tt.voronoi_edge(co, CENTRES, 0.012))


def shell(mb, surf, spec):
    bm = tt.dome(SC, RX, RY, 0.115, 0.045, power=2.7, segments=110, rings=44,
                 ridge=lambda x, y: 0.010 * max(0.0, 1.0 - abs(x) / 0.1))
    nw, nd = NOTCH
    for v in bm.verts:   # pull the front margin back over the neck
        f = nh.smoothstep(SC.y - RY * 0.55, SC.y - RY, v.co.y)
        if f > 0.0 and abs(v.co.x) < nw:
            v.co.y += nd * f * (1.0 - (v.co.x / nw) ** 2)
    mb.add(bm, shell_col)


SPEC = tt.TetrapodSpec(
    name="Henodus",
    axis=AXIS, power=2.6,
    limbs=[FORE, HIND],
    voxel=0.010, max_tris=8000,
    pivot="centre",
    mouth=(-0.76, -0.66, -0.010, -0.006, 0.004), mouth_min_x=0.0,
    eyes=(-0.655, 0.050, 0.016, (0.70, 0.55, 0.20), 0.062),
    back=(0.32, 0.30, 0.20), flank=(0.48, 0.45, 0.32), belly=(0.80, 0.76, 0.60),
    pattern=("spots", (0.22, 0.20, 0.13), 22.0, 0.5),
    paint_extra=lambda co, n, c, spec: nh.lerp(c, (0.20, 0.17, 0.12), 0.75 * nh.smoothstep(-0.71, -0.74, co.y)),
    post=shell,
)

if __name__ == "__main__":
    tt.run(SPEC)
