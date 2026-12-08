"""
Procedural Mediterranean planarian (Schmidtea mediterranea) for map colonies (Swim style).

The freshwater planarian of regeneration research, about 1 cm long: a soft, flat, gliding worm
with a triangular, arrow-shaped head carrying a pointed auricle on each side and two eye cups set
in pale unpigmented patches (the 'cross-eyed' look), a body of even width with a rounded margin
and a pointed tail. Brown, finely speckled back, a paler pharynx area in mid-body, pale grey sole.
Built with nh_b3_flatworms_flat.py.

Usage:
  blender --background --python tools/blender/schmidtea_mediterranea.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SchmidteaPlanarian.fbx
Pivot at the body centre, faces -Y, back up (+Z).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_b3_flatworms_flat as fw  # noqa: E402

BROWN = (0.30, 0.17, 0.08)
DARK = (0.16, 0.08, 0.04)
PALE = (0.55, 0.40, 0.26)
SOLE = (0.62, 0.55, 0.48)
WHITE = (0.92, 0.88, 0.80)


def paint(t, xr, top):
    if not top:
        return SOLE
    c = BROWN
    # fine speckles
    sp = noise.noise(Vector((t * 60, xr * 9, 3.0)))
    if sp > 0.35:
        c = DARK
    # paler pharynx shadow along the midline in mid-body
    ph = fw.band(xr, 0.0, 0.16, 0.08) * fw.band(t, 0.52, 0.13, 0.06)
    c = nh.lerp(c, PALE, ph * 0.6)
    # paler margin
    c = nh.lerp(c, PALE, nh.smoothstep(0.82, 1.0, abs(xr)) * 0.6)
    return c


SPEC = fw.Spec(
    half_width=0.22,
    profile=[(0.0, 0.03), (0.04, 0.42), (0.085, 0.80), (0.10, 0.98), (0.115, 0.66), (0.16, 0.58),
             (0.26, 0.86), (0.45, 1.0), (0.70, 0.95), (0.88, 0.62), (1.0, 0.04)],
    top=0.28, belly=0.08, thick_profile=[(0.0, 0.5), (0.15, 0.8), (0.3, 1.0)], dome=2.4, mottle=0.08, paint=paint,
)


def build():
    f = fw.Flat(SPEC)
    mb = nh.MeshBuilder()
    mb.add(f.body(), None)
    for sd in (-1, 1):
        fw.add_all(mb, f.eye_spot(0.085, sd * 0.22, 0.017, white=WHITE, white_r=2.0))
    return mb.to_object("SchmidteaPlanarian")


if __name__ == "__main__":
    nh.run(build, "SchmidteaPlanarian", background=(0.10, 0.13, 0.12),
           views=((35, 35), (0, 90), (-90, 8)))
