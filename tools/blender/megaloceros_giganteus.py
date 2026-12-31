"""
Procedural Irish elk (Megaloceros giganteus, Pleistocene - early Holocene of
Eurasia) for map colonies.

A giant deer about 2 m at the shoulder whose stags carried the largest antlers
of any deer, up to 3.6 m across. Proportions from the mounted skeletons (Dublin,
Paris MNHN, Munich, Cleveland) and the NHM restoration: trunk (point of shoulder
to buttock) about as long as the withers are high, chest bottom about half the
withers height, a strong shoulder hump, a thick muscular neck held up at ~45 deg,
a short tail. Antlers (custom here, not the builder's): a short round beam out
from the skull with a forward brow tine, then a vast palm tilted about 45 deg,
spreading outward and backward, with tines along its rear and outer rim (so the
palms show broad from the front, the side and from above, as on the mounts).
Coat reconstructed from cave paintings (Cougnac, Chauvet): pale fawn with a dark
collar band across the shoulders and throat and a dark hump.
Built with nh_neo_quad.py. Faces -Y, pivot on the ground.

--female: the hind (MegalocerosGiganteusFemale.fbx, species.json femaleModel), drawn at the
stag's scale beside him: no antlers, about 0.93x linear (80% of the mass), a slimmer neck
without the throat beard, a lower hump, the collar band fainter (as on the cave paintings of hinds).

--rest: the lying-down pose (MegalocerosGiganteusRest.fbx / …FemaleRest.fbx, species.json
restModel / femaleRestModel) - nh_neo_quad.py's generic opt-in rest=True sphinx pose (see
ursus_maritimus.py for the mechanism); the custom antler/head parts in all_details/face_extra are
placed through nh_neo_quad's own Layout.h(), so the great palmate antlers settle down with the
head with no separate change.

Usage:
  blender --background --python tools/blender/megaloceros_giganteus.py -- [--female] [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/MegalocerosGiganteus.fbx (MegalocerosGiganteusFemale.fbx;
--rest: …Rest.fbx)
"""

import math
import sys
from dataclasses import replace
from pathlib import Path

from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

FEMALE = "--female" in sys.argv
# HEAD_ROWS/EAR/EAR_SET below are keyed by the species' base identity (stag vs hind), not by
# s.name (which --rest suffixes with "Rest" for the export filename) - so REST doesn't break
# these lookups or the stag-only antler check in all_details().
BASE_NAME = "MegalocerosGiganteusFemale" if FEMALE else "MegalocerosGiganteus"

ANTLER_SPAN = 1.75   # scale of the antlers: ~2.15 tip to tip, withers ~1.5 -> ~2.9 m on a 2 m stag


