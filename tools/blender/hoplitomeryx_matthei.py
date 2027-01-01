"""
Procedural Hoplitomeryx matthei (Late Miocene island of Gargano, Italy) for map
colonies: the "prongdeer", a small island ruminant.

A roe-deer-sized ruminant with five horns - one long horn up the middle of the
nose and a pair of horns above each eye - and long sabre-like upper canines
like a musk deer. Russet brown coat, pale belly.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--rest: the lying-down pose (HoplitomeryxMattheiRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism);
this script's own head/horns (extra=body_shape) are placed through nh_neo_quad's own Layout, so
they settle down with the rest of the body with no separate change.

Usage:
  blender --background --python tools/blender/hoplitomeryx_matthei.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/HoplitomeryxMatthei.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402,F401
import nh_neo_quad as q  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged


# ---------------------------------------------------------------- face
# Duiker-like face (face rework 2026-12-14) from the Simeonovski life head (Orgebin et al. 2025 fig. 1e,
# profile), the Anton head (three-quarter front), the skull casts IGF 2954 V and RGM 260965, and head-on /
# profile photos of the living look-alikes (common duiker, iNaturalist 125890150; Siberian musk deer,
# iNaturalist 17739097): a short wedge head, broad across the orbits (the horn-bearing rims), deep cranium,
# the big eyes on the sides at the widest point under the supraorbital horns, a straight nasal line
# tapering to a slender, pointed muzzle with a bulging dark nose pad and comma nostrils, the mouth line low
# on the muzzle, pale lips and chin, a deep rounded lower jaw, the sabre canines coming out from under the
# upper lip, and big leaf ears up and out behind the horns.

# (t along the head axis, half-width, top, bottom, lower-half width factor), all in head lengths
HEAD_ROWS = (
    (-0.04, 0.17, 0.17, -0.24, 0.90), (0.06, 0.21, 0.215, -0.31, 0.88), (0.17, 0.235, 0.225, -0.345, 0.82),
    (0.29, 0.240, 0.200, -0.335, 0.76), (0.40, 0.195, 0.168, -0.29, 0.76), (0.51, 0.155, 0.142, -0.25, 0.78),
    (0.62, 0.130, 0.128, -0.232, 0.80), (0.73, 0.112, 0.115, -0.207, 0.84), (0.83, 0.102, 0.108, -0.190, 0.86),
    (0.90, 0.100, 0.105, -0.180, 0.86), (0.95, 0.095, 0.098, -0.163, 0.86), (0.985, 0.078, 0.080, -0.128, 0.86),
    (1.008, 0.045, 0.042, -0.068, 0.86))
NOSE = (0.09, 0.08, 0.08)
LIP = (0.86, 0.82, 0.74)
EAR = 0.150                                         # ear length (~0.56 head lengths)
EAR_SET = ((0.03, 0.17, 0.13), (0.62, 0.38, 0.72))   # base (t, side, up) and direction (out, back, up)


def _row(t):
    rows = HEAD_ROWS
    for a, c in zip(rows, rows[1:]):
        if a[0] <= t <= c[0]:
            k = (t - a[0]) / (c[0] - a[0])
            return tuple(x + (y - x) * k for x, y in zip(a, c))
    return rows[0] if t < rows[0][0] else rows[-1]


def head_loft(b, L):
    """The head as one loft of egg-shaped rings (wide forehead, narrower jaw below), with the brow
    rims, the jaw angles, the bulging nose pad and the chin; it covers the builder's small head
    (kept inside) and fuses into the neck."""
    import bmesh
    s = L.s
    HL = s.head_len
    F, U = L.F, L.U
    X = Vector((1, 0, 0))
    bm = bmesh.new()
    sides = 20
    rings = []
    for t, hw, top, bot, lowf in HEAD_ROWS:
        c = L.hb + F * (t * HL)
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            ca, sa = math.cos(a), math.sin(a)
            if sa >= 0:
                x, z = ca * hw, sa * top
            else:
                x, z = ca * hw * (1 + (lowf - 1) * (-sa) ** 0.7), sa * -bot
            ring.append(bm.verts.new(c + X * (x * HL) + U * (z * HL)))
        rings.append(ring)
    for a, c in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], c[j], c[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    b.add(bm, s.coat)
    for sx in (-1, 1):
        # orbital rim over the eye (carries the horns), and the masseter / rounded jaw angle
        b.add(nh.ellipsoid(L.h(s.eye_t - 0.06, sx * 0.17, 0.15), (HL * 0.06, HL * 0.07, HL * 0.025)), s.coat)
        b.add(nh.ellipsoid(L.h(0.22, sx * 0.14, -0.17), (HL * 0.07, HL * 0.13, HL * 0.10)), s.coat)
    b.add(nh.ellipsoid(L.h(0.958, 0, 0.005), (HL * 0.100, HL * 0.068, HL * 0.095)), NOSE)     # nose pad
    b.add(nh.ellipsoid(L.h(0.88, 0, -0.13), (HL * 0.062, HL * 0.085, HL * 0.048)), LIP)     # chin / lower lip


def _ear_frame(L, sx):
    (bt, bs, bu), (dx, dy, dz) = EAR_SET
    base = Vector(L.h(bt, sx * bs, bu))
    d = Vector((sx * dx, dy, dz)).normalized()
    return base, d


def ears(b, L):
    """Big leaf ears on the sides of the poll behind the supraorbital horns, held up and out (as on
    both restorations and on duikers / musk deer)."""
    s = L.s
    e = EAR
    for sx in (-1, 1):
        base, d = _ear_frame(L, sx)
        tip = base + d * e
        pts = [base, base.lerp(tip, 0.35), base.lerp(tip, 0.7), tip]
        b.add(nh.tube([tuple(p) for p in pts], [e * 0.15, e * 0.26, e * 0.19, max(e * 0.03, s.voxel * 0.8)],
                      sides=12, scale_xy=(0.32, 1.0)), s.coat)


def _orient(out):
    out = Vector(out).normalized()
    up = Vector((0, 0, 1)) - out * out.z
    if up.length < 1e-4:
        up = Vector((0, 1, 0))
    up.normalize()
    return Matrix((up.cross(out).normalized(), up, out)).transposed()


def face_details(mb, L, surf):
    """Crisp face parts on the fused skin: comma nostrils in the nose pad, the mouth line and the
    pale inner ears."""
    s = L.s
    HL = s.head_len
    dark = (0.04, 0.035, 0.03)
    for sx in (-1, 1):
        p, n = surf.near(L.h(0.99, sx * 0.042, 0.012))
        mb.add(nh.ellipsoid(tuple(p - Vector(n) * HL * 0.006), (HL * 0.013, HL * 0.028, HL * 0.009), subdivisions=2,
                            rotation=_orient(n) @ Matrix.Rotation(sx * 0.5, 3, "Z")), dark)
        pts = []
        for i in range(8):
            t = 0.64 + 0.33 * i / 7
            hw = _row(t)[1]
            pp, _n = surf.near(L.h(t, sx * hw * (1.0 - 0.6 * (i / 7) ** 3), -0.112 + 0.03 * i / 7))
            pts.append(tuple(pp))
        mb.add(nh.tube(pts, [HL * 0.006] * 7 + [HL * 0.004], sides=6), dark)
        e = EAR
        base, d = _ear_frame(L, sx)
        nrm = d.cross(Vector((0, 0, 1))).normalized()
        if nrm.y > 0:
            nrm = -nrm
        w = nrm.cross(d).normalized()
        c = base + d * (e * 0.52) + nrm * (e * 0.055)
        mb.add(nh.ellipsoid(tuple(c), (e * 0.32, e * 0.12, e * 0.02), subdivisions=2,
                            rotation=Matrix((d, w, nrm)).transposed()), (0.58, 0.47, 0.38))


_LAYOUTS = {}


def face_paint(co, n, c, s):
    """Face colours (Simeonovski restoration, duikers; inferred): dark nose pad, pale lips and chin,
    a pale ring round the eye, a slightly darker forehead and nasal bridge."""
    if s.name not in _LAYOUTS:
        _LAYOUTS[s.name] = q.Layout(s)
    L = _LAYOUTS[s.name]
    HL = s.head_len
    d = Vector(co) - L.hb
    t, x, u = d.dot(L.F) / HL, co.x / HL, d.dot(L.U) / HL
    if t < -0.1 or t > 1.1 or u < -0.36 or u > 0.3 or abs(x) > 0.3:
        return c
    r = _row(min(max(t, HEAD_ROWS[0][0]), HEAD_ROWS[-1][0]))
    if t > 0.10 and u > r[2] * 0.55:
        c = nh.lerp(c, s.dark, 0.25 * nh.smoothstep(0.1, 0.3, t) * (1 - nh.smoothstep(0.8, 0.9, t)))
    if t > 0.905 and u > -0.085:
        c = nh.lerp(c, NOSE, nh.smoothstep(0.905, 0.935, t))
    elif t > 0.58 and u < -0.09:
        c = nh.lerp(c, LIP, nh.smoothstep(0.58, 0.74, t) * nh.smoothstep(-0.09, -0.115, u))
    eu = s.eye_u * s.head_r[1] / HL
    de = math.hypot((t - s.eye_t) * 0.9, u - eu)
    if abs(x) > 0.12 and de < 0.08:
        c = nh.lerp(c, LIP, 0.55 * (1 - nh.smoothstep(0.05, 0.08, de)))
    return c


def body_shape(b, L):
    """Arch the loins and round the rump off (the builder's trunk is a level tube with a blunt
    end that read as a box from above), and deepen the brisket ahead of a tucked flank; plus the
    lofted head and the ears."""
    head_loft(b, L)
    ears(b, L)
    s = L.s
    gy, gz = s.girth
    yl = L.yh * 0.45
    b.add(nh.ellipsoid((0, yl, L.axis_z(yl) + gz * 0.12), (gy * 0.92, s.length * 0.48, gz * 0.85), subdivisions=3),
          s.coat)
    b.add(nh.ellipsoid((0, L.yh + gy * 0.12, L.zh - gz * 0.15), (gy * 0.85, gy * 0.80, gz * 0.90), subdivisions=3),
          s.coat)
    b.add(nh.ellipsoid((0, L.ys - gy * 0.05, L.zf - gz * 0.35), (gy * 0.80, gy * 1.0, gz * 0.80), subdivisions=3),
          s.coat)


SPEC = q.Spec(
    name="HoplitomeryxMattheiRest" if REST else "HoplitomeryxMatthei",
    rest=REST,
    # roe-deer-sized but robust island ruminant (~30-44 kg): deep compact trunk, legs a bit
    # shorter and stouter than a roe deer's ("low gear" island limbs), duiker-like short head
    leg_f=0.37, leg_h=0.44, length=0.50, girth=(0.13, 0.17), belly=1.0,
    leg_r=(0.035, 0.037), leg_taper=0.52, foot="hoof", foot_r=0.9, stride=0.10,
    neck_len=0.20, neck_angle=42, neck_r=(0.105, 0.072),
    head_len=0.24, head_r=(0.052, 0.055), snout_r=(0.016, 0.018), head_pitch=40, cranium=0.85, jaw=0.6,
    eye_t=0.36, eye_u=0.25, eye_r=0.019,
    ears="none", extra=body_shape, extra_details=face_details, pattern=face_paint,
    tail_len=0.07, tail_r=0.022, tail_droop=0.85,
    # five horns (Leinders 1984; Antón and Simeonovski restorations): one tall unpaired horn on
    # the back of the nasals just in front of the eyes, a long pair above the orbits swept up and
    # back, and a short pair on the lateral orbital rims pointing outward
    # 2026-12-28: the pairs spread in a V (they were near-parallel rods): orbital pair ~30 deg out from
    # the midline, lateral pair ~50 deg out, nasal horn upright (Anton head, skull casts)
    horns=[dict(material="bone", t=0.44, s=0, u=0.25, len=0.19, r=0.016, dir=(0, 0.05, 1), bend=(0, 0.30, 0),
                tip=0.004, color=(0.40, 0.36, 0.32))]
          + [dict(material="bone", t=0.30, s=sx * 0.17, u=0.22, len=0.22, r=0.016, dir=(sx * 0.60, 0.45, 1),
                  bend=(sx * -0.15, 0.35, 0), tip=0.004, color=(0.40, 0.36, 0.32)) for sx in (-1, 1)]
          + [dict(material="bone", t=0.25, s=sx * 0.25, u=0.13, len=0.09, r=0.013, dir=(sx * 1.0, 0.25, 0.75),
                  tip=0.003, color=(0.40, 0.36, 0.32)) for sx in (-1, 1)],
    # sabre-like upper canines, just showing below the lip as in the musk deer
    tusks=[dict(t=0.70, s=sx * 0.076, u=-0.08, dir=(sx * 0.12, 0.2, -1), len=0.032, r=0.0055, tip=0.0012,
                bend=(0, 0.35, 0)) for sx in (-1, 1)],
    # coat colour inferred (grey-brown like duikers / musk deer; restorations vary)
    coat=(0.50, 0.39, 0.26), dark=(0.30, 0.23, 0.15), pale=(0.84, 0.78, 0.66), leg_col=(0.36, 0.28, 0.19),
    shag=0.0015, voxel=0.011, max_tris=3800,
)

if __name__ == "__main__":
    q.main(SPEC)
