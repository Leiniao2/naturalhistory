"""
Procedural Devonobius delta for the map: a centipede from the Middle Devonian (Givetian,
about 386 million years ago) of Gilboa, New York - one of the oldest centipedes known
and the only member of its own order, Devonobiomorpha, an epimorphic centipede probably
closest to the living Craterostigmomorpha (Tasmania/New Zealand). It was under about a
centimetre long. Eyeless head (no ocelli, no Tomosvary organ), at least 14 antennal articles,
robust forcipules, and strong heterotergy: long and short tergites alternate (Shear & Bonamo
1988; Wikipedia).

A flattened, eyeless head with many-jointed antennae and a pair of venom claws (forcipules)
folded under the head - the centipede's poison fangs, already present - followed by a
flat trunk of alternating long and short tergites, each segment carrying a pair of legs,
and a last pair of longer, trailing legs. A small predator in the leaf litter of the
first forests.

Built with nh_dev_arthro pieces. Colours are unknown: amber-orange tergites with darker
margins, paler legs.

Usage:
  blender --background --python tools/blender/devonobius_delta.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Devonobius.fbx (Ground: pivot on the ground,
facing -Y).
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mathutils import Vector  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_dev_arthro as ar  # noqa: E402

NAME = "Devonobius"

BODY = (0.62, 0.36, 0.12)
DARK = (0.22, 0.11, 0.04)
RIM = (0.36, 0.18, 0.07)
LEG = (0.78, 0.60, 0.36)
FANG = (0.18, 0.08, 0.04)

BASE = 0.045
SEGS = 15


def tergite(mb, centre, hw, hl, h, color, p=3.2, segs=20, rings=8):
    """Rounded-rectangle (superellipse) plate, domed above and flatter below: a centipede
    tergite seen from above has nearly straight sides and rounded corners."""
    def deform(v):
        rh = math.hypot(v.x, v.y)
        if rh < 1e-6:
            m = 1.0
        else:
            m = rh / (abs(v.x) ** p + abs(v.y) ** p) ** (1.0 / p)
        return m * (0.55 if v.z < 0 else 1.0)
    mb.add(nh.uv_ellipsoid(centre, (hw, hl, h), segs, rings, deform=deform), color)


def build():
    mb = nh.MeshBuilder()
    L = 1.4
    # heterotergy (Shear & Bonamo 1988; Wikipedia): long and short tergites alternate
    lens = [1.28 if i % 2 == 0 else 0.72 for i in range(SEGS)]
    unit = (L - 0.20) / sum(lens)
    y_head = -L / 2 + 0.07
    # head capsule: broad, flat, a little wider than the trunk, no eyes
    head = Vector((0, y_head, BASE + 0.024))
    tergite(mb, head, 0.078, 0.066, 0.024, ar.glossy(nh.lerp(BODY, DARK, 0.25)), p=2.6)
    # forcipular segment (maxilliped coxosternite) just behind/under the head
    fseg = Vector((0, y_head + 0.075, BASE + 0.016))
    tergite(mb, fseg, 0.072, 0.022, 0.016, ar.glossy(nh.lerp(BODY, DARK, 0.35)))
    for s in (-1, 1):
        # antennae: 14+ articles, moderately long, curving out and forward
        pts = [head + Vector((s * (0.028 + 0.022 * k), -0.055 - 0.038 * k, 0.010 + 0.010 * k - 0.0018 * k * k))
               for k in range(9)]
        ar.jointed(mb, pts, [0.010 - 0.0009 * k for k in range(9)], ar.glossy(LEG), None, sides=5)
        # robust forcipules: out from under the head, then hooking in toward the midline in front
        f = Vector((s * 0.050, y_head + 0.045, BASE + 0.006))
        mb.add(nh.tube([f, f + Vector((s * 0.030, -0.060, 0.002)), f + Vector((s * 0.012, -0.115, 0.004)),
                        f + Vector((-s * 0.030, -0.140, 0.004))], [0.020, 0.017, 0.010, 0.0], sides=7), FANG)
    # a continuous soft trunk under the tergites (pleural membrane)
    y_first = y_head + 0.10
    y_last = y_first + unit * sum(lens)
    mb.add(nh.tube([Vector((0, y_first - 0.01, BASE + 0.012)), Vector((0, (y_first + y_last) / 2, BASE + 0.012)),
                    Vector((0, y_last - 0.01, BASE + 0.012))], [0.060, 0.062, 0.040], sides=14, scale_xy=(1.0, 0.32)),
           ar.glossy(nh.lerp(BODY, LEG, 0.5)))
    y = y_first
    for i in range(SEGS):
        seg_l = lens[i] * unit
        yc = y + seg_l / 2
        long_seg = i % 2 == 0
        taper = 1.0 if i < SEGS - 3 else 1.0 - 0.12 * (i - SEGS + 3)
        w = (0.072 if long_seg else 0.066) * taper

        def col(co, n, yc=yc, hl=seg_l / 2):
            c = ar.glossy(BODY)(co, n)
            c = nh.lerp(c, RIM, 0.75 * nh.smoothstep(0.6, 0.98, abs(co.y - yc) / hl))
            return nh.lerp(c, DARK, 0.5 * nh.smoothstep(0.004, 0.0, abs(co.x)) * (n.z > 0.8))
        tergite(mb, Vector((0, yc, BASE + 0.020)), w, seg_l * 0.56, 0.020, col)
        last = i == SEGS - 1
        for s in (-1, 1):
            if last:
                ar.jointed(mb, [Vector((s * 0.05, yc, BASE + 0.01)), Vector((s * 0.10, yc + 0.08, BASE + 0.03)),
                                Vector((s * 0.17, yc + 0.28, 0.01))], [0.012, 0.010, 0.004], ar.glossy(LEG), None, 5)
            else:
                swing = 0.03 * math.sin(i * 1.3 + (0 if s > 0 else math.pi))
                ar.leg(mb, s, (0.055, yc, BASE + 0.01), 0.07 + swing, 0.25, BASE + 0.065, 0.010, ar.glossy(LEG))
        y += seg_l
    return ar.finish_ground(mb, NAME, BASE + 0.01)


if __name__ == "__main__":
    nh.run(build, NAME, **ar.GROUND_VIEWS)
