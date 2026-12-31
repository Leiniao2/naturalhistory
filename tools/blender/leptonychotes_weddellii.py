"""
Procedural Weddell seal (Leptonychotes weddellii) for map colonies (Swim style).
See tools/dossiers/animals/leptonychotes_weddellii.md.

A bulky true seal (2.5-3.5 m, 400-600 kg) with a small, round, "cat-like" head: short broad
muzzle, short up-curved mouth line (the "smile"), nostrils on top of the nose in a V, big dark
eyes, short pale whiskers, no ear flaps; short clawed fore-flippers against the chest, hind
flippers trailing as a bilobed fan. Dark bluish-grey above with silver-white blotches and
streaks, paler silver-grey belly and face.

Built with build_fine() from imagotaria_downsi.py. Faces -Y, pivot at the body centre.

--rest: the hauled-out pose (LeptonychotesWeddelliiRest.fbx, species.json restModel) - the short
clawed phocid fore-flipper pulled in close against the chest, hind flippers drawn together:
imagotaria_downsi.py's opt-in build_fine(P) "rest" swap (same recipe as mirounga_leonina.py's
phocid rest flippers).

Usage:
  blender --background --python tools/blender/leptonychotes_weddellii.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/LeptonychotesWeddellii.fbx (--rest: …Rest.fbx)
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import imagotaria_downsi as IM  # noqa: E402

REST = "--rest" in sys.argv   # hauled-out pose (…Rest.fbx), opt-in: default behaviour unchanged
NAME = "LeptonychotesWeddelliiRest" if REST else "LeptonychotesWeddellii"

# (y, centre z, half-width, half-height up, half-height down); nose y=-0.80, tail tip +0.575
STATIONS = [
    (-0.806, 0.062, 0.005, 0.005, 0.005),
    (-0.802, 0.062, 0.020, 0.018, 0.020),   # nose pad
    (-0.792, 0.062, 0.036, 0.028, 0.033),
    (-0.776, 0.063, 0.048, 0.035, 0.043),   # whisker pads (short broad muzzle)
    (-0.758, 0.065, 0.052, 0.041, 0.047),
    (-0.738, 0.068, 0.056, 0.050, 0.051),   # orbits
    (-0.716, 0.070, 0.065, 0.060, 0.058),
    (-0.692, 0.069, 0.071, 0.066, 0.064),   # round braincase
    (-0.666, 0.066, 0.075, 0.072, 0.072),
    (-0.640, 0.060, 0.082, 0.080, 0.082),   # occiput: no visible neck
    (-0.600, 0.050, 0.098, 0.096, 0.100),
    (-0.540, 0.036, 0.124, 0.122, 0.128),
    (-0.460, 0.022, 0.152, 0.150, 0.158),
    (-0.360, 0.012, 0.176, 0.172, 0.180),
    (-0.240, 0.006, 0.192, 0.186, 0.194),
    (-0.110, 0.005, 0.196, 0.190, 0.196),   # deepest, bulky mid-trunk
    (0.020, 0.008, 0.186, 0.180, 0.182),
    (0.150, 0.014, 0.160, 0.154, 0.150),
    (0.270, 0.020, 0.124, 0.118, 0.112),
    (0.370, 0.024, 0.090, 0.084, 0.078),
    (0.450, 0.027, 0.062, 0.056, 0.050),    # pelvis
    (0.510, 0.029, 0.040, 0.034, 0.030),    # tail base
    (0.555, 0.030, 0.020, 0.016, 0.014),
    (0.575, 0.030, 0.0, 0.0, 0.0),
]
EYE = (0.046, -0.733, 0.082, 0.0195)
BACK, FLANK, BELLY = (0.15, 0.16, 0.18), (0.32, 0.33, 0.35), (0.60, 0.61, 0.62)

P = dict(
    name=NAME, stations=STATIONS, head_rows=9, face_y=-0.62, head_y=-0.62,
    bumps=[
        ((0.027, -0.786, 0.052), (0.020, 0.017, 0.017), 0.013),   # whisker pads
        ((EYE[0], EYE[1], EYE[2]), 0.013, -0.004),                # orbit socket
        ((0.034, -0.736, 0.102), (0.014, 0.012, 0.008), 0.004),   # soft brow
        ((0.000, -0.752, 0.104), (0.012, 0.014, 0.008), -0.002),  # slight stop
        ((0.000, -0.700, 0.134), 0.030, 0.004),                   # round crown
        ((0.050, -0.712, 0.050), 0.020, 0.005),                   # cheeks
        ((0.000, -0.782, 0.026), (0.016, 0.014, 0.010), 0.004),   # chin
        ((0.0080, -0.800, 0.072), 0.0045, -0.004),                # nostril pits
    ],
    mouth=(-0.799, 0.038, -0.760, 0.052, 0.0030, 0.0036),         # short, up-curved "smile"
    eye=EYE, eye_out=(0.76, -0.50, 0.36), eye_sink=0.72,
    eye_ring=(0.08, 0.08, 0.09), eye_ring_k=0.85,
    nostrils=((0.0078, -0.801, 0.072), (0, 1.0, -0.75), (0.0032, 0.0024, 0.0080), (-0.65, 0.42, 0.0)),
    nose_paint=(-0.795, 0.060, (0.08, 0.08, 0.09)),
    pad=((0.025, -0.784, 0.055), (0.020, 0.018, 0.018), (0.72, 0.72, 0.72), 0.5),
    whiskers=dict(rows=4, cols=5, origin=(0.028, -0.791, 0.062), dy=0.0062, dz=0.0058, len=0.040, grow=0.12,
                  back=0.40, down=0.06, r=0.0010, jitter=0.30, col=(0.86, 0.84, 0.78)),
    ear_hole=(0.062, -0.680, 0.090),
    fore=dict(kind="phocid", root=(0.115, -0.470, -0.085), tip=(0.215, -0.270, -0.190), chord=1.15),
    hind=dict(root=(0.030, 0.495, 0.030), length=0.30, width=0.18, spread=0.20, tilt=0.80, toe=0.05, bilobe=0.18),
    # REST: fore-flipper drawn in close against the flank (shorter reach), hind flippers brought
    # together (lower spread) and laid flatter (higher tilt) - same recipe as mirounga_leonina.py
    fore_rest=dict(kind="phocid", root=(0.115, -0.470, -0.085), tip=(0.157, -0.384, -0.103), chord=0.85),
    hind_rest=dict(root=(0.030, 0.495, 0.030), length=0.30, width=0.18, spread=0.05, tilt=0.95, toe=0.05, bilobe=0.18),
    rest=REST,
    back=BACK, flank=FLANK, belly=BELLY, flip=(0.17, 0.18, 0.20),
    spots=((0.68, 0.69, 0.70), 19.0, 0.22, 0.36, 0.8, True),
    voxel=0.0055, tris=14000, protect=2.0,
)


def _face(co, n, col):
    """pale silvery face and muzzle, the dark wet rim round the eyes stays"""
    if co.y < -0.66:
        k = nh.smoothstep(-0.66, -0.72, co.y)
        col = nh.lerp(col, (0.62, 0.63, 0.64), 0.55 * k * (1 - 0.4 * max(0.0, n.z)))
        ex, ey, ez, er = EYE
        de = math.sqrt((abs(co.x) - ex) ** 2 + (co.y - ey) ** 2 + (co.z - ez) ** 2)
        col = nh.lerp(col, (0.09, 0.09, 0.10), 0.85 * (1 - nh.smoothstep(er * 1.1, er * 1.75, de)))
    return col


P["paint_extra"] = _face

if __name__ == "__main__":
    IM.run_fine(P)
