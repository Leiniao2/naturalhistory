"""
Procedural walrus (Odobenus rosmarus) for map colonies (Swim style).
See tools/dossiers/animals/odobenus_rosmarus.md.

Adult bull (~3 m, 1-1.7 t): a vast, thick-skinned body deepest at the chest; a small head on a
massive, creased neck with knobbly "bosses"; the broad, flat-fronted mystacial pad bristling with
rows of short, stiff, cream whiskers; long ivory tusks (upper canines) hanging down and a little
back from under the pad; small eyes set high on the sides; nostrils on top of the muzzle; no ear
flaps; short broad fore-flippers; hind flippers trailing as a fan. Cinnamon to pinkish brown skin
with sparse hair, paler below. Cows look the same apart from being smaller, slimmer and having
thinner, more curved tusks (not modelled separately: the game normalises size).

Built with build_fine() from imagotaria_downsi.py. Faces -Y, pivot at the body centre.

--rest: the hauled-out pose (OdobenusRosmarusRest.fbx, species.json restModel) - the short, broad
fore-flippers folded in flatter against the body, hind flippers drawn together:
imagotaria_downsi.py's opt-in build_fine(P) "rest" swap. Real walruses haul out tusks-down, often
on their side or belly with the tusks resting on the ground, which would need the whole body
tilted/rotated (new pose code, not just flipper data) - kept here instead in the same belly-down
posture as the other pinnipeds, just with the (already short) flippers tucked in further; the
tusks (fixed to the head, drawn by _shells below) are unaffected either way, hanging the same.

Usage:
  blender --background --python tools/blender/odobenus_rosmarus.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/OdobenusRosmarus.fbx (--rest: …Rest.fbx)
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import imagotaria_downsi as IM  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

REST = "--rest" in sys.argv   # hauled-out pose (…Rest.fbx), opt-in: default behaviour unchanged
NAME = "OdobenusRosmarusRest" if REST else "OdobenusRosmarus"
IVORY = (0.88, 0.82, 0.66)

# (y, centre z, half-width, half-height up, half-height down); pad front y=-0.80
STATIONS = [
    (-0.806, 0.040, 0.012, 0.010, 0.010),
    (-0.803, 0.042, 0.060, 0.036, 0.050),   # flat, broad front of the mystacial pad
    (-0.793, 0.044, 0.076, 0.046, 0.062),
    (-0.776, 0.048, 0.082, 0.054, 0.068),   # mystacial pad
    (-0.752, 0.055, 0.080, 0.062, 0.068),
    (-0.728, 0.064, 0.074, 0.070, 0.066),   # muzzle top rising to the forehead
    (-0.700, 0.070, 0.078, 0.076, 0.072),   # orbits
    (-0.668, 0.070, 0.090, 0.086, 0.084),
    (-0.630, 0.064, 0.112, 0.106, 0.112),   # neck
    (-0.580, 0.054, 0.146, 0.138, 0.152),
    (-0.500, 0.040, 0.190, 0.182, 0.198),
    (-0.400, 0.028, 0.220, 0.212, 0.228),
    (-0.280, 0.020, 0.234, 0.224, 0.238),   # deepest: chest
    (-0.150, 0.018, 0.230, 0.218, 0.230),
    (-0.010, 0.020, 0.212, 0.200, 0.206),
    (0.120, 0.024, 0.180, 0.168, 0.166),
    (0.240, 0.027, 0.138, 0.128, 0.122),
    (0.340, 0.029, 0.098, 0.090, 0.084),
    (0.420, 0.030, 0.066, 0.060, 0.054),    # pelvis
    (0.485, 0.031, 0.042, 0.036, 0.032),    # tail base
    (0.535, 0.032, 0.020, 0.017, 0.015),
    (0.560, 0.032, 0.0, 0.0, 0.0),
]
EYE = (0.066, -0.698, 0.096, 0.0125)
BACK, FLANK, BELLY = (0.44, 0.29, 0.21), (0.58, 0.40, 0.30), (0.64, 0.47, 0.38)
PINK = (0.72, 0.50, 0.42)

P = dict(
    name=NAME, stations=STATIONS, head_rows=7, face_y=-0.62, head_y=-0.62, head_per=8,
    bumps=[
        ((0.040, -0.788, 0.028), (0.036, 0.024, 0.036), 0.014),   # the two lobes of the mystacial pad
        ((0.000, -0.800, 0.040), (0.020, 0.010, 0.030), -0.004),  # shallow groove down the pad midline
        ((EYE[0], EYE[1], EYE[2]), 0.010, -0.003),                # small orbit
        ((0.052, -0.700, 0.110), (0.016, 0.012, 0.008), 0.005),   # brow lump over the eye
        ((0.070, -0.670, 0.050), 0.024, 0.006),                   # cheeks
        ((0.000, -0.760, -0.006), (0.020, 0.020, 0.012), 0.004),  # lower lip / chin
    ],
    mouth=(-0.790, 0.004, -0.725, 0.010, 0.0024, 0.0032),
    eye=EYE, eye_out=(0.86, -0.30, 0.42), eye_sink=0.55,
    eye_col=(0.12, 0.05, 0.04), eye_ring=(0.55, 0.28, 0.24), eye_ring_k=0.7,
    nostrils=((0.018, -0.794, 0.092), (0, 0.6, -0.8), (0.0110, 0.0060, 0.0065), (0.6, 0.0, 0.45)),
    ear_hole=(0.086, -0.660, 0.094),
    fore=dict(kind="otariid", root=(0.140, -0.400, -0.090), span=0.58, chord=0.90, sweep=1.2, droop=1.3, thick=1.3),
    hind=dict(root=(0.032, 0.490, 0.030), length=0.29, width=0.19, spread=0.20, tilt=0.80, toe=0.07, bilobe=0.08),
    # REST: the already-short fore-flipper folded flatter against the body (less span/sweep, more
    # droop), hind flippers brought together - same recipe as the other otariid-type rest flippers
    fore_rest=dict(kind="otariid", root=(0.140, -0.400, -0.090), span=0.30, chord=0.77, sweep=0.54, droop=2.6, thick=1.3),
    hind_rest=dict(root=(0.032, 0.490, 0.030), length=0.29, width=0.19, spread=0.05, tilt=0.95, toe=0.07, bilobe=0.08),
    rest=REST,
    back=BACK, flank=FLANK, belly=BELLY, flip=(0.38, 0.26, 0.19),
    voxel=0.0058, tris=15000, protect=2.0,
)


def _station(y):
    for a, b in zip(STATIONS, STATIONS[1:]):
        if a[0] <= y <= b[0]:
            f = (y - a[0]) / (b[0] - a[0])
            return [a[i] + (b[i] - a[i]) * f for i in range(5)]
    return list(STATIONS[-1])


def _parts(b):
    """creases round the neck and shoulders, and the knobbly bosses of the bull's neck"""
    for k in range(7):
        y = -0.610 + 0.040 * k
        _, zc, hw, hu, hd = _station(y)
        pts = []
        for a in range(19):
            ang = math.radians(195 + 150 * a / 18)
            pts.append((math.cos(ang) * hw * 0.985, y + 0.006 * math.sin(a * 1.3), zc + math.sin(ang) * hd * 0.985))
        b.add(nh.tube(pts, [0.012] * 19, sides=8, scale_xy=(1.0, 0.55)), (0.5, 0.5, 0.5))
    for k in range(18):   # bosses: low rounded knobs on the upper neck and shoulders
        h1 = math.sin(k * 12.9898) * 43758.5453
        h2 = math.sin(k * 78.233) * 24634.6345
        u, v = h1 - math.floor(h1), h2 - math.floor(h2)
        y = -0.60 + 0.30 * u
        _, zc, hw, hu, hd = _station(y)
        ang = math.radians(20 + 140 * v)
        p = (math.cos(ang) * hw * 0.97, y, zc + math.sin(ang) * hu * 0.97)
        b.add(nh.ellipsoid(p, (0.022, 0.022, 0.010), subdivisions=2), (0.5, 0.5, 0.5))


