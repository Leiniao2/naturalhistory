"""
Procedural low-poly Euglypha tuberculata (testate amoeba, Euglyphida) for colony instancing.

An egg-shaped glassy test (shell) lying along Y: a broad rounded fundus at +Y narrowing to a
round mouth at the -Y end. The test is built of neat, overlapping oval silica scales laid in
regular alternating rows (quincunx), each scale a slightly domed plate whose mouthward edge
lifts over the next row, like roof tiles or fish scales; the scales get smaller toward the
mouth. The mouth is edged by a ring of small pointed, toothed apertural scales. The glass is
faked in vertex colour: pale blue-white silica with bright scale rims, tinted greyish where the
cell body fills the back two-thirds of the test, with a large pale nucleus and its dark
nucleolus showing through the top and the bottom; the front third, round the mouth, is clear.
Inside the mouth the grey granular cell shows, and several fine, straight, pointed filopodia
fan out forward from it. The test is tilted slightly mouth-down, the way it crawls. Colour is
in vertex colours (see nh_model).

Usage:
  blender --background --python tools/blender/euglypha_tuberculata.py -- [--render out.png]

Output: Assets/Resources/Models/Species/Euglypha.fbx
About 2 units long (test ~1.45 + filopodia), mouth and filopodia toward -Y.
Pivot at the centre (Drift).
"""

import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402
import nh_fish as nf  # noqa: E402

SEED = 11
TILT = math.radians(12)   # mouth end down
SEGMENTS = 16             # base shell lathe segments (it's mostly hidden under the scales)
ROWS = 10                 # longitudinal rows of body scales
SCALE_SIDES = 14          # vertices round each scale (oval, not hexagonal)

# Outer profile (y, r): fundus at +Y round the egg to the mouth at -Y.
PROFILE = [
    (0.73, 0.0), (0.715, 0.11), (0.66, 0.235), (0.55, 0.335), (0.38, 0.41), (0.18, 0.44),
    (-0.02, 0.43), (-0.20, 0.39), (-0.36, 0.32), (-0.50, 0.245), (-0.61, 0.185),
    (-0.68, 0.155), (-0.72, 0.145),
]
# the lip rolls into the mouth and the cell surface closes the solid inside it
INNER = [(-0.735, 0.13), (-0.725, 0.112), (-0.69, 0.10), (-0.665, 0.065), (-0.655, 0.0)]

GLASS = (0.64, 0.80, 0.84)        # clear silica, pale blue-white
GLASS_EDGE = (0.95, 0.98, 1.00)   # bright scale rims
GLASS_GREEN = (0.62, 0.76, 0.72)  # greenish-grey tint of thicker glass
CELL_SEEN = (0.34, 0.38, 0.39)    # grey cell body through the glass
CELL_DARK = (0.26, 0.29, 0.30)    # granules
NUC = (0.74, 0.80, 0.82)          # pale nucleus
NUC_RIM = (0.20, 0.23, 0.25)      # its envelope
NUCLEOLUS = (0.12, 0.13, 0.15)
GAP = 0.72                        # the base shell (seen in the cracks): the glass a bit darker
CELL = (0.62, 0.63, 0.62)         # the cell inside the mouth
CELL_GRAIN = (0.48, 0.49, 0.48)
POD_BASE = (0.70, 0.72, 0.72)
POD_TIP = (0.90, 0.95, 0.96)
TOOTH = (0.88, 0.95, 0.97)

NUC_Y, NUC_R = 0.34, 0.20         # nucleus (on the axis, seen through top and bottom)
CELL_FRONT = -0.30                # the cell fills the test behind this


