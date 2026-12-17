"""
Procedural green-banded broodsac (Leucochloridium paradoxum) for map colonies (Ground style):
the 'zombie snail'.

The fluke itself is a tiny worm in the gut of songbirds; what everyone knows is its sporocyst in
an amber snail (Succinea): long tubes packed with larvae that push up into the snail's eye
tentacles, swelling them into fat, pulsating sausages ringed with bands of emerald green, white
and dark brown, which birds mistake for caterpillars and peck off. Modelled as an infected amber
snail: a small, thin, glassy amber shell with a short spire and a huge body whorl, a pale
yellowish-grey body, and both eye tentacles swollen into banded broodsacs with the dark eye
spot at the tip. Shell sweep after lissachatina_fulica.py.

Usage:
  blender --background --python tools/blender/leucochloridium_paradoxum.py -- [--render out.png]

Output: Assets/Resources/Models/Species/ZombieSnailFluke.fbx
Pivot on the ground (sole at z = 0), faces -Y.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import nh_model as nh  # noqa: E402
import nh_ammonite as am  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

AMBER = (0.80, 0.62, 0.24)
AMBER_LIGHT = (0.94, 0.82, 0.48)
SUTURE = (0.45, 0.26, 0.08)
LIP = (0.90, 0.78, 0.55)
SKIN = (0.76, 0.70, 0.42)
SKIN_DARK = (0.50, 0.46, 0.26)
GREEN = (0.22, 0.62, 0.10)
DEEP = (0.05, 0.24, 0.08)
WHITE = (0.94, 0.94, 0.86)
BROWN = (0.22, 0.12, 0.05)
EYE = (0.04, 0.03, 0.03)

W = 3.4            # very fast whorl expansion: small spire, huge body whorl
K = math.log(W) / math.tau
WHORLS = 3.0
COIL_A = 1.0
COIL_H = 2.4
TUBE_STRETCH = 1.45
SHELL_SCALE = 0.0027
SHELL_TILT = -45
SHELL_SPIN = 165
SHELL_POS = Vector((0.0, 0.16, 0.06))
SHELL_STRETCH_Y = 1.3
SHELL_SQUASH_Z = 0.8
N_PHI = 16
PER_TURN = 34


def tube_r(g):
    gap = (1 - 1 / W) * math.hypot(COIL_A, COIL_H)
    return 1.22 * g * gap / (1 + 1 / W)


def shell():
    rings, cols = [], []
    t_end = WHORLS * math.tau
    steps = int(WHORLS * PER_TURN)
    for i in range(steps + 1):
        t = t_end * i / steps
        g = math.exp(K * t)
        a = -t
        radial = Vector((math.cos(a), math.sin(a), 0.0))
        c = radial * (COIL_A * g) + Vector((0, 0, -COIL_H * g))
        r = tube_r(g)
        ring, ring_c = [], []
        for k in range(N_PHI):
            phi = k / N_PHI * math.tau
            off = radial * (math.cos(phi) * r) + Vector((0, 0, math.sin(phi) * r * TUBE_STRETCH))
            ring.append((c + off).to_tuple())
            up = math.sin(phi)
            growth = 0.5 + 0.5 * math.sin(t * 9.0 + 2 * noise.noise(Vector((t, 0.2, 0.7))))
            col = nh.lerp(AMBER, AMBER_LIGHT, 0.3 + 0.3 * math.cos(phi) + 0.15 * growth)
            col = nh.lerp(col, SUTURE, nh.smoothstep(0.6, 0.95, abs(up)) * 0.5)
            if i == steps - 1:
                col = LIP
            elif i == steps:
                col = SKIN
            ring_c.append(col)
        rings.append(ring)
        cols.append(ring_c)
    return am.grid_mesh(rings, cols, cap_start=True, cap_end=True)


def to_model(bm):
    nh.transform(bm, Matrix.Scale(SHELL_SCALE, 4))
    nh.transform(bm, Matrix.Rotation(math.radians(SHELL_SPIN), 4, "Z"))
    nh.transform(bm, Matrix.Rotation(math.radians(SHELL_TILT), 4, "X"))
    # Succinea shells are elongate ovals (length ~2x width, Wikipedia/AnimalBase): stretch the
    # shell along the body and flatten it a little so it lies obliquely over the back
    nh.transform(bm, Matrix.Diagonal((0.92, SHELL_STRETCH_Y, SHELL_SQUASH_Z, 1.0)))
    low = min(bm.verts, key=lambda v: v.co.z).co.copy()
    cy = sum(v.co.y for v in bm.verts) / len(bm.verts)
    nh.transform(bm, Matrix.Translation(SHELL_POS - Vector((0, cy, low.z))))
    return bm


def body_parts():
    """The amber snail's body: a broad, long, flat-soled foot that shows in front of and behind
    the shell (photos: the foot is about half the shell's width and longer than the shell), a
    thick neck rising to the head."""
    parts = []
    foot = [(0, 0.66, 0.02), (0, 0.56, 0.035), (0, 0.40, 0.05), (0, 0.20, 0.06), (0, 0.0, 0.065), (0, -0.20, 0.065),
            (0, -0.34, 0.06)]
    parts.append(nh.tube(foot, [0.0, 0.04, 0.075, 0.095, 0.10, 0.095, 0.08], sides=16, scale_xy=(1.35, 0.7)))
    neck = [(0, -0.22, 0.08), (0, -0.34, 0.105), (0, -0.44, 0.12), (0, -0.50, 0.11)]
    parts.append(nh.tube(neck, [0.085, 0.078, 0.066, 0.05], sides=14, scale_xy=(1.15, 1.0)))
    parts.append(nh.ellipsoid((0, -0.48, 0.08), (0.075, 0.06, 0.05), subdivisions=2))
    return parts


def skin(co, n):
    c = nh.lerp(SKIN, SKIN_DARK, 0.3 * max(0.0, n.z))
    v = abs(noise.noise(co * 50.0))
    return nh.lerp(c, SKIN_DARK, nh.smoothstep(0.05, 0.0, v) * 0.5)


def broodsac(sx):
    """A swollen, banded eye tentacle: emerald and white rings, a dark-spotted brown tip."""
    base = Vector((sx * 0.03, -0.46, 0.13))
    d = Vector((sx * 0.30, -0.80, 0.55)).normalized()   # held forward and up (Commons photo)
    L = 0.36
    n = 14
    pts = [base + d * L * k / n for k in range(n + 1)]
    rad = [0.020 + 0.024 * math.sin(math.pi * min(1.0, 0.15 + 0.85 * k / n)) ** 0.5 for k in range(n + 1)]
    rad[-1] = 0.012
    bm = nh.tube(pts, rad, sides=14)

    def col(co, _n):
        u = (Vector(co) - base).dot(d) / L
        if u < 0.12:
            return SKIN
        if u > 0.86:
            return BROWN
        ph = (u - 0.12) * 9.0
        f = ph - math.floor(ph)
        if f < 0.42:
            return GREEN
        if f < 0.52:
            return DEEP
        if f < 0.9:
            return WHITE
        return BROWN
    tip = pts[-1]
    eye = nh.ellipsoid(tuple(tip + d * 0.004), (0.012, 0.012, 0.012), subdivisions=2)
    return [(bm, col), (eye, EYE)]


def lower_tentacles():
    out = []
    for sx in (-1, 1):
        b2 = Vector((sx * 0.03, -0.515, 0.08))
        out.append((nh.tube([b2, b2 + Vector((sx * 0.02, -0.035, -0.012)), b2 + Vector((sx * 0.028, -0.05, -0.025))],
                            [0.010, 0.007, 0.005], sides=5), SKIN))
    return out


def build():
    body = nh.MeshBuilder()
    for p in body_parts():
        body.add(p, SKIN)
    fused = body.fuse(voxel=0.011, smooth=5, smooth_factor=0.5, max_tris=3000)
    for v in fused.verts:
        if v.co.z < 0.004:
            v.co.z = 0.004
    mb = nh.MeshBuilder()
    mb.add(fused, skin)
    for sx in (-1, 1):
        for bm, c in broodsac(sx):
            mb.add(bm, c)
    for bm, c in lower_tentacles():
        mb.add(bm, c)
    mb.add(to_model(shell()))
    obj = mb.to_object("ZombieSnailFluke", roughness=0.3)
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, "ZombieSnailFluke", ground=(0.30, 0.38, 0.20), views=((40, 22), (-90, 6), (20, 65)))