def _paint(co, n, col):
    # pinkish, blotchy skin (old bulls nearly pink), sparse-haired
    m = noise.noise(co * 9.0 + Vector((2.0, 5.0, 1.0)))
    col = nh.lerp(col, PINK, 0.45 * nh.smoothstep(-0.1, 0.4, m) * nh.smoothstep(-0.2, 0.4, -co.y))
    # deep transverse skin wrinkles on the neck and fore body
    w = noise.noise(Vector((co.x * 5.0, co.y * 55.0, co.z * 5.0)))
    col = nh.lerp(col, (0.30, 0.19, 0.14), 0.35 * nh.smoothstep(0.15, 0.45, w) * nh.smoothstep(0.05, -0.25, co.y))
    # the pad: pale, bristly
    if co.y < -0.76 and co.z < 0.08:
        col = nh.lerp(col, (0.66, 0.52, 0.42), 0.5)
    return col


def _shells(mb, tree):
    # tusks: long ivory upper canines hanging down and a little back from under the pad
    for sx in (-1, 1):
        r0 = Vector((sx * 0.034, -0.772, 0.010))
        pts, rad = [], []
        for i in range(9):
            t = i / 8.0
            pts.append(tuple(r0 + Vector((-sx * 0.010 * t, 0.075 * t * t + 0.012 * t, -0.250 * t))))
            rad.append(0.0135 * (1 - 0.55 * t) if i < 8 else 0.0035)
        mb.add(nh.tube(pts, rad, sides=12), IVORY)
    # bristles: rows of short, stiff, cream whiskers on the front and sides of the pad
    wcol = (0.90, 0.84, 0.68)
    n = 0
    for row in range(11):
        z = -0.016 + 0.0075 * row
        for k in range(-9, 10):
            x = 0.0085 * k + (0.004 if row % 2 else 0.0)
            if abs(x) < 0.006:
                continue
            hit = tree.ray_cast(Vector((x, -0.90, z)), Vector((0, 1, 0)))
            if hit[0] is None or hit[0].y > -0.755:
                continue
            p0 = hit[0] + Vector((0, 0.0015, 0))
            nrm = hit[1]
            d = (nrm + Vector((0, -0.2, -0.45))).normalized()
            ln = 0.010 + 0.003 * (row % 3) + 0.003 * min(abs(k), 5) / 5
            mb.add(nh.tube([tuple(p0), tuple(p0 + d * ln * 0.5 + Vector((0, 0, -0.002))), tuple(p0 + d * ln)],
                           [0.0013, 0.0010, 0.0002], sides=4), wcol)
            n += 1


P["extra_parts"] = _parts
P["paint_extra"] = _paint
P["extra_shells"] = _shells

if __name__ == "__main__":
    IM.run_fine(P)
