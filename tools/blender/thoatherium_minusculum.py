"""
Procedural Thoatherium minusculum (Early-Middle Miocene of Patagonia) for map
colonies: a small proterotheriid litoptern, a South American hoofed mammal that
evolved a single-toed, horse-like foot even more reduced than a modern horse's.

Proportions from Scott's 1910 skeleton plate (Princeton Patagonia reports), the
Thoatherium silhouette in the Barinasuchus scale chart and Knight's 1905
restoration (dossier tools/dossiers/animals/thoatherium_minusculum.md): a small,
gazelle-like runner about 70 cm long and ~0.5 m tall at the head, height ~0.68
of length; a compact, deep, slightly arched barrel (chest depth ~0.41 of withers
height) with the croup a little higher than the withers; a short neck carried
at ~35 degrees with the head about level with the withers; a short, pointed
skull (~0.30 of shoulder-hip distance) with a big eye set high and far back;
long, very slender legs (cannons ~half the leg) on single small hooves; a short,
slightly raised tail. Colour inferred from small antelopes: warm fawn-brown,
darker saddle, pale belly, throat and inner legs.
Built with nh_neo_quad.py (extra parts in this script). Faces -Y, pivot on the ground.

--rest: the lying-down pose (ThoatheriumMinusculumRest.fbx, species.json restModel) -
nh_neo_quad.py's generic opt-in rest=True sphinx pose (see ursus_maritimus.py for the mechanism).
Stands in for an equid in this batch: the real horses in this game (equus_quagga.py,
hipparion_mediterraneum.py) are bespoke builds that don't share nh_neo_quad's generic build()
pipeline, so a rest pose for either would be new pose-design work, not a flag flip.

Usage:
  blender --background --python tools/blender/thoatherium_minusculum.py -- [--rest] [--render out.png]

Output: Assets/Resources/Models/Species/ThoatheriumMinusculum.fbx (--rest: …Rest.fbx)
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
import nh_model as nh  # noqa: E402
import nh_neo_quad as q  # noqa: E402

DARK = (0.30, 0.21, 0.13)
MUZZLE = (0.86, 0.80, 0.70)     # pale chin and lips (small antelopes, inferred)
NOSE = (0.16, 0.12, 0.10)       # dark bare nose pad and nostril rims

# ---------------------------------------------------------------- head (face rework)
# Lofted from cross-sections in the head frame (t from the poll to the muzzle tip, in head lengths;
# off toward the forehead), measured on the AMNH Thoatherium skull cast (lateral) and Knight's 1905
# restoration, widths from head-on faces of small hornless antelopes / duikers (living look-alikes):
# a short pointed head with a nearly straight top line, a deep rounded jaw behind (mandible depth
# ~0.5 L below the orbit), the big orbit high and about 0.4 L from the poll (the snout is short),
# the face narrowing quickly in front of the eyes to a slim, soft, pointed muzzle with a small
# naked nose pad and a rounded chin.
# (t, half-width, half-depth, offset toward the forehead)
HEAD_PROFILE = [(0.00, 0.15, 0.19, 0.00), (0.10, 0.19, 0.30, -0.10), (0.24, 0.21, 0.32, -0.12),
                (0.38, 0.225, 0.25, -0.05), (0.52, 0.16, 0.21, -0.065), (0.68, 0.12, 0.18, -0.055),
                (0.84, 0.105, 0.165, -0.055), (0.94, 0.10, 0.155, -0.05), (1.00, 0.085, 0.12, -0.045)]
EYE_T, EYE_OFF = 0.36, 0.10
HEAD_L = 0.25   # poll to muzzle tip (skull ~0.32 of withers height)
BUILDER_HL = 0.12  # the builder's own head is kept small and hidden inside the loft


def head_section(t):
    for (t0, *a), (t1, *b) in zip(HEAD_PROFILE, HEAD_PROFILE[1:]):
        if t <= t1:
            f = nh.smoothstep(t0, t1, t)
            return tuple(x + (y - x) * f for x, y in zip(a, b))
    return tuple(HEAD_PROFILE[-1][1:])


HEAD_DROP = 0.008   # the neck meets the back of the skull high up, so the deep jaw hangs below its end


def head_base(L):
    return L.head0 - L.F * 0.026 - L.U * HEAD_DROP


def head_rot(L):
    """Local x: sideways, y: along the face (poll -> muzzle), z: toward the forehead."""
    return Matrix((Vector((1, 0, 0)), L.F, L.U)).transposed()


def head_pt(L, t, off, side=0.0):
    HL = HEAD_L
    return tuple(head_base(L) + L.F * (t * HL) + L.U * (off * HL) + Vector((side * HL, 0, 0)))


def head_local(L, co):
    HL = HEAD_L
    d = Vector(co) - head_base(L)
    return d.dot(L.F) / HL, d.dot(L.U) / HL, co[0] / HL


def lofted_head(b, L, c):
    HL = HEAD_L
    rot = head_rot(L)
    for i in range(36):
        t = i / 35 * 0.985
        w, d, off = head_section(t)
        b.add(nh.ellipsoid(head_pt(L, t, off), (w * HL, 0.07 * HL, d * HL), subdivisions=3, rotation=rot), c)
    for sx in (-1, 1):
        # masseter over the deep round jaw
        b.add(nh.ellipsoid(head_pt(L, 0.26, -0.22, sx * 0.09), (0.08 * HL, 0.16 * HL, 0.17 * HL), subdivisions=3,
                           rotation=rot), c)
        # small nostril wings on the slim muzzle
        b.add(nh.ellipsoid(head_pt(L, 0.92, 0.015, sx * 0.06), (0.04 * HL, 0.07 * HL, 0.045 * HL), subdivisions=3,
                           rotation=rot), c)
    # rounded angle of the deep mandible below and behind the eye (skull: the jaw hangs well below
    # the neck's end, giving a clear throat notch behind it)
    b.add(nh.ellipsoid(head_pt(L, 0.20, -0.40), (0.15 * HL, 0.14 * HL, 0.13 * HL), subdivisions=3, rotation=rot), c)
    # rounded chin and soft upper lip
    b.add(nh.ellipsoid(head_pt(L, 0.86, -0.12), (0.065 * HL, 0.09 * HL, 0.05 * HL), subdivisions=3, rotation=rot), c)
    b.add(nh.ellipsoid(head_pt(L, 0.96, -0.06), (0.07 * HL, 0.05 * HL, 0.06 * HL), subdivisions=3, rotation=rot), c)


def head_paint(co, n, c, s):
    L = q.Layout(s)
    t, u, x = head_local(L, co)
    if t < -0.05 or t > 1.2:
        return c
    w, d, off = head_section(min(max(t, 0.0), 1.0))
    if abs(u - off) > d * 1.6 or abs(x) > w * 1.6:
        return c
    # pale chin, lips and throat patch below the mouth line
    lo = nh.smoothstep(off - d * 0.2, off - d * 0.75, u) * nh.smoothstep(0.55, 0.75, t)
    c = nh.lerp(c, MUZZLE, 0.75 * lo)
    # small dark nose pad at the very tip, and the mouth line running back to the cheek
    c = nh.lerp(c, NOSE, 0.9 * nh.smoothstep(0.91, 0.965, t) * nh.smoothstep(off - 0.04, off + 0.0, u))
    if t > 0.74 and abs(x) > 0.02:
        mu = off - 0.045 - (0.98 - t) * 0.05
        c = nh.lerp(c, (0.12, 0.09, 0.07), 0.85 * nh.smoothstep(0.014, 0.004, abs(u - mu)))
    # pale eye ring and a darker brow and nasal bridge
    e = math.hypot(t - EYE_T, (u - EYE_OFF) * 0.9)
    c = nh.lerp(c, MUZZLE, 0.45 * nh.smoothstep(0.08, 0.045, e) * nh.smoothstep(0.08, 0.14, abs(x)))
    if u - off > d * 0.5 and 0.2 < t < 0.93:
        c = nh.lerp(c, DARK, 0.35 * nh.smoothstep(d * 0.5, d * 0.85, u - off))
    return c


def cup_ear(base, height, width, depth, tilt_x, splay, thick=0.003):
    """Closed, cupped, pointed ear open toward -Y, solidified, then posed (after hipparion)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=1.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.15], context="VERTS")
    for v in bm.verts:
        z01 = (v.co.z + 1) * 0.5
        taper = 0.12 + 0.88 * math.sin(math.pi * min(1.0, z01 * 0.9 + 0.1)) ** 0.8
        v.co = Vector((v.co.x * width * taper, v.co.y * depth, z01 * height))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nh.transform(bm, Matrix.Rotation(math.radians(splay), 4, "Y") @ Matrix.Rotation(math.radians(tilt_x), 4, "X"))
    nh.transform(bm, Matrix.Translation(Vector(base)))
    return bm


