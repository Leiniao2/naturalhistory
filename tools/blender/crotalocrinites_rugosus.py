"""
Procedural Crotalocrinites rugosus (mid-Silurian, Wenlock crinoid from Gotland, Sweden,
and the Wenlock Limestone of England) for map colonies (Fixed style).

A sea lily: a branching root holdfast on the sea floor, a stout stem of stacked
columnals, a small cup (calyx) and the genus' hallmark - arms that branch again and
again and are joined side by side into five broad, net-like, ruffled fans which spread
into a wide funnel (when closed they fold together like a rattle; Crotalocrinites means
"rattle crinoid"). Pale purplish-grey to buff. Faces -Y, pivot on the sea floor.

Usage:
  blender --background --python tools/blender/crotalocrinites_rugosus.py -- [--render out.png]

Output: Assets/Resources/Models/Species/CrotalocrinitesRugosus.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bmesh  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

import nh_model as nh  # noqa: E402

NAME = "CrotalocrinitesRugosus"
STEM = (0.62, 0.55, 0.52)
STEM_DARK = (0.40, 0.34, 0.33)
CUP = (0.56, 0.46, 0.46)
FAN = (0.74, 0.62, 0.58)
FAN_DARK = (0.42, 0.32, 0.34)
EDGE = (0.86, 0.78, 0.68)

STEM_H = 1.05
CUP_Z = STEM_H + 0.05
STEM_R = 0.048


def stem(mb):
    """Stout round stem of stacked columnals (each a low barrel, so the outline is beaded),
    thickening a little toward the root."""
    n = 30
    pts, radii = [], []
    for i in range(n + 1):
        t = i / n
        pts.append(Vector((0.035 * math.sin(t * 2.3), 0.025 * math.sin(t * 1.7 + 0.4), STEM_H * t)))
        bead = 0.006 * abs(math.cos(t * n * 0.5 * math.pi))
        radii.append(STEM_R * (1.12 - 0.15 * t) + bead)
    mb.add(nh.tube(pts, radii, sides=10),
           lambda co, n: nh.lerp(STEM, STEM_DARK, 0.55 * nh.smoothstep(0.55, 0.95, math.cos(co.z * 2 * math.pi * 22.0))))


def roots(mb):
    """Radix: knobbly roots that branch twice and creep over the sea floor."""
    def branch(p, d, length, r, depth):
        q = p + d * length
        q.z = max(0.012, q.z)
        mid = (p + q) * 0.5 + Vector((0, 0, 0.01 * depth))
        mb.add(nh.tube([p, mid, q], [r, r * 0.85, r * 0.6], sides=7), STEM_DARK)
        for k in range(2 if depth else 0):
            knob = p + (q - p) * (0.35 + 0.3 * k)
            mb.add(nh.uv_ellipsoid(tuple(knob), (r * 0.7, r * 0.7, r * 0.6), 6, 4), STEM_DARK)
        if depth:
            for s in (-0.45, 0.5):
                c, si = math.cos(s), math.sin(s)
                nd = Vector((d.x * c - d.y * si, d.x * si + d.y * c, -0.08)).normalized()
                branch(q, nd, length * 0.65, r * 0.6, depth - 1)
    for k in range(5):
        a = k / 5 * math.tau + 0.3
        d = Vector((math.cos(a), math.sin(a), -0.35)).normalized()
        branch(Vector((0, 0, 0.07)), d, 0.15, 0.032, 2)


def fan(mb, a0, a1):
    """One arm fan of a ray: the ray's arms branch again and again and are joined side by side
    into a net-like sheet, pleated along the arms (radial ridges) and spreading up and out into
    a sector of the funnel; its outer margin is scalloped by the arm tips."""
    bm = bmesh.new()
    nu, nv = 42, 9
    ridges = 7.0
    thick = 0.012
    top, bot = [], []
    for i in range(nv + 1):
        v = i / nv
        trow, brow = [], []
        for j in range(nu + 1):
            u = j / nu
            a = a0 + (a1 - a0) * u
            # scalloped margin: the arm tips stand out a little beyond the web
            tip = 0.025 * v ** 4 * (0.5 + 0.5 * math.cos(u * ridges * 2 * math.pi))
            r = 0.085 + 0.42 * v + tip
            z = CUP_Z + 0.02 + 0.40 * v - 0.06 * v * v
            # rounded pleats along the arms, growing outward; the sheet bends down at the fan edges
            pl = 0.016 * (0.25 + v) * math.cos(u * ridges * 2 * math.pi)
            edge = 0.03 * v * (abs(u - 0.5) * 2) ** 3
            nup = Vector((-math.cos(a) * 0.55, -math.sin(a) * 0.55, 0.85)).normalized()  # inner side
            p = Vector((math.cos(a) * r, math.sin(a) * r, z)) - nup * (pl - edge)
            # lens-shaped section: thick along the middle, closing to an edge at the sides and margin
            t = thick * math.sqrt(max(0.0, 1 - (2 * u - 1) ** 6)) * math.sqrt(max(0.0, 1 - v ** 6))
            if t < 1e-5:
                vt = vb = bm.verts.new(p)
            else:
                vt = bm.verts.new(p + nup * t)
                vb = bm.verts.new(p - nup * t)
            trow.append(vt)
            brow.append(vb)
        top.append(trow)
        bot.append(brow)
    # explicit winding (inner side faces up/in, outer side down/out); recalc_face_normals on a
    # thin pleated sheet flips patches of faces and the bake then shows dark blotches
    for i in range(nv):
        for j in range(nu):
            for grid, flip in ((top, True), (bot, False)):
                quad = [grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]]
                if flip:
                    quad.reverse()
                quad = list(dict.fromkeys(quad))
                if len(quad) >= 3:
                    try:
                        bm.faces.new(quad)
                    except ValueError:
                        pass
    # close the inner end (hidden in the cup)
    for j in range(nu):
        quad = [top[0][j], top[0][j + 1], bot[0][j + 1], bot[0][j]]
        quad = list(dict.fromkeys(quad))
        if len(quad) >= 3:
            try:
                bm.faces.new(quad)
            except ValueError:
                pass
    half = (a1 - a0) * 0.5
    mid = (a0 + a1) * 0.5

    def col(co, n):
        r = math.hypot(co.x, co.y)
        a = math.atan2(co.y, co.x)
        da = (a - mid + math.pi) % math.tau - math.pi
        u = da / half * 0.5 + 0.5
        # arms: light ridges along the pleats; the net between them a little darker, with
        # fine cross-links (pinnule mesh) as faint rings
        arm = 0.5 + 0.5 * math.cos(u * ridges * 2 * math.pi)
        mesh = 0.5 + 0.5 * math.cos(r * 2 * math.pi * 9.0)
        c = nh.lerp(FAN_DARK, FAN, 0.45 + 0.55 * arm)
        c = nh.lerp(c, FAN_DARK, 0.18 * mesh * (1 - arm))
        c = nh.lerp(c, EDGE, 0.6 * nh.smoothstep(0.42, 0.52, r))
        return nh.lerp(c, FAN_DARK, 0.12 * (0.5 + 0.5 * noise.noise(co * 12.0)))
    mb.add(bm, col)


def cup(mb):
    """Small low cup of thick plates; the five rays rise from its rim."""
    mb.add(nh.uv_ellipsoid((0, 0, CUP_Z), (0.095, 0.095, 0.075), 20, 10,
                           deform=lambda n: 0.75 if n.z < 0 else 0.9),
           lambda co, n: CUP if math.cos(math.atan2(co.y, co.x) * 5) < 0.75 else STEM_DARK)
    for k in range(5):  # ray bases (first brachials) where each fan springs from the cup
        a = k / 5 * math.tau
        d = Vector((math.cos(a), math.sin(a), 0))
        mb.add(nh.tube([Vector((0, 0, CUP_Z)) + d * 0.05, Vector((0, 0, CUP_Z + 0.05)) + d * 0.10],
                       [0.032, 0.026], sides=8), CUP)


def build():
    mb = nh.MeshBuilder()
    stem(mb)
    roots(mb)
    cup(mb)
    for k in range(5):
        a = k / 5 * math.tau
        fan(mb, a - 0.60, a + 0.60)
    obj = mb.to_object(NAME, roughness=0.6)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, NAME, ground=(0.30, 0.30, 0.27), background=(0.05, 0.14, 0.18), views=((30, 25), (0, 70), (-90, 5)))
