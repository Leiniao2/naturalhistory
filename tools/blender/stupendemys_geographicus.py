"""
Procedural Stupendemys geographicus (Middle-Late Miocene of northern South
America) for map colonies: a giant side-necked freshwater turtle (Podocnemididae)
with a shell up to about 2.4-2.9 m long, one of the largest turtles ever.

Shown swimming, adult male (Cadena et al. 2020, Sci. Adv. 6:eaay4593):
- a broad (width ~0.78 x length), low carapace, highest a little in front of the
  middle, its front margin raised and the rear margin low and flared; widest
  behind the middle;
- two broad, flattened horns on the front margin flanking a deep neck notch,
  each about a fifth of the carapace width at the base, about 0.15 x carapace
  length long and curving upward (the "mature adult" profile in the paper);
- a long, low, flat skull with a pointed snout and dorsolateral orbits on a
  thick neck that bends sideways (pleurodire);
- webbed, clawed, paddle-like feet of a river turtle (not sea-turtle flippers);
- short tail; dark brown-olive carapace with scute seams, grey-olive skin.
Faces -Y, pivot at the body centre (swimmer).

Usage:
  blender --background --python tools/blender/stupendemys_geographicus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/StupendemysGeographicus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
import nh_model as nh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SHELL = (0.25, 0.22, 0.15)
SHELL_RIM = (0.33, 0.29, 0.20)
SEAM = (0.11, 0.10, 0.07)
SKIN = (0.36, 0.36, 0.30)
SKIN_DARK = (0.24, 0.24, 0.20)
BELLY = (0.66, 0.62, 0.48)
CLAW = (0.16, 0.14, 0.11)
HORN = (0.40, 0.35, 0.24)       # keratin-sheathed carapace horns, a little paler than the shell
HORN_TIP = (0.62, 0.57, 0.46)   # worn, scuffed tips

# carapace layout (model units; carapace length 1.24)
CX, CY = 0.0, -0.04             # polar centre of the shell (its highest point is just in front)
HALF_W = 0.485
FRONT, BACK = 0.58, 0.66        # from the centre to the front / rear margin
HORN_X = 0.17                   # horn centre-lines either side of the neck notch


def outline_r(th):
    """Carapace outline radius (top view) at angle th from the polar centre; th = -pi/2 is forward."""
    c, s = math.cos(th), math.sin(th)
    ry = FRONT if s < 0 else BACK
    wx = HALF_W * (1.0 + 0.05 * s)                  # widest behind the middle
    r = 1.0 / math.sqrt((c / wx) ** 2 + (s / ry) ** 2)
    d = (th + math.pi / 2 + math.pi) % math.tau - math.pi   # angle from straight ahead
    r -= 0.07 * math.exp(-(d / 0.16) ** 2)          # neck notch between the horns
    return r


def edge_z(th):
    return 0.008 - 0.035 * math.sin(th)             # front margin raised, rear margin low


def carapace(n_ang=96, n_rad=14):
    """Lens-shaped shell: a low dome on top, a flatter plastron below, rounded rim."""
    bm = bmesh.new()

    def top(rho, th):
        r = outline_r(th)
        x, y = CX + math.cos(th) * r * rho, CY + math.sin(th) * r * rho
        dome = 0.17 * (1.0 - rho ** 2) ** 0.6 * (1.0 - 0.10 * rho * math.sin(th))
        return Vector((x, y, edge_z(th) * rho ** 2 + 0.012 + dome))

    def bot(rho, th):
        r = outline_r(th)
        x, y = CX + math.cos(th) * r * rho, CY + math.sin(th) * r * rho
        belly = 0.10 * (1.0 - rho ** 2) ** 0.5
        return Vector((x, y, edge_z(th) * 0.5 * rho ** 2 - 0.012 - belly))

    rhos = [math.sin(0.5 * math.pi * k / n_rad) for k in range(1, n_rad + 1)]   # denser at the rim
    ths = [k / n_ang * math.tau for k in range(n_ang)]
    tc = bm.verts.new(top(0.0, 0.0))
    bc = bm.verts.new(bot(0.0, 0.0))
    T = [[bm.verts.new(top(r, t)) for t in ths] for r in rhos]
    Bt = [[bm.verts.new(bot(r, t)) for t in ths] for r in rhos]
    # rounded rim: one ring outside the outline at mid height
    rim = []
    for t in ths:
        r = outline_r(t) + 0.012
        rim.append(bm.verts.new(Vector((CX + math.cos(t) * r, CY + math.sin(t) * r, edge_z(t) * 0.75))))
    for k in range(n_ang):
        j = (k + 1) % n_ang
        bm.faces.new([tc, T[0][k], T[0][j]])
        bm.faces.new([bc, Bt[0][j], Bt[0][k]])
        for i in range(n_rad - 1):
            bm.faces.new([T[i][k], T[i + 1][k], T[i + 1][j], T[i][j]])
            bm.faces.new([Bt[i][k], Bt[i][j], Bt[i + 1][j], Bt[i + 1][k]])
        bm.faces.new([T[-1][k], rim[k], rim[j], T[-1][j]])
        bm.faces.new([Bt[-1][k], Bt[-1][j], rim[j], rim[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def paddle(mb, root, elbow, tip, chord, sx, claws, thick=0.26):
    """Webbed river-turtle foot: a round limb into a broad, flat, leaf-shaped web with a
    rounded edge (aerofoil-like section), claws along the leading edge near the tip."""
    root, elbow, tip = Vector(root), Vector(elbow), Vector(tip)
    mb.add(nh.tube([root, root.lerp(elbow, 0.5), elbow], [0.08, 0.07, 0.06], sides=12,
                   scale_xy=(1.0, 0.9)), SKIN)
    pts = [elbow.lerp(tip, t) for t in (0.0, 0.2, 0.45, 0.7, 0.86, 0.96, 1.0)]
    radii = [chord * k for k in (0.42, 0.62, 0.86, 1.0, 0.92, 0.6, 0.0)]   # a fan, widest near the toes
    mb.add(nh.tube(pts, radii, sides=14, scale_xy=(1.0, thick)), SKIN)
    # claws: short dark curved cones fanned along the front edge of the web
    fwd = (tip - elbow).normalized()
    side = fwd.cross(Vector((0, 0, 1))).normalized()
    if side.y > 0:        # point toward the head (-Y)
        side = -side
    L = (tip - elbow).length
    for i in range(claws):     # claws poke out of the rounded web edge at the toe tips
        a = math.radians(-55 + 110 * i / max(1, claws - 1))
        d = (fwd * math.cos(a) + side * math.sin(a)).normalized()
        at = elbow.lerp(tip, 0.76) + fwd * (L * 0.22 * math.cos(a)) + side * (chord * 0.88 * math.sin(a))
        mb.add(nh.tube([at - d * 0.012, at + d * 0.022, at + d * 0.036 - Vector((0, 0, 0.006))],
                       [0.008, 0.005, 0.0], sides=6), CLAW)


def build():
    b = nh.MeshBuilder()
    b.add(carapace(), SHELL)
    # horns: broad, flattened, curving up from the front margin either side of the neck notch
    for sx in (-1, 1):
        x = sx * HORN_X
        pts = [(x * 0.95, -0.38, 0.10), (x, -0.52, 0.085), (x * 1.02, -0.63, 0.10),
               (x * 1.02, -0.70, 0.15), (x * 0.98, -0.715, 0.205), (x * 0.95, -0.705, 0.235)]
        b.add(nh.tube(pts, [0.095, 0.095, 0.078, 0.052, 0.030, 0.0], sides=16, scale_xy=(1.35, 0.58)), HORN)
    # neck: thick, slightly bent to one side (side-necked turtle)
    b.add(nh.tube([(0, -0.40, -0.005), (0.01, -0.58, 0.0), (0.03, -0.70, 0.005), (0.045, -0.78, 0.01)],
                  [0.095, 0.085, 0.075, 0.07], sides=16, scale_xy=(1.2, 0.85)), SKIN)
    # head: long, low and flat, pointed snout
    hx = 0.048
    b.add(nh.tube([(hx, -0.76, 0.012), (hx, -0.82, 0.018), (hx + 0.002, -0.89, 0.016),
                   (hx + 0.004, -0.95, 0.006), (hx + 0.005, -0.985, -0.002), (hx + 0.005, -0.997, -0.004)],
                  [0.075, 0.082, 0.074, 0.056, 0.036, 0.0], sides=16, scale_xy=(1.3, 0.68)), SKIN)
    b.add(nh.tube([(hx, -0.78, -0.012), (hx, -0.87, -0.022), (hx + 0.004, -0.96, -0.018)],
                  [0.062, 0.052, 0.022], sides=12, scale_xy=(1.15, 0.55)), BELLY)          # lower jaw
    # limbs: front pair reaching out and back mid-stroke, hind pair trailing
    for sx in (-1, 1):
        paddle(b, (sx * 0.36, -0.30, -0.02), (sx * 0.56, -0.36, -0.035), (sx * 0.78, -0.24, -0.05),
               0.10, sx, 5)
        paddle(b, (sx * 0.30, 0.36, -0.03), (sx * 0.44, 0.48, -0.04), (sx * 0.62, 0.70, -0.05),
               0.09, sx, 4)
    b.add(nh.tube([(0, 0.52, -0.02), (0, 0.64, -0.03), (0.01, 0.74, -0.04)], [0.05, 0.035, 0.0], sides=10,
                  scale_xy=(1.0, 0.8)), SKIN)
    fused = b.fuse(voxel=0.011, smooth=3, smooth_factor=0.5, max_tris=14000)
    fused.normal_update()
    col = fused.loops.layers.color.get("Col")
    for f in fused.faces:
        for l in f.loops:
            c = l[col]
            c = (c[0], c[1], c[2])
            p = l.vert.co
            dx, dy = p.x - CX, p.y - CY
            th = math.atan2(dy, dx)
            rho = math.hypot(dx, dy) / outline_r(th)
            horn = abs(abs(p.x) - HORN_X) < 0.13 and p.y < -0.50 and p.z > 0.02 and (rho > 0.97 or p.z > 0.12)
            if horn:
                t = nh.smoothstep(0.10, 0.23, p.z)
                c = nh.lerp(HORN, HORN_TIP, t * t)
                l[col] = (c[0], c[1], c[2], nh.HORN_ALPHA)
                continue
            if rho < 1.02 and l.vert.normal.z > 0.1 and p.z > edge_z(th) - 0.002:
                c = shell_paint(p, rho, th)
            elif rho < 0.92 and l.vert.normal.z < -0.3:
                c = nh.lerp(BELLY, SHELL_RIM, 0.25)                      # plastron
            elif not (near(c, CLAW) or near(c, BELLY)):
                c = nh.lerp(SKIN, SKIN_DARK, nh.smoothstep(-0.2, 0.8, l.vert.normal.z))   # darker above
            l[col] = (c[0], c[1], c[2], 1.0)
    mb = nh.MeshBuilder()
    mb.add(fused)
    for sx in (-1, 1):   # dorsolateral eyes on the flat skull
        at = Vector((hx + sx * 0.07, -0.875, 0.046))
        nh.eye(mb, at, (sx * 0.75, -0.15, 0.65), 0.013, SKIN, iris=(0.22, 0.18, 0.08))
    return mb.to_object("StupendemysGeographicus")


def near(c, ref, tol=0.03):
    return all(abs(a - b) < tol for a, b in zip(c, ref))


def shell_paint(p, rho, th):
    """Scute seams: vertebrals, pleurals, marginals; paler rim, dark mottling."""
    w = outline_r(0.0 if p.x >= 0 else math.pi)
    u = abs(p.x - CX) / w                       # 0 at the midline, 1 at the rim
    v = (p.y - CY) / (FRONT if p.y < CY else BACK)
    d = 1.0
    if rho < 0.86:
        d = min(d, abs(u - 0.20 * (1.0 - 0.25 * v * v)) * 1.6)                # vertebral | pleural
        if u < 0.20:
            for vy in (-0.62, -0.32, -0.02, 0.28, 0.56):
                d = min(d, abs(v - vy) * 1.3)
        else:
            for vy in (-0.45, -0.12, 0.20, 0.50):
                d = min(d, abs(v - vy - 0.08 * (u - 0.2)) * 1.3)
    d = min(d, abs(rho - 0.86) * 1.6)                                          # pleural | marginal
    if rho > 0.86:
        d = min(d, (0.5 - abs(((th / math.tau * 24.0) % 1.0) - 0.5)) * 0.35)
    c = nh.lerp(SHELL, SHELL_RIM, nh.smoothstep(0.80, 1.0, rho))
    m = noise.noise(Vector((p.x * 7, p.y * 7, 0.3)))
    c = nh.lerp(c, SEAM, 0.25 * max(0.0, m))
    seam = 1.0 - nh.smoothstep(0.03, 0.07, d)
    return nh.lerp(c, SEAM, 0.95 * seam)


if __name__ == "__main__":
    nh.run(build, "StupendemysGeographicus", background=(0.04, 0.10, 0.13), views=((35, 35), (-90, 5), (0, 80)))
