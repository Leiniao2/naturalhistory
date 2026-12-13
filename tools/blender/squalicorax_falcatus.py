"""
Procedural Squalicorax falcatus (Late Cretaceous anacoracid 'crow shark').

A 2.5-metre lamniform shark: a slim, torpedo body with a short, rounded snout, a tall
triangular first dorsal fin, long pectorals, a crescent tail with a longer upper lobe and
a mouth full of curved, saw-edged teeth. Dusky brown-grey back, a paler grey flank and a
white belly, dark fin tips.
Faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/squalicorax_falcatus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Squalicorax.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402
import bmesh  # noqa: E402
from archelon_ischyros import foil_flipper  # noqa: E402  (aerofoil fin loft)


def vfin(spec, up=True, z0=0.0):
    """Vertical aerofoil fin: foil_flipper's span axis (x) turned into height (z)."""
    bm = foil_flipper(spec, 1 if up else -1)
    for v in bm.verts:
        x, y, z = v.co
        v.co = (z, y, z0 + x)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# (span, y of the leading edge, z, chord, thickness ratio); swept, tapering, rounded tips
DORSAL = [(0.0, -0.20, 0.0, 0.25, 0.12), (0.08, -0.14, 0.0, 0.18, 0.11), (0.15, -0.075, 0.0, 0.115, 0.10),
          (0.21, -0.02, 0.0, 0.06, 0.10), (0.235, 0.01, 0.0, 0.025, 0.10), (0.245, 0.025, 0.0, 0.0, 0.1)]
CAUDAL_UP = [(0.0, 0.66, 0.0, 0.15, 0.12), (0.08, 0.76, 0.0, 0.11, 0.11), (0.16, 0.85, 0.0, 0.08, 0.10),
             (0.24, 0.94, 0.0, 0.05, 0.10), (0.29, 1.00, 0.0, 0.025, 0.10), (0.305, 1.025, 0.0, 0.0, 0.1)]
CAUDAL_LO = [(0.0, 0.70, 0.0, 0.10, 0.12), (0.06, 0.76, 0.0, 0.075, 0.11), (0.12, 0.82, 0.0, 0.045, 0.10),
             (0.15, 0.855, 0.0, 0.02, 0.10), (0.16, 0.87, 0.0, 0.0, 0.1)]
PECT = [(0.07, -0.34, -0.07, 0.16, 0.14), (0.14, -0.30, -0.10, 0.135, 0.12), (0.22, -0.24, -0.13, 0.10, 0.11),
        (0.29, -0.17, -0.16, 0.065, 0.10), (0.33, -0.12, -0.18, 0.035, 0.10), (0.345, -0.09, -0.185, 0.0, 0.1)]

BACK = (0.26, 0.24, 0.22)
FLANK = (0.44, 0.43, 0.42)
BELLY = (0.94, 0.93, 0.90)
TIP = (0.10, 0.09, 0.09)


def paint(co, n):
    c = FLANK if n.z > -0.25 else BELLY
    c = nh.lerp(c, BACK, nh.smoothstep(0.2, 0.8, n.z))
    return cc.mottle(c, co, 0.05)


def fin_col(co, n):
    return TIP if abs(co.z) > 0.22 or abs(co.x) > 0.30 or co.y > 0.95 else BACK


def make():
    # fusiform lamniform body, depth ~0.17 of the total length
    axis = [(0.80, 0.0, 0.0, 0.0), (0.72, 0.0, 0.018, 0.026), (0.52, 0.0, 0.048, 0.066),
            (0.25, 0.0, 0.105, 0.13), (-0.05, 0.0, 0.13, 0.16), (-0.35, 0.0, 0.12, 0.14),
            (-0.58, 0.0, 0.085, 0.088), (-0.70, 0.005, 0.06, 0.055), (-0.76, 0.01, 0.038, 0.032),
            (-0.785, 0.012, 0.0, 0.0)]
    jaw = [(-0.52, -0.06, 0.06, 0.02), (-0.63, -0.055, 0.045, 0.016), (-0.70, -0.05, 0.0, 0.0)]
    s = tp.Spec(name="Squalicorax", axis=axis, paint=paint, power=2.0, jaw=jaw, hinge=(-0.52, -0.045),
                jaw_open=14, pivot="centre", eye=(0.05, -0.63, 0.025, 0.011), eye_col=(0.03, 0.03, 0.04),
                voxel=0.009, max_tris=9000)

    def crisp(mb, s):
        # heterocercal tail (long upper lobe), falcate dorsal: aerofoil sections, rounded tips
        mb.add(vfin(CAUDAL_UP, True, 0.0), fin_col)
        mb.add(vfin(CAUDAL_LO, False, 0.0), fin_col)
        mb.add(vfin(DORSAL, True, 0.13), fin_col)
        mr.fin(mb, [(0, 0.50, 0.04), (0, 0.55, 0.035)], [(0, 0.54, 0.08), (0, 0.57, 0.035)], BACK)
        mr.fin(mb, [(0, 0.40, -0.05), (0, 0.46, -0.045)], [(0, 0.45, -0.10), (0, 0.48, -0.045)], BACK)
        for sx in (1, -1):
            mb.add(foil_flipper(PECT, sx), fin_col)
            for k in range(5):
                p = (sx * (0.095 - 0.004 * k), -0.38 - 0.014 * k, 0.015)
                mb.add(nh.ellipsoid(p, (0.003, 0.004, 0.028), subdivisions=1), (0.18, 0.17, 0.16))
        up = [(sx * 0.05 * (1 - 0.1 * k), -0.62 - 0.016 * k, -0.05) for k in range(5) for sx in (1, -1)]
        cc.teeth_row(mb, up, 0.016, 0.007, down=True)
        lo = [(sx * 0.04 * (1 - 0.1 * k), -0.58 - 0.016 * k, -0.05) for k in range(4) for sx in (1, -1)]
        cc.teeth_row(mb, lo, 0.014, 0.006, down=False, rot=s._jaw_rot)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "Squalicorax")