def face_details(mb, L, surf):
    s = L.s
    for sx in (-1, 1):
        # ears: tall, pointed, upright on the poll (Knight 1905), turned a little out
        base = Vector(head_pt(L, 0.06, 0.15, sx * 0.10))
        tipz = base.z

        def ear_color(co, n, tipz=tipz):
            inner = nh.smoothstep(-0.3, -0.8, n.y)
            tip = 0.75 * nh.smoothstep(tipz + 0.05, tipz + 0.07, co.z)
            col = nh.lerp(nh.lerp(s.coat, DARK, 0.3), DARK, tip)
            return nh.lerp(col, MUZZLE, inner * 0.4 * (1.0 - tip))
        mb.add(cup_ear(tuple(base), 0.06, 0.02, 0.012, tilt_x=12, splay=sx * 18), ear_color)
        # nostrils: small comma slits on the front of the muzzle
        p, nn = surf.near(head_pt(L, 0.985, 0.0, sx * 0.04))
        mb.add(nh.ellipsoid(tuple(p - nn * 0.0028), (0.0025, 0.0045, 0.0065), subdivisions=2, rotation=head_rot(L)),
               (0.03, 0.025, 0.02))


def extra(b, L):
    s = L.s
    gy, gz = s.girth
    c = s.coat
    # arched loins rising to a rounded croup a little above the withers (skeleton: sacrum ~6% higher)
    b.add(nh.ellipsoid((0, L.yh * 0.35, L.axis_z(L.yh * 0.35) + gz * 0.42), (gy * 0.78, s.length * 0.36, gz * 0.55),
                       subdivisions=3), c)
    b.add(nh.ellipsoid((0, L.yh - 0.02, L.zh + gz * 0.45), (gy * 0.95, 0.16, gz * 0.70), subdivisions=3), c)
    # haunches: the big thigh and buttock muscles of a runner, rounding off the rump behind the hip
    for sx in (-1, 1):
        b.add(nh.ellipsoid((sx * gy * 0.55, L.yh + 0.02, L.zh - gz * 0.35), (gy * 0.55, 0.11, gz * 1.15),
                           subdivisions=3), c)
    b.add(nh.ellipsoid((0, L.yh + gy * 0.55, L.zh + gz * 0.05), (gy * 0.85, 0.07, gz * 0.9), subdivisions=3), c)
    # withers: a low ridge over the shoulder blades
    b.add(nh.ellipsoid((0, L.ys + 0.06, L.zf + gz * 0.62), (gy * 0.55, 0.14, gz * 0.45), subdivisions=3), c)
    # deep ribcage behind the elbows (keel of the chest), so the belly line rises to a tucked-up flank
    b.add(nh.ellipsoid((0, L.ys + 0.09, L.zf - gz * 0.55), (gy * 0.95, 0.19, gz * 1.05), subdivisions=3), c)
    b.add(nh.ellipsoid((0, L.ys + 0.20, L.zf - gz * 0.25), (gy * 1.0, 0.16, gz * 0.95), subdivisions=3), c)
    # neck base: a wedge blending into the chest, not a pipe
    # (kept short so the throat narrows below the jaw: a clear throat notch, as in Knight 1905)
    b.add(nh.ellipsoid(tuple(L.neck0 + L.neck_dir * 0.03 + Vector((0, 0.015, -0.03))), (gy * 0.72, 0.075, gz * 0.70),
                       subdivisions=3), c)
    lofted_head(b, L, c)


