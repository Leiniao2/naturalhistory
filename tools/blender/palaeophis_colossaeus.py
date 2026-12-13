"""
Procedural Palaeophis colossaeus (Mali and Niger, Trans-Saharan Seaway, early-middle Eocene)
for map colonies: a giant sea snake (Palaeophiidae), perhaps 8 m long or more,
one of the longest snakes known.

A long, muscular, laterally compressed body flattening toward the tail into a
paddle for swimming, with a fairly small head. It hunted fish and other prey in
warm, shallow coastal seas. Olive-grey with darker bands and a pale belly (unknown).
Built with nh_pal_snake.py, then squeezed sideways and centred.
Dossier: tools/dossiers/animals/palaeophis_colossaeus.md.
Faces -Y, pivot at the body centre (swimmer).

Usage:
  blender --background --python tools/blender/palaeophis_colossaeus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PalaeophisColossaeus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_snake as sn  # noqa: E402
from mathutils import Vector  # noqa: E402

SPEC = sn.Spec(
    name="PalaeophisColossaeus",
    # small head as in sea snakes; the tail tapers late (tail=0.1) so the squeeze below turns it
    # into a deep, flat paddle; compressed trunk (tall neural spines and hypapophyses on the
    # laterally compressed vertebrae, Rage et al.)
    length=2.4, girth=0.08, head_len=0.09, head_w=0.045, neck=0.6, tail=0.1, voxel=0.012,
    base=(0.38, 0.40, 0.33), saddle=(0.16, 0.18, 0.16), belly=(0.80, 0.78, 0.66),
    saddles=26, saddle_w=0.4, side_spots=0.3, head_col=(0.28, 0.30, 0.25),
)


def build():
    obj = sn.build(SPEC)
    vs = obj.data.vertices
    L = SPEC.length
    # depth is scaled about each cross-section's own centre (the builder sets the body on the
    # ground, so scaling z about 0 would only raise the back into a hump)
    nb = 120
    zlo, zhi = [1e9] * (nb + 1), [-1e9] * (nb + 1)
    for v in vs:
        k = int(max(0.0, min(1.0, (v.co.y + L / 2) / L)) * nb)
        zlo[k], zhi[k] = min(zlo[k], v.co.z), max(zhi[k], v.co.z)
    for v in vs:
        # squeeze sideways (deep, narrow swimming body), more toward the paddle tail
        t = (v.co.y + L / 2) / L
        k = int(max(0.0, min(1.0, t)) * nb)
        zc = (zlo[k] + zhi[k]) / 2
        sq = 0.75 - 0.42 * nh.smoothstep(0.62, 0.95, t)
        if t > 0.08:
            v.co.x *= sq
            v.co.z = zc + (v.co.z - zc) * (1.0 + 0.9 * nh.smoothstep(0.62, 0.97, t))
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    obj.data.update()
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, background=(0.05, 0.22, 0.32), views=((35, 25), (-90, 5), (0, 80)))