def resample(pts, n):
    """Catmull-Rom through the profile, resampled evenly by arc length -> [(y, r)], length."""
    P = [Vector((y, r)) for y, r in pts]
    dense = []
    for i in range(len(P) - 1):
        p0, p1, p2 = P[max(i - 1, 0)], P[i], P[i + 1]
        p3 = P[min(i + 2, len(P) - 1)]
        for k in range(20):
            t = k / 20
            t2, t3 = t * t, t * t * t
            dense.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                                + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    dense.append(P[-1])
    acc = [0.0]
    for a, b in zip(dense, dense[1:]):
        acc.append(acc[-1] + (b - a).length)
    out, j = [], 0
    for i in range(n + 1):
        target = acc[-1] * i / n
        while j < len(dense) - 2 and acc[j + 1] < target:
            j += 1
        t = (target - acc[j]) / max(acc[j + 1] - acc[j], 1e-9)
        out.append(dense[j].lerp(dense[j + 1], t))
    out[0].y = 0.0
    return [(p.x, max(p.y, 0.0)) for p in out], acc[-1]


class Surface:
    """The outer test wall, parametrised by arc length s from the fundus pole and angle phi."""

    def __init__(self):
        self.pts, self.length = resample(PROFILE, 200)

    def _at(self, s):
        n = len(self.pts) - 1
        x = max(0.0, min(n - 1e-6, s / self.length * n))
        i = int(x)
        t = x - i
        (y0, r0), (y1, r1) = self.pts[i], self.pts[i + 1]
        return y0 + (y1 - y0) * t, r0 + (r1 - r0) * t, (y1 - y0), (r1 - r0)

    def radius(self, s):
        return self._at(s)[1]

    def point(self, s, phi):
        """position, outward normal, unit tangent toward the mouth"""
        y, r, dy, dr = self._at(s)
        ln = math.hypot(dy, dr) or 1.0
        dy, dr = dy / ln, dr / ln
        c, sn = math.cos(phi), math.sin(phi)
        pos = Vector((c * r, y, sn * r))
        normal = Vector((c * -dy, dr, sn * -dy)).normalized()
        tang = Vector((c * dr, dy, sn * dr)).normalized()
        return pos, normal, tang


def seen(co, rng_noise=True):
    """What the glass shows at co: the clear test, or the grey cell (and nucleus) behind it."""
    cell = nh.smoothstep(CELL_FRONT - 0.08, CELL_FRONT + 0.10, co.y)
    cell *= 1.0 - nh.smoothstep(0.62, 0.74, co.y) * 0.5  # thinner over the fundus
    g = nh.smoothstep(0.1, 0.6, noise.noise(co * 14.0)) if rng_noise else 0.0
    c = nh.lerp(CELL_SEEN, CELL_DARK, g * 0.6)
    # the nucleus: a pale disc with a dark rim and a dark nucleolus, through top and bottom
    d = math.hypot(co.x, co.y - NUC_Y) / NUC_R
    face = nh.smoothstep(0.15, 0.28, abs(co.z))
    if d < 1.25 and face > 0:
        nuc = nh.lerp(NUC_RIM, NUC, nh.smoothstep(0.72, 0.95, 1.0 - d + 0.62)) if d < 1.0 else NUC_RIM
        nuc = nh.lerp(nuc, NUCLEOLUS, 1.0 - nh.smoothstep(0.28, 0.42, d))
        w = (1.0 - nh.smoothstep(1.0, 1.2, d)) * face
        c = nh.lerp(c, nuc, w)
    glass = nh.lerp(GLASS, GLASS_GREEN, nh.smoothstep(-0.2, 0.6, noise.noise(co * 3.0)) * 0.5)
    return nh.lerp(glass, c, cell * 0.85)