def palm_antlers(mb, L, surf):
    """Megaloceros antlers: burr, short round beam out and a little back and up, a forward
    brow tine, then a broad palm (overlapping flat lobes fused into one piece) in a plane
    tilted ~45 deg, spreading outward and back, with tines along its rear and outer rim
    curling a little up."""
    A = ANTLER_SPAN
    s = L.s
    base = nh.contrast(q.ANTLER_BASE, s.coat)
    for sx in (-1, 1):
        root = Vector(L.h(0.14, sx * 0.12, 0.27))
        part = nh.MeshBuilder()
        beam_end = root + Vector((sx * A * 0.12, A * 0.03, A * 0.03))
        part.add(nh.tube([tuple(root - (beam_end - root) * 0.15), tuple(beam_end)], [A * 0.020, A * 0.017], sides=10), base)
        part.add(nh.ellipsoid(tuple(root), (A * 0.024,) * 3, subdivisions=2), base)   # burr
        # brow tine: forward and out, flattening and forking at the end
        bt0 = root + Vector((sx * A * 0.03, 0, A * 0.008))
        part.add(q.bent_tube(bt0, (sx * 0.45, -1, 0.25), A * 0.13, A * 0.014, bend=(sx * 0.3, 0, 0.5), tip_r=A * 0.005,
                             flat=0.7), base)
        part.add(q.bent_tube(bt0 + Vector((sx * A * 0.05, -A * 0.07, A * 0.03)), (sx * 0.2, -0.6, 1.0), A * 0.05,
                             A * 0.008, tip_r=A * 0.003), base)
        # palm frame: 'along' outward (a little up and back), its face turned forward, up and out,
        # so the palm shows broad from the front, the side and above (as on the mounts)
        # 2026-12-28: tilted up ~20 deg, swept back ~20 deg, face turned forward-up ~35 deg (front view of the Dublin-type mount,
        # Commons "Irish Elk front"; was nearly horizontal, which read as a moose)
        along = Vector((sx, 0.36, 0.32)).normalized()
        nrm = Vector((-sx * 0.30, -0.55, 0.78))
        nrm = (nrm - along * nrm.dot(along)).normalized()
        back = nrm.cross(along).normalized()
        if back.y < 0:
            back = -back
        rot = Matrix((along, back, nrm)).transposed()
        PL = A * 0.40   # palm length along 'along'

        def at(u, v, w=0.0):
            # cupped: the rim lifts toward the face normal
            return beam_end + along * (u * PL) + back * (v * PL) + nrm * (w + PL * 0.22 * (v - 0.22) ** 2)

        # outline: front edge vf(u), rear edge vr(u) (in palm lengths) - broad from near the beam,
        # broadest past the middle, rounded at the end
        prof = [(0.00, -0.06, 0.16), (0.08, -0.08, 0.24), (0.16, -0.10, 0.32), (0.25, -0.11, 0.40), (0.35, -0.12, 0.48),
                (0.45, -0.12, 0.54), (0.55, -0.11, 0.58), (0.65, -0.10, 0.60), (0.75, -0.07, 0.58), (0.84, -0.04, 0.53),
                (0.92, 0.01, 0.44), (0.98, 0.08, 0.33)]
        fine = []
        for (u0, f0, r0), (u1, f1, r1) in zip(prof, prof[1:]):   # 3 lobes per step: a smooth rim
            for k in range(3):
                t = k / 3
                fine.append((u0 + (u1 - u0) * t, f0 + (f1 - f0) * t, r0 + (r1 - r0) * t))
        fine.append(prof[-1])
        for u, vf, vr in fine:
            hw = (vr - vf) * 0.5
            th = A * (0.012 - 0.004 * u)
            part.add(nh.ellipsoid(tuple(at(u, (vf + vr) * 0.5)), (PL * 0.10, PL * hw, th), rotation=rot), base)
        # tines: long snags off the rear rim pointing back and up, two or three round the tip
        c0 = at(0.45, 0.10)
        # (u, v, length, lift toward the face normal): long upcurved snags on the rear rim (Taylor 1904,
        # the Dublin and Paris mounts), shorter ones round the tip, two drop tines off the front edge
        tines = ((0.10, 0.20, 0.17, 0.9), (0.32, 0.45, 0.11, 0.5), (0.50, 0.56, 0.19, 0.6), (0.66, 0.62, 0.15, 0.5),
                 (0.81, 0.58, 0.20, 0.5), (0.94, 0.45, 0.13, 0.4), (1.02, 0.25, 0.14, 0.3), (1.03, 0.04, 0.09, 0.1))
        # (no drop tines on the front edge: the mounts show a smooth front rim)
        for u, v, ln, lift in tines:
            p0 = at(u * 0.95, v * 0.9)
            d = (at(u, v) - c0).normalized()
            part.add(q.bent_tube(p0, d + nrm * lift * 0.5, A * ln, A * 0.019, bend=nrm * lift * 1.2 - d * 0.25, tip_r=A * 0.005,
                                 flat=0.65), base)
        fused = part.fuse(voxel=A * 0.0055, smooth=6, max_tris=1500)
        mb.add(fused, nh.horn_gradient(root, root + along * (A * 0.5), base, q.BONE, start=0.12), alpha=nh.IVORY_ALPHA)


# ---------------------------------------------------------------- face
# Deer face from the fallow deer (closest living relative; iNaturalist head-on and profile photos)
# and the Megaloceros skulls (Dublin/Cleveland mount, 1856 plate): a wedge, broad and flat across
# the orbits, the large eyes set on the sides at the widest point under a low brow rim, tapering
# to a narrow, deep, round-ended muzzle with a bulging dark nose pad and comma nostrils, the mouth
# low on the muzzle, a pale chin, a deep lower jaw with a rounded angle under the ear, the preorbital
# gland a dark slit in front of the eye, and big leaf ears out to the sides below the antlers.

