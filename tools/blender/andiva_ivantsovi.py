"""
Procedural Andiva ivantsovi (Ediacaran proarticulate, White Sea, Russia, ~555 Ma) for map
colonies (Swim style). A flat oval body, longer than wide, with a broad smooth shield-like
zone at the front (a few much-enlarged first isomers sweeping round the front margin),
then rows of narrow transverse isomers that alternate (half offset) either side of a midline
groove and fan round the rounded rear. Built with nh_dickinsonid.py. Warm grey-tan with
paler crests and a paler front shield.

Usage:
  blender --background --python tools/blender/andiva_ivantsovi.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Andiva.fbx
Pivot at the body centre, faces -Y (front).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_dickinsonid as dk  # noqa: E402

SPEC = dk.Spec(
    name="Andiva",
    half_length=0.8,
    half_width=0.46,         # L:W 1.75 (6-10 x 4-5.5 cm, Fedonkin 2002; Ivantsov sketch)
    width_skew=0.0,
    front_round=2.4,
    back_round=2.2,
    widest=-0.40,            # widest well in front: spoon/tongue outline, narrower rear
    isomers=46,              # many fine isomers (fossil and sketch show fine ribbing)
    rows_per=3,
    cols=11,
    grow=0.35,
    head=0,                  # the smooth front crescent is added by AndivaBody below
    head_scale=4.0,
    mid_front=0.80,
    mid_back=0.90,
    fan=1.1,
    sweep=0.06,
    bow=-0.09,                # isomers arch forward (convex to the front), as in the sketch
    height=0.07,
    thickness=0.03,
    relief=0.30,
    groove=0.45,
    groove_fade_front=0.7,
    seed=23,
    crest=(0.82, 0.74, 0.60),
    body=(0.64, 0.56, 0.44),
    furrow=(0.34, 0.28, 0.20),
    midline=(0.28, 0.22, 0.15),
    front_tint=None,          # only the smooth crescent is pale (BAND_TINT)
    back_tint=(0.56, 0.48, 0.36),
)


BAND_W = 0.125      # width of the smooth anterior crescent at the front tip (~6.5% of length)
BAND_END = -0.30    # the crescent tapers out along the sides at this y (fraction of half_length)
BAND_EDGE = (0.42, 0.36, 0.28)
BAND_TINT = (0.88, 0.82, 0.70)


class AndivaBody(dk.Dickinsoniid):
    """Andiva's front is a narrow smooth crescent of uniform width following the anterior margin
    (Fedonkin 2002; Ivantsov's sketch), not a wedge of enlarged isomers: the isomer relief and
    the midline groove are smoothed out within BAND_W of the front margin."""

    def _front_poly(self):
        if not hasattr(self, "_poly"):
            pts = []
            for side in (-1, 1):
                for k in range(121):
                    pts.append(self.outline_at(side, 0.5 * k / 120))
            self._poly = pts
        return self._poly

    def band(self, side, t, u):
        hl = self.s.half_length
        p, _, _ = self.point(side, t, u)
        best, near = 1e9, None
        for q in self._front_poly():
            d = (p.x - q.x) ** 2 + (p.y - q.y) ** 2
            if d < best:
                best, near = d, q
        d = best ** 0.5
        w = BAND_W * nh.smoothstep(BAND_END * hl, -0.72 * hl, near.y)
        if w <= 1e-4:
            return 0.0, 0.0
        inside = 1.0 - nh.smoothstep(w * 0.80, w, d)
        edge = math.exp(-((d - w * 0.92) / (w * 0.09)) ** 2) * (w / BAND_W)
        return inside, edge

    def height(self, side, t, u, e, length, phase):
        h = super().height(side, t, u, e, length, phase)
        b, _ = self.band(side, t, u)
        if b > 0:
            hs = super().height(side, t, max(u, 0.18), e, length, 0.5) * 0.92
            h = h + (hs - h) * b
        return h

    def color(self, side, t, u, e, phase, isomer, co):
        c = super().color(side, t, u, e, phase, isomer, co)
        b, edge = self.band(side, t, u)
        c = nh.lerp(c, BAND_TINT, b * 0.85)
        return nh.lerp(c, BAND_EDGE, min(1.0, edge) * 0.6)


def build():
    return AndivaBody(SPEC).build()


if __name__ == "__main__":
    nh.run(build, "Andiva", background=(0.05, 0.14, 0.18), views=((0, 89), (30, 35), (-90, 10)))
