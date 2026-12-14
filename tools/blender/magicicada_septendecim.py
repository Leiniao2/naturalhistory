"""
Procedural Magicicada septendecim (17-year periodical cicada, eastern North America) for map
swarms: perched at rest with its wings folded like a roof (PeriodicalCicada, the sitting swarm)
and in flight (--flight: PeriodicalCicadaFlight, swapped in when it flies).

A stout cicada about 3-4 cm long: a black body and a broad, blunt head with widely set,
bulging bright red eyes and three tiny ocelli; clear glassy wings longer than the body with
bright orange veins and leading edges, the forewing tip marked with a small dark "W";
orange legs. Males sing with drum-like tymbals at the base of the abdomen.
The wings follow the real cicada vein plan, laid by hand like the honey bee's (apis_mellifera).
Faces -Y; at rest the pivot is on the ground, in flight at the body centre.

Usage:
  blender --background --python tools/blender/magicicada_septendecim.py -- [--flight] [--render out.png]

Output: Assets/Resources/Models/Species/PeriodicalCicada.fbx (PeriodicalCicadaFlight.fbx with --flight)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_b3_insects_living_kit as ik  # noqa: E402
import apis_mellifera as bee  # noqa: E402
import math  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

BLACK = (0.04, 0.035, 0.03)
RED = (0.85, 0.10, 0.04)
ORANGE = (0.95, 0.48, 0.08)
MEMBRANE = (0.84, 0.78, 0.62)    # glassy with a faint amber tint


DARK = (0.16, 0.08, 0.04)

# Cicada wings (Cicadidae), in wing lengths as apis_mellifera's: x from the root (0) to the tip
# (1), y back from the leading edge. Forewing: a thick orange costal margin to the node; at the
# base the closed basal cell, from which R, M and CuA fan out; R splits at the node into R1, along
# the front, and Rs; M forks twice; crossveins (r-m, m, m-cu) close the ulnar cells; the long veins
# end on a row of crossveins from which short veins run out to the ambient vein, a vein following
# the margin a little inside it: so eight long apical cells round the tip, and the veins never
# reach the edge. Behind, the clavus with its anal veins. Magicicada's dark "W" sits on the
# crossveins near the tip. Hindwing: the same plan reduced, six apical cells, a broad anal lobe.
FORE_OUTLINE = [
    (0.0, 0.050), (0.10, 0.020), (0.30, 0.004), (0.50, 0.0), (0.70, 0.005), (0.85, 0.025), (0.95, 0.060),
    (0.995, 0.110), (0.985, 0.170), (0.94, 0.220), (0.85, 0.268), (0.72, 0.305), (0.58, 0.325),
    (0.44, 0.325), (0.32, 0.305), (0.22, 0.275), (0.13, 0.228), (0.06, 0.170), (0.02, 0.112), (0.0, 0.080),
]
_S = [(0.62, 0.010), (0.72, 0.050), (0.80, 0.080), (0.85, 0.120), (0.85, 0.165), (0.80, 0.205), (0.73, 0.240),
      (0.65, 0.268)]  # where the long veins meet the row of crossveins before the apical cells
FORE = [
    ([(0.0, 0.050), (0.10, 0.022), (0.25, 0.008), (0.42, 0.003)], 2.2),             # costa, thick
    ([(0.01, 0.068), (0.10, 0.048), (0.20, 0.040)], 1.3),                            # Sc + R (basal cell, front)
    ([(0.01, 0.088), (0.10, 0.080), (0.20, 0.070)], 1.1),                            # M stem (basal cell, back)
    ([(0.20, 0.040), (0.20, 0.055), (0.20, 0.070)], 1.0),                            # closing the basal cell
    ([(0.20, 0.040), (0.32, 0.028), (0.42, 0.020)], 1.1),                            # R, to the node
    ([(0.42, 0.020), (0.55, 0.011), (0.62, 0.010), (0.70, 0.009)], 0.9),             # R1
    ([(0.42, 0.020), (0.56, 0.036), _S[1]], 0.8),                                    # Rs
    ([(0.20, 0.070), (0.31, 0.088), (0.40, 0.100)], 0.9),                            # M
    ([(0.40, 0.100), (0.52, 0.100), (0.62, 0.100)], 0.8),                            # M1+2
    ([(0.62, 0.100), (0.72, 0.090), _S[2]], 0.7),                                    # M1
    ([(0.62, 0.100), (0.75, 0.112), _S[3]], 0.7),                                    # M2
    ([(0.40, 0.100), (0.52, 0.135), (0.62, 0.150)], 0.8),                            # M3+4
    ([(0.62, 0.150), (0.75, 0.160), _S[4]], 0.7),                                    # M3
    ([(0.62, 0.150), (0.72, 0.180), _S[5]], 0.7),                                    # M4
    ([(0.20, 0.070), (0.30, 0.125), (0.45, 0.180), (0.55, 0.200)], 0.9),             # CuA
    ([(0.55, 0.200), (0.65, 0.222), _S[6]], 0.7),                                    # CuA1
    ([(0.55, 0.200), (0.60, 0.240), _S[7]], 0.7),                                    # CuA2
    ([(0.60, 0.037), (0.61, 0.068), (0.62, 0.100)], 0.55),                           # r-m
    ([(0.58, 0.100), (0.58, 0.122), (0.585, 0.145)], 0.55),                          # m
    ([(0.52, 0.135), (0.52, 0.165), (0.52, 0.193)], 0.55),                           # m-cu
    (_S, 0.6),                                                                       # crossveins before the apical cells
    ([(0.70, 0.009), (0.82, 0.024), (0.925, 0.060), (0.972, 0.110), (0.962, 0.168), (0.918, 0.214),
      (0.835, 0.257), (0.715, 0.293), (0.60, 0.311)], 0.7),                          # ambient vein
    ([_S[1], (0.80, 0.023)], 0.6), ([_S[2], (0.91, 0.054)], 0.6),                    # apical veins
    ([_S[3], (0.966, 0.100)], 0.6), ([_S[4], (0.964, 0.163)], 0.6),
    ([_S[5], (0.92, 0.212)], 0.6), ([_S[6], (0.83, 0.259)], 0.6),
    ([_S[7], (0.71, 0.294)], 0.6),
    ([(0.02, 0.100), (0.20, 0.180), (0.40, 0.270), (0.52, 0.312)], 0.7),             # claval suture
    ([(0.03, 0.120), (0.22, 0.220), (0.40, 0.290)], 0.55),                           # anal veins
]
FORE_COSTA = [(0.0, 0.050), (0.10, 0.020), (0.25, 0.006), (0.42, 0.002), (0.42, 0.019), (0.32, 0.027),
              (0.20, 0.039), (0.10, 0.047), (0.01, 0.066)]
FORE_BASAL = [(0.01, 0.068), (0.10, 0.048), (0.20, 0.040), (0.20, 0.070), (0.10, 0.080), (0.01, 0.088)]
FORE_W = [[(0.715, 0.044), (0.735, 0.044), (0.745, 0.062), (0.725, 0.064)],         # the dark "W"
          [(0.79, 0.074), (0.81, 0.074), (0.815, 0.092), (0.795, 0.094)]]
HIND_OUTLINE = [
    (0.0, 0.040), (0.15, 0.015), (0.35, 0.003), (0.55, 0.0), (0.72, 0.012), (0.86, 0.040), (0.95, 0.085),
    (0.98, 0.140), (0.94, 0.200), (0.84, 0.250), (0.70, 0.290), (0.55, 0.330), (0.42, 0.370),
    (0.30, 0.400), (0.18, 0.390), (0.08, 0.320), (0.02, 0.200), (0.0, 0.100),
]
_H = [(0.55, 0.030), (0.66, 0.065), (0.72, 0.110), (0.72, 0.160), (0.66, 0.205), (0.58, 0.245)]
HIND = [
    ([(0.0, 0.040), (0.20, 0.012), (0.45, 0.002), (0.60, 0.002)], 1.4),              # costa
    ([(0.01, 0.060), (0.20, 0.040), (0.40, 0.030), _H[0]], 1.0),                     # R
    ([_H[0], (0.62, 0.016), (0.68, 0.010)], 0.7),                                    # R1
    ([(0.40, 0.030), (0.55, 0.050), _H[1]], 0.7),                                    # Rs
    ([(0.01, 0.080), (0.20, 0.085), (0.40, 0.105), (0.55, 0.120)], 0.8),             # M
    ([(0.55, 0.120), _H[2]], 0.65), ([(0.55, 0.120), _H[3]], 0.65),                  # M1+2, M3+4
    ([(0.02, 0.100), (0.20, 0.130), (0.40, 0.180), (0.52, 0.220)], 0.8),             # CuA
    ([(0.52, 0.220), _H[4]], 0.65), ([(0.52, 0.220), _H[5]], 0.65),                  # CuA1, CuA2
    ([(0.48, 0.043), (0.48, 0.078), (0.48, 0.112)], 0.5),                            # r-m
    (_H, 0.55),                                                                      # crossveins before the apical cells
    ([(0.68, 0.010), (0.82, 0.035), (0.92, 0.080), (0.955, 0.140), (0.92, 0.190), (0.83, 0.235),
      (0.70, 0.270), (0.60, 0.298)], 0.6),                                           # ambient vein
    ([_H[1], (0.85, 0.045)], 0.5), ([_H[2], (0.935, 0.105)], 0.5), ([_H[3], (0.935, 0.180)], 0.5),
    ([_H[4], (0.80, 0.243)], 0.5), ([_H[5], (0.64, 0.287)], 0.5),                     # apical veins
    ([(0.02, 0.130), (0.18, 0.240), (0.30, 0.360)], 0.55),                           # anal veins
    ([(0.02, 0.160), (0.10, 0.280), (0.18, 0.370)], 0.5),
]


def wing(length, hind, seed):
    """One right wing (apis_mellifera.build_wing): glassy, the veins bright orange."""
    if hind:
        return bee.build_wing(length, HIND_OUTLINE, HIND, seed, membrane=MEMBRANE, vein=ORANGE, vein_fine=ORANGE,
                              vein_w=0.0042, amp=(0.008, 0.006))
    return bee.build_wing(length, FORE_OUTLINE, FORE, seed, membrane=MEMBRANE, vein=ORANGE, vein_fine=ORANGE,
                          vein_w=0.0036, amp=(0.006, 0.004),
                          patches=[(FORE_COSTA, ORANGE), (FORE_BASAL, ORANGE)] + [(w, DARK) for w in FORE_W])


BODY_FLIGHT = [(0, -0.33, 0.0, 0.0, 0.0), (0, -0.32, 0.0, 0.08, 0.05), (0, -0.27, 0.01, 0.13, 0.07),
               (0, -0.20, 0.02, 0.14, 0.10), (0, -0.05, 0.02, 0.13, 0.11), (0, 0.10, 0.0, 0.11, 0.09),
               (0, 0.24, -0.02, 0.07, 0.06), (0, 0.31, -0.03, 0.02, 0.02), (0, 0.32, -0.03, 0.0, 0.0)]
# at rest the abdomen tucks down under the wing roof (the thorax stays broad and humped in front)
BODY_REST = [(0, -0.33, 0.0, 0.0, 0.0), (0, -0.32, 0.0, 0.08, 0.05), (0, -0.27, 0.01, 0.13, 0.07),
             (0, -0.20, 0.02, 0.14, 0.10), (0, -0.08, 0.01, 0.125, 0.10), (0, 0.06, -0.02, 0.095, 0.075),
             (0, 0.20, -0.04, 0.06, 0.05), (0, 0.29, -0.05, 0.02, 0.02), (0, 0.30, -0.05, 0.0, 0.0)]


def build_body(mb, rest=False):
    """Body, head, eyes, ocelli and legs (rest: standing on its six orange legs; else tucked for flight)."""
    blk = ik.shade(BLACK, gloss=0.55, under=0.3, power=10)
    mb.add(ik.body(BODY_REST if rest else BODY_FLIGHT, sides=18, power=2.0),
           lambda co, n: nh.lerp(blk(co, n), ORANGE, 0.6) if co.y > 0.02 and (co.y * 22) % 1.0 < 0.12 and n.z < 0 else blk(co, n))
    mb.add(nh.uv_ellipsoid((0, -0.29, 0.02), (0.125, 0.05, 0.075), 16, 10), blk)          # broad short head
    mb.add(nh.uv_ellipsoid((0, -0.33, -0.01), (0.05, 0.03, 0.06), 10, 8), blk)            # ridged clypeus
    for k in range(4):
        mb.add(nh.tube([(-0.04, -0.355, 0.02 - k * 0.018), (0.04, -0.355, 0.02 - k * 0.018)], [0.004, 0.004], sides=4), (0.2, 0.1, 0.05))
    for s in (-1, 1):
        ik.compound_eye(mb, (s * 0.135, -0.27, 0.025), (0.04, 0.04, 0.04), RED, (1.0, 0.6, 0.5))
        ik.antenna(mb, [(s * 0.05, -0.33, 0.02), (s * 0.08, -0.36, 0.03)], 0.006, 0.003, BLACK, segs=4)
        if rest:
            # standing: front legs reaching forward, middle out to the side, hind legs back
            for y, kn, ft in ((-0.22, (0.12, -0.27, -0.08), (0.15, -0.33, -0.17)),
                              (-0.14, (0.15, -0.13, -0.08), (0.20, -0.10, -0.17)),
                              (-0.06, (0.14, 0.02, -0.09), (0.19, 0.12, -0.17))):
                h = Vector((s * 0.05, y, -0.06))
                k = Vector((s * kn[0], kn[1], kn[2]))
                a = Vector((s * ft[0], ft[1], ft[2] + 0.01))
                ik.leg(mb, [h, k, a, a + (a - k).normalized() * 0.03 + Vector((0, 0, -0.01))],
                       [0.012, 0.010, 0.007, 0.004], ORANGE, tarsi=2, claw=False)
        else:
            for y, d in ((-0.22, -0.05), (-0.14, 0.02), (-0.06, 0.08)):
                h = Vector((s * 0.05, y, -0.06))
                k = h + Vector((s * 0.06, d, -0.03))
                a = k + Vector((s * 0.01, 0.05, -0.04))
                ik.leg(mb, [h, k, a, a + Vector((0, 0.03, -0.01))], [0.011, 0.01, 0.007, 0.004], ORANGE, tarsi=2, claw=False)
    for x, y in ((0, -0.26), (-0.02, -0.24), (0.02, -0.24)):
        mb.add(nh.uv_ellipsoid((x, y + 0.01, 0.095), (0.008, 0.008, 0.006), 6, 4), RED)


def place_folded(parts, mb, mirror, hinge, roll_deg, droop_deg):
    """A wing folded back along the body (tip toward +y), rolled so its trailing edge rises to the
    mid-line and its orange leading edge runs down the flank: the cicada's tent-like roof."""
    m = (Matrix.Translation(Vector(hinge))
         @ Matrix.Rotation(math.radians(-droop_deg), 4, "X")   # tips a little down
         @ Matrix.Rotation(math.radians(roll_deg), 4, "Y")     # trailing edge up toward the mid-line
         @ Matrix.Rotation(math.radians(92.5), 4, "Z"))        # swept right back, tips converging a little
    if mirror:
        m = Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ m
    for bm, col, alpha in parts:
        nh.transform(bm, m)
        if mirror:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        mb.add(bm, col, smooth=False, alpha=alpha)


