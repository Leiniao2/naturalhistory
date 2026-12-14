"""
Procedural Platystrophia ponderosa (Late Ordovician orthide brachiopod, abundant in the
Cincinnatian of Ohio, Indiana and Kentucky; shell up to about 4-5 cm wide) for the map
(Fixed style).

A large, thick, strongly biconvex brachiopod: a straight hinge line a little wider than
the rounded body with short pointed ears, a few coarse, sharp-crested ribs on each flank,
a high median fold on the dorsal valve with a deep matching sulcus in the ventral one,
and a zig-zag commissure where the ribs interlock. Three shells lie on the sea floor.
Grey-buff (colour conjectural). Built with nh_brachiopod.spiriferid (like
mucrospirifer_mucronatus.py), which handles strophic, ribbed, folded shells.

Usage:
  blender --background --python tools/blender/vinlandostrophia_ponderosa.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PlatystrophiaPonderosa.fbx (pivot on the sea floor, z = 0)
"""

import math
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Matrix, Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_brachiopod as br  # noqa: E402

NAME = "PlatystrophiaPonderosa"
MUD = ((0.30, 0.29, 0.26), (0.44, 0.42, 0.37))
SPEC = br.SpiriferSpec(
    outline_exp=3.2, fold_ribs=True,   # subquadrate outline, costae on the fold too (builder opt-ins)
    width=0.95, length=0.76, body_w=0.98, ear_from=1.3, ear_exp=1.6,
    dorsal_h=0.36, ventral_h=0.30, fold_w=0.34, fold_h=0.10, uplift=0.17,
    ribs=7, rib_amp=0.034, growth_lines=8, thick=0.014, n_theta=64, n_r=10,
    beak=0.07, interarea=0.05,
    shell=(0.80, 0.71, 0.56), shell_dark=(0.55, 0.46, 0.35), inside=(0.25, 0.22, 0.18),
)

SHELLS = (
    (0.00, -0.10, 10, 4, 2, 1.0),
    (-0.50, 0.40, 150, 6, 1, 0.82),
    (0.54, 0.36, -40, -3, 1, 0.75),
)




def build():
    return _build()


def _build():
    mb = nh.MeshBuilder()
    def height(x, y):          # flat sea floor at z = 0 (no sediment patch modelled)
        return 0.0
    for i, (x, y, yaw, tilt, gape, k) in enumerate(SHELLS):
        spec = replace(SPEC, width=SPEC.width * k, length=SPEC.length * k, dorsal_h=SPEC.dorsal_h * k,
                       ventral_h=SPEC.ventral_h * k, fold_h=SPEC.fold_h * k, uplift=SPEC.uplift * k,
                       rib_amp=SPEC.rib_amp * k, beak=SPEC.beak * k, interarea=SPEC.interarea * k)
        parts = br.spiriferid(spec, seed=i + 1, gape=math.radians(gape), spiralia=False)
        rot = Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X")
        m = rot @ Matrix.Translation(Vector((0, spec.length * 0.4, 0)))
        zmin = min((m @ v.co).z for bm, _c in parts for v in bm.verts)
        m = Matrix.Translation(Vector((x, y, height(x, y) - zmin - 0.025 * k))) @ m
        br.place(mb, parts, m)
    return br.finish(mb, NAME, roughness=0.65)


if __name__ == "__main__":
    nh.run(build, NAME, ground=MUD[0], background=(0.05, 0.14, 0.18), views=br.VIEWS)
