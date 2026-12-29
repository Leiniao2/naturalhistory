"""
Procedural Pteropus vampyrus (large flying fox, living, Malay Peninsula, Sumatra, Java, Borneo,
the Philippines and Timor) in flight, wings spread, for map colonies.

The bat with the longest wingspan alive, up to 1.5 m, head-body 27-32 cm, 0.65-1.1 kg: a
fox-faced fruit bat that cannot echolocate and finds fruit and flowers by sight and smell. Its
own build (the old nh_pal_bat body had a ball head with a bulb muzzle):
  * a fox face - a domed cranium, a long, tapering, slightly down-curved muzzle ending in a dark
    naked nose pad with two separate, slightly tubular nostrils, a dark lip line, big round
    dark-brown eyes set forward at the muzzle base, simple pointed ears without a tragus;
  * long-woolly fur: blackish-brown body and belly, a pale golden-buff to orange mantle on the
    nape and shoulders, a dark mahogany-brown head;
  * long, fairly narrow wings with tapered tips (cambered, billowing membranes on the arm and
    fingers III-V, finger II close behind the leading edge), a clawed thumb at each wrist, black
    membranes haired only near the body; no tail and only a narrow membrane along the legs,
    the feet with five clawed toes trailing behind.
It reuses the membrane and bone code of rhinolophus_ferrumequinum.py (wing()). Its own face,
body, ears and colours are here; onychonycteris_finneyi.py builds on this file's BatSpec.
Faces -Y, pivot at the body centre (Swarm).

Usage:
  blender --background --python tools/blender/pteropus_vampyrus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PteropusVampyrus.fbx
"""

import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
import nh_model as nh  # noqa: E402
import rhinolophus_ferrumequinum as rf  # noqa: E402  (wing membrane + bones, _rot, _z_of)


@dataclass
class BatSpec:
    name: str
    # colours
    body: tuple = (0.11, 0.085, 0.07)
    belly: tuple = (0.15, 0.11, 0.085)
    mantle: tuple = (0.62, 0.42, 0.20)
    mantle_amt: float = 1.0
    head: tuple = (0.26, 0.14, 0.08)
    membrane: tuple = (0.075, 0.06, 0.055)
    bone: tuple = (0.09, 0.07, 0.06)
    nose: tuple = (0.05, 0.04, 0.035)
    ear_col: tuple = (0.08, 0.06, 0.05)
    iris: tuple = (0.22, 0.11, 0.04)
    # head (model units; the whole bat is lofted at the horseshoe bat's frame: half-span 0.95)
    head_c: tuple = (0.0, -0.170, 0.014)
    head_r: tuple = (0.036, 0.040, 0.033)
    muzzle_len: float = 0.058    # from the cranium front to the nose tip
    muzzle_r: tuple = (0.026, 0.012)  # radius at the base, at the tip
    muzzle_drop: float = 0.016   # how much the nose tip sits below the cranium centre
    eye_r: float = 0.0110
    eye_at: tuple = (0.021, -0.031, 0.011)  # offset from head_c (x mirrored)
    eye_out: tuple = (0.50, -0.82, 0.28)
    ear_len: float = 0.040
    ear_w: float = 0.014
    ear_at: tuple = (0.026, 0.004, 0.026)
    ear_lean: tuple = (0.35, 0.25, 1.0)
    ear_round: float = 0.0       # 0 = pointed tip, 1 = round tip
    # body
    chest: tuple = (0.068, 0.100, 0.056)
    rump: tuple = (0.054, 0.092, 0.046)
    # wing outline for rf.wing (+x side, before the dihedral)
    edges: tuple = ((0.085, -0.085), (0.30, -0.030), (0.50, -0.150), (0.95, -0.01), (0.70, 0.22), (0.48, 0.30),
                    (0.11, 0.17))
    tail: float = 0.0            # tail length behind the rump (0 = none)
    tail_membrane: bool = False
    finger_claws: int = 0        # extra claws on digits II..(1+n) (Onychonycteris: 4)
    leg_scale: float = 1.0       # hind-leg length factor (Onychonycteris has long legs)
    fur_tris: int = 7000
    cheeks: float = 1.0          # size factor of the cheeks under the eyes
    lip_pads: float = 1.0       # size of the lip pads along the muzzle
    extra: object = None         # f(spec, mb) for more details