def build():
    """At rest (perched, the map's sitting swarm): the clear orange-veined wings folded back over
    the abdomen like a steep roof, reaching well past its tip."""
    mb = nh.MeshBuilder()
    build_body(mb, rest=True)
    for mirror in (False, True):
        place_folded(wing(0.50, True, 43 + mirror), mb, mirror, hinge=(0.135, -0.12, 0.015), roll_deg=44, droop_deg=7)
        place_folded(wing(0.78, False, 41 + mirror), mb, mirror, hinge=(0.150, -0.17, 0.030), roll_deg=46 + 2 * mirror,
                     droop_deg=9)
    return ik.ground_finish(mb, "PeriodicalCicada", hip=-0.06, roughness=0.45)


def build_flight():
    mb = nh.MeshBuilder()
    build_body(mb)
    for mirror in (False, True):
        bee.place(wing(0.78, False, 41 + mirror), mb, mirror, hinge=(0.09, -0.15, 0.08), sweep_deg=8, lift_deg=10)
        bee.place(wing(0.50, True, 43 + mirror), mb, mirror, hinge=(0.08, -0.05, 0.06), sweep_deg=25, lift_deg=6)
    return ik.flier_finish(mb, "PeriodicalCicadaFlight", roughness=0.45)


if __name__ == "__main__":
    if "--flight" in sys.argv:
        nh.run(build_flight, "PeriodicalCicadaFlight", **ik.FLIER_VIEWS)
    else:
        nh.run(build, "PeriodicalCicada", **ik.GROUND_VIEWS)
