"""
Procedural Spirula spirula (ram's horn squid, deep mesopelagic oceans worldwide) for map
colonies (Swim style). A tiny coleoid barely 5 cm long: a short, blunt, rounded body ending
in a swollen posterior knob that houses a small, loosely coiled, gas-filled internal shell
(shown as a faint coiled ridge through the translucent skin) with a glowing green photophore
at the very tip, a head with large eyes, eight short arms and two longer tentacles. It hangs
head-down in the water when resting. Pivot at the body centre, arms forward/down (-Y).

Usage:
  blender --background --python tools/blender/spirula_spirula.py -- [--render out.png]

Output: Assets/Resources/Models/Species/SpirulaSpirula.fbx
"""

import math
import sys
from pathlib import Path

import bmesh
from mathutils import Vector, noise

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_ammonite as am  # noqa: E402

BODY = (0.66, 0.58, 0.60)
DARK = (0.40, 0.34, 0.38)
SHELL_LINE = (0.80, 0.78, 0.74)
PHOTO = (0.42, 0.95, 0.55)
ARM = (0.60, 0.52, 0.54)
EYE = (0.03, 0.03, 0.05)
IRIS = (0.30, 0.30, 0.20)

Y_COLLAR, Y_END = -0.26, 0.40

# (y, radius): blunt rounded body from the arm collar, holding its width, swelling into a
# rounded posterior knob (houses the internal shell) then tapering to a point at the tip.
BODY_R = [(Y_COLLAR, 0.0), (Y_COLLAR + 0.02, 0.085), (0.0, 0.11), (0.14, 0.115), (0.24, 0.125),
          (0.32, 0.105), (0.37, 0.06), (Y_END - 0.015, 0.012), (Y_END, 0.0)]


def _interp(table, y):
    if y <= table[0][0]:
        return table[0][1]
    for (y0, v0), (y1, v1) in zip(table, table[1:]):
        if y <= y1:
            t = (y - y0) / (y1 - y0)
            t = t * t * (3 - 2 * t)
            return v0 + (v1 - v0) * t
    return table[-1][1]


def body_shape(y):
    return _interp(BODY_R, y)


def mantle():
    bm = bmesh.new()
    ny, na = 32, 20
    rings = []
    for i in range(ny):
        y = Y_COLLAR + (Y_END - Y_COLLAR) * i / (ny - 1)
        r = body_shape(y)
        if i in (0, ny - 1) or r < 0.006:
            rings.append([bm.verts.new((0, y, 0))])
            continue
        rings.append([bm.verts.new((r * math.cos(k / na * math.tau), y, r * math.sin(k / na * math.tau)))
                      for k in range(na)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for k in range(na):
                bm.faces.new([b[(k + 1) % na], b[k], a[0]])
        elif len(b) == 1:
            for k in range(na):
                bm.faces.new([a[k], a[(k + 1) % na], b[0]])
        else:
            for k in range(na):
                j = (k + 1) % na
                bm.faces.new([a[k], a[j], b[j], b[k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def body_color(p, n):
    r = max(math.hypot(p.x, p.z), 1e-3)
    up = nh.smoothstep(-0.3, 0.7, p.z / r)
    col = nh.lerp(BODY, DARK, up * 0.6)
    sp = noise.noise(p * 40.0)
    col = nh.lerp(col, DARK, nh.smoothstep(0.30, 0.55, sp) * 0.3)
    # faint coiled shell ridge showing through the translucent skin of the rear knob
    if p.y > 0.18:
        ang = math.atan2(p.z, p.x) + p.y * 9.0
        ring = abs(((ang / math.tau) % 1.0) - 0.5)
        g = nh.smoothstep(0.08, 0.0, ring) * nh.smoothstep(0.16, 0.30, p.y)
        col = nh.lerp(col, SHELL_LINE, 0.5 * g)
    return col


def arm_path(k, n_arms, length, tentacle=False):
    a = (k + 0.5) / n_arms * math.tau
    d = Vector((math.cos(a), 0, math.sin(a)))
    pts, radii = [], []
    n = 14 if tentacle else 9
    for i in range(n):
        t = i / (n - 1)
        r = 0.028 + length * t
        bend = Vector((-d.z, 0, d.x)) * 0.02 * t * t * (1 if k % 2 else -1)
        y = Y_COLLAR - 0.02 - r * 0.25
        p = d * r * 0.5 + bend + Vector((0, y - Y_COLLAR + 0.02, 0)) * 0 + Vector((0, 0, 0))
        p = Vector((d.x * r, Y_COLLAR - 0.02 - r * 0.9, d.z * r)) + bend
        pts.append(tuple(p))
        base_r = 0.009 if tentacle else 0.014
        radii.append(base_r * (1 - t) ** 1.1 + 0.0012)
    radii[-1] = 0.0
    return pts, radii


def build():
    parts = nh.MeshBuilder()
    grey = (0.5, 0.5, 0.5)
    parts.add(mantle(), grey)
    parts.add(nh.ellipsoid(center=(0, Y_COLLAR + 0.01, 0.0), radii=(0.085, 0.09, 0.08), subdivisions=3), grey)
    for s in (-1, 1):
        parts.add(nh.ellipsoid(center=(s * 0.058, Y_COLLAR + 0.015, 0.014), radii=(0.034, 0.038, 0.034),
                               subdivisions=3), grey)
    fused = parts.fuse(voxel=0.009, smooth=5, smooth_factor=0.5, max_tris=4500)
    mb = nh.MeshBuilder()
    mb.add(fused, color=body_color)
    for s in (-1, 1):
        c = Vector((s * 0.085, Y_COLLAR + 0.015, 0.03))
        mb.add(nh.ellipsoid(center=c, radii=(0.026, 0.034, 0.032), subdivisions=2),
               color=lambda co, n, s=s: EYE if n.x * s > 0.5 else IRIS)
    for k in range(8):
        pts, radii = arm_path(k, 8, 0.11)
        mb.add(nh.tube(pts, radii, sides=5, cap_start=False), ARM)
    for s in (-1, 1):
        pts, radii = arm_path(0 if s < 0 else 1, 8, 0.17, tentacle=True)
        mb.add(nh.tube(pts, radii, sides=5, cap_start=False), ARM)
    # glowing green photophore at the tip of the posterior knob
    mb.add(nh.ellipsoid((0, Y_END - 0.01, 0.0), (0.028, 0.022, 0.028), subdivisions=2), PHOTO)
    obj = mb.to_object("SpirulaSpirula", roughness=0.4)
    corners = [Vector(c) for c in obj.bound_box]
    centre = sum(corners, Vector()) / 8
    for v in obj.data.vertices:
        v.co -= centre
    return obj


if __name__ == "__main__":
    nh.run(build, "SpirulaSpirula", background=(0.03, 0.08, 0.14), views=((35, 25), (-90, 8), (0, 90)))
