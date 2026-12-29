"""
Procedural Rhinolophus ferrumequinum (greater horseshoe bat, living, Europe,
North Africa and Asia) in flight, wings spread, for map colonies.

A small cave-roosting insect hunter: head-body 57-71 mm, tail 35-43 mm,
wingspan 35-40 cm (dossier tools/dossiers/animals/rhinolophus_ferrumequinum.md).
Its own build (the shared nh_pal_bat early-bat body had a bead-eyed mouse face):
  * a round furry head whose short muzzle is covered by the noseleaf - the broad
    horseshoe round the nostrils, the upright sella in the middle and the pointed
    lancet rising between the eyes - tiny dark eyes beside the lancet base, and
    big, broad-based ears ending in a sharp tip turned outward, with no tragus
    and with cross-folds on the back;
  * broad, round-tipped wings (a slow, fluttering low flier) as cambered,
    billowing membranes stretched on the arm and the fingers III-V, a small
    thumb claw, the legs and the tail inside a full tail membrane;
  * grey-brown fur tinged red on the back, paler grey-white belly, light
    grey-brown membranes and ears, pinkish-brown noseleaf.
Faces -Y, pivot at the body centre (Swarm).

Usage:
  blender --background --python tools/blender/rhinolophus_ferrumequinum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/RhinolophusFerrumequinum.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402

NAME = "RhinolophusFerrumequinum"
FUR = (0.44, 0.33, 0.25)        # grey-brown with a reddish tinge
BACK = (0.40, 0.29, 0.21)
BELLY = (0.68, 0.62, 0.55)      # grey-white
MEMBRANE = (0.30, 0.24, 0.20)   # light grey-brown, a little darker than the fur
BONE = (0.24, 0.19, 0.16)
LEAF = (0.50, 0.37, 0.31)       # pinkish-brown naked noseleaf
LEAF_DARK = (0.36, 0.24, 0.20)
EAR = (0.38, 0.30, 0.25)
EAR_IN = (0.50, 0.40, 0.34)

# body frame (model units; 1 unit ~ 19 cm: wingspan 1.9 = 37 cm, head-body 0.34 = 65 mm)
HALF_SPAN = 0.95
HEAD_C = Vector((0.0, -0.150, 0.012))   # centre of the cranium
HEAD_R = 0.052


def _z_of(x):
    """Dihedral and billow height of the wing plane at |x| (the arm rises a little from the body)."""
    a = abs(x) / HALF_SPAN
    return 0.05 * abs(x) - 0.025 * math.sin(min(1.0, a) * math.pi)


def _rot(fwd, up):
    f = Vector(fwd).normalized()
    u = (Vector(up) - f * Vector(up).dot(f)).normalized()
    return Matrix((u.cross(f).normalized(), f, u)).transposed()   # local x side, y = fwd, z = up


def body_and_head(b):
    """Fused furry body: chest, belly tapering to the rump, short neck and a round head with a
    short broad muzzle (which the noseleaf covers)."""
    b.add(nh.ellipsoid((0, -0.035, 0.002), (0.058, 0.085, 0.050), subdivisions=3), FUR)    # chest
    b.add(nh.ellipsoid((0, 0.060, -0.002), (0.048, 0.085, 0.042), subdivisions=3), FUR)    # belly / rump
    b.add(nh.ellipsoid((0, -0.105, 0.010), (0.040, 0.040, 0.036), subdivisions=3), FUR)    # neck ruff
    b.add(nh.ellipsoid(tuple(HEAD_C), (HEAD_R, HEAD_R * 0.95, HEAD_R * 0.88), subdivisions=3), FUR)
    b.add(nh.ellipsoid(tuple(HEAD_C + Vector((0, -0.045, -0.016))), (0.030, 0.030, 0.024), subdivisions=3), FUR)  # muzzle
    for sx in (-1, 1):   # puffed cheeks / swollen nasal lobes either side of the leaf
        b.add(nh.ellipsoid(tuple(HEAD_C + Vector((sx * 0.024, -0.036, -0.012))), (0.024, 0.024, 0.022)), FUR)
    # shoulders: the arm roots
    for sx in (-1, 1):
        b.add(nh.tube([(sx * 0.030, -0.060, 0.010), (sx * 0.085, -0.085, _z_of(0.085) + 0.006)], [0.022, 0.013], sides=8), FUR)
    # hind legs: thigh and shin reaching back and out to support the tail membrane
    for sx in (-1, 1):
        hip = Vector((sx * 0.032, 0.105, -0.004))
        knee = Vector((sx * 0.085, 0.150, -0.006))
        b.add(nh.tube([tuple(hip), tuple(knee)], [0.016, 0.009], sides=8), FUR)
    # tail root
    b.add(nh.tube([(0, 0.13, -0.002), (0, 0.17, -0.004)], [0.012, 0.007], sides=8), FUR)


def paint_body(co, n):
    c = nh.lerp(BELLY, FUR, nh.smoothstep(-0.45, 0.25, n.z))
    c = nh.lerp(c, BACK, 0.6 * nh.smoothstep(0.5, 0.95, n.z) * nh.smoothstep(-0.12, -0.02, co.y))
    c = nh.lerp(c, tuple(x * 0.82 for x in c), 0.35 * max(0.0, noise.noise(co * 55)))
    return c


# ------------------------------------------------------------------ wings

def wing_edges():
    """Leading edge (shoulder -> elbow -> wrist -> tip along digit III) and the finger tips that
    the scalloped trailing edge runs between, for the +x wing (x, y) before the dihedral.
    Broad, round-ended wings: the tip region is wide (digits III and IV fan out), the plagiopatagium
    reaches back to the ankle."""
    shoulder = (0.085, -0.085)
    elbow = (0.28, -0.035)
    wrist = (0.47, -0.135)
    d3 = (HALF_SPAN, -0.02)           # wing tip
    d4 = (0.80, 0.20)
    d5 = (0.56, 0.31)
    ankle = (0.105, 0.165)
    return shoulder, elbow, wrist, d3, d4, d5, ankle


def _bez(p0, p1, p2, t):
    return tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(p0, p1, p2))


def wing(mb, sx):
    """One membrane as a grid between the leading edge and the trailing edge (two skins), cambered
    and billowing between the fingers, with the arm and finger bones on it."""
    shoulder, elbow, wrist, d3, d4, d5, ankle = wing_edges()
    # leading edge: shoulder -> wrist (the propatagium runs straight from shoulder to wrist,
    # in front of the elbow) -> tip
    lead = []
    N = 28
    for i in range(N + 1):
        t = i / N
        if t < 0.5:
            lead.append(_bez(shoulder, (0.27, -0.155), wrist, t / 0.5))
        else:
            lead.append(_bez(wrist, (0.74, -0.135), d3, (t - 0.5) / 0.5))
    # trailing edge: ankle -> d5 -> d4 -> tip, each span a concave scallop; the tip end rounded
    trail = []
    spans = [(ankle, d5, 0.42), (d5, d4, 0.30), (d4, d3, 0.26)]
    per = [10, 8, 10]
    for (a, c, depth), n in zip(spans, per):
        for k in range(n):
            t = k / n
            x = a[0] + (c[0] - a[0]) * t
            y = a[1] + (c[1] - a[1]) * t
            # scallop inward (toward the leading edge) between the fingers
            seg = math.hypot(c[0] - a[0], c[1] - a[1])
            y -= depth * seg * 0.28 * math.sin(t * math.pi)
            trail.append((x, y))
    trail.append(d3)
    # resample trail to N+1 points by arc length
    def resample(pts, n):
        d = [0.0]
        for p, q in zip(pts, pts[1:]):
            d.append(d[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        out = []
        for i in range(n + 1):
            s = d[-1] * i / n
            j = max(k for k in range(len(d)) if d[k] <= s + 1e-9)
            j = min(j, len(pts) - 2)
            u = (s - d[j]) / max(1e-9, d[j + 1] - d[j])
            out.append((pts[j][0] + (pts[j + 1][0] - pts[j][0]) * u, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * u))
        return out
    trail = resample(trail, N)
    lead = resample(lead, N)
    M = 7   # chordwise rows
    bm = bmesh.new()
    th = 0.0035
    top, bot = [], []
    for i in range(N + 1):
        rt, rb = [], []
        for j in range(M + 1):
            v = j / M
            x = lead[i][0] + (trail[i][0] - lead[i][0]) * v
            y = lead[i][1] + (trail[i][1] - lead[i][1]) * v
            z = _z_of(x) + 0.018 * math.sin(v * math.pi) * (0.6 + 0.4 * math.sin(i / N * math.pi))   # camber / billow
            z -= 0.012 * v  # trailing part sags a little
            p = Vector((sx * x, y, z))
            rt.append(bm.verts.new(p + Vector((0, 0, th * (1 - v * 0.6)))))
            rb.append(bm.verts.new(p - Vector((0, 0, th * (1 - v * 0.6)))))
        top.append(rt)
        bot.append(rb)
    for i in range(N):
        for j in range(M):
            bm.faces.new([top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]])
            bm.faces.new([bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]])
    for i in range(N):  # leading and trailing rims
        for j in (0, M):
            q = [top[i][j], bot[i][j], bot[i + 1][j], top[i + 1][j]]
            bm.faces.new(q if j == 0 else list(reversed(q)))
    for j in range(M):
        for i in (0, N):
            q = [top[i][j], top[i][j + 1], bot[i][j + 1], bot[i][j]]
            bm.faces.new(q if i == 0 else list(reversed(q)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def mcol(co, n):
        return nh.lerp(MEMBRANE, tuple(x * 0.8 for x in MEMBRANE), 0.4 * max(0.0, noise.noise(co * 14)))
    mb.add(bm, mcol)

    def P(xy, lift=0.004):
        return (sx * xy[0], xy[1], _z_of(xy[0]) + 0.012 + lift)
    # arm: humerus shoulder->elbow, forearm elbow->wrist (thick), then the fingers
    mb.add(nh.tube([P(shoulder), P(elbow), P(wrist)], [0.0075, 0.0062, 0.0055], sides=7), BONE)
    for tip, mid in ((d3, (0.72, -0.10)), (d4, (0.66, 0.05)), (d5, (0.53, 0.12))):
        mb.add(nh.tube([P(wrist), P(mid), P(tip, 0.0)], [0.0045, 0.0033, 0.0012], sides=6), BONE)
        mb.add(nh.ellipsoid(P(mid), (0.0048, 0.0048, 0.0040), subdivisions=1), BONE)   # knuckle
    # digit II: short, close behind the leading edge
    mb.add(nh.tube([P(wrist), P((0.70, -0.130))], [0.005, 0.002], sides=5), BONE)
    # thumb with its claw, on the leading edge at the wrist
    w = Vector(P(wrist))
    mb.add(nh.tube([tuple(w), tuple(w + Vector((sx * 0.004, -0.030, 0.006)))], [0.0055, 0.0008], sides=6), (0.16, 0.12, 0.10))
    # lower leg and foot at the trailing edge of the wing
    knee = (sx * 0.085, 0.150, -0.006)
    a = (sx * ankle[0], ankle[1], _z_of(ankle[0]) - 0.006)
    mb.add(nh.tube([knee, a], [0.008, 0.005], sides=6), FUR)
    for k in range(5):
        dx = (k - 2) * 0.004
        mb.add(nh.tube([a, (a[0] + sx * dx * 0.5 + sx * 0.004, a[1] + 0.026, a[2] - 0.004)], [0.0022, 0.0008], sides=4),
               (0.20, 0.15, 0.12))


def tail_membrane(mb):
    """The uropatagium: from the ankles back to the tail tip (the tail runs to its edge), slightly
    cupped downward, with the tail inside it."""
    tip = (0.0, 0.335, -0.012)
    N, M = 12, 6
    bm = bmesh.new()
    th = 0.003
    rows_t, rows_b = [], []
    for i in range(N + 1):
        u = i / N   # from left ankle (0) to right ankle (1) along the free edge
        x = -0.105 + 0.21 * u
        # free edge: a shallow V/arc from ankle to the tail tip
        ye = 0.165 + (tip[1] - 0.165) * (1 - abs(2 * u - 1)) ** 0.9 - 0.035 * math.sin(u * math.pi * 2) ** 2
        rt, rb = [], []
        for j in range(M + 1):
            v = j / M   # from body (0) to edge (1)
            y0 = 0.115
            xx = x * (0.35 + 0.65 * v)
            y = y0 + (ye - y0) * v
            z = -0.004 - 0.010 * math.sin(v * math.pi) * (1 - abs(2 * u - 1)) - 0.006 * v
            rt.append(bm.verts.new(Vector((xx, y, z + th))))
            rb.append(bm.verts.new(Vector((xx, y, z - th))))
        rows_t.append(rt)
        rows_b.append(rb)
    for i in range(N):
        for j in range(M):
            bm.faces.new([rows_t[i][j], rows_t[i + 1][j], rows_t[i + 1][j + 1], rows_t[i][j + 1]])
            bm.faces.new([rows_b[i][j], rows_b[i][j + 1], rows_b[i + 1][j + 1], rows_b[i + 1][j]])
    for i in range(N):
        q = [rows_t[i][M], rows_t[i + 1][M], rows_b[i + 1][M], rows_b[i][M]]
        bm.faces.new(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mb.add(bm, MEMBRANE)
    mb.add(nh.tube([(0, 0.16, -0.004), (0, 0.25, -0.012), tip], [0.0055, 0.004, 0.0015], sides=6), BONE)


# ------------------------------------------------------------------ face

def noseleaf(mb, surf_y):
    """Horseshoe (a broad U of flesh round the nostrils, open below toward the lip), the sella
    (an upright, narrow-waisted plate in the middle) and the lancet (a pointed, upright triangle
    between the eyes), on the front of the muzzle. surf_y: y of the muzzle front."""
    fwd = Vector((0, -1, 0.18)).normalized()   # the leaf faces forward, a little up
    up = Vector((0, 0.18, 1)).normalized()
    side = Vector((1, 0, 0))
    c = Vector((0, surf_y + 0.004, HEAD_C.z - 0.020))   # centre of the horseshoe
    # horseshoe: a thick ribbon following a U, its rim standing proud of the face
    R1, R2 = 0.029, 0.013
    n = 22
    bm = bmesh.new()
    outer_f, inner_f, outer_b, inner_b = [], [], [], []
    for k in range(n + 1):
        a = math.radians(-20 + 220 * k / n)  # from the lower right round the top to the lower left
        dirn = side * math.cos(a) + up * math.sin(a)
        dirn = side * math.cos(a) * 1.0 + up * (math.sin(a) * 0.78)
        pr = c + dirn * R1
        pi = c + dirn * R2
        cup = 0.003 * (1 - math.sin(a) * 0.3)
        outer_f.append(bm.verts.new(pr - fwd * (0.0035 + cup)))
        inner_f.append(bm.verts.new(pi - fwd * 0.0015))
        outer_b.append(bm.verts.new(pr + fwd * 0.003))
        inner_b.append(bm.verts.new(pi + fwd * 0.004))
    for k in range(n):
        bm.faces.new([outer_f[k], outer_f[k + 1], inner_f[k + 1], inner_f[k]])
        bm.faces.new([inner_b[k], inner_b[k + 1], outer_b[k + 1], outer_b[k]])
        bm.faces.new([outer_b[k], outer_b[k + 1], outer_f[k + 1], outer_f[k]])
        bm.faces.new([inner_f[k], inner_f[k + 1], inner_b[k + 1], inner_b[k]])
    for k in (0, n):
        q = [outer_f[k], inner_f[k], inner_b[k], outer_b[k]]
        bm.faces.new(q if k == 0 else list(reversed(q)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mb.add(bm, LEAF)
    # the fleshy pad inside the horseshoe, with the two nostril pits
    mb.add(nh.ellipsoid(tuple(c + fwd * 0.001), (0.016, 0.004, 0.013), subdivisions=3, rotation=_rot(fwd, up)), LEAF_DARK)
    for sx in (-1, 1):
        mb.add(nh.ellipsoid(tuple(c + side * sx * 0.0075 - up * 0.003 - fwd * 0.005), (0.0042, 0.003, 0.0030),
                            subdivisions=2, rotation=_rot(fwd, up)), (0.08, 0.05, 0.05))
    # sella: an upright plate rising from the middle of the pad
    s0 = c + up * 0.006 - fwd * 0.006
    mb.add(nh.tube([tuple(s0), tuple(s0 + up * 0.012 - fwd * 0.002), tuple(s0 + up * 0.020 - fwd * 0.001)],
                   [0.0050, 0.0035, 0.0048], sides=8, scale_xy=(1.0, 0.5)), LEAF)
    # lancet: a pointed triangle above the horseshoe, between the eyes, standing up from the forehead
    base = c + up * (R1 * 0.78 + 0.004) - fwd * 0.002
    tipp = base + up * 0.034 + fwd * 0.010
    lb = bmesh.new()
    th = 0.0025
    pts = [base + side * 0.012, tipp, base - side * 0.012, base - up * 0.006]
    vf = [lb.verts.new(p - fwd * th) for p in pts]
    vb = [lb.verts.new(p + fwd * th) for p in pts]
    lb.faces.new(vf)
    lb.faces.new(list(reversed(vb)))
    for i in range(4):
        j = (i + 1) % 4
        lb.faces.new([vf[i], vb[i], vb[j], vf[j]])
    bmesh.ops.recalc_face_normals(lb, faces=lb.faces)
    mb.add(lb, LEAF)
    # connecting ridge from sella to lancet
    mb.add(nh.tube([tuple(s0 + up * 0.018), tuple(base)], [0.0025, 0.002], sides=6), LEAF_DARK)
    # upper lip below the horseshoe (dark lip line)
    return c, base


def eyes(mb, lancet_base):
    """Tiny dark eyes deep in the fur on either side of the lancet base."""
    for sx in (-1, 1):
        at = lancet_base + Vector((sx * 0.022, 0.012, 0.000))
        out = Vector((sx * 0.75, -0.65, 0.15)).normalized()
        mb.add(nh.ellipsoid(tuple(at), (0.0045, 0.0045, 0.0040), subdivisions=3), (0.02, 0.015, 0.012))
        mb.add(nh.ellipsoid(tuple(at + out * 0.0038 + Vector((0, 0, 0.0015))), (0.0011,) * 3, subdivisions=1), (0.85, 0.85, 0.82))


def ear(mb, sx):
    """Big leaf-shaped ear without a tragus: broad base, outer edge concave below a sharp tip that
    turns outward, the conch opening forward-out; cross-folds (transverse ridges) on the back."""
    base = HEAD_C + Vector((sx * 0.036, 0.004, 0.034))
    up = Vector((sx * 0.55, 0.20, 1.0)).normalized()
    face = Vector((sx * 0.55, -1.0, 0.05))
    face = (face - up * face.dot(up)).normalized()
    side = up.cross(face).normalized() * (1 if sx > 0 else -1)
    H, W = 0.110, 0.034
    rows, cols = 12, 9
    bm = bmesh.new()
    front, back = [], []
    for i in range(rows + 1):
        u = i / rows
        # width profile: broad base, swelling, then narrowing to a point; tip bends outward
        w = W * (0.85 + 0.55 * math.sin(min(1.0, u / 0.45) * math.pi * 0.5)) * (1 - nh.smoothstep(0.30, 1.0, u)) ** 1.25
        w = max(w, 0.0008)
        bend = side * (0.026 * nh.smoothstep(0.55, 1.0, u) ** 1.6)
        lean = face * (-0.010 * u)
        rf, rb = [], []
        for j in range(cols + 1):
            v = j / cols * 2 - 1
            cup = 0.010 * (1 - v * v) * (1 - u * 0.7)
            th = 0.0022 + 0.003 * (1 - u)
            # the outer (back) edge sits further from the conch centre: asymmetric leaf
            off = v * w + (0.004 * u if v > 0 else 0.0)
            ridge = 0.0012 * math.sin(u * 40) * (1 - u) if v > -0.6 else 0.0
            p = base + up * (u * H) + side * off + bend + lean
            rf.append(bm.verts.new(p - face * cup + face * th * 0.3))
            rb.append(bm.verts.new(p - face * cup - face * (th + ridge)))
        front.append(rf)
        back.append(rb)
    for i in range(rows):
        for j in range(cols):
            bm.faces.new([front[i][j], front[i + 1][j], front[i + 1][j + 1], front[i][j + 1]])
            bm.faces.new([back[i][j], back[i][j + 1], back[i + 1][j + 1], back[i + 1][j]])
    for i in range(rows):
        for j in (0, cols):
            q4 = [front[i][j], back[i][j], back[i + 1][j], front[i + 1][j]]
            bm.faces.new(q4 if j == 0 else list(reversed(q4)))
    for j in range(cols):
        bm.faces.new([front[0][j], back[0][j], back[0][j + 1], front[0][j + 1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    def col(co, nrm):
        if Vector(nrm).dot(face) > 0.3:
            k = nh.smoothstep(1.0, 0.3, abs((Vector(co) - base).dot(side)) / W)
            return nh.lerp(EAR, EAR_IN, k)
        return EAR
    mb.add(bm, col)
    # antitragus: a low rounded lobe at the outer base of the ear
    mb.add(nh.ellipsoid(tuple(base + side * 0.026 - face * 0.004 + up * 0.006), (0.012, 0.005, 0.010), subdivisions=2,
                        rotation=_rot(face, up)), EAR)


def build():
    b = nh.MeshBuilder()
    body_and_head(b)
    fused = b.fuse(voxel=0.0045, smooth=6, smooth_factor=0.5, max_tris=6500)
    fused.normal_update()
    # fur tufts: a soft, slightly ragged displacement
    for v in fused.verts:
        a = 0.0018 * max(0.0, noise.noise(Vector((v.co.x * 90, v.co.y * 90, v.co.z * 40))))
        v.co += v.normal * a
    fused.normal_update()
    mb = nh.MeshBuilder()
    mb.add(fused, color=paint_body)
    front_y = min(v.co.y for v in mb.bm.verts if abs(v.co.x) < 0.01 and abs(v.co.z - (HEAD_C.z - 0.02)) < 0.01)
    for sx in (-1, 1):
        wing(mb, sx)
        ear(mb, sx)
    tail_membrane(mb)
    _c, lancet = noseleaf(mb, front_y)
    eyes(mb, lancet)
    return mb.to_object(NAME)


if __name__ == "__main__":
    nh.run(build, NAME, background=(0.10, 0.14, 0.20), views=((0, 70), (35, 25), (180, 40)))
