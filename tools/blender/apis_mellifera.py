"""
Procedural western honey bee worker (Apis mellifera) in flight, for map swarms.

Dark heart-shaped head with big oval compound eyes and elbowed antennae, a fuzzy
golden-brown thorax (short hair tufts break up the silhouette), and a tear-drop
abdomen banded amber, dark brown and pale hair like an Italian-type worker. Two
pairs of glassy wings raised mid-stroke, jointed legs, and orange pollen loads
packed on the hind legs.
Faces -Y, pivot at the body centre (flier).

Usage:
  blender --background --python tools/blender/apis_mellifera.py -- [--render out.png]

Output: Assets/Resources/Models/Species/HoneyBee.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, Matrix, noise  # noqa: E402

HEAD_COL = (0.08, 0.06, 0.045)
EYE = (0.04, 0.035, 0.035)
EYE_SHEEN = (0.20, 0.17, 0.14)
FACE_HAIR = (0.66, 0.54, 0.34)
FUZZ = (0.64, 0.46, 0.20)        # golden-tan thorax pile
FUZZ_LIGHT = (0.86, 0.72, 0.46)
FUZZ_DARK = (0.30, 0.19, 0.08)
AMBER = (0.80, 0.46, 0.13)
AMBER_DEEP = (0.58, 0.30, 0.09)
BAND_DARK = (0.15, 0.085, 0.04)
PALE_BAND = (0.88, 0.70, 0.40)
LEG = (0.20, 0.13, 0.07)
LEG_JOINT = (0.13, 0.085, 0.045)
POLLEN = (0.98, 0.58, 0.08)
MEMBRANE = (0.66, 0.63, 0.57)    # clear, faintly smoky (see-through: nh_model.WING_ALPHA)
VEIN = (0.12, 0.075, 0.04)       # veins: dark brown, crisp
VEIN_FINE = (0.20, 0.14, 0.08)   # the fading vein ends: a shade lighter
STIGMA = (0.09, 0.055, 0.03)     # pterostigma: darker still

HEAD = Vector((0.0, -0.36, 0.02))
THORAX = Vector((0.0, -0.17, 0.04))
ABD_START = Vector((0.0, -0.05, 0.02))
ABD_LEN = 0.52


def fbm(p, octaves=3):
    """Fractal noise in roughly [-1, 1]."""
    total, amp, freq, norm = 0.0, 1.0, 1.0, 0.0
    for _ in range(octaves):
        total += amp * noise.noise(p * freq)
        norm += amp
        amp *= 0.5
        freq *= 2.1
    return total / norm


def fuzz_displace(bm, amount, scale, mask=None):
    """Pushes vertices along their normals by fine noise: a soft, matted pile instead of needles."""
    bm.normal_update()
    for v in bm.verts:
        k = mask(v.co) if mask else 1.0
        if k > 0.0:
            v.co += v.normal * amount * k * (0.5 + 0.5 * fbm(v.co * scale))


def fuzz_col(base, light, dark, scale=38.0):
    """Noisy pile colour: lighter tips, darker gaps."""
    def col(co, n):
        f = fbm(co * scale + Vector((3.1, 7.7, 1.3)))
        c = nh.lerp(base, light, max(0.0, f) * 1.4) if f > 0 else nh.lerp(base, dark, -f * 1.2)
        return nh.lerp(c, dark, max(0.0, -n.z) * 0.45)
    return col


# ---------------------------------------------------------------- body

def build_head(mb, holoptic=False):
    """holoptic (drone, opt-in): the huge compound eyes wrap up and meet on the crown."""
    # heart-shaped from the front: wide at the eyes, narrowing to the mouth
    def heart(n):
        return 1.0 - 0.18 * max(0.0, -n.z) * (1.0 - abs(n.x))

    head = nh.uv_ellipsoid(HEAD, (0.105, 0.065, 0.105), 16, 10, deform=heart)
    # a little matted fuzz on the crown and back of the head
    fuzz_displace(head, 0.010, 40.0, mask=lambda co: nh.smoothstep(0.02, 0.07, co.z - HEAD.z))
    crown = fuzz_col(nh.lerp(HEAD_COL, FUZZ, 0.45), FACE_HAIR, HEAD_COL)
    mb.add(head, lambda co, n: crown(co, n) if n.z > 0.45 else HEAD_COL)
    for s in (-1, 1):
        c = HEAD + Vector((s * 0.080, 0.004, 0.012))

        def eye_col(co, n):
            return nh.lerp(EYE, EYE_SHEEN, max(0.0, n.z) * 0.6 + max(0.0, -n.y) * 0.3)

        if holoptic:
            c = HEAD + Vector((s * 0.050, 0.000, 0.048))
            mb.add(nh.uv_ellipsoid(c, (0.064, 0.074, 0.118), 12, 10), eye_col)
        else:
            mb.add(nh.uv_ellipsoid(c, (0.040, 0.050, 0.085), 10, 8), eye_col)
    # pale hairy face patch and mandibles
    face = nh.uv_ellipsoid(HEAD + Vector((0, -0.045, 0.000)), (0.055, 0.025, 0.058), 12, 8)
    fuzz_displace(face, 0.008, 45.0)
    mb.add(face, fuzz_col(FACE_HAIR, FUZZ_LIGHT, HEAD_COL, 50.0))
    for s in (-1, 1):
        mb.add(nh.tube([HEAD + Vector((s * 0.030, -0.040, -0.080)), HEAD + Vector((s * 0.012, -0.060, -0.102))],
                       [0.011, 0.006], sides=5), HEAD_COL)
    # three ocelli on the crown
    for x, y in ((0.0, -0.01), (-0.022, 0.012), (0.022, 0.012)):
        z = 0.104
        if holoptic:          # pushed forward and down onto the face by the eyes
            y, z = y - 0.06, 0.07
        mb.add(nh.uv_ellipsoid(HEAD + Vector((x, y, z)), (0.009, 0.009, 0.007), 6, 4), EYE_SHEEN)
    # elbowed antennae: scape up and forward, flagellum bending down and out
    for s in (-1, 1):
        base = HEAD + Vector((s * 0.020, -0.055, 0.035))
        elbow = base + Vector((s * 0.025, -0.060, 0.080))
        tip = elbow + Vector((s * 0.080, -0.120, -0.010))
        mb.add(nh.tube([base, elbow], [0.009, 0.008], sides=5), HEAD_COL)
        mb.add(nh.tube([elbow, elbow.lerp(tip, 0.5) + Vector((0, -0.01, 0.02)), tip],
                       [0.008, 0.008, 0.006], sides=5), HEAD_COL)


def build_thorax(mb, scale=1.0, fuzz=(FUZZ, FUZZ_LIGHT, FUZZ_DARK)):
    # thorax, neck and petiole fused into one soft lump, then given a matted pile
    fb = nh.MeshBuilder()
    fb.add(nh.uv_ellipsoid(THORAX, (0.125 * scale, 0.140 * scale, 0.125 * scale), 16, 12), FUZZ)
    fb.add(nh.uv_ellipsoid(HEAD.lerp(THORAX, 0.55), (0.042, 0.042, 0.042), 8, 6), FUZZ)
    fb.add(nh.uv_ellipsoid(THORAX.lerp(ABD_START, 0.8), (0.035, 0.040, 0.035), 8, 6), FUZZ)
    body = fb.fuse(voxel=0.024, smooth=4)
    fuzz_displace(body, 0.011, 58.0)
    mb.add(body, fuzz_col(*fuzz))


def build_abdomen(mb, length=ABD_LEN, radius=0.150, taper=0.30, sting=True, drop=0.10,
                  amber=(AMBER, AMBER_DEEP), dark_from=4, band_dark=BAND_DARK, pale_band=True, start=ABD_START,
                  blunt=False):
    """Defaults: the worker. Queen and drone (opt-in) change the length, girth, taper and bands."""
    ABD_LEN = length
    ABD_START = start
    AMBER, AMBER_DEEP = amber
    BAND_DARK = band_dark
    n_seg = 6
    steps = 36
    pts, radii = [], []
    for i in range(steps + 1):
        t = i / steps
        pts.append(ABD_START + Vector((0.0, t * ABD_LEN, -drop * t * t)))
        phase = (t * n_seg) % 1.0
        step = 1.0 - 0.07 * nh.smoothstep(0.75, 1.0, phase)  # overlapping tergite edges
        if blunt:   # drone: a broad, round-ended abdomen
            r = radius * math.sin(math.pi * (0.14 + t * 0.86)) ** 0.45 * (1.0 - taper * t)
        else:
            r = radius * math.sin(math.pi * (0.14 + t * 0.86)) ** 0.7 * (1.0 - taper * t)  # tapers to the tip
        radii.append(r * step)
    radii[0] = 0.04
    radii[-1] = 0.0
    abd = nh.tube(pts, radii, sides=14, scale_xy=(1.0, 0.92))
    # fuzzier toward the front, like the pile on the first tergites
    fuzz_displace(abd, 0.010, 42.0,
                  mask=lambda co: 0.35 + 0.65 * (1.0 - nh.smoothstep(0.05, 0.25, co.y - ABD_START.y)))
    pile = fuzz_col(PALE_BAND, FUZZ_LIGHT, AMBER_DEEP, 55.0)
    front = fuzz_col(FUZZ, FUZZ_LIGHT, FUZZ_DARK)

    def col(co, n):
        t = max(0.0, min(0.999, (co.y - ABD_START.y) / ABD_LEN))
        phase = (t * n_seg) % 1.0
        seg = int(t * n_seg)
        if t < 0.06:
            return front(co, n)
        amber = nh.lerp(AMBER, AMBER_DEEP, min(1.0, seg * 0.22))
        if phase < 0.18 and seg >= 1 and pale_band:
            c = pile(co, n)                      # pale hair band at the segment front
        elif phase < 0.70:
            c = nh.lerp(amber, BAND_DARK, 0.85 if seg >= dark_from else 0.0)
        else:
            c = BAND_DARK                        # brown-black hind margin
        f = fbm(co * 60.0)
        c = nh.lerp(c, FUZZ_DARK if f < 0 else FUZZ_LIGHT, abs(f) * 0.18)
        return nh.lerp(c, BAND_DARK, max(0.0, -n.z) * 0.3)

    mb.add(abd, col)
    # sting tip
    end = pts[-1]
    if sting:
        mb.add(nh.tube([end + Vector((0, -0.03, 0.006)), end + Vector((0, 0.025, -0.008))], [0.008, 0.002], sides=4),
           BAND_DARK)


def leg(mb, points, radii, color=LEG):
    return leg_(mb, points, radii, color)


def leg_(mb, points, radii, color=LEG):
    """Segmented leg: a slim tube per segment with darker rounded joints and a blunt foot."""
    for a, b, ra, rb in zip(points, points[1:], radii, radii[1:]):
        mb.add(nh.tube([a, b], [ra, rb], sides=5), color)
    for p, r in zip(points[1:], radii[1:]):
        mb.add(nh.uv_ellipsoid(p, (r * 1.25,) * 3, 5, 3), LEG_JOINT)


def build_legs(mb, pollen=True, reach=1.0):
    """pollen=False (queen, drone: opt-in) leaves off the pollen loads; reach stretches the legs."""
    def leg(mb, points, radii, color=LEG):
        p0 = points[0]
        leg_(mb, [p0 + (p - p0) * reach for p in points], radii, color)
    for s in (-1, 1):
        # front legs tucked forward under the head
        hip = THORAX + Vector((s * 0.040, -0.075, -0.095))
        pts = [hip, hip + Vector((s * 0.045, -0.025, -0.045)), hip + Vector((s * 0.040, -0.085, -0.040)),
               hip + Vector((s * 0.030, -0.120, -0.060))]
        leg(mb, pts, [0.011, 0.0085, 0.007, 0.0055])
        # middle legs folded under the thorax
        hip = THORAX + Vector((s * 0.050, -0.010, -0.105))
        pts = [hip, hip + Vector((s * 0.065, 0.010, -0.040)), hip + Vector((s * 0.050, 0.080, -0.075)),
               hip + Vector((s * 0.040, 0.130, -0.085))]
        leg(mb, pts, [0.011, 0.0085, 0.007, 0.0055])
        # hind legs trailing back under the abdomen, pollen basket on the tibia
        hip = THORAX + Vector((s * 0.055, 0.050, -0.100))
        knee = hip + Vector((s * 0.070, 0.050, -0.045))
        ankle = knee + Vector((s * 0.025, 0.165, -0.060))
        foot = ankle + Vector((s * 0.005, 0.085, -0.010))
        leg(mb, [hip, knee, ankle, foot], [0.012, 0.010, 0.012, 0.006])
        basket = knee.lerp(ankle, 0.62) + Vector((s * 0.014, 0, 0.004))
        if pollen:
            mb.add(nh.uv_ellipsoid(basket, (0.032, 0.046, 0.032), 10, 7,
                               deform=lambda n: 1.0 + 0.06 * math.sin(n.x * 9 + n.y * 7)), POLLEN)


# ---------------------------------------------------------------- wings

# Shared by the other bee, wasp, ant and fly models (melittosphex_burmensis, titanomyrma_gigantea,
# glossina_oligocena, mosquito): their few-celled wings follow their own real vein plan, which
# nh_venation's generic networks don't give, so the veins are laid out by hand in the wing's
# (u, v) space and then made irregular by one smooth random warp (so joints stay joined).

def laid_veins(lines, seed, amp=(0.020, 0.030)):
    """lines: [(control points [(u, v)], width factor)] in a wing's (u, v) space (u root 0 .. tip
    1, v leading edge 0 .. trailing edge 1). Returns [(points [(u, v)], width)]: each run as a
    smooth curve through its points, then all warped by the same smooth noise field (seeded):
    the cells come out uneven and the veins gently bent, not ruled, while veins that meet still
    meet. The leading edge stays on the leading edge."""
    def warp(u, v):
        p = Vector((u * 3.1, v * 3.1, seed * 0.731))
        du = noise.noise(p) + 0.5 * noise.noise(p * 2.3 + Vector((5.2, 1.3, 0)))
        dv = noise.noise(p + Vector((17.0, 3.0, 0))) + 0.5 * noise.noise(p * 2.3 + Vector((9.1, 7.7, 0)))
        keep = nh.smoothstep(0.0, 0.06, v) * nh.smoothstep(0.0, 0.06, 1.0 - v)
        return (max(0.0, u + du * amp[0] * min(1.0, u * 8.0)), min(1.0, max(0.0, v + dv * amp[1] * keep)))

    out = []
    for ctrl, w in lines:
        c = [Vector(q) for q in ctrl]
        c = [c[0] * 2 - c[1]] + c + [c[-1] * 2 - c[-2]]
        pts = []
        for i in range(1, len(c) - 2):
            p0, p1, p2, p3 = c[i - 1], c[i], c[i + 1], c[i + 2]
            k = max(2, int((p2 - p1).length / 0.035))
            for j in range(k):
                t = j / k
                pts.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                  + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        pts.append(c[-2])
        out.append(([warp(q.x, q.y) for q in pts], w))
    return out


def vein_ribbon(points, w0, w1, thickness, normal=(0.0, 0.0, 1.0)):
    """Tapered flat strip along a polyline of 3D points lying in a wing whose face points along
    `normal`: a top and a bottom sheet, no side walls (cheap)."""
    nz = Vector(normal).normalized()
    pts = [Vector(p) for p in points]
    bm = bmesh.new()
    rows = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
        side = d.cross(nz).normalized()
        w = w0 + (w1 - w0) * i / max(len(pts) - 1, 1)
        rows.append([bm.verts.new(q + nz * z) for q in (p + side * w, p - side * w)
                     for z in (thickness / 2, -thickness / 2)])
    for (lt, lb, rt, rb), (lt2, lb2, rt2, rb2) in zip(rows, rows[1:]):
        bm.faces.new([lt, rt, rt2, lt2])
        bm.faces.new([lb, lb2, rb2, rb])
    return bm


def vein_parts(pos, lines, seed, half_width, col, col_fine, thickness=0.006, normal=(0.0, 0.0, 1.0),
               amp=(0.020, 0.030)):
    """[(bmesh, colour)]: the veins `lines` (see laid_veins) as fine ribbons on the wing
    pos(u, v) -> 3D point. Width factor 1 = half_width; thinner veins are paler (col_fine)."""
    parts = []
    for pts, w in laid_veins(lines, seed, amp):
        hw = half_width * (0.35 + 0.65 * min(w, 3.0))
        parts.append((vein_ribbon([pos(u, v) for u, v in pts], hw, hw * 0.75, thickness, normal),
                      nh.lerp(col_fine, col, min(1.0, max(0.0, (w - 0.3) / 0.7)))))
    return parts


# Honey bee venation (Apis mellifera), drawn to scale in wing lengths: x from the root (0) to the
# tip (1), y back from the leading edge. Forewing: the costa and subcosta+radius run close along
# the front to a small dark pterostigma; past it the long, narrow marginal cell reaches nearly to
# the tip, its rounded end clear of the edge. Under it three submarginal cells (the first large,
# the second small and narrowed in front, the third long and oblique with a curved outer vein),
# under those the discoidal cells (the two recurrent veins meeting the 2nd and 3rd submarginals),
# and the medial and cubital cells at the base. The outer third is bare: M and Cu fade out well
# short of the margin. Hindwing: a few veins, and a row of hamuli (hooks) on the leading edge
# that catch the forewing in flight.
APIS_FORE_OUTLINE = [
    (0.0, 0.035), (0.10, 0.020), (0.30, 0.008), (0.50, 0.0), (0.70, 0.0), (0.85, 0.012), (0.93, 0.035),
    (0.975, 0.070), (0.995, 0.110), (0.985, 0.150), (0.95, 0.200), (0.88, 0.250), (0.78, 0.290),
    (0.66, 0.312), (0.54, 0.312), (0.42, 0.292), (0.30, 0.252), (0.20, 0.205), (0.12, 0.160),
    (0.06, 0.120), (0.02, 0.090), (0.0, 0.065),
]
APIS_FORE = [
    ([(0.0, 0.035), (0.15, 0.017), (0.30, 0.008), (0.42, 0.004)], 1.5),             # costa
    ([(0.01, 0.050), (0.15, 0.036), (0.30, 0.025), (0.40, 0.016), (0.43, 0.008)], 1.2),  # Sc + R
    ([(0.48, 0.004), (0.62, 0.003), (0.76, 0.007), (0.86, 0.016), (0.905, 0.032)], 0.8),  # R1 (marginal cell, front)
    ([(0.46, 0.021), (0.555, 0.051), (0.66, 0.064), (0.78, 0.066), (0.87, 0.056), (0.905, 0.032)], 0.8),  # Rs
    ([(0.015, 0.075), (0.12, 0.110), (0.24, 0.150)], 1.1),                           # M + Cu
    ([(0.24, 0.150), (0.27, 0.115), (0.30, 0.085)], 0.9),                            # basal vein
    ([(0.30, 0.085), (0.32, 0.050), (0.335, 0.024)], 0.8),                           # Rs, 1st part
    ([(0.30, 0.085), (0.42, 0.107), (0.53, 0.122)], 0.8),                            # Rs + M
    ([(0.53, 0.122), (0.62, 0.140), (0.78, 0.165)], 0.75),                           # M
    ([(0.78, 0.165), (0.86, 0.188)], 0.3),                                           # M fading out
    ([(0.555, 0.051), (0.54, 0.088), (0.53, 0.122)], 0.6),                           # 1rs-m
    ([(0.615, 0.062), (0.615, 0.100), (0.62, 0.140)], 0.6),                          # 2rs-m
    ([(0.80, 0.065), (0.765, 0.098), (0.755, 0.130), (0.78, 0.165)], 0.6),           # 3rs-m (curved)
    ([(0.24, 0.150), (0.33, 0.200), (0.44, 0.226), (0.58, 0.250), (0.68, 0.264)], 0.75),  # Cu
    ([(0.68, 0.264), (0.745, 0.274)], 0.3),                                          # Cu fading out
    ([(0.585, 0.131), (0.575, 0.190), (0.565, 0.248)], 0.55),                        # 1m-cu (1st recurrent)
    ([(0.70, 0.153), (0.685, 0.210), (0.68, 0.264)], 0.55),                          # 2m-cu (2nd recurrent)
    ([(0.03, 0.095), (0.15, 0.150), (0.275, 0.216)], 0.7),                           # anal vein
    ([(0.29, 0.177), (0.275, 0.216)], 0.6),                                          # cu-a
    ([(0.275, 0.216), (0.39, 0.255), (0.49, 0.282)], 0.3),                           # Cu2 + A fading out
    ([(0.44, 0.226), (0.47, 0.262)], 0.3),                                           # stub under the 1st discoidal
]
# the small dark pterostigma where the subcosta+radius meets the costa
APIS_STIGMA = [(0.400, 0.007), (0.445, 0.001), (0.490, 0.002), (0.494, 0.012), (0.466, 0.026), (0.420, 0.020)]
APIS_HIND_OUTLINE = [
    (0.0, 0.030), (0.20, 0.016), (0.40, 0.006), (0.60, 0.0), (0.78, 0.010), (0.90, 0.035), (0.965, 0.075),
    (0.99, 0.110), (0.965, 0.160), (0.88, 0.210), (0.75, 0.250), (0.60, 0.270), (0.45, 0.265),
    (0.33, 0.250), (0.275, 0.236), (0.245, 0.212), (0.20, 0.216), (0.12, 0.196), (0.05, 0.155),
    (0.012, 0.100), (0.0, 0.060),
]
APIS_HIND = [
    ([(0.0, 0.034), (0.20, 0.024), (0.40, 0.012), (0.52, 0.004)], 1.0),              # C + Sc + R
    ([(0.34, 0.017), (0.50, 0.048), (0.66, 0.060), (0.76, 0.062)], 0.6),             # Rs
    ([(0.76, 0.062), (0.84, 0.066)], 0.3),                                           # Rs fading out
    ([(0.012, 0.068), (0.15, 0.098), (0.30, 0.128)], 0.85),                          # M + Cu
    ([(0.30, 0.128), (0.32, 0.075), (0.34, 0.017)], 0.6),                            # basal vein
    ([(0.30, 0.128), (0.45, 0.150), (0.60, 0.170)], 0.55),                           # M
    ([(0.60, 0.170), (0.71, 0.190)], 0.3),                                           # M fading out
    ([(0.47, 0.152), (0.485, 0.100), (0.50, 0.048)], 0.5),                           # rs-m
    ([(0.30, 0.128), (0.40, 0.178), (0.50, 0.208)], 0.55),                           # Cu
    ([(0.50, 0.208), (0.58, 0.232)], 0.3),                                           # Cu fading out
    ([(0.03, 0.090), (0.13, 0.150), (0.22, 0.188)], 0.5),                            # anal vein
    ([(0.235, 0.140), (0.22, 0.188)], 0.4),                                          # cu-a
]
APIS_HAMULI = (0.47, 0.62, 20)   # along the hindwing's leading edge: from, to (x), count


def build_wing(length, outline, lines, seed, stigma=None, hamuli=None, membrane=MEMBRANE, vein=VEIN,
               vein_fine=VEIN_FINE, stigma_col=STIGMA, vein_w=0.0050, amp=(0.006, 0.004), patches=()):
    """[(bmesh, colour, alpha)] for one right wing, root at the origin, x outward, -y forward:
    a clear, faintly smoky membrane (nh_model.WING_ALPHA, see-through in game) under crisp dark
    veins `lines` (laid_veins, in wing lengths), plus an optional filled pterostigma and a row of
    hamuli (from, to, count) on the leading edge. The other bees, wasps, flies and cicadas with
    hand-laid venation (bombus_terrestris, vespa_mandarinia, ...) pass their own colours, vein
    half-width (in wing lengths), warp amplitude and extra opaque patches [(outline, colour)]."""
    y0 = 0.05  # the root's middle sits on the hinge

    def pos(x, y):
        return Vector((x * length, (y - y0) * length, 0.0))

    parts = [(nh.flat_panel([pos(x, y) for x, y in outline], 0.004), membrane, nh.WING_ALPHA)]
    # a barely bent layout: the Apis wing is very regular, so the shared warp is kept small
    parts += [(bm, c, 1.0) for bm, c in vein_parts(pos, lines, seed, vein_w * length, vein, vein_fine, amp=amp)]
    if stigma:
        parts.append((nh.flat_panel([pos(x, y) for x, y in stigma], 0.0062), stigma_col, 1.0))
    for poly, col in patches:
        parts.append((nh.flat_panel([pos(x, y) for x, y in poly], 0.0058), col, 1.0))
    if hamuli:
        x0, x1, count = hamuli
        for i in range(count):
            x = x0 + (x1 - x0) * i / (count - 1)
            hook = [pos(x, 0.004), pos(x + 0.002, -0.008), pos(x + 0.009, -0.011)]  # forward, then bent outward
            parts.append((vein_ribbon(hook, 0.0016 * length, 0.0009 * length, 0.005), vein, 1.0))
    return parts


def place(parts, mb, mirror, hinge, sweep_deg, lift_deg):
    m = (Matrix.Translation(Vector(hinge))
         @ Matrix.Rotation(math.radians(-lift_deg), 4, "Y")
         @ Matrix.Rotation(math.radians(sweep_deg), 4, "Z"))
    if mirror:
        m = Matrix.Scale(-1, 4, Vector((1, 0, 0))) @ m
    for bm, col, alpha in parts:
        nh.transform(bm, m)
        if mirror:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        mb.add(bm, col, smooth=False, alpha=alpha)


def build():
    mb = nh.MeshBuilder()
    build_head(mb)
    build_thorax(mb)
    build_abdomen(mb)
    build_legs(mb)
    for mirror in (False, True):
        place(build_wing(0.50, APIS_FORE_OUTLINE, APIS_FORE, 11 + mirror, stigma=APIS_STIGMA), mb, mirror,
              hinge=(0.06, -0.19, 0.13), sweep_deg=28, lift_deg=32)
        place(build_wing(0.34, APIS_HIND_OUTLINE, APIS_HIND, 13 + mirror, hamuli=APIS_HAMULI), mb, mirror,
              hinge=(0.06, -0.12, 0.12), sweep_deg=40, lift_deg=26)
    obj = mb.to_object("HoneyBee", roughness=0.5)
    centre = Vector((0.0, -0.08, 0.02))
    for v in obj.data.vertices:
        v.co -= centre
    return obj


# Castes (species.json forms), at true size beside the 12-13 mm worker:
# - queen (18-20 mm): same head and thorax, a long, slender, tapering abdomen reaching well past
#   the wing tips (the wings cover only about half of it), shiny amber-brown with faint darker
#   hind margins and little pale hair; longer legs, no pollen loads (photos: queen-and-workers
#   top views, Apis_mellifera_Queen_side MD Talbot County side view);
# - drone (15-17 mm): heavier, with a big hairy thorax, huge eyes meeting on the crown, a broad
#   blunt abdomen with no sting, dark brown with narrow amber bands, and long wings reaching
#   the abdomen tip (photos: Apis mellifera carnica drone aborning/postnatal).
def build_queen():
    mb = nh.MeshBuilder()
    build_head(mb)
    build_thorax(mb, scale=1.06)
    build_abdomen(mb, length=0.92, radius=0.135, taper=0.30, drop=0.06, amber=((0.72, 0.38, 0.12), (0.62, 0.30, 0.10)),
                  dark_from=99, band_dark=(0.42, 0.20, 0.07), pale_band=False)
    build_legs(mb, pollen=False, reach=1.2)
    for mirror in (False, True):
        place(build_wing(0.50, APIS_FORE_OUTLINE, APIS_FORE, 11 + mirror, stigma=APIS_STIGMA), mb, mirror,
              hinge=(0.06, -0.19, 0.13), sweep_deg=72, lift_deg=6)
        place(build_wing(0.34, APIS_HIND_OUTLINE, APIS_HIND, 13 + mirror, hamuli=APIS_HAMULI), mb, mirror,
              hinge=(0.06, -0.12, 0.12), sweep_deg=76, lift_deg=4)
    obj = mb.to_object("HoneyBeeQueen", roughness=0.45)
    centre = Vector((0.0, 0.05, 0.02))
    for v in obj.data.vertices:
        v.co -= centre
    return obj


def build_drone():
    mb = nh.MeshBuilder()
    build_head(mb, holoptic=True)
    build_thorax(mb, scale=1.25)
    build_abdomen(mb, length=0.62, radius=0.19, taper=0.18, drop=0.08, sting=False, blunt=True,
                  start=ABD_START + Vector((0.0, 0.03, 0.0)),
                  amber=((0.55, 0.34, 0.14), (0.40, 0.24, 0.10)), dark_from=1, band_dark=(0.16, 0.10, 0.05))
    build_legs(mb, pollen=False, reach=1.1)
    for mirror in (False, True):
        place(build_wing(0.66, APIS_FORE_OUTLINE, APIS_FORE, 11 + mirror, stigma=APIS_STIGMA), mb, mirror,
              hinge=(0.08, -0.20, 0.15), sweep_deg=70, lift_deg=8)
        place(build_wing(0.45, APIS_HIND_OUTLINE, APIS_HIND, 13 + mirror, hamuli=APIS_HAMULI), mb, mirror,
              hinge=(0.08, -0.12, 0.14), sweep_deg=74, lift_deg=6)
    obj = mb.to_object("HoneyBeeDrone", roughness=0.5)
    centre = Vector((0.0, -0.04, 0.02))
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__" and "--queen" in sys.argv:
    nh.run(build_queen, "HoneyBeeQueen", background=(0.22, 0.32, 0.20), views=((35, 25), (0, 80), (-90, 8), (180, 15)))
elif __name__ == "__main__" and "--drone" in sys.argv:
    nh.run(build_drone, "HoneyBeeDrone", background=(0.22, 0.32, 0.20), views=((35, 25), (0, 80), (-90, 8), (180, 15)))
elif __name__ == "__main__":
    nh.run(build, "HoneyBee", background=(0.22, 0.32, 0.20), views=((35, 25), (0, 80), (-90, 8), (180, 15)))
