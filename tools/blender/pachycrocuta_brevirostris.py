"""
Procedural Pachycrocuta brevirostris (giant short-faced hyena, Pliocene to Middle Pleistocene,
~2.6-0.5 Ma, of Africa and Eurasia) for map colonies.

The largest true hyena: 90-100 cm at the shoulder, ~110 kg (large ones ~150 kg), a lioness-sized
Crocuta-plan animal (tools/dossiers/animals/pachycrocuta_brevirostris.md). Proportions follow
Mauricio Anton's skeletal diagram and life restoration and the Crocuta mounts: high, heavy
forequarters, a long well-muscled neck, a back sloping to a low rump, massive limbs with short
distal segments (fore longer than hind), and a very deep, domed skull with a high sagittal crest
and a short, broad, blunt muzzle (brevirostris). Coat (restoration, inferred): tawny, paler below,
dark transverse bars on the flanks, dark spots on the legs, dark muzzle, dark crest along the neck
and a bushy dark-tipped tail. Head and body geometry adapted from dinocrocuta_gigantea.py.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/pachycrocuta_brevirostris.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PachycrocutaBrevirostris.fbx
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import math  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402


# Head profile in head-axis units (fractions of head_len): t along the axis (0 = occiput, 1 = nose),
# top / bottom height of the outline above / below the axis, and half-width. From the NNHM and
# Tianjin D. gigantea skulls (side and three-quarter photos): a high sagittal crest at the back, the
# forehead arched into a dome over the eyes, a very deep mandible, zygomatic breadth ~0.62 L, and a
# short, deep, blunt muzzle (depth ~0.40 L at t 0.8). Pachycrocuta: muzzle shortened ~10% (brevirostris;
# Musee Crozatier and Zhoukoudian skulls).
HEAD = [
    (-0.08, 0.15, -0.14, 0.16),
    (0.04, 0.30, -0.26, 0.27),
    (0.18, 0.41, -0.33, 0.34),
    (0.34, 0.41, -0.34, 0.35),
    (0.48, 0.31, -0.32, 0.28),
    (0.60, 0.22, -0.29, 0.22),
    (0.72, 0.19, -0.275, 0.205),
    (0.83, 0.17, -0.26, 0.195),
    (0.91, 0.135, -0.215, 0.17),
    (0.96, 0.045, -0.12, 0.105),
]


def _catmull(rows, n):
    out = []
    m = len(rows)
    for i in range(m - 1):
        p0, p1, p2, p3 = rows[max(i - 1, 0)], rows[i], rows[i + 1], rows[min(i + 2, m - 1)]
        for k in range(n):
            u = k / n
            out.append(tuple(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u
                                    + (-a + 3 * b - 3 * c + d) * u ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(rows[-1])
    return out


def extra(b, L):
    """Lofted bone-cracker head, heavy forequarters and withers, rounded ears."""
    s = L.s
    sides = 22
    bm = bmesh.new()
    rings = []
    for t, top, bot, w in _catmull(HEAD, 4):
        mid = (top + bot) * 0.5
        hh = (top - bot) * 0.5
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            z = math.sin(a)
            ww = w * (1.0 - 0.20 * max(0.0, -z))   # egg: full width over the cheeks, narrower toward the jaw
            ring.append(bm.verts.new(Vector(L.h(t, math.cos(a) * ww, mid + z * hh))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([r0[k], r0[j], r1[j], r1[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    c = q.colour_of(s, q.COAT)
    b.add(bm, c)
    gy, gz = s.girth
    # deep chest and high, heavy withers: the hyena-like forequarter that makes the back slope down
    b.add(nh.ellipsoid((0, L.ys + 0.06, L.zf - gz * 0.10), (gy * 0.98, s.length * 0.36, gz * 1.22), subdivisions=3), c)
    b.add(nh.ellipsoid((0, L.ys + s.length * 0.14, L.zf + gz * 0.40), (gy * 0.82, s.length * 0.62, gz * 0.85), subdivisions=3), c)
    for sx in (-1, 1):   # shoulder / triceps mass
        b.add(nh.ellipsoid((sx * gy * 0.50, L.ys + 0.02, L.zf + gz * 0.05), (gy * 0.50, 0.15, gz * 0.95),
                           subdivisions=3), c)
    # tucked-up loins: a narrower, shallower waist in front of the rump
    b.add(nh.ellipsoid((0, L.yh - 0.04, L.zh + gz * 0.22), (gy * 0.85, s.length * 0.26, gz * 0.72), subdivisions=3), c)
    # thick neck, deeper below (throat) than the builder tube
    n0, n1 = L.neck0, L.head0
    b.add(nh.tube([tuple(n0 + Vector((0, 0.02, -0.02))), tuple(n0.lerp(n1, 0.55)), tuple(n1 + Vector((0, 0.03, -0.01)))],
                  [s.neck_r[0] * 1.05, s.neck_r[0] * 0.92, s.neck_r[1] * 1.0], sides=16, scale_xy=(0.88, 1.08)), c)
    # robust forearms: taper from elbow to wrist
    r = s.leg_r[0]
    for x, st in ((-gy * 0.62, -s.stride), (gy * 0.62, s.stride * 0.8)):
        elbow = Vector((x, L.ys + r * 0.6, s.leg_f * 0.88))
        wrist = Vector((x, L.ys + st * 0.55, s.leg_f * 0.36))
        b.add(nh.tube([tuple(elbow + Vector((0, 0, r * 0.8))), tuple(elbow.lerp(wrist, 0.45)), tuple(wrist)],
                      [r * 1.3, r * 1.1, r * 0.78], sides=12, scale_xy=(0.9, 1.1)), c)
    # short bushy tail held back and down, the brush darker (restoration)
    root = Vector((0, L.yh + gy * 0.75, L.zh + gz * 0.45))
    pts, rr = [root], [0.045]
    d = Vector((0, 1, 0.15)).normalized()
    for i in range(5):
        d = (d + Vector((0, 0, -0.32))).normalized()
        pts.append(pts[-1] + d * 0.075)
    rr += [0.05, 0.065, 0.075, 0.07, 0.035]
    b.add(nh.tube([tuple(p) for p in pts[:3]], rr[:3], sides=10), c)
    b.add(nh.tube([tuple(p) for p in pts[2:]], rr[2:], sides=10), q.colour_of(s, q.MANE))
    # ears: medium, rounded, upright, set wide at the back of the skull
    e = 0.15
    for sx in (-1, 1):
        base = Vector(L.h(0.10, sx * 0.22, 0.30))
        tip = base + Vector((sx * e * 0.35, e * 0.25, e * 0.85))
        b.add(nh.tube([tuple(base), tuple(base.lerp(tip, 0.5)), tuple(tip)], [e * 0.45, e * 0.40, e * 0.18],
                      sides=10, scale_xy=(1.0, 0.42)), c)


def crest(color):
    """A short darker crest of hair along the top of the neck and withers."""
    def f(co, n, c, s):
        L = q.Layout(s)
        if n.z < 0.55 or abs(co.x) > 0.06:
            return c
        if not (L.head0.y + 0.05 < co.y < L.ys + s.length * 0.45):
            return c
        return nh.lerp(c, color, 0.65 * (1 - abs(co.x) / 0.06))
    return f


def flank_stripes(color, freq=15.0, amount=0.9):
    """Dark transverse stripes over the flanks, rump and upper legs (restoration)."""
    def f(co, n, c, s):
        L = q.Layout(s)
        if co.y < L.ys - 0.05 or co.y > L.yh + 0.12 or co.z < s.leg_h * 0.95 or n.z < -0.30:
            return c
        band = 0.5 + 0.5 * math.sin(co.y * freq * math.tau / 2 + 0.55 * co.z * freq + 0.8 * nh_noise(co))
        return nh.lerp(c, color, amount * nh.smoothstep(0.74, 0.88, band))
    return f


def leg_bars(color, amount=0.6):
    def f(co, n, c, s):
        if not (0.08 < co.z < s.leg_f * 0.9) or abs(co.x) < s.girth[0] * 0.3:
            return c
        band = 0.5 + 0.5 * math.sin(co.z * 22 * math.tau / 2 + co.y * 2.0)
        return nh.lerp(c, color, amount * nh.smoothstep(0.72, 0.9, band))
    return f


def nh_noise(co):
    import mathutils.noise as noise
    return noise.noise(Vector(co) * 4.0)


def mouth(color=(0.10, 0.08, 0.07)):
    """Dark lip line along the muzzle, curving up at the corner of the mouth."""
    def f(co, n, c, s):
        L = q.Layout(s)
        d = Vector(co) - L.hb
        t = d.dot(L.F) / s.head_len
        u = d.dot(L.U) / s.head_len
        if 0.45 < t < 0.97 and abs(d.x) > 0.02:
            lip = -0.13 + 0.06 * nh.smoothstep(0.62, 0.45, t)
            k = 1.0 - min(1.0, abs(u - lip) / 0.03)
            if k > 0:
                return nh.lerp(c, color, k)
        return c
    return f


def nose_and_canines(mb, L, surf):
    p, _n = surf.hit(L.h(0.72, 0, 0.02), L.F)
    mb.add(nh.ellipsoid(tuple(p), (0.03, 0.02, 0.022), subdivisions=2), (0.05, 0.04, 0.04))
    for sx in (-1, 1):   # upper canines, the lower half showing below the lip
        o = Vector(L.h(0.80, sx * 0.09, -0.05))
        lip, _n = surf.hit(o, (0, 0, -1))
        root = lip + Vector((0, 0, 0.02))
        mb.add(q.bent_tube(root, (0, -0.12, -1), 0.042, 0.013, tip_r=0.003, bend=(0, 0.25, 0)),
               nh.horn_gradient(root, root + Vector((0, 0, -0.055)), (0.80, 0.76, 0.64), (0.93, 0.91, 0.85)),
               alpha=nh.IVORY_ALPHA)


DARK = (0.20, 0.14, 0.10)


def underside(color, amount=0.75):
    """Pale greyish belly, throat and inner legs (restoration)."""
    def f(co, n, c, s):
        k = nh.smoothstep(-0.05, -0.6, n.z)
        if co.z < s.leg_f * 0.9 and abs(co.x) < s.girth[0] * 0.75:
            k = max(k, 0.6 * nh.smoothstep(0.3, -0.3, n.x * (1 if co.x > 0 else -1)))
        return nh.lerp(c, color, amount * k)
    return f


def leg_spots(color, amount=0.85):
    """Dark spots on the lower legs (restoration), not bars."""
    sp = q.spots(color, freq=9.0, size=0.30, amount=amount, zmin=0.05)

    def f(co, n, c, s):
        if not (0.06 < co.z < s.leg_f * 0.85) or abs(co.x) < s.girth[0] * 0.3:
            return c
        return sp(co, n, c, s)
    return f


SPEC = q.Spec(
    name="PachycrocutaBrevirostris",
    leg_f=0.50, leg_h=0.38, length=0.74, girth=(0.19, 0.235), belly=0.95,
    leg_r=(0.082, 0.068), leg_taper=0.62, foot="paw", foot_r=1.15, stride=0.12,
    neck_len=0.30, neck_angle=14, neck_r=(0.22, 0.16),
    head_len=0.36, head_r=(0.09, 0.10), snout_r=(0.04, 0.045), head_pitch=18, cranium=1.0, jaw=0.7,
    eye_t=0.44, eye_u=0.8, eye_r=0.024,
    ears="none",
    tail_len=0.0, mane=0.05,
    coat=(0.70, 0.53, 0.32), dark=(0.45, 0.34, 0.22), pale=(0.84, 0.78, 0.66), mane_col=DARK,
    pattern=q.combine(underside((0.80, 0.77, 0.70)), flank_stripes(DARK, freq=14.0, amount=0.9), leg_spots(DARK), crest(DARK),
                      q.face((0.18, 0.13, 0.10), t0=0.56, amount=0.9), mouth()),
    extra=extra, extra_details=nose_and_canines,
    shag=0.005, voxel=0.016, max_tris=4200,
)

if __name__ == "__main__":
    q.main(SPEC)