# (t along the head axis, half-width, top, bottom, lower-half width factor), all in head lengths
HEAD_ROWS = {
    "MegalocerosGiganteus": (
        (-0.04, 0.16, 0.16, -0.21, 0.90), (0.06, 0.19, 0.205, -0.29, 0.88), (0.17, 0.215, 0.215, -0.33, 0.82),
        (0.29, 0.222, 0.195, -0.32, 0.74), (0.40, 0.175, 0.16, -0.275, 0.74), (0.51, 0.140, 0.137, -0.235, 0.76),
        (0.62, 0.115, 0.120, -0.200, 0.80), (0.73, 0.102, 0.108, -0.172, 0.84), (0.83, 0.100, 0.102, -0.165, 0.86),
        (0.90, 0.101, 0.097, -0.160, 0.86), (0.95, 0.093, 0.088, -0.145, 0.86), (0.985, 0.070, 0.062, -0.110, 0.86),
        (1.005, 0.030, 0.022, -0.050, 0.86)),
}
HEAD_ROWS["MegalocerosGiganteusFemale"] = HEAD_ROWS["MegalocerosGiganteus"]
NOSE = (0.11, 0.09, 0.08)
LIP = (0.86, 0.80, 0.69)


def _row(rows, t):
    for a, c in zip(rows, rows[1:]):
        if a[0] <= t <= c[0]:
            k = (t - a[0]) / (c[0] - a[0])
            return tuple(x + (y - x) * k for x, y in zip(a, c))
    return rows[0] if t < rows[0][0] else rows[-1]


def deer_head(b, L):
    """The deer head as one loft of egg-shaped rings (wide forehead, narrower jaw below), with the
    brow rims, the bulging nose pad and the chin; it covers the builder's simple head (kept small
    inside) and fuses into the neck."""
    import bmesh
    s = L.s
    HL = s.head_len
    rows = HEAD_ROWS[BASE_NAME]
    F, U = L.F, L.U
    X = Vector((1, 0, 0))
    bm = bmesh.new()
    sides = 20
    rings = []
    for t, hw, top, bot, lowf in rows:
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
        # brow rim over the eye (supraorbital), and the masseter / jaw angle
        b.add(nh.ellipsoid(L.h(s.eye_t - 0.02, sx * 0.165, 0.15), (HL * 0.065, HL * 0.09, HL * 0.025)), s.coat)
        b.add(nh.ellipsoid(L.h(0.22, sx * 0.13, -0.17), (HL * 0.07, HL * 0.13, HL * 0.10)), s.coat)
    # nose pad bulge and the chin / lower lip under it
    b.add(nh.ellipsoid(L.h(0.955, 0, 0.0), (HL * 0.090, HL * 0.060, HL * 0.082)), NOSE)
    b.add(nh.ellipsoid(L.h(0.88, 0, -0.14), (HL * 0.068, HL * 0.085, HL * 0.05)), LIP)


def deer_ears(b, L):
    """Big leaf-shaped deer ears on the sides of the poll behind and below the antler burrs, held
    out sideways and a little up and back (as on the head-on fallow buck photos)."""
    s = L.s
    e = EAR[BASE_NAME]
    for sx in (-1, 1):
        (bt, bs, bu), (dx, dy, dz) = EAR_SET[BASE_NAME]
        base = Vector(L.h(bt, sx * bs, bu))
        d = Vector((sx * dx, dy, dz)).normalized()
        tip = base + d * e
        pts = [base, base.lerp(tip, 0.35), base.lerp(tip, 0.7), tip]
        b.add(nh.tube([tuple(p) for p in pts], [e * 0.15, e * 0.24, e * 0.17, max(e * 0.03, s.voxel * 0.8)],
                      sides=12, scale_xy=(0.32, 1.0)), s.coat)


def face_extra(b, L):
    deer_head(b, L)
    deer_ears(b, L)


def _local(L, co):
    d = Vector(co) - L.hb
    HL = L.s.head_len
    return d.dot(L.F) / HL, co.x / HL, d.dot(L.U) / HL


def _orient(at, out):
    out = Vector(out).normalized()
    up = Vector((0, 0, 1)) - out * out.z
    if up.length < 1e-4:
        up = Vector((0, 1, 0))
    up.normalize()
    return Matrix((up.cross(out).normalized(), up, out)).transposed()