def _xy(v, sx):
    return Vector((v[0] * sx, v[1], v[2]))


def body_and_head(s, b):
    hc = Vector(s.head_c)
    b.add(nh.ellipsoid((0, -0.035, 0.002), s.chest, subdivisions=3), s.body)
    b.add(nh.ellipsoid((0, 0.065, -0.002), s.rump, subdivisions=3), s.body)
    b.add(nh.ellipsoid((0, -0.115, 0.010), (0.040, 0.045, 0.037), subdivisions=3), s.body)   # neck
    hr = s.head_r
    b.add(nh.ellipsoid(tuple(hc), hr, subdivisions=3), s.head)
    # muzzle: a tapering, slightly down-curved snout from the front of the cranium
    m0 = hc + Vector((0, -hr[1] * 0.55, -0.004))
    tip = hc + Vector((0, -hr[1] * 0.55 - s.muzzle_len, -s.muzzle_drop))
    mid = m0.lerp(tip, 0.5) + Vector((0, 0, 0.003))
    b.add(nh.tube([tuple(m0), tuple(mid), tuple(tip)], [s.muzzle_r[0], (s.muzzle_r[0] + s.muzzle_r[1]) * 0.5,
                                                         s.muzzle_r[1]], sides=14, scale_xy=(1.0, 0.82)), s.head)
    for sx in (-1, 1):   # cheeks under the eyes, lip pads along the muzzle
        if s.cheeks > 0:
            k = s.cheeks
            b.add(nh.ellipsoid(tuple(hc + Vector((sx * 0.020 * k, -0.028, -0.012))), (0.016 * k, 0.022 * k, 0.016 * k),
                               subdivisions=2), s.head)
        if s.lip_pads > 0:
            k = s.lip_pads
            b.add(nh.ellipsoid(tuple(m0.lerp(tip, 0.55) + Vector((sx * s.muzzle_r[0] * 0.45 * k, 0, -s.muzzle_r[0] * 0.45))),
                               (s.muzzle_r[0] * 0.45 * k, s.muzzle_len * 0.3, s.muzzle_r[0] * 0.4 * k), subdivisions=2), s.head)
    for sx in (-1, 1):   # shoulders (arm roots)
        b.add(nh.tube([(sx * 0.032, -0.060, 0.010), (sx * 0.085, -0.085, rf._z_of(0.085) + 0.006)], [0.024, 0.014], sides=8),
              s.body)
    L = s.leg_scale
    for sx in (-1, 1):   # thighs
        hip = Vector((sx * 0.032, 0.110, -0.004))
        knee = Vector((sx * 0.085 * L, 0.110 + 0.045 * L, -0.008))
        b.add(nh.tube([tuple(hip), tuple(knee)], [0.017, 0.010], sides=8), s.body)
    if s.tail > 0:
        b.add(nh.tube([(0, 0.13, -0.002), (0, 0.17, -0.004)], [0.012, 0.007], sides=8), s.body)


def paint_body(s):
    hc = Vector(s.head_c)

    def col(co, n):
        c = nh.lerp(s.belly, s.body, nh.smoothstep(-0.45, 0.25, n.z))
        # mantle: pale golden collar on the nape and shoulders, fading onto the back
        nape = math.exp(-((co.y + 0.105) / 0.055) ** 2) * nh.smoothstep(-0.2, 0.5, n.z)
        c = nh.lerp(c, s.mantle, s.mantle_amt * min(1.0, nape * 1.2))
        # head darker / mahogany, blending at the neck
        k = nh.smoothstep(-0.130, -0.150, co.y)
        c = nh.lerp(c, s.head, k)
        # muzzle tip and lips a little darker, fur tufts
        c = nh.lerp(c, tuple(x * 0.7 for x in s.head), nh.smoothstep(hc.y - 0.07, hc.y - 0.10, co.y) * 0.6)
        c = nh.lerp(c, tuple(x * 0.8 for x in c), 0.35 * max(0.0, noise.noise(co * 60)))
        return c
    return col


