"""
Procedural Enchodus petrosus (Late Cretaceous aulopiform, Western Interior Seaway), the
"sabre-toothed herring".

A slender, 1.5-metre predatory fish: a long torpedo body, a large head with big eyes and a
long jaw, a pair of huge, curved fangs at the front of each jaw (the palatine and dentary
fangs) plus rows of smaller teeth, a tall first dorsal fin, a small adipose fin, low
pectoral and pelvic fins and a deeply forked tail. Dark blue-green back, bright silvery
flanks, white belly.
Swim style: faces -Y, pivot at the body centre.

Usage:
  blender --background --python tools/blender/enchodus_petrosus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Enchodus.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_cre_core as cc  # noqa: E402
import nh_cre_tetrapod as tp  # noqa: E402
import nh_cre_marine as mr  # noqa: E402

BACK = (0.10, 0.22, 0.26)
FLANK = (0.72, 0.76, 0.78)
BELLY = (0.95, 0.95, 0.93)
FIN = (0.32, 0.40, 0.42)


def rfin(mb, r0, r1, tip, c_lead, c_trail, color, thickness=0.012, hint=(1, 0, 0)):
    """Aerofoil fin: a curved leading edge r0 -> tip and a curved trailing edge r1 -> tip
    (quadratic Beziers through c_lead / c_trail); chord rows run from the thick leading edge
    to the thin trailing edge, so the outline is swept with a rounded tip, not a slab."""
    n = 12
    lead = cc.bezier_pts(r0, c_lead, tip, n)
    trail = cc.bezier_pts(r1, c_trail, tip, n)
    # pull the last rows apart a little so the tip is rounded, not a needle
    trail[-1] = trail[-1] + (Vector(trail[-2]) - Vector(lead[-2])) * 0.25
    mb.add(cc.membrane(lead, trail, nv=5, thickness=thickness, normal_hint=Vector(hint)), color)


def make():
    # slender, slightly compressed body (depth ~ 1/6 of length), large head about a quarter
    # of the length with big eyes and a long gape
    axis = [(0.86, 0.0, 0.0, 0.0), (0.80, 0.0, 0.016, 0.036), (0.66, 0.0, 0.034, 0.062),
            (0.40, 0.0, 0.066, 0.115), (0.10, 0.0, 0.082, 0.15), (-0.20, 0.01, 0.084, 0.152),
            (-0.42, 0.025, 0.074, 0.13), (-0.58, 0.03, 0.055, 0.092), (-0.70, 0.025, 0.033, 0.052),
            (-0.77, 0.015, 0.0, 0.0)]
    # deep lower jaw (the dentary carries the front fangs), closing up under the snout
    jaw = [(-0.40, -0.075, 0.06, 0.05), (-0.52, -0.06, 0.05, 0.044), (-0.64, -0.042, 0.035, 0.032),
           (-0.74, -0.025, 0.02, 0.018), (-0.785, -0.02, 0.0, 0.0)]
    s = tp.Spec(name="Enchodus", axis=axis, paint=mr.fish_paint(BACK, FLANK, BELLY), power=2.0,
                jaw=jaw, hinge=(-0.40, -0.02), jaw_open=7, pivot="centre",
                eye=(0.05, -0.575, 0.05, 0.031), eye_col=(0.90, 0.85, 0.55), voxel=0.009, max_tris=10000)

    def crisp(mb, s):
        # deeply forked caudal with broad lobes
        mr.tail_lobes(mb, 0.80, 0.0, (1.05, 0.25), (1.05, -0.24), FIN, thickness=0.014, chord=0.12)
        X = (1, 0, 0)
        # tall, swept first dorsal at mid-body; small rounded adipose; anal fin under the peduncle
        rfin(mb, (0, -0.17, 0.14), (0, 0.03, 0.135), (0, 0.0, 0.29), (0, -0.12, 0.25), (0, 0.04, 0.19), FIN, hint=X)
        rfin(mb, (0, 0.47, 0.06), (0, 0.56, 0.05), (0, 0.56, 0.10), (0, 0.48, 0.10), (0, 0.58, 0.07), FIN,
             thickness=0.01, hint=X)
        rfin(mb, (0, 0.38, -0.09), (0, 0.58, -0.055), (0, 0.55, -0.17), (0, 0.42, -0.16), (0, 0.60, -0.09), FIN, hint=X)
        for sx in (1, -1):
            # pectorals low behind the gill cover, swept back
            rfin(mb, (sx * 0.06, -0.40, -0.09), (sx * 0.065, -0.34, -0.11), (sx * 0.19, -0.17, -0.18),
                 (sx * 0.13, -0.31, -0.15), (sx * 0.13, -0.22, -0.16), FIN, hint=(0, 0, 1))
            # abdominal pelvic fins
            rfin(mb, (sx * 0.04, 0.10, -0.135), (sx * 0.04, 0.18, -0.13), (sx * 0.11, 0.27, -0.18),
                 (sx * 0.08, 0.15, -0.17), (sx * 0.08, 0.24, -0.15), FIN, hint=(0, 0, 1))
        # the sabre fangs: the huge palatine fang at the front of the upper jaw (curved down
        # and back) and the dentary fangs at the tip of the lower jaw
        for sx in (1, -1):
            p = Vector((sx * 0.016, -0.73, 0.0))
            mb.add(cc.curved_cone(p, p + Vector((0, -0.012, -0.045)), p + Vector((0, 0.012, -0.085)), 0.010), cc.TOOTH)
        lo = [(sx * 0.014, -0.76, -0.035) for sx in (1, -1)]
        cc.teeth_row(mb, lo, 0.065, 0.009, down=False, rot=s._jaw_rot)
        small = [(sx * 0.034, -0.68 + 0.04 * k, -0.02) for k in range(5) for sx in (1, -1)]
        cc.teeth_row(mb, small, 0.016, 0.004, down=True)
        jaws = [(sx * 0.03, -0.70 + 0.045 * k, -0.045) for k in range(5) for sx in (1, -1)]
        cc.teeth_row(mb, jaws, 0.014, 0.004, down=False, rot=s._jaw_rot)
    s.crisp = crisp
    return s


if __name__ == "__main__":
    mr.run(make, "Enchodus")
