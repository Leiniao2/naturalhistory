"""
Procedural Pontolis magnus (Late Miocene-Early Pliocene odobenid, ~11.6-5.3 Ma, California and
Oregon) for map colonies (Swim style). See tools/dossiers/animals/pontolis_magnus.md.

A giant, heavily built walrus relative (>4 m, 2-4 t) with a 60 cm skull - twice a modern bull
walrus's - but no long tusks: stout canines whose tips just show below the lip. The body plan of
early walruses was sea-lion-like (long fore-flippers), so it is drawn as a massive sea lion:
long, low, broad-muzzled head with swollen whisker pads, deep chest and very thick neck, small ear
pinnae (inferred, as in sea lions), wing-like fore-flippers, trailing hind flippers. Dark brown,
paler below (colour inferred from sea lions and walrus).

Built with build_fine() from imagotaria_downsi.py. Faces -Y, pivot at the body centre.

--rest: the hauled-out pose (PontolisMagnusRest.fbx, species.json restModel) - the otariid wing
fore-flipper folded down close against the flank instead of held out, hind flippers brought
together: imagotaria_downsi.py's opt-in build_fine(P) "rest" swap (same recipe as
zalophus_californianus.py's otariid-type rest flippers).

Usage:
  blender --background --python tools/blender/pontolis_magnus.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/PontolisMagnus.fbx (--rest: …Rest.fbx)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import imagotaria_downsi as IM  # noqa: E402
from mathutils import Vector  # noqa: E402

REST = "--rest" in sys.argv   # hauled-out pose (…Rest.fbx), opt-in: default behaviour unchanged
NAME = "PontolisMagnusRest" if REST else "PontolisMagnus"

# (y, centre z, half-width, half-height up, half-height down); snout y=-0.80, tail tip +0.62
STATIONS = [
    (-0.805, 0.090, 0.010, 0.008, 0.008),
    (-0.799, 0.090, 0.030, 0.024, 0.028),   # broad nose pad
    (-0.786, 0.090, 0.044, 0.032, 0.040),
    (-0.764, 0.091, 0.054, 0.038, 0.050),   # broad muzzle, swollen whisker pads
    (-0.736, 0.094, 0.058, 0.042, 0.054),
    (-0.704, 0.099, 0.060, 0.048, 0.054),
    (-0.672, 0.105, 0.066, 0.056, 0.056),   # orbits
    (-0.638, 0.108, 0.076, 0.064, 0.062),   # zygomatic arches
    (-0.602, 0.106, 0.084, 0.070, 0.070),   # long, low braincase
    (-0.566, 0.098, 0.092, 0.078, 0.082),
    (-0.530, 0.088, 0.104, 0.090, 0.098),   # occiput; very thick neck
    (-0.480, 0.074, 0.124, 0.112, 0.122),
    (-0.420, 0.058, 0.152, 0.142, 0.154),
    (-0.340, 0.040, 0.182, 0.174, 0.188),   # shoulders
    (-0.240, 0.026, 0.202, 0.194, 0.208),
    (-0.130, 0.020, 0.206, 0.196, 0.208),   # chest, deepest
    (-0.010, 0.020, 0.194, 0.184, 0.192),
    (0.110, 0.022, 0.166, 0.156, 0.158),
    (0.230, 0.026, 0.126, 0.118, 0.114),
    (0.340, 0.029, 0.088, 0.082, 0.076),
    (0.430, 0.031, 0.060, 0.054, 0.048),    # pelvis
    (0.510, 0.032, 0.038, 0.032, 0.028),    # tail base
    (0.580, 0.033, 0.018, 0.015, 0.013),
    (0.615, 0.034, 0.0, 0.0, 0.0),
]
EYE = (0.056, -0.668, 0.120, 0.017)

P = dict(
    name=NAME, stations=STATIONS, head_rows=10, face_y=-0.52, head_y=-0.53,
    bumps=[
        ((0.040, -0.772, 0.080), (0.026, 0.032, 0.024), 0.014),   # large, swollen whisker pads
        ((EYE[0], EYE[1], EYE[2]), 0.013, -0.004),                # orbit
        ((0.046, -0.672, 0.142), (0.018, 0.014, 0.010), 0.006),   # heavy brow
        ((0.000, -0.700, 0.140), (0.016, 0.020, 0.010), -0.003),  # stop
        ((0.000, -0.610, 0.172), (0.024, 0.050, 0.014), 0.008),   # low sagittal crest
        ((0.070, -0.632, 0.088), 0.026, 0.008),                   # cheeks over the wide zygomatic arches
        ((0.000, -0.750, 0.040), (0.024, 0.024, 0.012), 0.006),   # deep chin over the big mandible
        ((0.036, -0.758, 0.060), (0.014, 0.016, 0.012), 0.005),   # upper lip over the canine roots
    ],
    mouth=(-0.792, 0.060, -0.690, 0.064, 0.0026, 0.0036),
    eye=EYE, eye_out=(0.82, -0.40, 0.32), eye_sink=0.75,
    nostrils=((0.012, -0.800, 0.096), (0, 1, 0), (0.0062, 0.0020, 0.0044), (0.0, 0.45, 0.0)),
    nose_paint=(-0.794, 0.078, (0.05, 0.04, 0.035)),
    pad=((0.040, -0.770, 0.078), (0.024, 0.030, 0.022), (0.34, 0.27, 0.21), 0.45),
    whiskers=dict(rows=6, cols=6, origin=(0.044, -0.786, 0.090), dy=0.0090, dz=0.0065, len=0.052, grow=0.12,
                  back=0.40, down=0.08, r=0.0013, jitter=0.30, col=(0.82, 0.76, 0.62)),
    ear=([(0.062, -0.566, 0.142), (0.072, -0.558, 0.146), (0.080, -0.548, 0.146), (0.085, -0.537, 0.142), (0.088, -0.529, 0.138)],
         [0.0075, 0.0078, 0.0062, 0.0038, 0.0010], (0.24, 0.18, 0.13)),
    fore=dict(kind="otariid", root=(0.12, -0.330, -0.070), span=0.95, chord=1.10, sweep=1.0, droop=1.1, thick=1.15),
    hind=dict(root=(0.034, 0.520, 0.030), length=0.32, width=0.17, spread=0.20, tilt=0.60, toe=0.09, bilobe=0.06),
    # REST: the wing fore-flipper folded down close against the flank (shorter span, less swept
    # back, curled down) instead of held out, hind flippers brought together - same recipe as
    # zalophus_californianus.py's otariid-type rest flippers
    fore_rest=dict(kind="otariid", root=(0.12, -0.330, -0.070), span=0.49, chord=0.94, sweep=0.45, droop=2.2, thick=1.15),
    hind_rest=dict(root=(0.034, 0.520, 0.030), length=0.32, width=0.17, spread=0.05, tilt=0.80, toe=0.09, bilobe=0.06),
    rest=REST,
    back=(0.20, 0.15, 0.11), flank=(0.33, 0.25, 0.18), belly=(0.48, 0.38, 0.29), flip=(0.16, 0.12, 0.09),
    voxel=0.0056, tris=15000, protect=2.0,
)


def _shells(mb, tree):
    # stout canine tips just showing below the upper lip (no long tusks)
    for sx in (-1, 1):
        p0 = Vector((sx * 0.033, -0.760, 0.064))
        mb.add(nh.tube([tuple(p0), tuple(p0 + Vector((0, 0.003, -0.016))), tuple(p0 + Vector((-sx * 0.002, 0.007, -0.030)))],
                       [0.0080, 0.0068, 0.0015], sides=10), (0.86, 0.80, 0.66))


P["extra_shells"] = _shells

if __name__ == "__main__":
    IM.run_fine(P)
