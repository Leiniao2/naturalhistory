"""
Procedural giant Pacific octopus (Enteroctopus dofleini, Pleistocene to today,
North Pacific from California to Japan) for map colonies.

The largest octopus, usually 3-5 m across the arms and 15-50 kg. Proportions from
field and aquarium photos (dossier tools/dossiers/animals/enteroctopus_dofleini.md):
a big, baggy mantle (ML ~0.5 m in large adults) held up and back over the head,
covered in longitudinal skin folds and large, truncate (paddle-like) papillae; a
head narrower than the mantle with large raised eyes and a horizontal bar pupil;
eight very thick-based arms ~3.5-4x the mantle length, webbed for ~1/4 of their
length, each with two alternating rows of big cream suckers that grow to 6 cm.
Reddish-brown with scattered white spots on the mantle and web.

Shown crawling with its arms spread over the sea floor, the arm tips curling and
twisting so the sucker rows show. Pivot at the bounding-box centre, faces -Y.

Usage:
  blender --background --python tools/blender/enteroctopus_dofleini.py -- [--render out.png]

Output: Assets/Resources/Models/Species/EnteroctopusDofleini.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Matrix, Quaternion, Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402

SKIN = (0.60, 0.22, 0.13)
DARK = (0.38, 0.11, 0.07)
PALE = (0.88, 0.62, 0.50)
SPOT = (0.93, 0.86, 0.78)
SUCKER = (0.95, 0.84, 0.74)
SUCKER_IN = (0.80, 0.52, 0.44)

ML = 0.29            # mantle length (model units); arms ~3.6x this
ARM_R0 = 0.058       # arm radius where it leaves the web crown

# per arm: (length, lateral bend, tip curl: 'up' rolls up and back, 'side' coils flat,
#           curl turns, twist of the oral face toward the viewer at the tip)
# arm order: k = 0..3 right side front->back, 4..7 left side back->front
ARMS = [
    (0.98, 0.9, "side", 1.6, 0.9),
    (1.00, -0.6, "up", 1.3, 0.0),
    (0.96, 0.7, "side", 1.4, 1.2),
    (0.90, -0.5, "up", 1.2, 0.0),
    (0.92, 0.4, "up", 1.1, 0.0),
    (0.95, -0.8, "side", 1.5, -1.1),
    (1.02, 0.6, "up", 1.4, 0.0),
    (0.97, -0.9, "side", 1.7, -0.8),
]


def flerp(a, b, t):
    return a + (b - a) * t


def arm_radius(s, L):
    t = s / L
    base = 1.0 + 0.30 * (1.0 - nh.smoothstep(0.0, 0.30, t))     # fleshy, webbed arm roots
    return ARM_R0 * base * (1 - t) ** 0.85 + 0.0035


def arm_frames(k):
    """Centre line, radius, tangent and oral (sucker-side) direction along arm k."""
    L, bend, kind, turns, twist = ARMS[k]
    side_sign = 1 if k < 4 else -1
    a = math.radians(-90 + (k + 0.5) * 45)        # front pair either side of -Y
    h = a
    n = 64
    ds = L / (n - 1)
    s_curl = L * (0.62 if kind == "up" else 0.58)
    p = Vector((math.cos(a) * 0.075, math.sin(a) * 0.075 - 0.02, 0.0))
    pts, rad, tan, oral = [], [], [], []
    T = Vector((math.cos(h), math.sin(h), 0))
    O = Vector((0, 0, -1))
    curl_axis = None
    for i in range(n):
        s = i * ds
        r = arm_radius(s, L)
        if s <= s_curl:
            # spread over the floor with a gentle S-bend; the base rises into the crown
            h += bend * 1.25 * math.sin(s / L * math.pi * 1.6) * ds
            T = Vector((math.cos(h), math.sin(h), 0))
            z = flerp(0.095, r * 0.92, nh.smoothstep(0.0, 0.16 * L, s))
            cur = Vector((p.x, p.y, z))
            O = Vector((0, 0, -1))
        else:
            u = (s - s_curl) / (L - s_curl)
            # a planar spiral: the turned angle grows as u^1.7, so the tip coils tightly
            kappa = turns * math.tau * 1.7 * u ** 0.7 / (L - s_curl)
            if kind == "up":
                if curl_axis is None:      # fixed at the curl start (T turns vertical later)
                    curl_axis = T.cross(Vector((0, 0, 1))).normalized()
                q = Quaternion(curl_axis, kappa * ds)
            else:
                q = Quaternion(Vector((0, 0, 1)), kappa * ds * side_sign * (1 if bend > 0 else -1))
            T = (q @ T).normalized()
            O = (q @ O).normalized()
            cur = cur + T * ds if i else cur
            if kind == "side":
                cur.z = max(cur.z, r * 0.92) + 0.002 * u
        if s <= s_curl:
            p = p + T * ds
        pts.append(cur.copy())
        rad.append(r)
        tan.append(T.copy())
        tw = twist * nh.smoothstep(0.35, 1.0, s / L)
        oral.append((Quaternion(T, tw) @ O).normalized())
    rad[-1] = 0.0
    return pts, rad, tan, oral


def sucker(bm, c, o, t, sr):
    """A sucker: a raised cream rim round a sunken centre, facing o on the arm."""
    o = o.normalized()
    sx = t.cross(o).normalized()
    sy = o.cross(sx).normalized()
    m = 6
    outer, inner = [], []
    for j in range(m):
        a = j / m * math.tau
        d = sx * math.cos(a) + sy * math.sin(a)
        outer.append(bm.verts.new(c + d * sr - o * sr * 0.25))
        inner.append(bm.verts.new(c + d * sr * 0.62 + o * sr * 0.32))
    mid = bm.verts.new(c + o * sr * 0.02)
    faces = []
    for j in range(m):
        jj = (j + 1) % m
        faces.append(bm.faces.new([outer[j], outer[jj], inner[jj], inner[j]]))
        faces.append(bm.faces.new([inner[j], inner[jj], mid]))
    return faces


def mantle_deform(n):
    """Longitudinal folds and lumpy skin on the mantle (n: unit vector, mantle axis = Y)."""
    ang = math.atan2(n.x, n.z)
    folds = 0.05 * math.sin(ang * 9 + 2.0 * noise.noise(n * 2.0)) * (1 - abs(n.y)) ** 0.5
    bag = 1.0 + 0.10 * n.y          # baggy: fuller toward the rear tip
    return bag + folds + 0.06 * noise.noise(n * 3.0)


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    tilt = Matrix.Rotation(math.radians(-32), 3, "X")      # mantle raised up and back
    m_c = Vector((0, 0.17, 0.235))
    parts.add(nh.ellipsoid(tuple(m_c), (0.135, ML / 2, 0.125), subdivisions=5,
                           rotation=tilt, deform=mantle_deform), grey)
    # big truncate papillae and skin flaps over the mantle and head
    for i in range(64):
        u = (i * 0.618034) % 1.0
        v = 0.12 + 0.80 * ((i * 0.381966 + 0.13) % 1.0)
        ang = (u - 0.5) * math.radians(250)
        y = (v - 0.5) * ML * 0.95
        ry = math.sqrt(max(0.0, 1 - (2 * y / ML) ** 2))
        loc = Vector((math.sin(ang) * 0.115 * ry, y, math.cos(ang) * 0.105 * ry))
        nrm = Vector((math.sin(ang), 0, math.cos(ang)))
        at = tilt @ (loc + nrm * 0.004) + m_c
        size = 0.013 + 0.010 * ((i * 7) % 5) / 4
        parts.add(nh.ellipsoid(tuple(at), (size, size, size * 0.8), subdivisions=1), grey)
    # head: narrower than the mantle, eye turrets on top
    parts.add(nh.ellipsoid((0, 0.0, 0.115), (0.10, 0.09, 0.085), subdivisions=4), grey)
    for sx in (-1, 1):
        parts.add(nh.ellipsoid((sx * 0.066, -0.012, 0.165), (0.042, 0.040, 0.038), subdivisions=3), grey)
    # arm crown and web: a thin scalloped sheet joining the arm bases
    def web_deform(n):
        ang = math.atan2(n.y, n.x) - math.radians(-90 + 22.5)
        lobe = abs(math.cos(ang * 4)) ** 0.6
        return 0.66 + 0.34 * lobe
    parts.add(nh.ellipsoid((0, -0.02, 0.050), (0.42, 0.42, 0.030), subdivisions=5, deform=web_deform), grey)
    parts.add(nh.ellipsoid((0, -0.02, 0.07), (0.13, 0.13, 0.06), subdivisions=3), grey)   # arm crown
    arms = []
    for k in range(8):
        pts, rad, tan, oral = arm_frames(k)
        arms.append((pts, rad, tan, oral))
        parts.add(nh.tube([tuple(p) for p in pts], rad, sides=10), grey)
    fused = parts.fuse(voxel=0.0065, smooth=4, smooth_factor=0.5, max_tris=11500)

    def skin_color(co, n):
        top = nh.smoothstep(0.05, 0.25, co.z) * nh.smoothstep(-0.1, 0.7, n.z)
        c = nh.lerp(SKIN, DARK, 0.45 * top)
        w = noise.noise(co * 9.0)
        c = nh.lerp(c, DARK, 0.45 * nh.smoothstep(0.05, 0.45, w))
        c = nh.lerp(c, (0.55, 0.30, 0.20), 0.35 * nh.smoothstep(0.1, 0.5, noise.noise(co * 4.0 + Vector((5, 1, 2)))))
        if n.z < -0.2 and co.z < 0.06:          # paler oral face of the arms and web
            c = nh.lerp(c, PALE, 0.7)
        sp = noise.noise(co * 38.0 + Vector((3.1, 0.7, 1.9)))
        if co.z > 0.02 and n.z > -0.2:
            c = nh.lerp(c, SPOT, 0.8 * nh.smoothstep(0.55, 0.66, sp))     # white spots
        return c

    mb = nh.MeshBuilder()
    mb.add(fused, color=skin_color)
    # suckers: two alternating rows, wherever the oral face is visible
    sb = bmesh.new()
    for pts, rad, tan, oral in arms:
        L = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
        acc, nxt, row = 0.0, 0.16 * L, 0
        for i in range(1, len(pts) - 2):
            acc += (pts[i] - pts[i - 1]).length
            if acc < nxt:
                continue
            r = rad[i]
            o, t = oral[i], tan[i]
            sr = r * 0.52
            nxt = acc + sr * 1.55
            if o.z < -0.55 and pts[i].z < r * 1.4:     # face down on the floor: hidden
                row += 1
                continue
            side = t.cross(o).normalized()
            c = pts[i] + o * r * 0.86 + side * r * 0.36 * (1 if row % 2 else -1)
            sucker(sb, c, o, t, sr)
            row += 1
    mb.add(sb, color=lambda co, n: SUCKER)
    # eyes: pale iris with a dark horizontal bar pupil, set in the turrets
    for sx in (-1, 1):
        at = Vector((sx * 0.096, -0.022, 0.176))
        out = Vector((sx * 0.85, -0.35, 0.40)).normalized()
        r = 0.024
        mb.add(nh.ellipsoid(tuple(at - out * r * 0.35), (r, r, r), subdivisions=3), (0.82, 0.74, 0.52))
        bar = nh.ellipsoid((0, 0, 0), (r * 0.62, r * 0.13, r * 0.24), subdivisions=2)
        e_long = Vector((0, 0, 1)).cross(out).normalized()      # horizontal, fore-aft
        e_short = out.cross(e_long).normalized()
        basis = Matrix((e_long, e_short, out)).transposed().to_4x4()
        nh.transform(bar, Matrix.Translation(at + out * r * 0.55) @ basis)
        mb.add(bar, (0.02, 0.02, 0.02))
        mb.add(nh.ellipsoid(tuple(at + out * r * 0.55 + Vector((0, -0.004, 0.008))), (r * 0.16,) * 3,
                            subdivisions=1), (0.95, 0.95, 0.92))
    obj = mb.to_object("EnteroctopusDofleini", roughness=0.35)
    vs = obj.data.vertices
    lo = Vector((min(v.co.x for v in vs), min(v.co.y for v in vs), min(v.co.z for v in vs)))
    hi = Vector((max(v.co.x for v in vs), max(v.co.y for v in vs), max(v.co.z for v in vs)))
    c = (lo + hi) / 2
    for v in vs:
        v.co -= c
    return obj


if __name__ == "__main__":
    nh.run(build, "EnteroctopusDofleini", background=(0.05, 0.16, 0.22), views=((35, 30), (-90, 8), (0, 85)))
