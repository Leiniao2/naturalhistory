"""
Procedural Icaronycteris index (early Eocene, ~52 Ma, Green River Formation,
Wyoming) in flight, wings spread, for map colonies.

One of the oldest well-preserved bats, about 14 cm long with a 37 cm wingspan.
It already flew and probably echolocated much like living insect-eating bats, but
it kept a claw on its index finger as well as the thumb, had relatively short,
broad wings and a long tail free of the hind legs (no full tail membrane). Moth scales
have been found in its gut. Fur: brown (unknown).
Built with the bat builder in pteropus_vampyrus.py (BatSpec / build_bat: lofted body, arm and
finger bones carrying the membranes, thumb claws) with a Myotis-like face (living vespertilionid
look-alike: short, broad, furred muzzle with puffy lip glands, small eyes close to the ears, tall
oval ears with a pointed tragus), the clawed index finger, and a long tail free of the hind legs
(myotis_extra, also used by palaeochiropteryx_tupaiodon.py). Replaces the old nh_pal_bat +
nh_face_post version (flat slab wings, rat-like snout). Faces -Y, pivot at the body centre (Swarm).

Usage:
  blender --background --python tools/blender/icaronycteris_index.py -- [--render out.png]

Output: Assets/Resources/Models/Species/IcaronycterisIndex.fbx
"""

import dataclasses
import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import pteropus_vampyrus as pv  # noqa: E402


def myotis_extra(tail_len=0.0, tragus=True, tail_y0=0.13):
    """Details beyond build_bat: a pointed tragus in front of each ear opening (vespertilionid
    look), and a long thin tail that runs free behind the legs (tail_len > 0)."""
    def extra(s, mb):
        if tragus:
            for sx in (-1, 1):
                t = dataclasses.replace(
                    s, ear_len=s.ear_len * 0.42, ear_w=s.ear_w * 0.24, ear_round=0.0,
                    ear_at=(s.ear_at[0] + 0.003, s.ear_at[1] - s.ear_w * 0.22, s.ear_at[2] + 0.001),
                    ear_lean=(s.ear_lean[0], s.ear_lean[1] - 0.05, s.ear_lean[2]),
                    ear_col=tuple(min(1.0, c * 1.25) for c in s.ear_col))
                pv.ear(t, mb, sx)
        if tail_len > 0:
            pts, rad = [], []
            n = 8
            for k in range(n + 1):
                u = k / n
                pts.append((0.0, tail_y0 + tail_len * u, -0.004 - 0.020 * u * u))
                rad.append(0.0075 * (1 - u) + 0.0018 * u)
            mb.add(nh.tube(pts, rad, sides=8), s.body)
    return extra


SPEC = pv.BatSpec(
    name="IcaronycterisIndex",
    body=(0.40, 0.31, 0.22), belly=(0.58, 0.49, 0.37), mantle=(0.40, 0.31, 0.22), mantle_amt=0.0,
    head=(0.42, 0.32, 0.23), membrane=(0.24, 0.19, 0.15), bone=(0.20, 0.15, 0.12), nose=(0.30, 0.20, 0.17),
    ear_col=(0.26, 0.20, 0.16), iris=(0.03, 0.02, 0.02),
    # Myotis-like head: a short, broad muzzle with lip glands, the forehead rising gently into a
    # domed cranium; small eyes set back near the ear base; tall oval ears
    head_c=(0.0, -0.148, 0.016), head_r=(0.033, 0.035, 0.031),
    muzzle_len=0.028, muzzle_r=(0.018, 0.0065), muzzle_drop=0.009, lip_pads=0.75, cheeks=0.7,
    eye_r=0.0046, eye_at=(0.019, -0.022, 0.009), eye_out=(0.75, -0.55, 0.32),
    ear_len=0.046, ear_w=0.018, ear_at=(0.022, 0.000, 0.021), ear_lean=(0.55, 0.30, 1.0), ear_round=0.8,
    chest=(0.058, 0.088, 0.054), rump=(0.046, 0.086, 0.042),
    # relatively short, broad wings (span/head-body ~4.6: 37 cm over ~8 cm); plagiopatagium to the ankle
    edges=((0.085, -0.085), (0.28, -0.030), (0.45, -0.135), (0.86, -0.02), (0.70, 0.22), (0.50, 0.31), (0.13, 0.20)),
    tail=0.04, tail_membrane=False, finger_claws=1, leg_scale=1.15,
    extra=myotis_extra(tail_len=0.23),
)

if __name__ == "__main__":
    nh.run(lambda: pv.build_bat(SPEC), SPEC.name, background=(0.10, 0.14, 0.20), views=((0, 70), (35, 25), (180, 40)))
