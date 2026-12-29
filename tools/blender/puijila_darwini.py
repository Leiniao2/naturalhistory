"""
Procedural Puijila darwini (Late Oligocene-Early Miocene, ~24-21 Ma, Haughton Crater lake beds,
Devon Island, Arctic Canada) for map colonies (Ground style, walking on four legs).
See tools/dossiers/animals/puijila_darwini.md.

A stem pinniped without flippers: an otter-shaped semi-aquatic carnivore ~1 m long (head and body
~0.65 m, tail ~0.35 m). Long low body on short, robust limbs; large, probably webbed five-toed
feet (hind feet bigger); a long, round, thick-based tapering tail (unspecialised, not a paddle);
a broad, short-snouted, slightly flattened head with whisker pads, a dark nose pad, small eyes
under a low brow and small rounded ear pinnae. Fur colour inferred from river otters: brown,
paler throat and chest.

Adapted from giant_otter.py (fused body parts, crisp details); its helpers are imported
unchanged. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/puijila_darwini.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PuijilaDarwini.fbx
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import giant_otter as GO  # noqa: E402  (Surface, oriented only)
from mathutils import Vector, noise  # noqa: E402

NAME = "PuijilaDarwini"
FUR = (0.22, 0.15, 0.10)
FUR_SHEEN = (0.33, 0.24, 0.16)
FUR_TIP = (0.40, 0.30, 0.20)
PALE = (0.62, 0.52, 0.40)
PAW = (0.12, 0.08, 0.06)
NOSE = (0.04, 0.035, 0.03)
EYE = (0.015, 0.012, 0.01)
WHISKER = (0.80, 0.76, 0.66)
CLAW = (0.18, 0.15, 0.12)

# head landmarks (snout tip at y ~ -0.62)
HEAD_C = (0, -0.490, 0.272)
EYE_P = (0.056, -0.553, 0.290)


def fur(co, n):
    side = nh.smoothstep(0.9, 0.0, n.z)
    c = nh.lerp(FUR, FUR_SHEEN, 0.5 * side)
    c = nh.lerp(c, FUR_TIP, 0.30 * max(0.0, noise.noise(co * 30.0)))
    c = nh.lerp(c, FUR, 0.4 * max(0.0, noise.noise(co * 5.0)))
    # paler throat, chest and lips (river-otter pattern; inferred)
    if co.y < -0.15:
        k = nh.smoothstep(0.0, -0.55, n.z) * nh.smoothstep(-0.15, -0.30, co.y)
        c = nh.lerp(c, PALE, 0.85 * k)
    if co.z < 0.04:
        c = nh.lerp(c, PAW, nh.smoothstep(0.04, 0.015, co.z))
    if co.y < -0.56:
        c = nh.lerp(c, FUR, 0.4)
    return c


def fur_displace(co, n):
    if co.z < 0.035:
        return 0.0
    streak = noise.noise(Vector((co.x * 70.0, co.y * 18.0, co.z * 70.0)))
    return 0.0013 * noise.noise(co * 55.0) + 0.0010 * streak


def torso():
    pts, rs = [], []
    n = 24
    for i in range(n + 1):
        t = -1.0 + 2.0 * i / n                        # -1 chest .. +1 rump
        pts.append((0, 0.30 * t, 0.165 + 0.030 * (1 - t * t) - 0.006 * t))
        rs.append(max(0.0, 0.098 * (1.0 - abs(t) ** 2.4) ** 0.5 * (1.0 - 0.04 * t)))
    return [nh.tube(pts, rs, sides=24, scale_xy=(1.02, 1.0))]


def shoulders_haunches():
    parts = []
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid((sx * 0.045, -0.17, 0.170), (0.058, 0.085, 0.075), segments=18, rings=12))
        parts.append(nh.uv_ellipsoid((sx * 0.050, 0.15, 0.165), (0.062, 0.095, 0.078), segments=18, rings=12))
    return parts


def neck_head():
    x, y, z = HEAD_C
    parts = [
        nh.tube([(0, -0.14, 0.180), (0, -0.24, 0.202), (0, -0.34, 0.232), (0, -0.42, 0.258), (0, -0.465, 0.268)],
                [0.090, 0.086, 0.080, 0.076, 0.072], sides=22),
        # broad, rather flat skull
        nh.uv_ellipsoid((0, y, z + 0.010), (0.078, 0.085, 0.058), segments=26, rings=16),
        # short broad muzzle and chin
        nh.uv_ellipsoid((0, y - 0.092, z - 0.008), (0.048, 0.088, 0.038), segments=22, rings=14),
        nh.uv_ellipsoid((0, y - 0.075, z - 0.034), (0.034, 0.042, 0.022), segments=16, rings=10),
    ]
    for sx in (1, -1):
        parts.append(nh.uv_ellipsoid((sx * 0.025, y - 0.132, z - 0.012), (0.024, 0.030, 0.021), segments=16, rings=10))  # whisker pads
        parts.append(nh.uv_ellipsoid((sx * 0.055, y - 0.012, z - 0.010), (0.038, 0.048, 0.036), segments=16, rings=10))  # cheeks
        parts.append(nh.uv_ellipsoid((sx * 0.040, -0.553, z + 0.044), (0.020, 0.016, 0.008), segments=12, rings=8))  # low brow
    return parts


TOE_TIPS = []


def leg(sx, front):
    """Short robust leg on a large webbed five-toed foot (hind foot longer)."""
    if front:
        top = Vector((sx * 0.058, -0.17, 0.160))
        elbow = Vector((sx * 0.080, -0.160, 0.090))
        wrist = Vector((sx * 0.082, -0.188, 0.038))
        radii = [0.050, 0.036, 0.024, 0.022]
        paw_c = Vector((sx * 0.084, -0.218, 0.014))
        paw_r = (0.034, 0.044, 0.014)
    else:
        top = Vector((sx * 0.060, 0.15, 0.150))
        elbow = Vector((sx * 0.088, 0.115, 0.090))
        wrist = Vector((sx * 0.090, 0.160, 0.040))
        radii = [0.058, 0.040, 0.025, 0.023]
        paw_c = Vector((sx * 0.094, 0.110, 0.014))
        paw_r = (0.040, 0.060, 0.014)
    parts = [nh.tube([top, elbow, wrist, paw_c + Vector((0, 0.010, 0.010))], radii, sides=14),
             nh.uv_ellipsoid(paw_c, paw_r, segments=16, rings=10)]
    outline = []
    for k in range(5):
        a = math.radians(-50 + 25 * k)
        d = Vector((math.sin(a), -math.cos(a), 0))
        tip = paw_c + Vector((d.x * paw_r[0] * 1.5, d.y * paw_r[1] * 1.4, -0.003))
        parts.append(nh.tube([paw_c + Vector((d.x * paw_r[0] * 0.5, d.y * paw_r[1] * 0.5, 0.0)), tip],
                             [0.010, 0.0078], sides=8))
        TOE_TIPS.append((tip, d))
        outline.append(paw_c + Vector((d.x * paw_r[0] * 1.35, d.y * paw_r[1] * 1.25, -0.005)))
    outline.append(paw_c + Vector((0, 0.02, -0.005)))
    parts.append(nh.flat_panel([tuple(p) for p in outline], thickness=0.009))   # webbing
    return parts


def tail():
    """Long, round, thick-based tail tapering to a point, held low (unspecialised, no paddle):
    it sags from the root, its outer half trails just above the ground and swings a little aside."""
    pts = [(0, 0.20, 0.168), (0, 0.30, 0.145), (0.003, 0.40, 0.112), (0.010, 0.50, 0.084), (0.022, 0.60, 0.062),
           (0.036, 0.68, 0.050), (0.048, 0.735, 0.044), (0.054, 0.768, 0.041)]
    rs = [0.068, 0.058, 0.048, 0.038, 0.028, 0.019, 0.010, 0.0]
    return [nh.tube(pts, rs, sides=16)]


def details(surf):
    out = []
    x, y, z = HEAD_C
    base, nrm = surf.snap((0, y - 0.176, z + 0.008))
    out.append((GO.oriented(nh.uv_ellipsoid((0, 0, 0), (0.016, 0.011, 0.005), segments=14, rings=8), nrm, base - nrm * 0.0025), NOSE))
    for sx in (1, -1):
        p, n = surf.snap((sx * 0.008, y - 0.182, z + 0.004))
        out.append((GO.oriented(nh.uv_ellipsoid((0, 0, 0), (0.0045, 0.0028, 0.003), segments=8, rings=5),
                                n, p + n * 0.005, spin=math.radians(sx * 30)), (0.0, 0.0, 0.0)))
    for sx in (1, -1):
        # eyes: small, dark, set under the low brow, looking forward-out
        p, n = surf.snap((sx * EYE_P[0], EYE_P[1], EYE_P[2]))
        out.append((nh.ellipsoid(p - n * 0.0045, (0.0095, 0.0095, 0.0090), subdivisions=2), EYE))
        out.append((nh.ellipsoid(p - n * 0.0045 + (n + Vector((0, -0.4, 0.6))).normalized() * 0.0088,
                                 (0.0014,) * 3, subdivisions=1), (0.9, 0.9, 0.88)))
        # small rounded ear pinnae, low and back on the head
        p, n = surf.snap((sx * 0.072, -0.457, z + 0.046))
        ear = nh.uv_ellipsoid((0, 0, 0), (0.017, 0.007, 0.014), segments=12, rings=8)
        out.append((GO.oriented(ear, Vector((sx, 0.35, 0.25)).normalized(), p, spin=0.0), FUR))
        # whiskers fanning back from the pads
        for k in range(10):
            u = k / 9.0
            p, n = surf.snap((sx * 0.048, y - 0.145 + 0.03 * u, z - 0.004 - 0.022 * u))
            d = (n * 0.5 + Vector((sx * 0.9, 0.35 + 0.2 * u, 0.05 - 0.15 * u))).normalized()
            ln = 0.050 + 0.025 * (1 - u)
            out.append((nh.tube([p - n * 0.002, p + d * ln * 0.55, p + d * ln + Vector((0, 0, -0.008))],
                                [0.0014, 0.0009, 0.0], sides=3), WHISKER))
    for tip, d in TOE_TIPS:
        base = tip + Vector((d.x * 0.002, d.y * 0.002, 0.0))
        out.append((nh.tube([base, base + Vector((d.x * 0.008, d.y * 0.008, -0.007))], [0.0036, 0.0], sides=6), CLAW))
    return out


def build():
    TOE_TIPS.clear()
    body = nh.MeshBuilder()
    parts = torso() + shoulders_haunches() + neck_head() + tail()
    for sx in (1, -1):
        for front in (True, False):
            parts += leg(sx, front)
    for p in parts:
        body.add(p, FUR)
    fused = body.fuse(voxel=0.0075, smooth=5, smooth_factor=0.5, max_tris=11000)
    fused.normal_update()
    for v in fused.verts:
        v.co += v.normal * fur_displace(v.co, v.normal)
    fused.normal_update()
    surf = GO.Surface(fused)
    mb = nh.MeshBuilder()
    extra = details(surf)
    mb.add(fused, color=fur)
    for bm, col in extra:
        mb.add(bm, col)
    obj = mb.to_object(NAME, roughness=0.5)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.30, 0.40, 0.24), views=((35, 25), (-90, 8), (160, 60)))