def face(s, mb, tree):
    hc = Vector(s.head_c)
    hr = s.head_r
    tip = hc + Vector((0, -hr[1] * 0.55 - s.muzzle_len, -s.muzzle_drop))

    def hit(at, out):
        out = Vector(out).normalized()
        h = tree.ray_cast(Vector(at) + out * 0.05, -out, 0.2)
        return (h[0], h[1]) if h[0] is not None else (Vector(at), out)
    # nose pad: a dark naked rhinarium on the snout tip with two separate nostrils
    p, n = hit(tip + Vector((0, -0.01, 0.002)), (0, -1, 0.15))
    mb.add(nh.ellipsoid(tuple(p - n * 0.003), (s.muzzle_r[1] * 1.05, 0.006, s.muzzle_r[1] * 0.85), subdivisions=2), s.nose)
    for sx in (-1, 1):
        q = p + Vector((sx * s.muzzle_r[1] * 0.42, 0.0005, 0.001))
        mb.add(nh.tube([tuple(q), tuple(q + Vector((sx * 0.0015, -0.0022, 0.0005)))], [s.muzzle_r[1] * 0.32, s.muzzle_r[1] * 0.28],
                       sides=8), s.nose)
        mb.add(nh.ellipsoid(tuple(q + Vector((sx * 0.0015, -0.0026, 0.0005))), (s.muzzle_r[1] * 0.16,) * 3, subdivisions=1),
               (0.01, 0.008, 0.008))
    # lip line along each side of the muzzle to the mouth corner below the eye
    for sx in (-1, 1):
        pts = []
        for k in range(7):
            t = k / 6
            y = tip.y + 0.010 + (hc.y - 0.012 - tip.y) * t
            z = tip.z - s.muzzle_r[1] * 0.7 + (hc.z - 0.020 - (tip.z - s.muzzle_r[1] * 0.7)) * t
            q, _n = hit(Vector((sx * 0.05, y, z)), (sx, 0, -0.1))
            pts.append(tuple(q - _n * 0.0006 * s.muzzle_r[1] / 0.012))
        mb.add(nh.tube(pts[:-1], [0.0011 * s.muzzle_r[1] / 0.012] * (len(pts) - 1), sides=5), (0.03, 0.022, 0.02))
    # eyes: big, round, set forward at the muzzle base
    for sx in (-1, 1):
        at = hc + Vector((sx * s.eye_at[0], s.eye_at[1], s.eye_at[2]))
        out = Vector((sx * s.eye_out[0], s.eye_out[1], s.eye_out[2])).normalized()
        q, nn = hit(at, out)
        r = s.eye_r
        c = q - out * r * 0.62
        mb.add(nh.ellipsoid(tuple(c), (r, r, r * 0.95), subdivisions=3), s.iris)
        mb.add(nh.ellipsoid(tuple(c + out * r * 0.55), (r * 0.55, r * 0.55, r * 0.55), subdivisions=2), (0.01, 0.008, 0.008))
        mb.add(nh.ellipsoid(tuple(c + (out + Vector((0, -0.2, 0.6))).normalized() * r * 0.92), (r * 0.17,) * 3, subdivisions=1),
               (0.92, 0.92, 0.9))


