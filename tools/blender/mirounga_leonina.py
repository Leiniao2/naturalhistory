"""
Procedural southern elephant seal (Mirounga leonina) for map colonies (Swim style).
See tools/dossiers/animals/mirounga_leonina.md.

Adult bull (main model, 4.5-5.8 m, up to 3.7 t): a vast fat spindle with a massive chest and neck
whose skin forms a thick, creased, scarred "shield"; a broad head with large round black eyes and
the short, inflatable proboscis (shorter than the northern species') hanging from the forehead
over the mouth, its nostrils at the tip; short clawed fore-flippers; big bilobed hind fan.
Grey-brown, paler below, the neck shield pinkish-grey with scars.
--female: the cow (MiroungaLeoninaFemale.fbx, species.json femaleModel; 2.6-3 m, 350-900 kg):
a third of the bull's length, no proboscis, a rounded dog-like face with huge dark eyes, slimmer
neck, brownish grey.

Built with build_fine() from imagotaria_downsi.py. Faces -Y, pivot at the body centre.

--rest: the hauled-out pose (MiroungaLeoninaRest.fbx / MiroungaLeoninaFemaleRest.fbx, species.json
restModel / femaleRestModel) - flat on the belly, slack, fore-flippers tucked in close against the
flank instead of held out, hind flippers drawn together instead of spread: imagotaria_downsi.py's
opt-in build_fine(P) "rest" swap, which just substitutes this script's own fore_rest/hind_rest
dicts for fore/hind for the duration of the build (the body loft itself, already a straight
torpedo resting on its belly, needs no change).

Usage:
  blender --background --python tools/blender/mirounga_leonina.py -- [--female] [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/MiroungaLeonina[Female].fbx (--rest: …Rest.fbx)
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import imagotaria_downsi as IM  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

FEMALE = "--female" in sys.argv
REST = "--rest" in sys.argv        # hauled-out pose (…Rest.fbx), opt-in: default behaviour unchanged
NAME = ("MiroungaLeoninaFemale" if FEMALE else "MiroungaLeonina") + ("Rest" if REST else "")

# (y, centre z, half-width, half-height up, half-height down); muzzle tip y=-0.80
BULL_ST = [
    (-0.806, 0.050, 0.006, 0.006, 0.006),
    (-0.800, 0.050, 0.030, 0.026, 0.030),   # broad muzzle under the proboscis
    (-0.785, 0.050, 0.050, 0.040, 0.046),
    (-0.765, 0.054, 0.062, 0.052, 0.054),   # whisker pads
    (-0.740, 0.060, 0.072, 0.064, 0.062),
    (-0.712, 0.066, 0.082, 0.076, 0.072),   # orbits
    (-0.682, 0.068, 0.094, 0.088, 0.086),
    (-0.650, 0.066, 0.108, 0.100, 0.104),   # head merging into the neck
    (-0.610, 0.060, 0.132, 0.124, 0.134),
    (-0.560, 0.050, 0.164, 0.156, 0.170),   # neck shield
    (-0.480, 0.036, 0.188, 0.180, 0.192),
    (-0.380, 0.024, 0.210, 0.202, 0.214),
    (-0.260, 0.016, 0.222, 0.212, 0.222),   # deepest: chest
    (-0.130, 0.014, 0.218, 0.206, 0.214),
    (0.000, 0.016, 0.204, 0.192, 0.196),
    (0.130, 0.020, 0.176, 0.164, 0.164),
    (0.250, 0.024, 0.148, 0.140, 0.136),
    (0.350, 0.027, 0.106, 0.098, 0.092),
    (0.430, 0.029, 0.072, 0.066, 0.060),    # pelvis
    (0.495, 0.030, 0.046, 0.040, 0.036),    # tail base
    (0.545, 0.031, 0.024, 0.020, 0.018),
    (0.570, 0.031, 0.0, 0.0, 0.0),
]
COW_ST = [
    (-0.806, 0.060, 0.005, 0.005, 0.005),
    (-0.801, 0.060, 0.024, 0.021, 0.024),   # nose pad
    (-0.789, 0.060, 0.038, 0.031, 0.037),
    (-0.770, 0.062, 0.050, 0.040, 0.047),   # whisker pads (short broad muzzle)
    (-0.748, 0.066, 0.058, 0.049, 0.053),
    (-0.724, 0.070, 0.066, 0.060, 0.060),   # orbits
    (-0.698, 0.071, 0.073, 0.068, 0.067),   # round head
    (-0.670, 0.068, 0.078, 0.074, 0.074),
    (-0.638, 0.062, 0.086, 0.082, 0.086),
    (-0.596, 0.052, 0.104, 0.100, 0.108),
    (-0.530, 0.038, 0.134, 0.130, 0.140),
    (-0.440, 0.024, 0.166, 0.162, 0.172),
    (-0.330, 0.014, 0.188, 0.182, 0.192),
    (-0.200, 0.010, 0.198, 0.190, 0.198),   # deepest
    (-0.060, 0.011, 0.194, 0.186, 0.190),
    (0.080, 0.015, 0.172, 0.164, 0.164),
    (0.210, 0.020, 0.138, 0.130, 0.126),
    (0.320, 0.024, 0.102, 0.095, 0.090),
    (0.410, 0.027, 0.070, 0.064, 0.058),
    (0.480, 0.029, 0.045, 0.040, 0.035),
    (0.535, 0.030, 0.023, 0.019, 0.017),
    (0.560, 0.030, 0.0, 0.0, 0.0),
]

if FEMALE:
    EYE = (0.052, -0.718, 0.090, 0.0215)
    BACK, FLANK, BELLY = (0.30, 0.27, 0.23), (0.45, 0.41, 0.35), (0.60, 0.56, 0.49)
    P = dict(
        name=NAME, stations=COW_ST, head_rows=8, face_y=-0.62, head_y=-0.62,
        bumps=[
            ((0.030, -0.778, 0.050), (0.021, 0.020, 0.019), 0.013),   # whisker pads
            ((EYE[0], EYE[1], EYE[2]), 0.015, -0.005),                # orbit
            ((0.038, -0.722, 0.114), (0.016, 0.012, 0.008), 0.004),   # brow
            ((0.000, -0.742, 0.112), (0.014, 0.014, 0.008), -0.003),  # stop
            ((0.056, -0.694, 0.050), 0.020, 0.005),                   # cheeks
            ((0.000, -0.778, 0.022), (0.018, 0.016, 0.010), 0.004),   # chin
            ((0.0095, -0.800, 0.070), 0.005, -0.004),                 # nostril pits
        ],
        mouth=(-0.799, 0.036, -0.752, 0.044, 0.0026, 0.0032),
        eye=EYE, eye_out=(0.74, -0.52, 0.36), eye_sink=0.70,
        eye_ring=(0.10, 0.09, 0.08), eye_ring_k=0.8,
        nostrils=((0.0095, -0.801, 0.070), (0, 1.0, -0.6), (0.0034, 0.0025, 0.0075), (-0.55, 0.40, 0.0)),
        nose_paint=(-0.796, 0.058, (0.12, 0.10, 0.09)),
        pad=((0.030, -0.776, 0.050), (0.020, 0.020, 0.018), (0.55, 0.50, 0.44), 0.4),
        whiskers=dict(rows=4, cols=5, origin=(0.034, -0.788, 0.058), dy=0.0068, dz=0.0062, len=0.042, grow=0.12,
                      back=0.40, down=0.06, r=0.0010, jitter=0.30, col=(0.80, 0.76, 0.68)),
        ear_hole=(0.068, -0.672, 0.090),
        fore=dict(kind="phocid", root=(0.135, -0.440, -0.085), tip=(0.230, -0.230, -0.200), chord=1.15),
        hind=dict(root=(0.030, 0.480, 0.030), length=0.30, width=0.18, spread=0.20, tilt=0.80, toe=0.05, bilobe=0.20),
        # REST: fore-flipper drawn in close against the flank (shorter reach, tucked up rather than
        # hanging down), hind flippers brought together (lower spread) and laid flatter (higher tilt)
        fore_rest=dict(kind="phocid", root=(0.135, -0.440, -0.085), tip=(0.175, -0.350, -0.105), chord=0.85),
        hind_rest=dict(root=(0.030, 0.480, 0.030), length=0.30, width=0.18, spread=0.05, tilt=0.95, toe=0.05, bilobe=0.20),
        rest=REST,
        back=BACK, flank=FLANK, belly=BELLY, flip=(0.24, 0.21, 0.18),
        voxel=0.0055, tris=14000, protect=2.0,
    )
else:
    EYE = (0.064, -0.700, 0.094, 0.0185)
    BACK, FLANK, BELLY = (0.30, 0.27, 0.24), (0.44, 0.40, 0.35), (0.56, 0.52, 0.46)
    SHIELD = (0.58, 0.48, 0.45)
    P = dict(
        name=NAME, stations=BULL_ST, head_rows=7, face_y=-0.63, head_y=-0.63,
        bumps=[
            ((0.040, -0.776, 0.050), (0.024, 0.022, 0.020), 0.012),   # whisker pads either side of the trunk
            ((EYE[0], EYE[1], EYE[2]), 0.015, -0.005),                # orbit
            ((0.050, -0.704, 0.120), (0.018, 0.014, 0.010), 0.006),   # heavy brow
            ((0.070, -0.676, 0.050), 0.026, 0.008),                   # jowls
            ((0.000, -0.770, 0.018), (0.024, 0.020, 0.012), 0.006),   # heavy chin
        ],
        mouth=(-0.798, 0.030, -0.735, 0.040, 0.0028, 0.0034),
        eye=EYE, eye_out=(0.82, -0.40, 0.36), eye_sink=0.70,
        eye_ring=(0.12, 0.10, 0.09), eye_ring_k=0.8,
        nostrils=((0.010, -0.828, 0.032), (0, 0.55, 0.85), (0.0050, 0.0035, 0.0070), (0.9, 0.0, 0.35)),
        pad=((0.040, -0.774, 0.050), (0.022, 0.020, 0.020), (0.52, 0.47, 0.42), 0.4),
        whiskers=dict(rows=4, cols=5, origin=(0.050, -0.784, 0.056), dy=0.0075, dz=0.0068, len=0.048, grow=0.12,
                      back=0.40, down=0.10, r=0.0012, jitter=0.30, col=(0.78, 0.74, 0.66)),
        ear_hole=(0.090, -0.655, 0.094),
        fore=dict(kind="phocid", root=(0.170, -0.420, -0.110), tip=(0.270, -0.210, -0.230), chord=1.25),
        hind=dict(root=(0.030, 0.490, 0.030), length=0.30, width=0.19, spread=0.20, tilt=0.80, toe=0.05, bilobe=0.20),
        fore_rest=dict(kind="phocid", root=(0.170, -0.420, -0.110), tip=(0.210, -0.330, -0.130), chord=0.85),
        hind_rest=dict(root=(0.030, 0.490, 0.030), length=0.30, width=0.19, spread=0.05, tilt=0.95, toe=0.05, bilobe=0.20),
        rest=REST,
        back=BACK, flank=FLANK, belly=BELLY, flip=(0.24, 0.21, 0.19),
        voxel=0.0058, tris=15500, protect=2.0, head_per=8,
    )

    # proboscis: from the forehead between the eyes, over the muzzle, drooping in front of the mouth
    TRUNK = [(0, -0.700, 0.116), (0, -0.738, 0.114), (0, -0.774, 0.102), (0, -0.802, 0.082),
             (0, -0.818, 0.060), (0, -0.824, 0.042), (0, -0.822, 0.030)]
    TRUNK_R = [0.024, 0.031, 0.034, 0.032, 0.028, 0.023, 0.016]

    def _parts(b):
        b.add(nh.tube(TRUNK, TRUNK_R, sides=20, scale_xy=(1.15, 1.0)), (0.5, 0.5, 0.5))
        # transverse wrinkles across the trunk (folds of the relaxed proboscis)
        for k in range(4):
            t = 0.25 + 0.15 * k
            i = int(t * (len(TRUNK) - 1))
            f = t * (len(TRUNK) - 1) - i
            c = Vector(TRUNK[i]).lerp(Vector(TRUNK[i + 1]), f)
            r = TRUNK_R[i] + (TRUNK_R[i + 1] - TRUNK_R[i]) * f
            d = (Vector(TRUNK[i + 1]) - Vector(TRUNK[i])).normalized()
            up = Vector((0, -d.z, d.y))   # perpendicular in the y-z plane, pointing up/out
            pts = []
            for a in range(9):
                ang = math.pi * (a / 8.0)
                pts.append(tuple(c + Vector((math.cos(ang) * r * 1.12, 0, 0)) + up * math.sin(ang) * r * 0.98))
            b.add(nh.tube(pts, [0.0045] * 9, sides=6), (0.5, 0.5, 0.5))
        # neck shield folds: thick creases round the throat and sides of the neck
        for k in range(6):
            y = -0.600 + 0.042 * k
            hw, hd, zc = None, None, None
            for (sy, szc, shw, shu, shd), nxt in zip(BULL_ST, BULL_ST[1:]):
                if sy <= y <= nxt[0]:
                    f = (y - sy) / (nxt[0] - sy)
                    hw = shw + (nxt[2] - shw) * f
                    hd = shd + (nxt[4] - shd) * f
                    zc = szc + (nxt[1] - szc) * f
            pts = []
            for a in range(15):
                ang = math.radians(200 + 140 * a / 14)   # lower half: sides and throat
                pts.append((math.cos(ang) * hw * 0.985, y + 0.006 * math.sin(a), zc + math.sin(ang) * hd * 0.985))
            b.add(nh.tube(pts, [0.016] * 15, sides=8, scale_xy=(1.0, 0.7)), (0.5, 0.5, 0.5))
    P["extra_parts"] = _parts

    def _paint(co, n, col):
        # pinkish scarred neck shield
        k = nh.smoothstep(-0.66, -0.58, co.y) * (1 - nh.smoothstep(-0.36, -0.28, co.y))
        col = nh.lerp(col, SHIELD, 0.45 * k)
        sc = noise.noise(Vector((co.x * 40.0, co.y * 8.0, co.z * 40.0)) + Vector((1.3, 4.4, 2.2)))
        col = nh.lerp(col, (0.70, 0.62, 0.58), 0.5 * k * nh.smoothstep(0.40, 0.50, sc))
        # proboscis: darker grey with dark nostril tip
        if co.y < -0.72 and co.z > 0.03 and abs(co.x) < 0.05:
            col = nh.lerp(col, (0.30, 0.27, 0.25), 0.4)
        return col
    P["paint_extra"] = _paint

if __name__ == "__main__":
    IM.run_fine(P)