def lathe(profile):
    """Closed surface of revolution around the Y axis (the base wall under the scales)."""
    bm = bmesh.new()
    rings = []
    for y, r in profile:
        if r < 1e-6:
            rings.append([bm.verts.new((0.0, y, 0.0))])
            continue
        rings.append([bm.verts.new((math.cos(a) * r, y, math.sin(a) * r))
                      for a in (k / SEGMENTS * math.tau for k in range(SEGMENTS))])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(SEGMENTS):
                bm.faces.new([a[0], b[k], b[(k + 1) % SEGMENTS]])
        elif len(b) == 1:
            for k in range(SEGMENTS):
                bm.faces.new([a[k], a[(k + 1) % SEGMENTS], b[0]])
        else:
            for k in range(SEGMENTS):
                j = (k + 1) % SEGMENTS
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def base_shell():
    pts, _ = resample(PROFILE, 24)
    inner, _ = resample([PROFILE[-1]] + INNER, 5)
    profile = pts + inner[1:]

    def colour(co, _n):
        r = math.hypot(co.x, co.z)
        if co.y < -0.69 and r < 0.115:  # the cell plugging the mouth
            g = nh.smoothstep(0.2, 0.6, noise.noise(co * 40.0))
            return nh.lerp(CELL, CELL_GRAIN, g * 0.7)
        if co.y < -0.64:  # the bare neck just behind the lip
            return nh.lerp(seen(co), GLASS_EDGE, 0.4)
        return tuple(x * GAP for x in seen(co))
    return lathe(profile), colour


