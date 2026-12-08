"""
Procedural Canadia spinosa (a Cambrian bristle worm from the Burgess Shale, about 3 cm long)
for map colonies (Swim).

A slim worm of about twenty segments whose back is hidden under rows of broad, flattened,
golden bristles (paleae) that arch up from the upper lobe of each parapodium and overlap
over the midline like a thatch; the lower lobes carry long, fine bristles fanning out to the
sides. A small head with a pair of slender tentacles. The paleae of Burgess Shale worms
had a diffraction-grating surface, so they are coloured iridescent gold-green.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/canadia_spinosa.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CanadiaSpinosa.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_annelids_worm as aw  # noqa: E402
from mathutils import Vector  # noqa: E402

NAME = "CanadiaSpinosa"
BODY = (0.62, 0.36, 0.30)
BELLY = (0.82, 0.62, 0.52)
PARA = (0.70, 0.44, 0.34)
PALEA_A = (0.86, 0.68, 0.24)
PALEA_B = (0.52, 0.72, 0.40)
CHAETA = (0.94, 0.86, 0.62)
TENT = (0.84, 0.56, 0.44)
SEG = 20


def build():
    mb = nh.MeshBuilder()
    ctrl = [(0, -0.55, 0), (0.04, -0.3, 0), (-0.04, 0.0, 0), (0.04, 0.3, 0), (0.0, 0.58, 0)]
    body = aw.worm_body(mb, ctrl, lambda t: 0.05 * (1 - 0.6 * t ** 2.2) * (0.75 + 0.25 * min(1, t * 8)),
                        SEG, lambda t, s, up: nh.lerp(BELLY, BODY, nh.smoothstep(-0.5, 0.2, up)),
                        flat=(1.0, 0.7))
    # neuropodia with long fine lateral bristles
    aw.parapodia(mb, body, PARA, CHAETA, t0=0.04, t1=0.99, length=0.9, chaetae=5, chaeta_len=2.4,
                 biramous=False, spread=60, droop=0.15, chaeta_r=0.08)
    # notopodial paleae: broad blades arching up and over the back, overlapping
    for s in range(SEG):
        t = body.seg_t(s)
        p, (fwd, side, up), r = body.at(t)
        for sg in (-1, 1):
            sd = side * sg
            root = p + sd * r * 0.8 + up * r * 0.4
            for k in range(5):
                a = -0.35 + 0.17 * k
                d = (fwd * (1.0 + a) + up * (0.55 - 0.08 * k) - sd * (0.25 + 0.12 * k)).normalized()
                tip = root + d * r * 2.8 + up * r * 0.2
                col = nh.lerp(PALEA_A, PALEA_B, 0.5 * (k / 4) * ((s % 3) / 2))
                mb.add(aw.blade(root, tip, r * 0.5, thick=0.25), col, smooth=False)
    # head: small prostomium, two tentacles
    hp, (fwd, side, up), hr = body.at(0.0)
    mb.add(nh.uv_ellipsoid(hp - fwd * 0.02, (0.035, 0.04, 0.026), segments=10, rings=6), BODY)
    for sg in (-1, 1):
        b = hp - fwd * 0.04 + side * sg * 0.015 + up * 0.01
        mb.add(nh.tube([b, b + Vector((sg * 0.04, -0.08, 0.02)), b + Vector((sg * 0.09, -0.15, 0.01))],
                       [0.008, 0.006, 0.0], sides=5), TENT)
        mb.add(nh.uv_ellipsoid(hp - fwd * 0.045 + side * sg * 0.013 + up * 0.018, (0.006,) * 3, 6, 4),
               (0.05, 0.03, 0.03))
    return aw.centre(mb.to_object(NAME, roughness=0.35))


if __name__ == "__main__":
    aw.export(build, NAME)
