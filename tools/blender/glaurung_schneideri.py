"""
Procedural Glaurung schneideri (Late Permian weigeltisaurid, Kupferschiefer of Germany) gliding,
for map colonies.

A gliding reptile named after Tolkien's first dragon: a slender, lizard-like body with a long
tail and gliding wings of skin stretched over long dermal rods from the flanks (wing shape,
rods and walking pose from weigeltisaurus_jaekeli.py). Unlike other weigeltisaurids it has no
spiky squamosal frill: its crest is two large, flat, rectangular horns (caudal processes of the
parietals) projecting straight back, its cheeks (jugals) bear big round-tipped conical spines,
the skull is lower and broader and the orbits small (Bulanov & Sennikov 2015). Coloured
olive-green with black bands, yellow membrane with dark rods (colour inferred).
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/glaurung_schneideri.py -- [--walk] [--render out.png]

Output: Assets/Resources/Models/Species/Glaurung.fbx
--walk: GlaurungWalk.fbx, walking on the ground with the wings folded along the flanks
(weigeltisaurus_jaekeli.walk_spec / folded_wings / walk_main); pivot on the ground.
"""

import dataclasses
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_per_tetra as pt  # noqa: E402
import weigeltisaurus_jaekeli as co  # noqa: E402
from mathutils import Vector as V  # noqa: E402

co.ROD = (0.06, 0.07, 0.05)
co.WING = (0.80, 0.70, 0.22)
co.EDGE = (0.10, 0.14, 0.08)
co.FRILL = (0.30, 0.34, 0.18)
HORN = (0.56, 0.54, 0.34)


def _flat_horn(u):
    """deform for a flat, round-cornered rectangular plate"""
    return 1.0 / max(0.7, (u.x ** 6 + u.y ** 6 + u.z ** 6) ** (1 / 6))


def frill(mb, spec):
    """Glaurung's crest (Bulanov & Sennikov 2015): no squamosal frill of spikes but two large,
    flat, rectangular horns - caudal processes of the parietals - projecting straight back
    from the skull roof, each almost as wide as the gap between them; and large conical,
    round-tipped spines on the jugals (cheeks)."""
    for sx in (1, -1):
        hz, _hw, hh, _x = pt.rows_at(spec.head, -0.425)
        zb, zt = hz + hh * 0.9, hz + hh * 0.9 + 0.026
        x0, w = sx * 0.022, 0.012
        rect = [(x0 - w, -0.425, zb), (x0 + w, -0.425, zb), (x0 + w * 0.9, -0.30, zt), (x0 - w * 0.9, -0.30, zt)]
        mb.add(pt.membrane(rect, 0.006), HORN, smooth=False)
        for k in range(3):     # jugal spines along the cheek, below and behind the eye
            y = -0.505 + 0.03 * k
            hz, hw, hh, _x = pt.rows_at(spec.head, y)
            base = V((sx * hw * 0.92, y, hz - hh * 0.25))
            tip = base + V((sx * (0.016 + 0.004 * k), 0.006, -0.004))
            mb.add(nh.tube([base, base + (tip - base) * 0.6, tip], [0.0042, 0.003, 0.0016], sides=7),
                   co.FRILL, smooth=True)


co.frill = frill


SPEC = dataclasses.replace(
    co.SPEC, name="Glaurung", 
    back=(0.20, 0.26, 0.12), flank=(0.32, 0.38, 0.18), belly=(0.78, 0.76, 0.52), mark=(0.05, 0.06, 0.04),
    pattern="bands", pattern_freq=34.0, pattern_amount=0.75, eye_col=(0.85, 0.55, 0.10),
    # lower, broader skull with small orbits than other weigeltisaurids
    head=[(r[0], r[1] - 0.004 * (r[3] > 0), r[2] * 1.12, r[3] * 0.8) for r in co.SPEC.head],
    eye=co.SPEC.eye[:2] + (co.SPEC.eye[2] - 0.004, 0.0085),
)

if __name__ == "__main__":
    if co.WALK:
        co.walk_main(co.walk_spec(SPEC, "GlaurungWalk"))
    else:
        pt.main(SPEC)
