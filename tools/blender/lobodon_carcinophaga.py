"""
Procedural crabeater seal (Lobodon carcinophaga) for map colonies (Swim style).
See tools/dossiers/animals/lobodon_carcinophaga.md.

A slender true seal (~2.3 m, ~200 kg), more lithe than other Antarctic seals: a longish head with
a long, narrow, pointed and slightly upturned muzzle, flat forehead, large dark eyes set well back,
nostrils on top of the nose tip, short pale whiskers, no ear flaps; fairly long pointed clawed
fore-flippers; hind flippers a bilobed fan. Pale silver-blond to buff (whitish when near the moult),
a little darker and browner along the back, darkening to brown on the flippers and hind end;
faint darker mottling and pale leopard-seal scars on the flanks.

Built with build_fine() from imagotaria_downsi.py. Faces -Y, pivot at the body centre.

--rest: the hauled-out pose (LobodonCarcinophagaRest.fbx, species.json restModel) - the clawed
phocid fore-flipper pulled in close against the chest (shorter reach) instead of held out, hind
flippers drawn together: imagotaria_downsi.py's opt-in build_fine(P) "rest" swap (same recipe as
mirounga_leonina.py's phocid rest flippers).

Usage:
  blender --background --python tools/blender/lobodon_carcinophaga.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/LobodonCarcinophaga.fbx (--rest: …Rest.fbx)
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import imagotaria_downsi as IM  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

REST = "--rest" in sys.argv   # hauled-out pose (…Rest.fbx), opt-in: default behaviour unchanged
NAME = "LobodonCarcinophagaRest" if REST else "LobodonCarcinophaga"

# (y, centre z, half-width, half-height up, half-height down); nose y=-0.80, tail tip +0.60
STATIONS = [
    (-0.806, 0.068, 0.004, 0.004, 0.004),
    (-0.802, 0.069, 0.014, 0.013, 0.015),   # pointed nose pad
    (-0.792, 0.068, 0.022, 0.019, 0.023),
    (-0.775, 0.066, 0.028, 0.023, 0.028),   # narrow whisker pads
    (-0.752, 0.066, 0.032, 0.026, 0.031),   # long rostrum
    (-0.728, 0.068, 0.036, 0.030, 0.034),
    (-0.704, 0.071, 0.042, 0.037, 0.038),   # orbits
    (-0.680, 0.073, 0.051, 0.044, 0.043),
    (-0.654, 0.072, 0.056, 0.049, 0.048),   # braincase, flat forehead
    (-0.626, 0.068, 0.058, 0.053, 0.053),
    (-0.598, 0.062, 0.061, 0.057, 0.059),   # occiput
    (-0.560, 0.054, 0.070, 0.067, 0.071),   # neck
    (-0.505, 0.042, 0.088, 0.086, 0.092),
    (-0.430, 0.028, 0.112, 0.110, 0.118),
    (-0.340, 0.017, 0.134, 0.130, 0.138),
    (-0.230, 0.010, 0.148, 0.143, 0.150),
    (-0.110, 0.008, 0.152, 0.146, 0.152),   # deepest
    (0.020, 0.010, 0.146, 0.140, 0.144),
    (0.150, 0.015, 0.126, 0.120, 0.120),
    (0.270, 0.020, 0.098, 0.092, 0.090),
    (0.370, 0.024, 0.072, 0.066, 0.062),
    (0.450, 0.027, 0.050, 0.045, 0.040),    # pelvis
    (0.515, 0.029, 0.033, 0.028, 0.025),    # tail base
    (0.565, 0.030, 0.017, 0.014, 0.012),
    (0.590, 0.030, 0.0, 0.0, 0.0),
]
EYE = (0.040, -0.696, 0.086, 0.0170)
BACK, FLANK, BELLY = (0.50, 0.44, 0.36), (0.70, 0.65, 0.56), (0.84, 0.82, 0.76)
FLIP = (0.30, 0.25, 0.20)

P = dict(
    name=NAME, stations=STATIONS, head_rows=10, face_y=-0.58, head_y=-0.58,
    bumps=[
        ((0.020, -0.782, 0.060), (0.013, 0.018, 0.012), 0.007),   # whisker pads
        ((EYE[0], EYE[1], EYE[2]), 0.012, -0.004),                # orbit socket
        ((0.030, -0.700, 0.105), (0.013, 0.012, 0.007), 0.003),   # brow
        ((0.000, -0.795, 0.080), (0.008, 0.010, 0.006), 0.002),   # upturned nose tip
        ((0.042, -0.668, 0.058), 0.018, 0.004),                   # cheeks
        ((0.000, -0.772, 0.040), (0.012, 0.016, 0.008), 0.003),   # chin
        ((0.0060, -0.801, 0.079), 0.0038, -0.003),                # nostril pits
    ],
    mouth=(-0.799, 0.054, -0.715, 0.056, 0.0018, 0.0022),         # long gape back towards the eye
    eye=EYE, eye_out=(0.78, -0.46, 0.34), eye_sink=0.72,
    eye_ring=(0.30, 0.26, 0.22), eye_ring_k=0.45,
    nostrils=((0.0060, -0.802, 0.078), (0, 1.0, -0.75), (0.0022, 0.0017, 0.0060), (-0.65, 0.42, 0.0)),
    nose_paint=(-0.797, 0.070, (0.10, 0.08, 0.07)),
    pad=((0.020, -0.780, 0.060), (0.014, 0.020, 0.012), (0.86, 0.84, 0.78), 0.4),
    whiskers=dict(rows=4, cols=5, origin=(0.020, -0.792, 0.066), dy=0.0065, dz=0.0050, len=0.036, grow=0.12,
                  back=0.40, down=0.06, r=0.0009, jitter=0.30, col=(0.88, 0.86, 0.80)),
    ear_hole=(0.050, -0.640, 0.088),
    fore=dict(kind="phocid", root=(0.095, -0.430, -0.080), tip=(0.165, -0.150, -0.180), chord=0.85),
    hind=dict(root=(0.026, 0.505, 0.030), length=0.29, width=0.16, spread=0.20, tilt=0.80, toe=0.05, bilobe=0.18),
    # REST: fore-flipper drawn in close against the flank (shorter reach), hind flippers brought
    # together (lower spread) and laid flatter (higher tilt) - same recipe as mirounga_leonina.py
    fore_rest=dict(kind="phocid", root=(0.095, -0.430, -0.080), tip=(0.124, -0.310, -0.097), chord=0.65),
    hind_rest=dict(root=(0.026, 0.505, 0.030), length=0.29, width=0.16, spread=0.05, tilt=0.95, toe=0.05, bilobe=0.18),
    rest=REST,
    back=BACK, flank=FLANK, belly=BELLY, flip=FLIP,
    spots=((0.52, 0.46, 0.38), 16.0, 0.30, 0.45, 0.35, True),
    voxel=0.0052, tris=13500, protect=2.0,
)


def _extra(co, n, col):
    # browner hind end towards the flippers (crab/07, crab/03)
    col = nh.lerp(col, nh.lerp(FLIP, BACK, 0.5), 0.6 * nh.smoothstep(0.30, 0.52, co.y))
    # pale leopard-seal scars: a few long thin streaks on the flanks
    if -0.45 < co.y < 0.25 and abs(n.z) < 0.6:
        s = noise.noise(Vector((co.x * 3.0, co.y * 26.0, co.z * 60.0)) + Vector((7.3, 2.1, 0.4)))
        col = nh.lerp(col, (0.90, 0.88, 0.84), 0.6 * nh.smoothstep(0.44, 0.52, s))
    return col


def _flip(co, n, col):
    return col


P["paint_extra"] = _extra
P["paint_flip"] = _flip

if __name__ == "__main__":
    IM.run_fine(P)