def scale(surf, s0, phi0, half_u, half_v, rng):
    """One oval silica scale on the wall, centred at (s0, phi0): half_u round the test, half_v
    along it. Its mouthward edge lifts (to lie over the next row) and it is gently domed."""
    bm = bmesh.new()
    vcol = {}
    r0 = max(surf.radius(s0), 0.03)
    lift = 0.010 + 0.06 * half_v       # rise of the mouthward edge
    side = 0.006                       # a slight sideways tilt, so neighbours overlap cleanly
    dome = 0.006 + 0.04 * half_v
    tint = rng.uniform(-0.03, 0.03)

    def place(u, v, rho):
        pos, n, _t = surf.point(s0 + v, phi0 + u / r0)
        h = 0.004 + lift * 0.5 * (1.0 + v / half_v) + side * u / half_u + dome * (1.0 - rho * rho)
        return pos + n * h

    centre = bm.verts.new(place(0.0, 0.0, 0.0))
    c_seen = seen(centre.co)
    vcol[centre] = tuple(min(1.0, x * 1.04 + tint) for x in c_seen)
    inner, rim = [], []
    for k in range(SCALE_SIDES):
        a = (k + 0.5) / SCALE_SIDES * math.tau
        cu, cv = math.cos(a), math.sin(a)
        vi = bm.verts.new(place(cu * half_u * 0.68, cv * half_v * 0.68, 0.68))
        vo = bm.verts.new(place(cu * half_u, cv * half_v, 1.0))
        vcol[vi] = tuple(min(1.0, x + tint) for x in seen(vi.co))
        # the rim catches the light: brightest along the free (mouthward) edge
        k_edge = 0.25 + 0.65 * max(0.0, cv) ** 1.3
        vcol[vo] = nh.lerp(seen(vo.co), GLASS_EDGE, k_edge)
        inner.append(vi)
        rim.append(vo)
    n = SCALE_SIDES
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new([centre, inner[k], inner[j]])
        bm.faces.new([inner[k], rim[k], rim[j], inner[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # face outward
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    f = bm.faces[0]
    _p, nrm, _t = surf.point(s0, phi0)
    if f.normal.dot(nrm) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm, vcol


def body_scales(mb, surf, rng):
    """Rows of overlapping scales from the fundus to the mouth, alternating half a scale."""
    s_end = surf.length - 0.035
    s = 0.07
    k = 0
    count = 0
    while s < s_end:
        r = surf.radius(s)
        n = ROWS if s > surf.length * 0.3 else max(5, min(ROWS, round(math.tau * r / 0.19)))
        width = math.tau * r / n
        half_u = width * 0.60
        half_v = max(width * 0.45, 0.05)
        step = half_v * 1.12
        if s + half_v * 0.4 > s_end:
            break
        for j in range(n):
            phi = (j + 0.5 * (k % 2)) / n * math.tau
            bm, vcol = scale(surf, s, phi, half_u, half_v, rng)
            nf.add_colored(mb, bm, vcol, smooth=True)
            count += 1
        s += step
        k += 1
    return count


def tooth(surf, phi, rng, n_teeth):
    """A small pointed apertural scale on the lip, pointing forward and a little inward, its
    tip toothed (a long central point between two small side teeth)."""
    s = surf.length - 0.02
    pos, nrm, tang = surf.point(s, phi)
    r = surf.radius(s)
    w = math.tau * r / n_teeth * 0.62
    L = 0.10
    outline = [(-w * 0.9, -0.06), (w * 0.9, -0.06), (w * 0.95, L * 0.40), (w * 0.62, L * 0.66), (w * 0.48, L * 0.56),
               (w * 0.22, L * 0.80), (0.0, L), (-w * 0.22, L * 0.80), (-w * 0.48, L * 0.56),
               (-w * 0.62, L * 0.66), (-w * 0.95, L * 0.40)]
    bm = nh.flat_panel([(x, y, 0.0) for x, y in outline], thickness=0.008)
    fwd = (tang + Vector((0, -0.9, 0)) - nrm * 0.25).normalized()   # out of the mouth, curling in
    out = (nrm - fwd * nrm.dot(fwd)).normalized()
    across = fwd.cross(out)
    rot = Matrix((across, fwd, out)).transposed().to_4x4()
    nh.transform(bm, Matrix.Translation(pos + nrm * 0.012) @ rot)
    return bm


def filopod(start, direction, length, radius):
    """Fine, straight, pointed filopodium."""
    d = Vector(direction).normalized()
    pts = [Vector(start) + d * (length * t) for t in (0.0, 0.25, 0.65, 1.0)]
    return nh.tube(pts, [radius, radius * 0.75, radius * 0.4, 0.0], sides=5, cap_start=False, cap_end=False)


def build():
    rng = random.Random(SEED)
    surf = Surface()
    mb = nh.MeshBuilder()

    base, col = base_shell()
    mb.add(base, col)
    n_scales = body_scales(mb, surf, rng)
    # one round scale capping the fundus pole
    cap = nh.ellipsoid((0, 0.728, 0), (0.12, 0.022, 0.12), subdivisions=1)
    mb.add(cap, lambda co, n: nh.lerp(seen(co), GLASS_EDGE, nh.smoothstep(0.06, 0.11, math.hypot(co.x, co.z)) * 0.6),
           smooth=False)
    n_teeth = 11
    for j in range(n_teeth):
        mb.add(tooth(surf, (j + 0.25) / n_teeth * math.tau, rng, n_teeth), TOOTH, smooth=False)
    print(f"{n_scales} body scales, {n_teeth} apertural teeth")

    # fine straight filopodia fanning forward (-Y) out of the mouth, a few reaching down
    for ang, spread, length in ((20, 0.30, 0.78), (75, 0.18, 0.62), (130, 0.42, 0.70),
                                (200, 0.25, 0.86), (250, 0.50, 0.58), (290, 0.12, 0.92),
                                (335, 0.38, 0.66)):
        a = math.radians(ang + rng.uniform(-8, 8))
        out = Vector((math.cos(a), 0.0, math.sin(a)))
        start = Vector((0, -0.66, 0)) + out * 0.05
        d = Vector((0, -1, 0)) + out * spread + Vector((0, 0, -0.12))
        body = filopod(start, d, length, 0.016)

        def pcol(co, _n, base=start, ln=length):
            return nh.lerp(POD_BASE, POD_TIP, nh.smoothstep(0.0, ln * 0.7, (co - base).length))
        mb.add(body, pcol)

    obj = mb.to_object("Euglypha", roughness=0.25)
    rot = Matrix.Rotation(TILT, 3, "X")  # mouth end down
    for v in obj.data.vertices:
        v.co = rot @ v.co
    lo = [min(v.co[a] for v in obj.data.vertices) for a in range(3)]
    hi = [max(v.co[a] for v in obj.data.vertices) for a in range(3)]
    for v in obj.data.vertices:
        for a in range(3):
            v.co[a] -= (lo[a] + hi[a]) / 2
    return obj


if __name__ == "__main__":
    nh.run(build, "Euglypha", views=((55, 20), (90, 5), (-20, 35), (0, 10), (0, 89)))
