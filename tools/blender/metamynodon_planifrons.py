"""
Procedural Metamynodon planifrons (late Eocene - early Oligocene of North America) for map
colonies.

A large, hornless amynodontid rhinocerotoid (~4 m long), long thought hippo-like and amphibious
(it is common in river-channel sandstones). The mounted skeletons (AMNH; Osborn 1898 skeletal)
show a heavy barrel body on moderately long, stout legs (belly ~0.35-0.4 of the shoulder height),
a level back, and a big, short, deep skull with a flat forehead ("planifrons"), very wide cheek
arches, the orbits fairly high and well forward, a short snout (a mobile upper lip or short
proboscis has been suggested) and large canines hidden by the lips in modern restorations; small
rounded ears, no horn, a short tail. Hairless grey skin (inferred, as in living rhinos).

Built with build_rhino() from ceratotherium_simum.py (nh_rhino body + sculpted face).
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/metamynodon_planifrons.py -- [--render out.png] [--quality]

Output: Assets/Resources/Models/Species/MetamynodonPlanifrons.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as _nh  # noqa: E402
import nh_rhino as r  # noqa: E402
from ceratotherium_simum import build_rhino  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (...Rest.fbx), opt-in: default behaviour unchanged

RHINO = r.Rhino(
    name="MetamynodonPlanifronsRest" if REST else "MetamynodonPlanifrons",
    rest=REST,
    # (y, belly z, back z, half-width): a deep, wide barrel, the back level, the withers a touch high
    body=[(y * 0.88, zb, zt, w) for y, zb, zt, w in (
        (0.92, 0.66, 0.76, 0.06), (0.86, 0.48, 0.96, 0.27), (0.70, 0.39, 1.03, 0.37),
        (0.40, 0.34, 1.02, 0.44), (0.05, 0.33, 1.03, 0.45), (-0.25, 0.355, 1.05, 0.43),
        (-0.45, 0.40, 1.07, 0.38), (-0.62, 0.46, 1.04, 0.33), (-0.78, 0.51, 0.97, 0.29),
        (-0.90, 0.53, 0.91, 0.26), (-0.98, 0.53, 0.87, 0.24))],
    low_full=0.42,
    head0=(0, -0.85, 0.88), head_pitch=22, head_len=0.48,
    # a big, short, deep head with a flat forehead and a blunt snout
    head=[(-0.05, 0.17, 0.17, 0.15), (0.05, 0.19, 0.20, 0.19), (0.25, 0.195, 0.165, 0.225), (0.45, 0.165, 0.14, 0.185),
          (0.65, 0.14, 0.13, 0.15), (0.82, 0.135, 0.125, 0.13), (0.95, 0.13, 0.095, 0.10), (1.0, 0.11, 0.06, 0.065)],
    lip="square", ears=(0.085, 0.05, 0.04), eye_t=0.42, eye_u=0.05, eye_r=0.016,
    leg_y=(-0.42, 0.53), leg_x=0.26, leg_r=(0.15, 0.10, 0.11), stride=0.07,
    horns=[],
    folds=[dict(a=(-0.27, 0.38), b=(-0.33, 1.02), w=0.05, depth=0.006, lip=0.4),
           dict(a=(0.35, 0.38), b=(0.42, 0.95), w=0.05, depth=0.006, lip=0.4)],
    tail_len=0.24,
    coat=(0.45, 0.43, 0.41), dark=(0.30, 0.29, 0.27), pale=(0.60, 0.58, 0.55), countershade=0.5,
    muzzle=(0.42, 0.39, 0.37), fold_dark=0.25,
    voxel=0.009, max_tris=24000,
)

FACE = dict(
    BODY_TRIS=8000, HEAD_TRIS=4200, K=1.0,
    EYE=dict(t=0.42, u=0.06, r=0.018),      # orbits fairly high on the head
    NOSTRIL=dict(t=0.94, u=0.03),
    MOUTH_U=-0.04,
    HORN_RIMS=(),
    # very wide cheek arches behind the eyes
    HEAD_W=[(-0.05, 0.14, 0.16), (0.05, 0.165, 0.19), (0.22, 0.18, 0.235), (0.40, 0.165, 0.21),
            (0.55, 0.14, 0.17), (0.68, 0.125, 0.15), (0.80, 0.12, 0.14), (0.90, 0.122, 0.14),
            (0.96, 0.12, 0.135), (1.0, 0.105, 0.12)],
    square=4.0,
    ear_shape=(0.8, 0.9),
)


def build():
    return build_rhino(RHINO, FACE)


if __name__ == "__main__":
    _nh.run(build, RHINO.name, ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (0, 10)))
