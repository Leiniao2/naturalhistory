"""
Procedural black-necked spitting cobra (Naja nigricollis, today; savannas and
dry woodland of sub-Saharan Africa) for map colonies.

A slender, smooth elapid of 1.2-2.2 m that defends itself by spraying venom
into an attacker's eyes from forward-pointing fang openings. Much smaller and
shorter-headed than the king cobra, with a modest, narrow hood. Black to dark
grey-brown above and below, the throat pale (cream to pinkish) crossed by a
broad black neck band that shows when the hood is spread.
Shown lying flat with the hood spread (rear() can raise the forebody, but the game
bends the body into the slither wave). Built with nh_pal_snake.py.
Faces -Y, pivot on the ground.

Usage:
  blender --background --python tools/blender/naja_nigricollis.py -- [--render out.png]

Output: Assets/Resources/Models/Species/NajaNigricollis.fbx
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nh_model as nh  # noqa: E402
import nh_pal_snake as sn  # noqa: E402
from mathutils import Vector, noise  # noqa: E402

SPEC = sn.Spec(
    name="NajaNigricollis",
    length=1.7, girth=0.034, head_len=0.075, head_w=0.036, neck=0.82, tail=0.20,
    base=(0.085, 0.078, 0.070), saddle=(0.045, 0.042, 0.040), belly=(0.20, 0.18, 0.16),
    saddles=30, saddle_w=0.25, side_spots=0.0, head_col=(0.07, 0.065, 0.06), voxel=0.010,
)

THROAT = (0.80, 0.68, 0.55)       # pale cream-pink throat
BAND = (0.025, 0.022, 0.022)      # broad black neck band
EYE_DARK = (0.04, 0.035, 0.03)

HOOD_LEN = 0.22                   # hood length behind the head
REAR_LIFT = math.radians(50)      # rearing angle of the raised forebody


def throat_paint(c, co, n, h0, h1):
    """Pale throat under the head and hood with a broad black band across it."""
    under = nh.smoothstep(-0.05, -0.45, n.z)
    if under <= 0.0:
        return c
    t = (co.y - (h0 - SPEC.head_len * 0.6)) / (h1 + 0.05 - (h0 - SPEC.head_len * 0.6))
    if t < 0.0 or t > 1.0:
        return c
    pale = nh.smoothstep(0.0, 0.08, t) * (1.0 - nh.smoothstep(0.85, 1.0, t))
    c = nh.lerp(c, THROAT, pale * under * (0.85 + 0.15 * noise.noise(co * 40)))
    band = nh.smoothstep(0.36, 0.42, t) * (1.0 - nh.smoothstep(0.62, 0.68, t))
    c = nh.lerp(c, BAND, band * under)
    # thin second dark bar nearer the chin, as in many populations
    bar2 = nh.smoothstep(0.17, 0.20, t) * (1.0 - nh.smoothstep(0.24, 0.27, t))
    return nh.lerp(c, BAND, 0.8 * bar2 * under)


def rear(me, y_start, z_axis):
    """Bend the forebody up off the ground (first bend) and back to level at the neck
    (second bend) so the head is held horizontal, like a cobra on guard."""
    b1, b2 = 0.22, 0.08                 # arc lengths of the two bends
    straight = 0.20                     # the hood, held up facing forward
    ymin = min(v.co.y for v in me.vertices)
    steps = 400
    ds = (y_start - ymin + 0.02) / steps

    def phi(s):
        if s < b1:
            return REAR_LIFT * nh.smoothstep(0.0, b1, s)
        s -= b1 + straight
        if s < 0:
            return REAR_LIFT
        return REAR_LIFT * (1.0 - nh.smoothstep(0.0, b2, s))

    table = [(0.0, Vector((0.0, y_start, z_axis)), 0.0)]
    pos = Vector((0.0, y_start, z_axis))
    for i in range(steps):
        s = (i + 0.5) * ds
        a = phi(s)
        pos = pos + Vector((0.0, -math.cos(a), math.sin(a))) * ds
        table.append(((i + 1) * ds, pos.copy(), phi((i + 1) * ds)))
    for v in me.vertices:
        s = y_start - v.co.y
        if s <= 0.0:
            continue
        k = min(int(s / ds), steps)
        _s0, c, a = table[k]
        c = c + Vector((0.0, -math.cos(a), math.sin(a))) * (s - _s0)
        up = Vector((0.0, math.sin(a), math.cos(a)))
        v.co = Vector((v.co.x, c.y, c.z)) + up * (v.co.z - z_axis)


def build():
    obj = sn.build(SPEC)
    me = obj.data
    vs = me.vertices
    ymin = min(v.co.y for v in vs)
    h0 = ymin + SPEC.head_len * 1.15            # back of the head
    h1 = h0 + HOOD_LEN                           # end of the hood
    # repaint the throat first, on the straight body, with the unspread normals
    col = me.color_attributes["Col"]
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = vs[me.loops[li].vertex_index]
            c = tuple(col.data[li].color_srgb[:3])
            if max(c) > 0.3 and c[2] < 0.2 or max(c) < 0.03:   # eyes, pupils, tongue
                continue
            c = throat_paint(c, v.co, v.normal, h0, h1)
            # faint grey-brown mottling so the black body still reads as scaled skin
            c = nh.lerp(c, (0.16, 0.14, 0.12), 0.35 * nh.smoothstep(0.35, 0.7, noise.noise(v.co * 55)))
            col.data[li].color_srgb = (c[0], c[1], c[2], 1.0)
    # narrow hood: the neck ribs spread sideways and flatten the neck behind the head
    for v in vs:
        if h0 - 0.015 < v.co.y < h1:
            t = (v.co.y - h0) / (h1 - h0)
            k = math.sin(math.pi * max(0.0, min(1.0, t)) ** 0.75) ** 1.2   # rounded oval outline
            v.co.x *= 1.0 + 1.8 * k
            v.co.z = SPEC.girth * 0.88 + (v.co.z - SPEC.girth * 0.88) * (1.0 - 0.35 * k)
    # taper the last of the tail to a point (the voxel remesh leaves a blunt stub)
    ymax = max(v.co.y for v in vs)
    for v in vs:
        t = nh.smoothstep(ymax - 0.12, ymax, v.co.y)
        if t > 0.0:
            zc = SPEC.girth * 0.25
            f = 1.0 - 0.75 * t
            v.co.x *= f
            v.co.z = zc + (v.co.z - zc) * f
    # rear(me, ...) left out: the game bends and coils the body flat (mapGait Slither), like the king cobra
    me.update()
    nh.ground_to_zero(obj)
    return obj


if __name__ == "__main__":
    nh.run(build, SPEC.name, ground=(0.52, 0.44, 0.30), views=((35, 30), (-90, 8), (0, 75), (25, 12)))