def face_details(mb, L, surf):
    """Crisp face parts on the fused skin: comma nostrils in the nose pad, the mouth line, the
    preorbital gland slits and the dark inner ears."""
    s = L.s
    HL = s.head_len
    dark = (0.04, 0.035, 0.03)
    for sx in (-1, 1):
        # nostrils: slanted slits on the front-sides of the nose pad
        p, n = surf.near(L.h(0.99, sx * 0.045, 0.015))
        mb.add(nh.ellipsoid(tuple(p - Vector(n) * HL * 0.006), (HL * 0.014, HL * 0.030, HL * 0.010), subdivisions=2,
                            rotation=_orient(p, n) @ Matrix.Rotation(sx * 0.5, 3, "Z")), dark)
        # mouth line from the corner to the front of the lips
        pts = []
        for i in range(8):
            t = 0.64 + 0.33 * i / 7
            hw = _row(HEAD_ROWS[BASE_NAME], t)[1]
            q, _n = surf.near(L.h(t, sx * hw * (1.0 - 0.6 * (i / 7) ** 3), -0.105 + 0.03 * i / 7))
            pts.append(tuple(q))
        mb.add(nh.tube(pts, [HL * 0.006] * 7 + [HL * 0.004], sides=6), dark)
        # preorbital gland: a dark slit in front of and below the eye
        p, n = surf.near(L.h(s.eye_t + 0.11, sx * 0.2, 0.01))
        mb.add(nh.ellipsoid(tuple(p - Vector(n) * HL * 0.004), (HL * 0.035, HL * 0.010, HL * 0.008), subdivisions=2,
                            rotation=_orient(p, n) @ Matrix.Rotation(sx * 0.35, 3, "Z")), (0.12, 0.09, 0.07))
        # inner ear: a paler, darker-edged hollow on the front face of the ear
        e = EAR[BASE_NAME]
        (bt, bs, bu), (dx, dy, dz) = EAR_SET[BASE_NAME]
        base = Vector(L.h(bt, sx * bs, bu))
        d = Vector((sx * dx, dy, dz)).normalized()
        nrm = d.cross(Vector((0, 0, 1))).normalized()
        if nrm.y > 0:
            nrm = -nrm
        w = nrm.cross(d).normalized()
        c = base + d * (e * 0.52) + nrm * (e * 0.055)
        rot = Matrix((d, w, nrm)).transposed()
        mb.add(nh.ellipsoid(tuple(c), (e * 0.36, e * 0.15, e * 0.02), subdivisions=2, rotation=rot),
               (0.62, 0.52, 0.44))


def all_details(mb, L, surf):
    face_details(mb, L, surf)
    if BASE_NAME == "MegalocerosGiganteus":
        palm_antlers(mb, L, surf)


def face_paint(s, co, n, c):
    """Face colours (fallow / red deer pattern; Megaloceros inferred): dark nose pad, pale lips and
    chin, a pale ring round the eye, a darker brow and forehead."""
    L = _layout(s)
    t, x, u = _local(L, co)
    if t < -0.1 or t > 1.1 or u < -0.36 or u > 0.3 or abs(x) > 0.3:   # head only (not the throat / chest)
        return c
    rows = HEAD_ROWS[BASE_NAME]
    r = _row(rows, min(max(t, rows[0][0]), rows[-1][0]))
    if t > 0.10 and u > r[2] * 0.55:   # forehead / brow
        c = nh.lerp(c, s.dark, 0.2 * nh.smoothstep(0.1, 0.3, t) * (1 - nh.smoothstep(0.75, 0.9, t)))
    if t > 0.905 and u > -0.085:         # nose pad
        c = nh.lerp(c, NOSE, nh.smoothstep(0.905, 0.935, t))
    elif t > 0.58 and u < -0.095:        # lips and chin
        c = nh.lerp(c, LIP, nh.smoothstep(0.58, 0.74, t) * nh.smoothstep(-0.095, -0.12, u))
    ex, eu = 0.2, s.eye_u * s.head_r[1] / s.head_len
    de = math.hypot((t - s.eye_t) * 0.9, u - eu)
    if abs(x) > 0.12 and de < 0.085:     # pale eye ring
        c = nh.lerp(c, LIP, 0.75 * (1 - nh.smoothstep(0.05, 0.085, de)))
    return c


