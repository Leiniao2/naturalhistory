"""
Procedural California sea lion (Zalophus californianus) for map colonies (Swim style, fore-flipper
"flight"). See tools/dossiers/animals/zalophus_californianus.md.

Adult male (main model, ~2.4 m, ~350 kg): robust neck, chest and shoulders, a high domed forehead
(sagittal crest) tufted with pale hairs, dark brown coat with a paler tan muzzle; long dark
wing-like fore-flippers, small rolled ear pinnae, long narrow muzzle with long pale whiskers.
--female: the cow (ZalophusCalifornianusFemale.fbx, species.json femaleModel, ~2 m, ~100 kg):
slimmer, slender neck, flat forehead with no crest, tawny/golden-brown coat, paler belly.

Built with build_fine() from imagotaria_downsi.py. Faces -Y, pivot at the body centre.

--rest: the hauled-out pose (ZalophusCalifornianusRest.fbx / …FemaleRest.fbx, species.json
restModel / femaleRestModel) - reclined, the long otariid fore-flippers folded in close against
the flank instead of held out like wings, hind flippers drawn together: imagotaria_downsi.py's
opt-in build_fine(P) "rest" swap of this script's own fore_rest/hind_rest dicts for fore/hind.

Usage:
  blender --background --python tools/blender/zalophus_californianus.py -- [--female] [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/ZalophusCalifornianus[Female].fbx (--rest: …Rest.fbx)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import imagotaria_downsi as IM  # noqa: E402

FEMALE = "--female" in sys.argv
REST = "--rest" in sys.argv         # hauled-out pose (…Rest.fbx), opt-in: default behaviour unchanged
NAME = ("ZalophusCalifornianusFemale" if FEMALE else "ZalophusCalifornianus") + ("Rest" if REST else "")

# (y, centre z, half-width, half-height up, half-height down); snout y=-0.80
MALE_ST = [
    (-0.803, 0.100, 0.006, 0.006, 0.006),
    (-0.798, 0.100, 0.021, 0.019, 0.021),   # nose pad
    (-0.786, 0.100, 0.031, 0.027, 0.033),
    (-0.765, 0.101, 0.040, 0.032, 0.040),   # whisker pads
    (-0.738, 0.103, 0.043, 0.036, 0.042),
    (-0.708, 0.108, 0.046, 0.042, 0.042),
    (-0.678, 0.114, 0.053, 0.052, 0.047),   # stop, orbits
    (-0.645, 0.118, 0.064, 0.064, 0.055),   # forehead rising to the crest
    (-0.610, 0.118, 0.070, 0.074, 0.063),   # sagittal crest
    (-0.575, 0.110, 0.074, 0.078, 0.070),
    (-0.540, 0.098, 0.080, 0.082, 0.078),   # occiput / throat
    (-0.500, 0.086, 0.088, 0.090, 0.088),   # thick neck
    (-0.455, 0.073, 0.102, 0.104, 0.104),
    (-0.390, 0.055, 0.128, 0.130, 0.132),
    (-0.320, 0.038, 0.152, 0.154, 0.158),   # massive shoulders
    (-0.240, 0.025, 0.168, 0.170, 0.176),
    (-0.150, 0.018, 0.172, 0.172, 0.180),   # chest, deepest
    (-0.050, 0.017, 0.162, 0.160, 0.166),
    (0.060, 0.019, 0.142, 0.138, 0.140),
    (0.180, 0.023, 0.112, 0.108, 0.106),
    (0.300, 0.027, 0.080, 0.076, 0.072),
    (0.400, 0.029, 0.058, 0.054, 0.050),    # pelvis
    (0.480, 0.031, 0.042, 0.037, 0.034),
    (0.550, 0.033, 0.029, 0.024, 0.021),    # tail base
    (0.610, 0.034, 0.016, 0.013, 0.011),
    (0.650, 0.035, 0.006, 0.005, 0.005),
    (0.660, 0.035, 0.0, 0.0, 0.0),
]
FEMALE_ST = [
    (-0.803, 0.098, 0.005, 0.005, 0.005),
    (-0.798, 0.098, 0.019, 0.018, 0.019),
    (-0.786, 0.098, 0.028, 0.025, 0.030),
    (-0.765, 0.099, 0.036, 0.029, 0.036),
    (-0.738, 0.101, 0.039, 0.032, 0.038),
    (-0.708, 0.105, 0.042, 0.037, 0.038),
    (-0.678, 0.109, 0.049, 0.045, 0.043),   # orbits
    (-0.645, 0.111, 0.058, 0.052, 0.049),
    (-0.610, 0.109, 0.062, 0.056, 0.054),   # braincase, smooth flat forehead
    (-0.575, 0.102, 0.062, 0.058, 0.058),
    (-0.540, 0.093, 0.061, 0.060, 0.061),
    (-0.500, 0.083, 0.064, 0.065, 0.067),   # slender neck
    (-0.455, 0.071, 0.076, 0.078, 0.082),
    (-0.390, 0.054, 0.100, 0.102, 0.108),
    (-0.320, 0.037, 0.124, 0.126, 0.134),
    (-0.240, 0.025, 0.144, 0.146, 0.154),
    (-0.150, 0.018, 0.154, 0.154, 0.162),
    (-0.050, 0.017, 0.152, 0.150, 0.156),
    (0.060, 0.019, 0.138, 0.134, 0.136),
    (0.180, 0.023, 0.110, 0.106, 0.104),
    (0.300, 0.027, 0.080, 0.076, 0.072),
    (0.400, 0.029, 0.058, 0.054, 0.050),
    (0.480, 0.031, 0.042, 0.037, 0.034),
    (0.550, 0.033, 0.029, 0.024, 0.021),
    (0.610, 0.034, 0.016, 0.013, 0.011),
    (0.650, 0.035, 0.006, 0.005, 0.005),
    (0.660, 0.035, 0.0, 0.0, 0.0),
]

if FEMALE:
    EYE = (0.044, -0.676, 0.121, 0.021)
    COL = dict(back=(0.36, 0.25, 0.15), flank=(0.50, 0.37, 0.23), belly=(0.66, 0.53, 0.36), flip=(0.16, 0.12, 0.09))
    PADC = (0.62, 0.50, 0.36)
else:
    EYE = (0.048, -0.677, 0.126, 0.0215)
    COL = dict(back=(0.12, 0.085, 0.06), flank=(0.22, 0.16, 0.11), belly=(0.36, 0.27, 0.19), flip=(0.09, 0.07, 0.055))
    PADC = (0.50, 0.38, 0.26)

P = dict(
    name=NAME, stations=FEMALE_ST if FEMALE else MALE_ST, head_rows=11, face_y=-0.53, head_y=-0.54,
    bumps=[
        ((0.032, -0.770, 0.088), (0.020, 0.028, 0.018), 0.012),   # whisker pads
        ((EYE[0], EYE[1], EYE[2]), 0.014, -0.004),                # orbit socket
        ((0.036, -0.681, EYE[2] + 0.022), (0.015, 0.014, 0.010), 0.005),   # brow
        ((0.000, -0.702, 0.140), (0.014, 0.020, 0.010), -0.003 if FEMALE else -0.004),   # stop
        ((0.000, -0.625, 0.168), 0.026, 0.004),                   # forehead
        ((0.054, -0.634, 0.094), 0.022, 0.006),                   # cheek
        ((0.000, -0.748, 0.067), 0.020, 0.004),                   # chin
    ] + ([] if FEMALE else [
        ((0.000, -0.612, 0.192), (0.030, 0.046, 0.020), 0.014),   # sagittal crest: high domed forehead
    ]),
    mouth=(-0.792, 0.085, -0.692, 0.080, 0.0022, 0.0035),
    eye=EYE, eye_out=(0.80, -0.42, 0.30), eye_sink=0.78,
    nostrils=((0.0100, -0.800, 0.105), (0, 1, 0), (0.0048, 0.0016, 0.0034), (0.0, 0.45, 0.0)),
    nose_paint=(-0.794, 0.088, (0.05, 0.04, 0.035)),
    pad=((0.032, -0.768, 0.092), (0.022, 0.034, 0.024), PADC, 0.55 if FEMALE else 0.75),
    whiskers=dict(rows=5, cols=6, origin=(0.032, -0.788, 0.100), dy=0.0085, dz=0.0062, len=0.064, grow=0.15,
                  back=0.45, down=0.04, r=0.0010, jitter=0.35, col=(0.84, 0.80, 0.70)),
    ear=([(0.050, -0.594, 0.136), (0.060, -0.585, 0.140), (0.069, -0.573, 0.140), (0.075, -0.560, 0.136), (0.078, -0.550, 0.131)],
         [0.0075, 0.0078, 0.0062, 0.0040, 0.0010], COL["flank"]) if FEMALE else
        ([(0.054, -0.594, 0.138), (0.065, -0.585, 0.143), (0.075, -0.573, 0.144), (0.082, -0.560, 0.141), (0.086, -0.550, 0.137)],
         [0.0080, 0.0083, 0.0068, 0.0043, 0.0011], tuple(c * 1.15 for c in COL["flank"])),
    fore=dict(kind="otariid", root=(0.08, -0.315, -0.040), span=1.0, chord=1.0),
    hind=dict(root=(0.035, 0.540, 0.030), length=0.34, width=0.15, spread=0.20, tilt=0.55, toe=0.10, bilobe=0.04),
    # REST: the long wing-like fore-flipper folded in close against the flank (shorter span, less
    # swept back, curled well down against the body) instead of held out; hind flippers together
    fore_rest=dict(kind="otariid", root=(0.08, -0.315, -0.040), span=0.52, chord=0.85, sweep=0.45, droop=2.0),
    hind_rest=dict(root=(0.035, 0.540, 0.030), length=0.34, width=0.15, spread=0.05, tilt=0.75, toe=0.10, bilobe=0.04),
    rest=REST,
    voxel=0.0050, tris=16000, protect=2.0, **COL,
)

if not FEMALE:
    import math
    from mathutils import Vector

    def _crest(co, n, col):
        """pale tan tuft of hairs on the male's crest"""
        if co.y < -0.52:
            d = math.sqrt((co.x / 0.034) ** 2 + ((co.y + 0.605) / 0.05) ** 2)
            k = (1 - nh.smoothstep(0.5, 1.2, d)) * nh.smoothstep(0.3, 0.8, n.z)
            col = nh.lerp(col, (0.55, 0.45, 0.32), 0.7 * k)
        return col
    P["paint_extra"] = _crest

if __name__ == "__main__":
    IM.run_fine(P)
