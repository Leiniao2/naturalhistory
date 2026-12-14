"""
Procedural Hupehsuchus nanchangensis (Early Triassic hupehsuchian, ~1 m) for map colonies
(Swim style).

A strange early marine reptile from Hubei, China, about 248 million years ago, a close
relative of the ichthyosaurs. Its long, flattened, toothless snout had grooved jaw edges
and a loose, stretchy throat, and it is thought to have gulped and strained small prey
from the water much like a baleen whale. A spindle-shaped body roofed by a double layer
of bony plates along the back, paddle-like limbs and a long swimming tail. Built with
the shared Triassic tetrapod recipe (nh_tri_tetrapod.py) plus crisp dorsal plates and
a pale grooved jaw rim. Painted brown-grey with a pale belly (speculative). Faces -Y,
pivot at the body centre.

Usage:
  blender --background --python tools/blender/hupehsuchus_nanchangensis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Hupehsuchus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_tri_tetrapod as tt  # noqa: E402
import nh_ichthyosaur as ich  # noqa: E402  (foil_shell only)
from mathutils import Vector  # noqa: E402


def sway(y):
    s = max(0.0, (y - 0.25) / 0.75)
    return 0.10 * s * s


# 2026-12-13 model-iterate ("Not boxy", "reads as its kind"): a hupehsuchian, not a dolphin-shaped
# ichthyosaur. BMNHC mount, holotype WGSC 26004 and the Wikipedia restoration: a long, flat,
# toothless snout; a short neck; a DEEP, rounded trunk (depth ~0.18-0.20 of length with the dorsal
# armour; deeper than wide) roofed by a row of plates; a long tapering tail with no fin; short limbs
# ending in broad polydactyl paddles. Sections are true ellipses (power 2, 32 sides), the paddles are
# separate aerofoil shells (ich.foil_shell) added after the fuse so they stay thin.
AXIS = [
    (-1.00, -0.004, 0.024, 0.008),
    (-0.94, -0.002, 0.032, 0.012),
    (-0.84, 0.000, 0.038, 0.018),
    (-0.74, 0.004, 0.044, 0.028),
    (-0.66, 0.006, 0.052, 0.042),
    (-0.58, 0.000, 0.054, 0.050),
    (-0.48, -0.010, 0.080, 0.090),
    (-0.34, -0.020, 0.108, 0.134),
    (-0.18, -0.022, 0.116, 0.148),
    (-0.02, -0.018, 0.104, 0.130),
    (0.14, -0.010, 0.076, 0.092),
    (0.30, 0.000, 0.048, 0.058, sway(0.30)),
    (0.50, 0.000, 0.030, 0.036, sway(0.50)),
    (0.70, -0.002, 0.018, 0.022, sway(0.70)),
    (0.88, -0.002, 0.008, 0.010, sway(0.88)),
    (1.00, -0.002, 0.002, 0.003, sway(1.00)),
]

FORE = tt.Limb(pts=[(0.07, -0.37, -0.08), (0.14, -0.36, -0.13), (0.19, -0.33, -0.17)],
               radii=[0.028, 0.022, 0.018], toes=0, claws=False)
HIND = tt.Limb(pts=[(0.05, 0.08, -0.06), (0.11, 0.12, -0.10), (0.15, 0.16, -0.125)],
               radii=[0.024, 0.019, 0.015], toes=0, claws=False)
# paddle per limb: (length, root chord, max chord, outward-back-down direction)
PADDLES = [(FORE, 0.17, 0.050, 0.115, (0.55, 0.62, -0.55)),
           (HIND, 0.13, 0.042, 0.090, (0.50, 0.70, -0.50))]
FIN_COL = (0.30, 0.28, 0.25)


def paddles(mb, surf, spec):
    """Broad polydactyl paddles: elliptical-fan aerofoils widening past the wrist, rounded tip."""
    for limb, ln, c0, cmax, d in PADDLES:
        for side in (1, -1):
            pts = tt.limb_chain(limb, side)
            span = Vector((d[0] * side, d[1], d[2])).normalized()
            cdir = Vector((0.0, 1.0, 0.0))
            cdir = (cdir - span * cdir.dot(span)).normalized()
            nrm = cdir.cross(span).normalized()
            o = pts[-1] - span * 0.02

            def station(t, o=o, span=span, cdir=cdir):
                c = (c0 + (cmax - c0) * math.sin(math.pi * min(1.0, t * 0.85))) * math.sqrt(max(0.0, 1.0 - t ** 3))
                le = o + span * (t * ln) + cdir * (-c * 0.35 + 0.02 * t * t)
                return le, c, 0.20 * (1.0 - 0.4 * t)
            mb.add(ich.foil_shell(station, cdir, nrm, 16, 9), FIN_COL)


def throat(co, n, c, spec):
    # pale grooved jaw rim and stretchy throat
    if co.y < -0.60:
        c = nh.lerp(c, (0.86, 0.80, 0.68), 0.5 * nh.smoothstep(0.1, -0.6, n.z))
    return c


SPEC = tt.TetrapodSpec(
    name="Hupehsuchus",
    axis=AXIS, power=2.0, sides=32,
    blobs=[((0.0, -0.70, -0.026), (0.040, 0.13, 0.028), 4)],     # gular pouch
    limbs=[FORE, HIND],
    voxel=0.008, max_tris=7000,
    pivot="centre",
    mouth=(-1.0, -0.62, -0.004, 0.006, 0.004), mouth_min_x=0.2,
    eyes=(-0.62, 0.032, 0.014, (0.75, 0.60, 0.25)),
    nostrils=(-0.80, 0.014),
    plates=[dict(xs=(0.0,), y0=-0.52, y1=0.85, step=0.034, size=0.018, wide=1.6, taper=0.6, shrink=0.3,
                 follow=sway, col=(0.20, 0.17, 0.14), keel_col=(0.42, 0.36, 0.28), height=1.6),
            dict(xs=(0.034, -0.034), y0=-0.44, y1=0.25, step=0.040, size=0.014, kind="knob", height=0.6,
                 taper=0.4, col=(0.26, 0.22, 0.17))],
    back=(0.26, 0.24, 0.22), flank=(0.48, 0.45, 0.40), belly=(0.86, 0.84, 0.78),
    pattern=("mottle", (0.32, 0.29, 0.25), 9.0, 0.35),
    paint_extra=throat,
    post=paddles,
)

if __name__ == "__main__":
    tt.run(SPEC, views=((35, 25), (-90, 4), (90, 4), (30, 62), (180, -40)))
