"""
Procedural Xenacanthus decheni (Early Permian xenacanth shark, ~70 cm) for map colonies.

A small freshwater shark of European lakes and rivers: an eel-like body with a long,
low ribbon of a dorsal fin running back into a pointed, symmetrical tail, two small anal
fins, broad paddle-like paired fins and a long, straight spine sticking up and back from
the back of the head. Olive-grey with dark mottling and a pale belly.
Built with nh_car_fish plus the xenacanth parts of orthacanthus_compressus.py (egg-section
trunk, aerofoil paddle fins, ribbon dorsal). Faces -Y, pivot at the body centre (Swim style).

Usage:
  blender --background --python tools/blender/xenacanthus_decheni.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Xenacanthus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_car_fish as cf  # noqa: E402
import nh_foil as nf  # noqa: E402
# reuse the xenacanth parts of the Orthacanthus build (ribbon fins, foil paddles, barbed spine,
# gill slits); importing it also swaps in the egg-section trunk (cf.body = nf.egg_body) for this run.
# Its helpers read their module's SPEC, so it is rebound to ours below (only in this process).
import orthacanthus_compressus as oc  # noqa: E402
from mathutils import Vector  # noqa: E402

SPINE = (0.80, 0.74, 0.58)
oc.SPINE = SPINE
oc.FIN = (0.27, 0.27, 0.20)
oc.FIN_EDGE = (0.56, 0.54, 0.40)

# Proportions (dossier tools/dossiers/animals/xenacanthus_decheni.md): eel-like, trunk depth
# ~0.13 L just behind the head (1909 skeletal reconstruction, Xenacanth.png restoration),
# head ~0.17 L, narrower and more pointed than Orthacanthus; dorsal ribbon from ~0.33 L running
# round the tail tip into the lower lobe; big rounded pectoral paddles, broad pelvics at ~0.6 L,
# two small anal fins; straight occipital spine angled up and back.


def fins(sp, tree):
    out = []
    out.append(oc.ribbon(sp, -0.22, 0.605, oc.key([(-0.22, 0.0), (-0.17, 0.022), (-0.05, 0.034),
                                                  (0.20, 0.060), (0.40, 0.068), (0.52, 0.054),
                                                  (0.60, 0.012), (0.605, 0.0)]), 1, th=0.011))
    out.append(oc.ribbon(sp, 0.36, 0.605, oc.key([(0.36, 0.0), (0.42, 0.026), (0.50, 0.034), (0.58, 0.020),
                                                 (0.605, 0.0)]), -1, th=0.010))
    for y0, y1, hh in ((0.22, 0.28, 0.026), (0.30, 0.35, 0.022)):
        out.append(oc.ribbon(sp, y0, y1, oc.key([(y0, 0.0), (y0 + 0.02, hh * 0.9), ((y0 + y1) / 2 + 0.01, hh),
                                                (y1, 0.0)]), -1, th=0.009, n=16))
    for sx in (-1, 1):
        root = Vector((sx * 0.048, -0.37, -0.040))
        out.append(nf.foil(root, (0, 1, 0.15), (sx * 0.80, 0.40, -0.45),
                           [(0.0, -0.016, 0.05), (0.035, -0.024, 0.062), (0.075, -0.018, 0.062),
                            (0.115, -0.004, 0.048), (0.14, 0.010, 0.032), (0.152, 0.020, 0.024)],
                           0.018, rows=14, th_min=0.005))
        proot = Vector((sx * 0.032, 0.08, -0.042))
        out.append(nf.foil(proot, (0, 1, 0.1), (sx * 0.5, 0.35, -0.80),
                           [(0.0, -0.016, 0.042), (0.025, -0.018, 0.05), (0.06, -0.008, 0.042),
                            (0.085, 0.010, 0.026), (0.094, 0.018, 0.02)],
                           0.015, rows=12, th_min=0.0045))
    return [(bm, oc.fin_paint) for bm in out]


def head_spine(sp, tree):
    """Long, straight occipital spine angled up and back, small barbs along its underside."""
    a = Vector((0, -0.42, oc.top(sp, -0.42) - 0.008))
    c = Vector((0, -0.24, a.z + 0.075))
    b = a.lerp(c, 0.5)
    out = [(nh.tube([a, b, c], [0.008, 0.0055, 0.0], sides=8), SPINE)]
    for k in range(6):
        p = a.lerp(c, 0.25 + 0.12 * k)
        for sx in (-1, 1):
            out.append((nh.tube([p, p + Vector((sx * 0.003, 0.006, -0.006))], [0.002, 0.0], sides=3), SPINE))
    return out


SPEC = cf.Spec(
    name="Xenacanthus",
    mid=[(-0.6, -0.010), (-0.45, 0.0), (0.3, 0.0), (0.6, 0.006)],
    height=[(-0.6, 0.0), (-0.595, 0.016), (-0.57, 0.030), (-0.50, 0.044), (-0.42, 0.056), (-0.30, 0.066),
            (-0.12, 0.064), (0.08, 0.054), (0.26, 0.040), (0.42, 0.025), (0.53, 0.012), (0.6, 0.0)],
    width=[(-0.6, 0.0), (-0.595, 0.024), (-0.57, 0.046), (-0.50, 0.062), (-0.42, 0.068), (-0.30, 0.064),
           (-0.12, 0.054), (0.08, 0.042), (0.26, 0.028), (0.42, 0.016), (0.53, 0.008), (0.6, 0.0)],
    fins=[],
    back=(0.30, 0.31, 0.24), flank=(0.48, 0.48, 0.38), belly=(0.86, 0.84, 0.74),
    fin_col=(0.27, 0.27, 0.20), pattern="mottle", pattern_col=(0.19, 0.19, 0.13), pattern_scale=0.5,
    eye=(-0.54, 0.020, 0.0095), iris=(0.70, 0.66, 0.35), gills=0,
    teeth=8, tooth_len=0.008, mouth_y=(-0.597, -0.54), mouth_z=-0.016,
    voxel=0.005, max_tris=7000,
    extra=[fins, head_spine, oc.mouth],
)
oc.SPEC = SPEC

if __name__ == "__main__":
    cf.run(SPEC)