def ear(s, mb, sx):
    """A simple ear without a tragus: broad base, tapering to a pointed (or rounded) tip, cupped
    forward-out, naked and dark."""
    hc = Vector(s.head_c)
    base = hc + Vector((sx * s.ear_at[0], s.ear_at[1], s.ear_at[2]))
    up = Vector((sx * s.ear_lean[0], s.ear_lean[1], s.ear_lean[2])).normalized()
    face_dir = Vector((sx * 0.45, -1.0, 0.0))
    face_dir = (face_dir - up * face_dir.dot(up)).normalized()
    side = up.cross(face_dir).normalized() * (1 if sx > 0 else -1)
    H, W = s.ear_len, s.ear_w
    rows, cols = 10, 8
    bm = bmesh.new()
    front, back = [], []
    for i in range(rows + 1):
        u = i / rows
        taper = (1 - u) ** (0.8 if s.ear_round < 0.5 else 0.45)
        w = max(W * (0.9 + 0.3 * math.sin(min(1.0, u / 0.35) * math.pi * 0.5)) * taper, 0.0006)
        rfw, rbw = [], []
        for j in range(cols + 1):
            v = j / cols * 2 - 1
            cup = 0.35 * W * (1 - v * v) * (1 - u * 0.6)
            th = 0.0016 + 0.0022 * (1 - u)
            p = base + up * (u * H) + side * (v * w)
            rfw.append(bm.verts.new(p - face_dir * cup + face_dir * th * 0.3))
            rbw.append(bm.verts.new(p - face_dir * cup - face_dir * th))
        front.append(rfw)
        back.append(rbw)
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
        if Vector(nrm).dot(face_dir) > 0.3:
            return tuple(min(1.0, x * 1.35) for x in s.ear_col)
        return s.ear_col
    mb.add(bm, col)


def finger_claws(s, mb, sx):
    """Claws on the wing fingers beyond the thumb (Onychonycteris kept one on every digit)."""
    shoulder, elbow, wrist, d3, d4, d5, ankle = s.edges

    def P(xy, lift=0.004):
        return Vector((sx * xy[0], xy[1], rf._z_of(xy[0]) + 0.012 + lift))
    tips = [(0.70, -0.130), d3, d4, d5][:s.finger_claws]
    for k, t in enumerate(tips):
        p = P(t)
        d = (p - P(wrist)).normalized()
        r = 0.0042 - 0.0005 * k
        mb.add(nh.tube([tuple(p), tuple(p + d * 0.010 + Vector((0, 0, 0.002))), tuple(p + d * 0.014 + Vector((0, 0, -0.004)))],
                       [r, r * 0.6, 0.0], sides=5), (0.12, 0.09, 0.07))


def build_bat(s):
    # rf.wing() reads these module globals: point them at this bat for the build
    rf.MEMBRANE, rf.BONE, rf.FUR = s.membrane, s.bone, s.body
    rf.wing_edges = lambda: s.edges
    rf.HALF_SPAN = s.edges[3][0]
    b = nh.MeshBuilder()
    body_and_head(s, b)
    fused = b.fuse(voxel=0.004, smooth=6, smooth_factor=0.5, max_tris=s.fur_tris)
    fused.normal_update()
    for v in fused.verts:   # woolly fur: a soft, ragged displacement
        a = 0.0016 * max(0.0, noise.noise(Vector((v.co.x * 90, v.co.y * 90, v.co.z * 40))))
        v.co += v.normal * a
    fused.normal_update()
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromBMesh(fused)
    mb = nh.MeshBuilder()
    mb.add(fused, color=paint_body(s))
    for sx in (-1, 1):
        rf.wing(mb, sx)
        ear(s, mb, sx)
        if s.finger_claws:
            finger_claws(s, mb, sx)
    if s.tail_membrane:
        rf.MEMBRANE = s.membrane
        rf.tail_membrane(mb)
    face(s, mb, tree)
    if s.extra:
        s.extra(s, mb)
    return mb.to_object(s.name)


SPEC = BatSpec(name="PteropusVampyrus")

if __name__ == "__main__":
    nh.run(lambda: build_bat(SPEC), SPEC.name, background=(0.10, 0.14, 0.20), views=((0, 70), (35, 25), (180, 40)))
