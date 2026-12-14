"""
Procedural Peltephilus ferox (Early-Middle Miocene of Patagonia) for map colonies: the
"horned armadillo", roughly 0.8-1.1 m long including the tail (about 11 kg).

An armadillo build (dossier: tools/dossiers/animals/peltephilus_ferox.md):
  * a long, low, flat-topped carapace (length : height about 2.6 : 1 for the shell
    alone) made of transverse rows of osteoderms, with a skirt that hangs down over
    the upper legs; the middle rows are the deeper, overlapping movable bands;
  * a short, deep, broad head with a bony shield of polygonal plates, small ears behind;
  * the trademark pair of tall, pointed horn-like osteoderms side by side over the
    nasals, in front of the eyes;
  * short, stout legs mostly hidden under the skirt; forefeet with three long curved
    digging claws, hind feet with five shorter ones;
  * a tapering tail about a fifth of the total length, sheathed in rings of armour.
The carapace and tail are lofted shells with real band steps (geometry, not paint);
the soft body, head and legs are fused. Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/peltephilus_ferox.py -- [--render out.png]

Output: Assets/Resources/Models/Species/PeltephilusFerox.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SHELL = (0.55, 0.46, 0.33)
SHELL_PALE = (0.68, 0.59, 0.44)
SEAM = (0.24, 0.19, 0.14)
SKIN = (0.40, 0.31, 0.24)
HAIR = (0.40, 0.32, 0.23)
FOOT = (0.27, 0.21, 0.16)
NOSE = (0.55, 0.40, 0.36)
HORN = (0.70, 0.63, 0.48)
HORN_TIP = (0.22, 0.18, 0.14)
CLAW = (0.20, 0.16, 0.12)

# carapace: front and rear y, rows of osteoderms, the movable rows in the middle
Y0, Y1 = -0.50, 0.44
ROWS = 17
MOVABLE = (6, 12)          # row indices with the deeper overlapping steps


def _lerp_keys(keys, t):
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-9)
            u = u * u * (3 - 2 * u)
            return v0 + (v1 - v0) * u
    return keys[-1][1]


# side profile (t = 0 front edge, 1 rear edge)
TOP = ((0.0, 0.405), (0.18, 0.475), (0.55, 0.50), (0.85, 0.48), (1.0, 0.395))
HALF_W = ((0.0, 0.150), (0.22, 0.200), (0.55, 0.215), (0.85, 0.200), (1.0, 0.160))
SKIRT = ((0.0, 0.215), (0.12, 0.175), (0.5, 0.150), (0.85, 0.165), (1.0, 0.205))


def carapace_section(t, theta, inset=0.0):
    """Point on the shell at y-parameter t and angle theta (0 = dorsal midline,
    +-pi/2 = skirt edge). Egg-shaped: a full dome, sides curving down into the skirt."""
    top = _lerp_keys(TOP, t) - inset
    w = _lerp_keys(HALF_W, t) - inset
    zb = _lerp_keys(SKIRT, t)
    n = 2.25
    s, c = math.sin(theta), math.cos(theta)
    x = w * math.copysign(abs(s) ** (2 / n), s)
    z = zb + (top - zb) * abs(c) ** (2 / n)
    # the skirt flares a touch outward at its lower edge
    x *= 1.0 + 0.04 * max(0.0, abs(s) - 0.85) / 0.15
    return x, z


def band_rings():
    """y positions of the loft rings with each row's overlap step: (t, lift) pairs.
    Each row rises toward its rear edge, then steps down to the next row."""
    out = [(0.0, 0.0)]
    for i in range(ROWS):
        a, b = i / ROWS, (i + 1) / ROWS
        amp = 0.009 if MOVABLE[0] <= i <= MOVABLE[1] else 0.004
        out.append((a + 0.02 / ROWS, 0.0))
        out.append((a + 0.55 * (b - a), amp * 0.45))
        out.append((b - 0.06 / ROWS, amp))
    out.append((1.0, 0.0))
    return out


def carapace():
    bm = bmesh.new()
    n_out, n_in = 26, 8
    rings = []
    tmax = math.pi / 2
    for (t, lift) in band_rings():
        y = Y0 + (Y1 - Y0) * t
        ring = []
        for k in range(n_out + 1):
            th = -tmax + 2 * tmax * k / n_out
            x, z = carapace_section(t, th)
            # lift outward along the rough normal (more on the back than at the skirt)
            nx, nz = math.sin(th), math.cos(th)
            fade = 0.4 + 0.6 * math.cos(th) ** 0.5 if abs(th) < tmax else 0.4
            ring.append(bm.verts.new((x + nx * lift * fade, y, z + nz * lift * fade)))
        for k in range(n_in - 1, 0, -1):
            th = -tmax + 2 * tmax * k / n_in
            x, z = carapace_section(t, th, inset=0.022)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    m = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(m):
            j = (k + 1) % m
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def carapace_colour(co, _n):
    t = (co.y - Y0) / (Y1 - Y0)
    row = t * ROWS
    ph = row % 1.0
    seam_row = 1.0 - nh.smoothstep(0.0, 0.07, min(ph, 1 - ph))
    # osteoderms in each row: rectangular in the movable bands, rounder in the shields
    ang = math.atan2(co.x, co.z - 0.12)
    per = 22.0 if MOVABLE[0] <= int(row) <= MOVABLE[1] else 17.0
    gx = (ang * per / math.pi + (0.5 if int(row) % 2 else 0.0)) % 1.0
    seam_col = 1.0 - nh.smoothstep(0.0, 0.12, min(gx, 1 - gx))
    base = nh.lerp(SHELL, SHELL_PALE, 0.5 + 0.5 * noise.noise(co * 11.0))
    base = nh.lerp(base, SHELL_PALE, 0.15 * nh.smoothstep(0.5, 0.95, ph))  # rear edge of each row catches light
    movable = MOVABLE[0] <= int(row) <= MOVABLE[1]
    c = nh.lerp(base, SEAM, max((0.8 if movable else 0.5) * seam_row, (0.4 if movable else 0.6) * seam_col))
    if co.z < 0.22:  # the skirt edge darkens
        c = nh.lerp(c, SEAM, 0.35 * nh.smoothstep(0.22, 0.15, co.z))
    return c


def tail():
    """A tapering tail of armour rings, hanging slightly toward the ground."""
    bm = bmesh.new()
    p0, p1, p2 = Vector((0, 0.36, 0.25)), Vector((0, 0.60, 0.14)), Vector((0, 0.82, 0.045))
    sides, nring = 14, 9
    rings = []
    samples = []
    for i in range(nring):
        a, b = i / nring, (i + 1) / nring
        samples += [(a + 0.01, 0.0), (a + 0.6 * (b - a), 0.5), (b - 0.01, 1.0)]
    samples.append((1.0, 0.0))
    for (u, lift) in samples:
        p = (1 - u) ** 2 * p0 + 2 * (1 - u) * u * p1 + u * u * p2
        d = (2 * (1 - u) * (p1 - p0) + 2 * u * (p2 - p1)).normalized()
        r = 0.085 * (1 - u) ** 1.15 + 0.008
        r += lift * (0.010 * (1 - u) + 0.003)
        side = Vector((1, 0, 0))
        up = side.cross(d).normalized()
        ring = []
        for k in range(sides):
            a = k / sides * math.tau
            ring.append(bm.verts.new(p + side * math.cos(a) * r + up * math.sin(a) * r * 0.92))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new([a[k], a[j], b[j], b[k]])
    bm.faces.new(list(reversed(rings[0])))
    tip = bm.verts.new(tuple(p2 + (p2 - p1).normalized() * 0.012))
    for k in range(sides):
        bm.faces.new([rings[-1][k], rings[-1][(k + 1) % sides], tip])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def tail_colour(co, _n):
    u = (co.y - 0.36) / 0.46
    ph = (u * 9) % 1.0
    seam = 1.0 - nh.smoothstep(0.0, 0.12, min(ph, 1 - ph))
    ang = math.atan2(co.x, co.z)
    gx = (ang * 7 / math.pi) % 1.0
    seam = max(seam, 0.6 * (1.0 - nh.smoothstep(0.0, 0.12, min(gx, 1 - gx))))
    base = nh.lerp(SHELL, SHELL_PALE, 0.5 + 0.5 * noise.noise(co * 13.0))
    return nh.lerp(base, SEAM, 0.8 * seam)


# head geometry anchors
HB = Vector((0, -0.50, 0.27))     # back of the skull
SN = Vector((0, -0.79, 0.165))    # snout tip


def build():
    b = nh.MeshBuilder()
    # soft body inside the shell: belly fur below the skirt, filling up to the shell
    b.add(nh.ellipsoid((0, -0.02, 0.255), (0.175, 0.47, 0.135), subdivisions=4), HAIR)
    b.add(nh.ellipsoid((0, 0.0, 0.32), (0.175, 0.46, 0.14), subdivisions=4), HAIR)
    b.add(nh.ellipsoid((0, 0.33, 0.26), (0.15, 0.13, 0.13), subdivisions=3), HAIR)   # rump to the tail
    # neck under the nuchal edge
    b.add(nh.ellipsoid((0, -0.48, 0.255), (0.12, 0.10, 0.105), subdivisions=3), SKIN)
    # head: short, deep, broad behind, a wedge to the blunt snout
    b.add(nh.ellipsoid(tuple(HB + Vector((0, -0.07, -0.025))), (0.105, 0.11, 0.095), subdivisions=4), SKIN)
    b.add(nh.tube([tuple(HB + Vector((0, -0.07, -0.02))), tuple(HB.lerp(SN, 0.6) + Vector((0, 0, -0.01))),
                   tuple(SN + Vector((0, 0.02, 0)))], [0.090, 0.070, 0.050], sides=16, scale_xy=(1.0, 1.08)), SKIN)
    b.add(nh.ellipsoid(tuple(SN + Vector((0, 0.012, -0.003))), (0.030, 0.026, 0.028), subdivisions=3), NOSE)
    # lower jaw, deep
    b.add(nh.tube([tuple(HB + Vector((0, -0.05, -0.085))), tuple(SN + Vector((0, 0.05, -0.05)))],
                  [0.06, 0.03], sides=12, scale_xy=(1.0, 0.8)), SKIN)
    # head shield: a low bony cap over the skull roof, from behind the horns to the nape
    b.add(nh.ellipsoid(tuple(HB + Vector((0, -0.085, 0.022))), (0.080, 0.150, 0.045), subdivisions=4,
                       deform=lambda v: 1.0 - 0.28 * max(0.0, -v.y) * abs(v.x)), SHELL)
    # nuchal band: closes the shell's front opening over the neck
    b.add(nh.ellipsoid((0, -0.465, 0.345), (0.125, 0.055, 0.075), subdivisions=3), SHELL)
    # legs: short, stout, mostly under the skirt
    legs = []
    for sx in (-1, 1):
        for (y, front) in ((-0.36, True), (0.27, False)):
            x = sx * 0.145
            top = Vector((x * 0.85, y, 0.27))
            knee = Vector((x * 1.05, y + (-0.01 if front else 0.035), 0.12))
            foot = Vector((x * 1.08, y - 0.03, 0.035))
            b.add(nh.tube([tuple(top), tuple(knee), tuple(foot)], [0.068, 0.055, 0.042], sides=12), HAIR)
            b.add(nh.ellipsoid(tuple(foot + Vector((0, -0.03, -0.01))), (0.048, 0.07, 0.028), subdivisions=3), FOOT)
            legs.append((foot, front, sx))
    fused = b.fuse(voxel=0.010, smooth=3, smooth_factor=0.5, max_tris=4000)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    # repaint: head shield plates, the shell colour on the filler
    for f in fused.faces:
        for l in f.loops:
            co = l.vert.co
            c = l[col]
            c = (c[0], c[1], c[2])
            if -0.70 < co.y < -0.47 and co.z > 0.295 + (co.y + 0.5) * 0.30 and abs(co.x) < 0.075 + (co.y + 0.5) * 0.12:
                cell = noise.noise(Vector((co.x * 30, co.y * 24, 0.5)))
                edge = 0.8 * (1.0 - nh.smoothstep(0.0, 0.03, abs(cell)))
                base = nh.lerp(SHELL, SHELL_PALE, 0.5 + 0.5 * noise.noise(co * 17.0))
                c = nh.lerp(base, SEAM, 0.75 * edge)
            elif co.y > -0.47 and co.z < 0.21:
                c = nh.lerp(HAIR, FOOT, nh.smoothstep(0.12, 0.03, co.z))
            l[col] = (c[0], c[1], c[2], 1.0)

    mb = nh.MeshBuilder()
    mb.add(fused)
    mb.add(carapace(), carapace_colour)
    mb.add(tail(), tail_colour)
    # the paired nasal horns: tall, laterally flattened cones over the nasals, in front of the eyes
    for sx in (-1, 1):
        root = Vector((sx * 0.032, -0.690, 0.268))
        mid = root + Vector((sx * 0.007, 0.010, 0.065))
        tip = root + Vector((sx * 0.016, 0.034, 0.128))
        mb.add(nh.tube([tuple(root + Vector((0, 0, -0.02))), tuple(root), tuple(mid), tuple(tip)],
                       [0.034, 0.032, 0.020, 0.0], sides=12, scale_xy=(0.62, 1.0)),
               nh.horn_gradient(root, tip, HORN, HORN_TIP), alpha=nh.HORN_ALPHA)
    # small rounded ears behind the head shield
    for sx in (-1, 1):
        mb.add(nh.ellipsoid((sx * 0.088, -0.462, 0.36), (0.016, 0.034, 0.052), subdivisions=2,
                            rotation=None), FOOT)
    # eyes: small, mid-side, below the shield edge
    for sx in (-1, 1):
        nh.eye(mb, (sx * 0.083, -0.625, 0.235), (sx * 0.9, -0.25, 0.2), 0.0105, SKIN)
    # claws: three long curved digging claws on the forefeet, five short ones behind
    for foot, front, sx in legs:
        spread = (-0.5, 0.0, 0.5) if front else (-0.7, -0.35, 0.0, 0.35, 0.7)
        for a in spread:
            base = foot + Vector((math.sin(a) * 0.032, -0.085, 0.008))
            ln = (0.085 if abs(a) < 0.1 else 0.065) if front else 0.035
            dirv = Vector((math.sin(a) * 0.35, -1.0, 0.0)).normalized()
            p1 = base + dirv * ln * 0.55 + Vector((0, 0, -0.004))
            p2 = base + dirv * ln + Vector((0, 0, -0.02))
            mb.add(nh.tube([tuple(base), tuple(p1), tuple(p2)], [0.011 if front else 0.008, 0.007, 0.0], sides=6,
                           scale_xy=(0.7, 1.0)), CLAW, alpha=nh.HORN_ALPHA)
    obj = mb.to_object("PeltephilusFerox")
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "PeltephilusFerox", ground=(0.45, 0.42, 0.30), views=((35, 20), (-90, 5), (-20, 10)))
