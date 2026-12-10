"""
Procedural Lingula anatina (living lingulid brachiopod, Indo-Pacific tidal flats) for the map,
Fixed style.

A "living fossil" lamp shell: an elongate, tongue-shaped, flattened shell about 4-5 cm long,
of two thin, near-equal organophosphatic valves - glossy olive-green to greenish brown,
banded with growth lines around the posterior beak, paler at the margin, the front edge
squarely truncated - and a long, thick, translucent pale fleshy pedicle. It lives upright
in a vertical burrow in intertidal sand and mud with only the front margin at the surface,
where the setae along the margin are gathered into three funnels, the setal
"pseudosiphons" (inhalant at the sides, exhalant in the middle). Only the animals are
modelled (no sediment or burrows): three individuals standing upright on their pedicles,
the shells at different heights and leans, each pedicle running down to its end on the
floor. Shared lingulid code lives in nh_brachiopod.py.

Usage:
  blender --background --python tools/blender/lingula_anatina.py -- [--render out.png]

Output: Assets/Resources/Models/Species/LingulaAnatina.fbx

Faces -Y; pivot on the floor at the pedicle ends (z = 0).
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_brachiopod as br  # noqa: E402

NAME = "LingulaAnatina"
SPEC = br.LingulidSpec(
    length=0.52, width=0.21, thick=0.026, widest=0.68, post_exp=1.7, ant_exp=3.2, fullness=3.0,
    growth_lines=6, n_len=30, n_around=26,
    shell=(0.32, 0.30, 0.15), shell_light=(0.47, 0.43, 0.25), margin=(0.70, 0.64, 0.44),
    commissure=(0.10, 0.10, 0.05),
    setae="siphons", setae_count=30, setae_len=0.10, setae_r=0.0035, setae_col=(0.46, 0.40, 0.26),
    pedicle_r=0.038, pedicle_col=(0.88, 0.79, 0.68), pedicle_col2=(0.80, 0.70, 0.60), pedicle_bands=9,
)

# (x, y) of the pedicle end on the floor, beak height above it, lean azimuth/angle (deg),
# facing azimuth (deg)
INDIVIDUALS = (
    ((-0.24, 0.10), 0.30, 0, 4, 10),
    ((0.04, -0.06), 0.40, 210, 10, -10),
    ((0.24, 0.16), 0.50, 40, 26, 25),
)


def build():
    rng = random.Random(9)
    mb = nh.MeshBuilder()
    for i, ((x, y), hb, laz, lean, faz) in enumerate(INDIVIDUALS):
        foot = Vector((x, y, 0.0))
        la, le = math.radians(laz), math.radians(lean)
        axis = Vector((math.cos(la) * math.sin(le), math.sin(la) * math.sin(le), math.cos(le)))
        beak = foot + axis * (hb / axis.z)
        fa = math.radians(faz)
        face = Vector((math.sin(fa), -math.cos(fa), 0.0))
        # the pedicle runs from the beak down to its end on the floor
        br.place_lingulid(mb, SPEC, rng, beak, axis, face, foot, seed=i + 1,
                          pedicle_slack=0.3, wiggle=0.004, holdfast=False)
    return br.finish(mb, NAME, roughness=0.35, floor=0.0)


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.50, 0.46, 0.37), background=(0.05, 0.14, 0.18), views=br.VIEWS)