_LAYOUTS = {}


def _layout(s):
    if s.name not in _LAYOUTS:
        _LAYOUTS[s.name] = q.Layout(s)
    return _LAYOUTS[s.name]


def cave_coat(amount):
    """Cave-painting coat (Cougnac, Chauvet; Naish 2018): the dark collar band round the neck base,
    a dark hump on the withers and a dark diagonal stripe from the shoulder down to the groin, on a
    pale fawn body."""
    collar = q.collar((0.28, 0.20, 0.13), -0.85, -0.45, amount=amount)
    dark = (0.30, 0.22, 0.14)

    def f(co, n, c, s):
        c = collar(co, n, c, s)
        gz = s.girth[1]
        top = s.leg_f + 2 * gz
        ys = -s.length / 2
        # hump: dark above the back line over the withers
        if co.z > top - gz * 0.25 and ys - 0.1 < co.y < ys + s.length * 0.35:
            k = min(1.0, (co.z - (top - gz * 0.25)) / (gz * 0.4))
            c = nh.lerp(c, dark, k * amount * 0.8)
        # flank stripe: from behind the shoulder high, down and back to the groin
        if abs(n.x) > 0.25 and s.leg_f * 0.95 < co.z < top:
            h = (top - co.z) / (2 * gz)   # 0 at the back, 1 at the belly
            ystripe = ys + s.length * (0.22 + 0.55 * h)
            d = abs(co.y - ystripe)
            if d < s.length * 0.05:
                c = nh.lerp(c, dark, amount * 0.75 * (1 - d / (s.length * 0.05)))
        return face_paint(s, co, n, c)
    return f


EAR = {"MegalocerosGiganteus": 0.20, "MegalocerosGiganteusFemale": 0.17}
# ear base (t, side, up in head lengths) and direction: the stag's go out and back under the antler
# beams, the hind's stand up and out (no antlers in the way)
EAR_SET = {"MegalocerosGiganteus": ((0.02, 0.18, 0.05), (0.74, 0.62, -0.06)),
           "MegalocerosGiganteusFemale": ((0.04, 0.17, 0.12), (0.78, 0.40, 0.48))}

REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
SPEC = q.Spec(
    name="MegalocerosGiganteusRest" if REST else "MegalocerosGiganteus",
    rest=REST,
    leg_f=0.80, leg_h=0.80, length=1.08, girth=(0.21, 0.28), belly=1.05,
    hump=0.45, hump_y=-0.36,
    leg_r=(0.066, 0.068), leg_taper=0.45, foot="hoof", stride=0.16,
    neck_len=0.58, neck_angle=55, neck_r=(0.21, 0.13),
    head_len=0.42, head_r=(0.088, 0.095), snout_r=(0.020, 0.024), head_pitch=55, eye_t=0.33, eye_u=0.30,
    eye_r=0.028, cranium=0.85, jaw=0.6,
    ears="none", extra=face_extra, beard=0.0,
    tail_len=0.13, tail_r=0.035, tail_droop=0.85,
    antler=0.0, extra_details=all_details,
    coat=(0.72, 0.58, 0.40), dark=(0.34, 0.25, 0.16), pale=(0.90, 0.85, 0.74),
    mane_col=(0.30, 0.22, 0.15),
    pattern=cave_coat(0.8), shag=0.006, voxel=0.018,
    max_tris=5800,
)

HIND = replace(
    SPEC, name="MegalocerosGiganteusFemaleRest" if REST else "MegalocerosGiganteusFemale",
    leg_f=0.75, leg_h=0.75, length=1.00, girth=(0.19, 0.26),
    hump=0.30,
    leg_r=(0.060, 0.062),
    neck_len=0.38, neck_angle=55, neck_r=(0.17, 0.11),
    head_len=0.34, head_r=(0.088, 0.085), snout_r=(0.020, 0.022), head_pitch=58, cranium=0.95, eye_r=0.024, beard=0.0, tail_len=0.12,
    pattern=cave_coat(0.45),
)

if __name__ == "__main__":
    q.main(HIND if "--female" in sys.argv else SPEC)
