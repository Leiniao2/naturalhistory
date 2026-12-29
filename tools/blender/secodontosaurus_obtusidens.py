"""
Procedural Secodontosaurus obtusidens (Early Permian sphenacodontid, ~2-2.5 m) for map colonies.

The "fox-faced" sail-back of the Texas red beds, a close relative of Dimetrodon: a tall sail of
skin on long neural spines from the neck to the hips (about 1.6 times the trunk depth), a short
neck, a robust body on short sprawling legs and a long tail - but a long, low, very narrow skull
(MCZ 1124, ~27 cm) whose snout tapers to a slim tip, with slender jaws and many small, similar
blade-like teeth instead of Dimetrodon's big fangs; the orbits sit high and far back.
Greyish-tan body with darker cross-bands; the sail reddish-orange with dark spines and a pale rim.

Built on dimetrodon_grandis.py, like sphenacodon_ferox.py: its tables and a few functions are
replaced only inside this process, so the Dimetrodon models don't change. Faces -Y, pivot on the
ground.

Usage:
  blender --background --python tools/blender/secodontosaurus_obtusidens.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Secodontosaurus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import dimetrodon_grandis as base  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402

base.NAME = NAME = "Secodontosaurus"
base.BACK = (0.40, 0.34, 0.26)       # greyish tan
base.FLANK = (0.56, 0.49, 0.38)
base.BELLY = (0.82, 0.76, 0.62)
base.BAND = (0.23, 0.18, 0.13)
base.LEG = (0.46, 0.40, 0.31)
base.SAIL = (0.72, 0.36, 0.17)       # reddish-orange membrane
base.SAIL_LOW = (0.40, 0.30, 0.22)
base.SAIL_TOP = (0.90, 0.78, 0.55)   # pale rim
base.SPINE = (0.28, 0.19, 0.13)
row_at = base.row_at

# a slimmer, slightly smaller-bodied animal than D. grandis
base.TORSO = [(c, a * 0.90, b * 0.94) for c, a, b in base.TORSO]


def _relax_tail(torso, y0, sag, power, sweep):
    """Relaxed tail: bend the tail sections (y > y0) along a curve instead of a straight slope.
    power > 1 -> free-hanging droop steepening toward the tip (sag lowers the tip further);
    power < 1 -> falls off the rump then levels out along the ground; sweep: extra sideways swing."""
    tail = [s for s in torso if s[0][1] > y0]
    if not tail:
        return torso
    base_z = max((s for s in torso if s[0][1] <= y0), key=lambda s: s[0][1])[0][2]
    y1, zt = tail[-1][0][1], tail[-1][0][2]
    out = []
    for c, a, b in torso:
        if c[1] > y0:
            u = (c[1] - y0) / (y1 - y0)
            dz = (zt - sag - base_z) * u ** power - (zt - base_z) * u
            c = (c[0] + sweep * u * u, c[1], c[2] + dz)
        out.append((c, a, b))
    return out


# relaxed tail: falls off the hips, the distal half trailing along the ground, swung aside
base.TORSO = _relax_tail(base.TORSO, 0.34, 0.0, 0.6, 0.10)

# skull (y, top z, tooth-margin z, half width): ~0.42 long, low (upper skull depth ~0.4 of its
# length at the back, only ~0.12 at mid-snout) and very narrow, the snout tapering evenly to a
# slim tip; no notch or big fangs (Wikipedia / MCZ 1124; Secodontosaurus BW, obtus1DB heads)
base.SKULL_ROWS = [
    (-0.56, 0.470, 0.335, 0.070),
    (-0.60, 0.486, 0.322, 0.073),
    (-0.64, 0.482, 0.315, 0.066),    # orbits
    (-0.68, 0.462, 0.312, 0.054),
    (-0.73, 0.432, 0.310, 0.042),
    (-0.79, 0.404, 0.309, 0.034),
    (-0.85, 0.385, 0.309, 0.030),
    (-0.90, 0.371, 0.310, 0.027),
    (-0.94, 0.357, 0.311, 0.023),
    (-0.965, 0.343, 0.313, 0.016),
    (-0.978, 0.328, 0.315, 0.006),
]
base.JAW_ROWS = [  # slender lower jaw (y, top z, bottom z, half width)
    (-0.56, 0.340, 0.262, 0.066),
    (-0.63, 0.318, 0.266, 0.058),
    (-0.70, 0.312, 0.276, 0.045),
    (-0.78, 0.310, 0.284, 0.034),
    (-0.86, 0.310, 0.288, 0.028),
    (-0.92, 0.311, 0.290, 0.023),
    (-0.957, 0.313, 0.293, 0.016),
    (-0.971, 0.314, 0.298, 0.006),
]
# skull length ~0.15 of the total (27 cm skull, 2-2.5 m; Secodontosaurus BW ~0.13-0.15): the rows
# above are drawn 0.42 long and compressed fore-aft about the back of the skull


def sy(y):
    return -0.56 + (y + 0.56) * SKULL_K


SKULL_K = 0.85
base.SKULL_ROWS = [(sy(y), t, m, w) for y, t, m, w in base.SKULL_ROWS]
base.JAW_ROWS = [(sy(y), t, b, w) for y, t, b, w in base.JAW_ROWS]
base.HINGE = Vector((0.0, -0.60, 0.322))
base.JAW_ROT = (Matrix.Translation(base.HINGE) @ Matrix.Rotation(math.radians(3), 4, "X")
                @ Matrix.Translation(-base.HINGE))
base.EYE_Y = EYE_Y = sy(-0.640)

# sail: Dimetrodon's outline, a little lower relative to the body (Secodontosaurus BW / obtus1DB)
_sail_height = base.sail_height
base.sail_height = lambda y: 0.82 * _sail_height(y)


def teeth(mb, surf, jaw_surf):
    """Many small, similar, blade-like teeth; the front upper ones slant back, the front lower
    ones forward."""
    cone = base.cone
    y = sy(-0.968)
    while y < -0.64:
        k = 1.0 - 0.45 * nh.smoothstep(sy(-0.90), -0.64, y)
        ln, r = 0.015 * k, 0.0036 * k
        slant = 0.006 if y < sy(-0.90) else 0.0015
        _top, bot, w = row_at(base.SKULL_ROWS, y)
        for sx in (1, -1):
            loc, _n = surf.hit((sx * w * 0.80, y, bot - 0.1), (0, 0, 1))
            if loc is None or loc.z > bot + 0.05:
                continue
            mb.add(cone(loc + Vector((0, 0, 0.005)), Vector((loc.x + sx * 0.001, y + slant, loc.z - ln)), r),
                   base.TOOTH, smooth=False)
        y += 0.0135 * SKULL_K
    up_dir = base.JAW_ROT.to_3x3() @ Vector((0, 0, 1))
    y = sy(-0.955)
    while y < -0.67:
        top, _bot, w = row_at(base.JAW_ROWS, y)
        slant = -0.005 if y < sy(-0.90) else -0.0015
        for sx in (1, -1):
            o = base.JAW_ROT @ Vector((sx * w * 0.86 * 0.6, y, top + 0.1))
            loc, _n = jaw_surf.hit(o, -up_dir)
            if loc is None:
                continue
            mb.add(cone(loc - up_dir * 0.005, loc + up_dir * 0.010 + Vector((0, slant, 0)), 0.0032),
                   base.TOOTH, smooth=False)
        y += 0.0145 * SKULL_K


def head_details(mb):
    top, _bot, w = row_at(base.SKULL_ROWS, EYE_Y)
    for sx in (1, -1):
        e = Vector((sx * w * 0.80, EYE_Y, top - 0.036))
        mb.add(nh.ellipsoid(e, (0.016, 0.020, 0.016), subdivisions=2), base.EYE)
        mb.add(nh.ellipsoid(e + Vector((sx * 0.011, -0.002, 0)), (0.005, 0.009, 0.010), subdivisions=1), base.PUPIL)
        t2, _b2, w2 = row_at(base.SKULL_ROWS, sy(-0.962))
        mb.add(nh.ellipsoid((sx * w2 * 0.66, sy(-0.966), t2 - 0.010), (0.004, 0.007, 0.005), subdivisions=1), base.PUPIL)
    mb.add(base.oriented((0, sy(-0.78), 0.311), (0.024, 0.17 * SKULL_K, 0.006), pitch=-1, segments=14, rings=6), base.MOUTH)


# triangle budget (~20k): a coarser sail grid and a lighter body mesh than D. grandis
_membrane, _decimate = base.sail_membrane, base.decimate
base.sail_membrane = lambda: _membrane(cols=64, rows=6)
base.decimate = lambda bm, n: _decimate(bm, 14000 if n == 17500 else n)
base.teeth = teeth
base.head_details = head_details


if __name__ == "__main__":
    nh.run(base.build, NAME, ground=(0.46, 0.38, 0.26), views=((35, 22), (-90, 6), (25, 65)))
