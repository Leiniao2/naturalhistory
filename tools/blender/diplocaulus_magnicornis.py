"""
Procedural Diplocaulus magnicornis (Early Permian nectridean lepospondyl, ~1 m) for map
colonies, swimming.

The "boomerang-headed" amphibian of the Texas red beds: a flattened, broad body with tiny
limbs and a long, flattened tail, and an extraordinary flat head whose back corners are
drawn out into long, swept-back horns, giving the skull its boomerang shape (it may have
worked as a hydrofoil). Small eyes on top of the head near the front. Mottled olive-brown
above, pale beneath. Built with nh_per_tetra. Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/diplocaulus_magnicornis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Diplocaulus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_per_tetra as pt  # noqa: E402
from mathutils import Vector as V  # noqa: E402

# Proportions (tools/dossiers/animals/diplocaulus_magnicornis.md; Douthitt 1917 skeletal, dorsal):
# the skull itself is the boomerang, ~0.16 L long at the midline and ~0.42 L across the horn
# tips, with a rounded snout, straight front edges sweeping back to the horn tips and a concave
# back edge; small eyes close together near the front. Trunk broad and flat (~0.2 L wide),
# tail long (~0.45 L) and laterally flattened, limbs tiny.

HEAD = (0.36, 0.34, 0.22)
SPAN = 0.275          # half the horn-tip span
SNOUT, BACK, TIP = -0.64, -0.45, -0.36   # midline front and back of the skull, horn-tip y


def skull_plate(nu=40, nv=12, th=0.030, thb=0.012, e=0.003):
    """The boomerang skull as one closed, lens-sectioned plate: lofted across the span (u from
    one horn tip to the other) with a cross-section running front edge -> back edge over the top
    and back underneath, so it is thick over the braincase and thins out to the horn tips."""
    bm = bmesh.new()
    rings = []
    for i in range(nu + 1):
        u = -1.0 + 2.0 * i / nu
        au = abs(u)
        x = SPAN * u
        yf = SNOUT + (TIP - SNOUT) * au ** 2.0
        yb = BACK + (TIP - BACK) * au ** 2.2
        k = (1.0 - 0.85 * au) * (1.0 - au ** 6)
        ring = []
        for j in range(nv + 1):                # top: front -> back
            v = j / nv
            s = math.sin(math.pi * v) ** 0.6
            ring.append(bm.verts.new((x, yf + (yb - yf) * v, e + th * k * s)))
        for j in range(nv - 1, 0, -1):         # underside: back -> front
            v = j / nv
            s = math.sin(math.pi * v) ** 0.6
            ring.append(bm.verts.new((x, yf + (yb - yf) * v, -e - thb * k * s)))
        rings.append(ring)
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def fused(b, spec):
    b.add(skull_plate(), HEAD)
    # tiny limbs: forelimbs just behind the skull, hind limbs at the pelvis
    for sx in (1, -1):
        for y, l in ((-0.40, 0.06), (0.00, 0.07)):
            p0 = V((sx * 0.09, y, -0.01))
            p1 = p0 + V((sx * l, l * 0.4, -0.012))
            b.add(pt.nh.tube([p0, p1], [0.014, 0.010], sides=8), spec.flank)
            b.add(pt.oriented(p1, (0.016, 0.018, 0.005)), spec.flank)


SPEC = pt.Spec(
    name="Diplocaulus",
    torso=[
        (-0.47, 0.0, 0.085, 0.034),
        (-0.40, 0.0, 0.115, 0.050),
        (-0.20, 0.0, 0.125, 0.060),
        (-0.02, 0.0, 0.11, 0.056),
        (0.08, 0.0, 0.065, 0.046),
        # long tail, laterally flattened (deeper than wide), tapering to a point
        (0.20, 0.0, 0.035, 0.042),
        (0.40, 0.0, 0.022, 0.036),
        (0.58, 0.0, 0.012, 0.022),
        (0.70, 0.0, 0.004, 0.010),
        (0.74, 0.0, 0.0, 0.0),
    ],
    torso_power=2.0,
    head=[      # braincase/snout core inside the plate
        (-0.48, 0.004, 0.08, 0.026),
        (-0.56, 0.004, 0.07, 0.022),
        (-0.62, 0.002, 0.03, 0.010),
        (-0.635, 0.0, 0.0, 0.0),
    ],
    head_power=2.0,
    eye=(0.040, -0.585, 0.028, 0.009), eye_sink=0.5, eye_col=(0.25, 0.22, 0.12),
    nostril=(0.02, -0.630, 0.008),
    back=(0.30, 0.30, 0.20), flank=(0.40, 0.38, 0.26), belly=(0.78, 0.74, 0.58), mark=(0.16, 0.16, 0.10),
    pattern="mottle", pattern_freq=10.0, pattern_amount=0.5,
    fused=fused, pivot="centre", voxel=0.005, max_tris=7000,
)

if __name__ == "__main__":
    pt.main(SPEC)
