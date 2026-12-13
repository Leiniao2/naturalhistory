"""
Procedural Phlegethontia longissima (Late Carboniferous of Mazon Creek, Illinois, a legless,
snake-like aistopod lepospondyl about 70 cm long) for map colonies (Ground style, slithering):
a small, pointed, lightly built head and an extremely long, thin, limbless body tapering to a
fine tail; dark brown above with pale crossbands and a cream belly. Pivot on the ground.
Built with nh_car_tetrapod, bent into an S-wave by nh_car_serpent. Faces -Y.

Usage:
  blender --background --python tools/blender/phlegethontia_longissima.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Phlegethontia.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402
import nh_car_serpent as sn  # noqa: E402

SPEC = tp.Spec(
    name="Phlegethontia",
    head_len=0.066, head_w=0.0195, head_h=0.0105, snout=0.28,   # lanceolate skull, wider than the neck
    neck_len=0.025, neck_r=0.0115,
    trunk_len=1.05, trunk_r=0.014, trunk_h=0.95,
    tail_len=0.35, tail_r=0.011, tail_curve=0.25,
    leg_r=0.002, front=(0.004, 0.004), hind=(0.004, 0.004), foot=0.0, toes=0, body_z=0.0145,
    # olive-brown with dark transverse bars (a Mazon Creek specimen shows dark bars and spots)
    back=(0.34, 0.27, 0.16), flank=(0.46, 0.37, 0.24), belly=(0.80, 0.72, 0.54),
    pattern="bands", pattern_col=(0.13, 0.10, 0.06), pattern_scale=0.9,
    head_col=(0.28, 0.20, 0.12), iris=(0.80, 0.60, 0.15), eye_r=0.0048, eye_at=0.55, eye_up=0.40, teeth=0,
    voxel=0.0035, max_tris=6000,
)

if __name__ == "__main__":
    tp.legs = lambda sp, spine: []   # aistopods have no trace of limbs (no leg stubs, no toes)
    sn.run(SPEC, amp=0.07, wavelength=0.5)
