"""
Procedural Lithomantis carbonarius (Late Carboniferous coal measures of Ayrshire, Scotland; a
palaeodictyopteran insect, the "stone mantis") for map colonies (Swarm style).

A beaked insect with two pairs of long, broad wings held flat out: a see-through membrane,
dark smoky brown over the basal two thirds and pale buff towards the tip (as in the Commons
fossil photo "Lithomantis (7991976359)"), with a dense, irregular archaic vein net (many
forking long veins, uneven crossveins, small cells) and broad, rounded tips; a pair of large,
rounded, veined prothoracic lobes standing out in front of them (Woodward 1876 figure); a
slim ringed body with a short sucking beak and two long cerci. Built with nh_car_palaeodicty
(wing and winglet outlines overridden locally while this script runs; Spec.abd_seg for a
smooth abdomen).
Faces -Y, pivot at the body centre (flier).

Output: Assets/Resources/Models/Species/Lithomantis.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402

import nh_car_palaeodicty as pd  # noqa: E402
from mathutils import Vector  # noqa: E402

SPEC = pd.Spec(
    name="Lithomantis",
    span=1.0, chord=0.25, hind_chord=0.30, body_len=0.74, body_r=0.044, winglet=0.22, cerci=0.6, abd_seg=0.06,
    abd_taper=0.4,
    body=(0.16, 0.11, 0.07), body_mark=(0.24, 0.17, 0.10),
    wing=(0.20, 0.14, 0.09), wing_root=(0.14, 0.09, 0.06), mark=(0.86, 0.78, 0.62),
    pattern="bands", bands=(0.68, 0.75, 0.82, 0.89, 0.96, 1.03), vein=(0.11, 0.08, 0.05),
    clear=True,
    venation=dict(preset="net", n_long=10, forks=0.8, cross=0.028, open_cells=2.6, depth=2),
)

_orig_wing_grid = pd.wing_grid


def _lithomantis_wing_grid(root, span, chord, sweep_deg, colour, nu=16, nv=6, th=0.006, lead_curve=0.15,
                           clear=False, venation=None, seed=1, vein_col=None, vein_w=None, opaque=None,
                           max_cross=None):
    """Local wing outlines (Woodward 1876 holotype figure): wings end in a broad, elliptically
    rounded tip instead of the builder's truncated one, and the prothoracic winglets are big
    rounded, veined lobes standing out beside the prothorax in front of the forewings (the
    builder's call is recognised by its 4 x 2 grid)."""
    winglet = nu == 4 and lead_curve == 0.0
    if winglet:
        root = (root[0], root[1] - 0.075, root[2] + 0.004)
        nu, nv, sweep_deg, u0 = 10, 5, 8, 0.30
        chord = span * 0.80
    else:
        u0 = 0.70
    sw = math.tan(math.radians(sweep_deg))

    def base(u):
        if winglet:
            return chord * (0.70 + 0.30 * math.sin(math.pi * min(1.0, 0.5 + u)))
        return chord * (0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.25 + u * 0.85)))

    def pos(u, v):
        if u <= u0:
            xu, e = u, 1.0
        else:
            a = (u - u0) / (1 - u0) * math.pi / 2
            xu, e = u0 + (1 - u0) * math.sin(a), max(0.04, math.cos(a))
        c0 = base(min(xu, u0 + 0.1))
        lead = root[1] + sw * span * xu - lead_curve * chord * xu * xu + c0 * (1 - e) * 0.42
        return Vector((root[0] + span * xu, lead + c0 * e * v, root[2] + 0.02 * span * xu * xu))

    fk = pd.fk
    if clear or venation is not None or opaque is not None:
        bm = fk.membrane(pos, nu, nv, colour, th, clear=clear, opaque=opaque)
        if venation is not None:
            vc = vein_col or fk._vein_default(colour)
            bm = fk.add_veins(bm, pos, venation, seed, vc, vein_w or 0.0024 * span, th, max_cross=max_cross,
                              pale=None if clear else fk._darkish(vc))
        return bm
    return _orig_wing_grid(root, span, chord, sweep_deg, colour, nu=nu, nv=nv, th=th, lead_curve=lead_curve)


if __name__ == "__main__":
    pd.wing_grid = _lithomantis_wing_grid  # only while this script runs: other palaeodictyopterans unchanged
    pd.run(SPEC)
