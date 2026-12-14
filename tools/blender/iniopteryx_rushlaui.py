"""
Procedural Iniopteryx rushlaui (Late Carboniferous of Indiana and Kansas, an iniopterygian,
a small ratfish relative about 40-45 cm long) for map colonies (Swim style).

A short, deep-headed fish with huge eyes and a blunt, rounded snout, a body tapering to a thin
tail ending in a small rounded paddle, a small dorsal fin and small pelvic fins, and enormous
wing-like pectoral fins set high on the shoulders just behind the head, swept up and back like
blades (aerofoil sections, rounded tips), their leading edges armed with rows of hooked
denticles (Zangerl & Case 1973; restorations by Nobu Tamura and others). It may have used them
to burst out of the water and glide like a flying fish. Dark brown, mottled, with pale fin edges
(inferred).

Built with nh_car_fish (egg-section trunk via nh_foil.egg_body, aerofoil pectorals via
nh_foil.foil) and the ribbon-fin helper of orthacanthus_compressus.py (imported only; the
Orthacanthus model is unchanged). Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/iniopteryx_rushlaui.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Iniopteryx.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_foil as nf  # noqa: E402
import orthacanthus_compressus as oc  # noqa: E402  (ribbon helper; sets cf.body = egg body)
from mathutils import Vector, noise  # noqa: E402

cf.body = nf.egg_body(egg=-0.08)
ribbon, key = oc.ribbon, oc.key

HOOK = (0.86, 0.82, 0.68)
FIN = (0.28, 0.22, 0.17)
FIN_EDGE = (0.62, 0.54, 0.42)

# pectoral wing: root high on the shoulder, span up, out and back (~0.45 L long)
P_ROOT = Vector((0.055, -0.33, 0.085))
P_SPAN = Vector((0.80, 0.55, 0.62)).normalized()
P_CHORD = Vector((0.0, 1.0, -0.25)).normalized()
P_ST = [(0.0, -0.020, 0.150), (0.06, -0.026, 0.190), (0.16, -0.022, 0.205), (0.28, -0.010, 0.195),
        (0.38, 0.008, 0.168), (0.46, 0.032, 0.128), (0.51, 0.058, 0.098), (0.53, 0.074, 0.084)]


def fin_paint(co, n):
    k = 0.85 + 0.3 * (0.5 + 0.5 * noise.noise(co * 40.0))
    d = (co - Vector((math.copysign(P_ROOT.x, co.x), P_ROOT.y, P_ROOT.z))).length
    t = nh.smoothstep(0.25, 0.5, d) if abs(co.x) > 0.04 else 0.3
    c = nh.lerp(FIN, FIN_EDGE, t * 0.7)
    return tuple(min(1.0, v * k) for v in c)


def fins(sp, tree):
    out = []
    # small rounded dorsal fin behind the pectorals
    out.append(ribbon(sp, -0.08, 0.10, key([(-0.08, 0.0), (-0.04, 0.05), (0.02, 0.07), (0.07, 0.04),
                                           (0.10, 0.0)]), 1, th=0.012, n=20))
    # tail: thin axis ending in a small rounded paddle (fin folds above and below)
    out.append(ribbon(sp, 0.42, 0.60, key([(0.42, 0.0), (0.48, 0.012), (0.54, 0.040), (0.58, 0.045),
                                          (0.60, 0.0)]), 1, th=0.010, n=20))
    out.append(ribbon(sp, 0.40, 0.60, key([(0.40, 0.0), (0.46, 0.016), (0.53, 0.046), (0.58, 0.050),
                                          (0.60, 0.0)]), -1, th=0.010, n=20))
    for sx in (-1, 1):
        root = Vector((sx * P_ROOT.x, P_ROOT.y, P_ROOT.z))
        out.append(nf.foil(root, P_CHORD, Vector((sx * P_SPAN.x, P_SPAN.y, P_SPAN.z)), P_ST, 0.020,
                           rows=16, th_min=0.005))
        # small pelvic fins low at mid-body
        out.append(nf.foil(Vector((sx * 0.035, 0.02, -0.050)), (0, 1, 0.1), (sx * 0.55, 0.35, -0.75),
                           [(0.0, -0.012, 0.050), (0.03, -0.010, 0.052), (0.06, 0.006, 0.036), (0.075, 0.018, 0.024)],
                           0.012, rows=10, th_min=0.004))
    return [(bm, fin_paint) for bm in out]


def hooks(sp, tree):
    """Rows of hooked denticles along the leading edge of each pectoral wing."""
    out = []
    for sx in (-1, 1):
        span = Vector((sx * P_SPAN.x, P_SPAN.y, P_SPAN.z))
        chord = (P_CHORD - span * P_CHORD.dot(span)).normalized()
        for k in range(10):
            v = 0.05 + 0.05 * k
            le = nf._interp(P_ST, v, 1)
            p = Vector((sx * P_ROOT.x, P_ROOT.y, P_ROOT.z)) + span * v + chord * (le + 0.003)
            fwd = Vector((sx * 0.004, -0.016, 0.006))
            out.append((nh.tube([p, p + fwd, p + fwd + Vector((0, 0.002, 0.010))], [0.0045, 0.0028, 0.0], sides=5),
                        HOOK))
    return out


SPEC = cf.Spec(
    name="Iniopteryx",
    mid=[(-0.6, -0.035), (-0.52, -0.012), (-0.3, 0.0), (0.6, 0.0)],
    height=[(-0.6, 0.0), (-0.595, 0.030), (-0.57, 0.060), (-0.52, 0.098), (-0.46, 0.125), (-0.38, 0.135), (-0.22, 0.118),
            (-0.05, 0.085), (0.15, 0.050), (0.35, 0.022), (0.50, 0.012), (0.6, 0.002)],
    width=[(-0.6, 0.0), (-0.595, 0.030), (-0.57, 0.058), (-0.52, 0.086), (-0.46, 0.105), (-0.38, 0.110), (-0.22, 0.092),
           (-0.05, 0.062), (0.15, 0.036), (0.35, 0.016), (0.50, 0.009), (0.6, 0.002)],
    fins=[],
    back=(0.27, 0.21, 0.16), flank=(0.44, 0.36, 0.28), belly=(0.78, 0.72, 0.62),
    fin_col=FIN, pattern="mottle", pattern_col=(0.14, 0.11, 0.08), pattern_scale=0.6,
    eye=(-0.47, 0.035, 0.046), iris=(0.62, 0.50, 0.26), gills=0,
    teeth=6, tooth_len=0.010, mouth_y=(-0.597, -0.545), mouth_z=-0.035,
    voxel=0.0045, max_tris=5000,
    extra=[fins, hooks],
)

if __name__ == "__main__":
    cf.run(SPEC)
