"""
Procedural Mischoptera nigra (Late Carboniferous of Commentry, France, a large megasecopteran
insect with a wingspan of about 20 cm) in level flight, for map colonies.

Megasecopterans were beaked plant-sucking insects related to the palaeodictyopterans: a small
head with a piercing-sucking beak and long antennae, two pairs of slender, narrow-based wings
held straight out (they could not fold them), a slim ringed abdomen and very long cerci. As
the name says, Mischoptera's wings were dark, almost black, with paler patches near the tips:
here a see-through, dark smoky membrane. Unlike the palaeodictyopterans' dense archaic net, a
megasecopteran wing has few crossveins: long, little-branched veins with a sparse, uneven ladder
of crossveins between them and no small cells.
Built with nh_car_palaeodicty (the prothoracic winglets of palaeodictyopterans are shrunk to
nothing here); proportions after Carpenter's restoration (long body, cerci longer than the
abdomen), and the wing outline is replaced locally (_wing_grid: petiolate base, rounded apex,
hind wings swept back) while this script runs. Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/mischoptera_nigra.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mischoptera.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_palaeodicty as pd  # noqa: E402

import math  # noqa: E402
from mathutils import Vector  # noqa: E402

# Proportions from Carpenter's restoration of the adult (Megasecoptera article figure, after
# Carpenter & Richardson 1968; Commons Larvae_and_adults_of_Mischoptera.jpg), per half-span 1:
# forewing max chord ~0.30 at ~60 % of its length on a narrow petiolate base, hind wing alike;
# head-to-abdomen-tip ~1.5, thorax ~0.17 wide, cerci ~1.15 (longer than the abdomen).
SPEC = pd.Spec(
    name="Mischoptera",
    span=1.0, chord=0.18, hind_chord=0.18, body_len=1.45, body_r=0.062, winglet=0.004, cerci=1.15,
    abd_taper=0.35, abd_seg=0.062,
    body=(0.10, 0.08, 0.07), body_mark=(0.17, 0.12, 0.09),
    wing=(0.13, 0.12, 0.12), wing_root=(0.16, 0.12, 0.10), mark=(0.72, 0.70, 0.64),
    pattern="spots", bands=(0.78, 0.9), vein=(0.03, 0.03, 0.03), eye=(0.40, 0.14, 0.08),
    clear=True, max_cross=180,
    venation=dict(preset="net", n_long=9, forks=0.5, cross=0.075, open_cells=99.0, depth=0),
)

_orig_wing_grid = pd.wing_grid


def _wing_grid(root, span, chord, sweep_deg, colour, nu=16, nv=6, th=0.006, lead_curve=0.15, clear=False,
               venation=None, seed=1, vein_col=None, vein_w=None, opaque=None, max_cross=None):
    """Local (only while this script runs): the builder's wing with a megasecopteran outline - a
    narrow stalk-like (petiolate) base widening to the broadest point at ~60 % of the length and a
    rounded tip; the leading edge stays nearly straight, the trailing edge carries the curve. The
    venation (nh_venation via the fossil kit) is laid out on this outline unchanged."""
    if not (clear or venation is not None or opaque is not None):
        return _orig_wing_grid(root, span, chord, sweep_deg, colour, nu, nv, th, lead_curve, clear,
                               venation, seed, vein_col, vein_w, opaque, max_cross)
    sw = math.tan(math.radians(sweep_deg * 2.2))   # hind wings swept back ~13 deg, forewings ~square

    def pos(u, v):
        x = root[0] + span * u
        w = 0.10 + 0.90 * math.sin(math.pi * min(1.0, 0.03 + u * 0.80)) ** 1.5
        w *= 1.0 - 0.8 * max(0.0, (u - 0.62) / 0.38) ** 2.0             # rounded, tapering tip
        c = chord * max(0.02, w)
        lead = root[1] + sw * span * u - 0.06 * chord * math.sin(math.pi * u)
        return Vector((x, lead + c * v, root[2] + 0.02 * span * u * u))

    fk = pd.fk
    bm = fk.membrane(pos, nu, nv, colour, th, clear=clear, opaque=opaque)
    if venation is not None:
        vc = vein_col or fk._vein_default(colour)
        bm = fk.add_veins(bm, pos, venation, seed, vc, vein_w or 0.0024 * span, th, max_cross=max_cross,
                          pale=None if clear else fk._darkish(vc))
    return bm


if __name__ == "__main__":
    pd.wing_grid = _wing_grid
    pd.run(SPEC)