def coat(co, n, c, s):
    L = q.Layout(s)
    # darker saddle along the back, fading down the flanks
    if L.ys - 0.05 < co.y < L.yh + s.girth[0] and n.z > 0.35:
        c = nh.lerp(c, DARK, 0.35 * nh.smoothstep(0.35, 0.85, n.z))
    # pale throat under the head and neck
    if co.y < L.ys and n.z < -0.2 and co.z > s.leg_f * 0.9:
        c = nh.lerp(c, s.pale, 0.7 * nh.smoothstep(-0.2, -0.6, n.z))
    return c


PATTERN = q.combine(coat, q.lower_legs((0.36, 0.26, 0.17), z1=0.40, amount=0.6), head_paint)


REST = "--rest" in sys.argv   # lying-down pose (…Rest.fbx), opt-in: default behaviour unchanged
SPEC = q.Spec(
    name="ThoatheriumMinusculumRest" if REST else "ThoatheriumMinusculum",
    rest=REST,
    leg_f=0.50, leg_h=0.53, length=0.60, girth=(0.110, 0.120), belly=1.0,
    leg_r=(0.033, 0.034), leg_taper=0.56, foot="hoof", foot_r=1.05, stride=0.13,
    neck_len=0.21, neck_angle=40, neck_r=(0.095, 0.038),
    # the builder's own head is shrunk inside the lofted head (lofted_head); its eye ray from inside
    # lands on the loft at EYE_T / EYE_OFF
    head_len=BUILDER_HL, head_r=(0.02, 0.025), snout_r=(0.012, 0.014), head_pitch=48, cranium=1.0, jaw=0.0,
    eye_t=(EYE_T * HEAD_L - 0.016) / BUILDER_HL, eye_u=(EYE_OFF * HEAD_L - HEAD_DROP) / 0.025, eye_r=0.0145,
    ears="none",
    tail_len=0.17, tail_r=0.022, tail_droop=0.45,
    coat=(0.60, 0.43, 0.26), dark=(0.36, 0.25, 0.15), pale=(0.90, 0.84, 0.72),
    shag=0.0, countershade=0.65, pattern=PATTERN,
    voxel=0.010, max_tris=3800, extra=extra, extra_details=face_details,
)

if __name__ == "__main__":
    q.main(SPEC)
