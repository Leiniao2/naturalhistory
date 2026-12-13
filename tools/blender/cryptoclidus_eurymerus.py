"""
Procedural Cryptoclidus eurymerus (Middle Jurassic Oxford Clay plesiosaur, England) for map colonies.

A long-necked plesiosaur about 4 m long: a small, flat head on a neck as long as the body,
jaws lined with many long, thin, interlocking teeth that formed a trap for small fish and
squid, a broad, flattened body with four long, pointed flippers (the hind pair slightly
larger), and a short tail. Dark slate-blue back fading to a pale belly, with faint
spots. Built with nh_jur_marine. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/cryptoclidus_eurymerus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Cryptoclidus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_jur_kit as kit  # noqa: E402
import nh_jur_marine as mr  # noqa: E402
import nh_ichthyosaur as ich  # noqa: E402  (foil_shell: lofted aerofoil wing)
import math  # noqa: E402
from mathutils import Vector  # noqa: E402


def foil_flipper(root, length, chord, sweep, droop, sx, thick):
    """Species-local replacement for nh_jur_marine.flipper: a long, swept, wing-like plesiosaur
    flipper (Cryptoclidus limbs are long hydrofoils, ~0.25-0.3 of body length): a nearly straight
    leading edge, a convex trailing edge swelling behind the root, narrowing to a rounded tip
    that curves back; aerofoil section (round, thick leading edge, thin trailing edge)."""
    sw, dr = math.radians(sweep), math.radians(droop)
    span = Vector((sx * math.cos(sw) * math.cos(dr), math.sin(sw), -math.sin(dr))).normalized()
    cdir = Vector((0.0, 1.0, 0.0))
    cdir = (cdir - span * cdir.dot(span)).normalized()
    nrm = cdir.cross(span).normalized()
    if nrm.z < 0:
        nrm = -nrm
    origin = Vector((sx * root[0], root[1], root[2]))

    def station(t):
        c = chord * (1.0 + 0.28 * math.sin(math.pi * min(1.0, t * 1.4))) * max(0.0, 1.0 - t ** 2.4) ** 0.55
        le = origin + span * (t * length) + cdir * (0.16 * length * t ** 2.2 - c * 0.12)
        return le, max(c, 0.004), 0.20 * (1.0 - 0.45 * t)
    return ich.foil_shell(station, cdir, nrm, 28, 12, root_inset=span * (-0.03))


mr.flipper = foil_flipper  # this script only: build() calls mr.flipper for each flipper

PAINT = kit.paint(back=(0.20, 0.25, 0.30), flank=(0.36, 0.42, 0.46), belly=(0.82, 0.82, 0.78),
                  spots=(0.12, 0.15, 0.18), spot_scale=14.0, spot_amt=0.4)

SPEC = mr.Spec(
    name="Cryptoclidus",
    # teardrop trunk (rounded in top view), neck thick at the base and tapering, tail ~0.2 of length
    rows=[(0, 0.82, 0.0, 0, 0), (0, 0.68, 0.0, 0.03, 0.025), (0, 0.5, 0.0, 0.085, 0.065), (0, 0.3, 0.0, 0.16, 0.105),
          (0, 0.05, 0.0, 0.2, 0.13), (0, -0.2, 0.0, 0.185, 0.12), (0, -0.4, 0.01, 0.115, 0.09),
          (0, -0.62, 0.03, 0.07, 0.062), (0, -0.88, 0.05, 0.05, 0.048), (0, -1.12, 0.06, 0.04, 0.038),
          (0, -1.2, 0.06, 0.045, 0.035), (0, -1.27, 0.055, 0.035, 0.025), (0, -1.33, 0.05, 0.02, 0.015), (0, -1.36, 0.048, 0, 0)],
    paint=PAINT,
    # long narrow hydrofoils (aspect ~4), hind pair slightly larger (Brown 1981; skeletal)
    flippers=[((0.16, -0.18, -0.04), 0.5, 0.115, 30, 8), ((0.15, 0.27, -0.04), 0.54, 0.12, 36, 8)],
    flipper_thick=0.014,
    teeth=[(-1.24, -1.34, 8, 0.024, 0.045, None, 0.016)],
    eye=(0.03, -1.21, 0.075), eye_r=0.011,
    jaw_line=(-1.18, -1.35, 0.045, 0.036),
    voxel=0.012,
)

if __name__ == "__main__":
    nh.run(lambda: mr.build(SPEC), "Cryptoclidus", **mr.PREVIEW)
