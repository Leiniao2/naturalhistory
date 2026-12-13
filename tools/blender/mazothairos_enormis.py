"""
Procedural Mazothairos enormis (Late Carboniferous of Mazon Creek, Illinois, one of the largest palaeodictyopteran insects, wingspan perhaps 50-55 cm) for map colonies (Soar style).

A giant beaked insect gliding on four long, broad wings held straight out, with small winglets on
the first thoracic segment, a stout body with a downturned sucking beak, a long ringed abdomen and
long tail cerci. The wing pattern is a guess: a see-through, smoky grey-brown membrane with paler crossbands
and a dense, irregular archaic vein net (nh_venation).
Built with nh_car_palaeodicty. Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/mazothairos_enormis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Mazothairos.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_car_palaeodicty as pd  # noqa: E402

SPEC = pd.Spec(
    name="Mazothairos",
    span=1.0, chord=0.22, hind_chord=0.26, body_len=0.85, body_r=0.075, winglet=0.15, cerci=0.6, abd_taper=0.3,
    body=(0.16, 0.12, 0.08), body_mark=(0.40, 0.28, 0.14),
    wing=(0.42, 0.37, 0.30), wing_root=(0.28, 0.20, 0.12), mark=(0.78, 0.74, 0.64),
    pattern="bands", bands=(0.42, 0.75), vein=(0.13, 0.10, 0.07),
    clear=True,
    venation=dict(preset="net", n_long=11, forks=0.8, cross=0.024, open_cells=2.6, depth=2),
)



def _round_wing_grid(root, span, chord, sweep_deg, colour, nu=16, nv=6, th=0.006, lead_curve=0.15, clear=False,
                     venation=None, seed=1, vein_col=None, vein_w=None, opaque=None, max_cross=None):
    """pd.wing_grid with a rounded, elliptical wing tip (palaeodictyopteran wings end in a broad
    round tip, not the builder's truncated one): beyond u0 the outline follows a quarter ellipse
    sampled by angle, so the grid columns stay evenly spread round the tip. Local to this script."""
    import math
    from mathutils import Vector
    sw = math.tan(math.radians(sweep_deg))
    u0 = 0.72

    def base(u):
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


_orig_wing_grid = pd.wing_grid

if __name__ == "__main__":
    pd.wing_grid = _round_wing_grid  # only while this script runs: other palaeodictyopterans unchanged
    pd.run(SPEC)
