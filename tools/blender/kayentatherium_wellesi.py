"""
Procedural Kayentatherium wellesi (Early Jurassic tritylodontid cynodont, Arizona) for map colonies.

A heavily built, badger-sized plant-eater about 1 m long, one of the last of the non-mammal
cynodonts and a close cousin of mammals: a deep, short-snouted head with a pair of big,
rodent-like gnawing incisors in front and broad grinding cheek teeth, small ears, a stout,
furry barrel of a body on short, strong, semi-sprawling legs with digging claws, and a short
tail. A fossil adult was found with 38 tiny babies. Painted grizzled brown fur with a paler
face stripe and belly (colour unknown). Built with nh_car_tetrapod. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/kayentatherium_wellesi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Kayentatherium.fbx
"""

import math
import sys
from pathlib import Path

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_tetrapod as tp  # noqa: E402
import nh_b2_jurassic_small as sm  # noqa: E402


class BarrelSpine(tp.Spine):
    """The builder's trunk is a straight-sided tube (reads as a box from above); give it a
    barrel shape: narrower at the shoulders, widest at mid-trunk (badger/beaver-like)."""

    def rx(self, s):
        r = super().rx(s)
        u = (s - self.s_neck) / self.sp.trunk_len
        if -0.15 < u < 1.15:
            r *= 1.0 + 0.16 * math.sin(math.pi * min(1.0, max(0.0, u))) ** 1.5 - 0.06 * math.exp(-((u - 0.02) / 0.12) ** 2)
        return r


def semi_erect_legs(sp, spine):
    """tp.legs with the knees/elbows tucked in (semi-erect cynodont stance: hind limbs nearly
    parasagittal, fore limbs a little sprawled) instead of the Carboniferous full sprawl."""
    out = []
    for hind in (False, True):
        s = spine.s_neck + sp.trunk_len * (0.1 if not hind else 0.92)
        root = spine.at(s).copy()
        r = spine.rx(s)
        up_len, lo_len = sp.hind if hind else sp.front
        lr = sp.leg_r * (1.1 if hind else 1.0)
        spread = 0.35 if hind else 0.55
        for sx in (-1, 1):
            phase = sx * (1 if hind else -1) * 0.35
            rt = root + Vector((sx * r * 0.62, 0, -spine.rz(s) * 0.35))
            kn = rt + Vector((sx * up_len * spread, -phase * up_len * 0.6 + (0.03 if hind else -0.0), -up_len * 0.45))
            ft = Vector((kn.x + sx * lo_len * 0.1, kn.y - phase * lo_len * 0.4, lr * 0.5))
            fwd = Vector((sx * (0.3 if hind else 0.25), -1.0, 0)).normalized()
            out.append((rt, kn, ft, fwd, lr, hind))
    return out


SPEC = tp.Spec(
    name="Kayentatherium",
    head_len=0.22, head_w=0.092, head_h=0.075, snout=0.5,   # skull >20 cm on a ~1 m animal, wide zygomatic arches
    neck_len=0.05, neck_r=0.085,
    # stout barrel trunk held clear of the ground on semi-sprawling legs; a moderately long,
    # slightly flattened tail (Wikipedia: flattened, flared caudal vertebrae; semi-aquatic)
    trunk_len=0.5, trunk_r=0.14, trunk_h=0.82, body_z=0.19,
    tail_len=0.3, tail_r=0.068, tail_fin=0.75, tail_curve=0.04,
    leg_r=0.04, front=(0.1, 0.13), hind=(0.11, 0.14), foot=0.055, toes=5,
    back=(0.30, 0.22, 0.14), flank=(0.44, 0.34, 0.22), belly=(0.72, 0.62, 0.46),
    pattern="blotches", pattern_col=(0.22, 0.16, 0.10), pattern_scale=1.2,
    head_col=(0.56, 0.48, 0.36), iris=(0.10, 0.07, 0.05), eye_r=0.014, eye_at=0.45, eye_up=0.45, teeth=0,
    voxel=0.008, max_tris=8000,
    # no external ears (pinnae are a crown-mammal trait; inferred absent)
    extra=[sm.incisors(0.03, 0.007), sm.whiskers(0.05)],
)

if __name__ == "__main__":
    tp.Spine = BarrelSpine   # species-local overrides: only this process uses them
    tp.legs = semi_erect_legs
    tp.run(SPEC)
