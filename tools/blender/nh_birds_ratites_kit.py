"""
Small helpers shared by the birds-batch "ratites" set (cassowary, elephant bird, kiwi, great auk,
kakapo, peafowl, hoatzin), on top of the shared bird builders nh_neo_bigbird.py, nh_pal_bird.py
and nh_neo_soar.py:

  * repaint(obj, fn): recolours a finished object's "Col" corners with fn(co, normal, rgb) -> rgb
    (or None to keep), KEEPING the alpha marks (bare skin, jaw, horn) the builders wrote.
  * attach(obj, mb): adds the shells collected in a MeshBuilder (casques, wattles, crests, trains,
    deep bills...) to a finished object, in its own coordinates, keeping its jaw UVs and alpha
    marks; one material slot. Use alpha= on mb.add for horn (nh.HORN_ALPHA) or bare skin (0.3).
  * bigbird_head(spec): the head centre nh_neo_bigbird.build() used for a Spec (before grounding,
    which for a standing bird moves it by ~0).
"""

import bpy
from mathutils import Vector

import nh_model as nh

BARE = 0.3


def repaint(obj, fn):
    me = obj.data
    attr = me.color_attributes.get("Col")
    if attr is None:
        return obj
    verts = me.vertices
    for li, loop in enumerate(me.loops):
        v = verts[loop.vertex_index]
        c = attr.data[li].color_srgb
        nc = fn(v.co, v.normal, (c[0], c[1], c[2]))
        if nc is not None:
            attr.data[li].color_srgb = (nc[0], nc[1], nc[2], c[3])
    return obj


def attach(obj, mb):
    extra = mb.to_object(obj.name + "_extra")
    bpy.ops.object.select_all(action="DESELECT")
    extra.select_set(True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.join()
    me = obj.data
    for p in me.polygons:
        p.material_index = 0
    while len(me.materials) > 1:
        me.materials.pop(index=len(me.materials) - 1)
    zs = [v.co.z for v in me.vertices]
    print(f"{obj.name}: with extras, height {max(zs) - min(zs):.3f} (lowest {min(zs):.3f})")
    return obj


def bigbird_head(s):
    bw, bl, bh = s.body
    C = Vector((0, 0.05, s.hip + bh * 0.35))
    top = C + Vector(s.neck[-1])
    return top + Vector((0, -s.head_r * 0.4, s.head_r * 0.3))
