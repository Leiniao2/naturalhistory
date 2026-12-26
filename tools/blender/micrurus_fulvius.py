"""
Procedural eastern coral snake (Micrurus fulvius) for map colonies.

A slender, smooth, glossy elapid of the south-eastern USA, usually 50-80 cm long, with a small,
blunt head no wider than the neck and a short tail. Its warning rings run all the way round the
body in the order "red touches yellow": broad black, narrow yellow, broad red, narrow yellow,
black again, a dozen or so times down the body, the red rings peppered with black tips to the
scales. The snout is black to just behind the eyes, then a broad yellow band crosses the back of
the head before the first black ring; the short tail has only black and yellow rings (no red)
and a black tip. Small black eyes with round pupils, dark forked tongue.
Built with nh_co_land_snake. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/micrurus_fulvius.py -- [--render out.png]

Output: Assets/Resources/Models/Species/MicrurusFulvius.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_co_land_snake as sn  # noqa: E402
from mathutils import noise  # noqa: E402

BLACK = (0.035, 0.035, 0.04)
YELLOW = (0.98, 0.80, 0.10)
RED = (0.86, 0.12, 0.05)
RED_DARK = (0.30, 0.05, 0.03)    # the black scale tips peppering the red rings

SPEC = sn.Spec(
    name="MicrurusFulvius",
    # photos: slender, mid-body diameter ~2.5% of the length; small blunt head barely wider than the neck
    length=2.2, girth=0.028, neck=0.88, neck_at=0.06, tail=0.11, tail_tip=0.25,
    head_len=0.068, head_w=0.026, head_h=0.019, snout=0.8, flat=0.9,
    eye_r=0.0052, eye_at=0.33, eye_col=(0.02, 0.02, 0.02), tongue_col=(0.10, 0.06, 0.07),
    voxel=0.0078, sides=16,
)

H = SPEC.head_len / SPEC.length        # head end (fraction of the length)
TAIL0 = 1.0 - SPEC.tail                 # vent
RINGS = 12                              # black rings on the body (neck ring included)
# one period of the body pattern, from the front of a black ring: black, yellow, red, yellow
W_BLACK, W_YEL, W_RED = 0.40, 0.09, 0.42


def paint(co, n, u):
    if u < H * 0.55:                    # black snout to just behind the eyes
        return BLACK
    if u < H * 1.15:                    # broad yellow band across the back of the head
        return YELLOW
    if u > TAIL0:                       # tail: black and yellow rings only, black tip
        t = (u - TAIL0) / (1.0 - TAIL0)
        f = (t * 3.2) % 1.0
        return YELLOW if (0.0 < f < 0.22 and t < 0.85) else BLACK
    t = (u - H * 1.15) / (TAIL0 - H * 1.15) * RINGS
    t += 0.06 * noise.noise(co * 25.0)  # slightly uneven ring edges
    f = t % 1.0
    tot = W_BLACK + 2 * W_YEL + W_RED
    f *= tot
    if f < W_BLACK:
        return BLACK
    if f < W_BLACK + W_YEL:
        return YELLOW
    if f < W_BLACK + W_YEL + W_RED:
        # red, peppered with black scale tips (mostly on the back)
        if noise.noise(co * 150.0) > 0.42 and n.z > -0.2:
            return RED_DARK
        return RED
    return YELLOW


if __name__ == "__main__":
    sn.main(SPEC, paint, ground=(0.42, 0.40, 0.33), contrast=0.2, passes=1, roughness=0.3)
