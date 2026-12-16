# Blender (batch): shrink .nhm models over a triangle budget (tools/mobile/ASSETS.md), keeping each
# face's colour. The map's plant tiles run to 300k triangles; a phone board shows 30 of them.
#   Blender -b --python tools/mobile/decimate_nhm.py -- <in dir> <out dir> [max triangles = 5000]
import bpy, os, struct, sys

args = sys.argv[sys.argv.index("--") + 1:]
src, dst = args[0], args[1]
budget = int(args[2]) if len(args) > 2 else 5000
os.makedirs(dst, exist_ok=True)


def read(path):
    b = open(path, "rb").read()
    nv, nt = struct.unpack_from("<II", b, 4)
    mn = struct.unpack_from("<3f", b, 12); sz = struct.unpack_from("<3f", b, 24)
    o = 36
    q = struct.unpack_from(f"<{nv * 3}H", b, o); o += 6 * nv
    wide = nv > 65535
    t = struct.unpack_from(f"<{nt * 3}{'I' if wide else 'H'}", b, o); o += (12 if wide else 6) * nt
    c = b[o:o + 3 * nt]
    v = [tuple(mn[k] + q[i * 3 + k] / 65535 * sz[k] for k in range(3)) for i in range(nv)]
    return v, [t[i * 3:i * 3 + 3] for i in range(nt)], [tuple(c[i * 3:i * 3 + 3]) for i in range(nt)]


def write(path, verts, tris, cols):
    mn = [min(p[k] for p in verts) for k in range(3)]
    sz = [max(1e-6, max(p[k] for p in verts) - mn[k]) for k in range(3)]
    wide = len(verts) > 65535
    with open(path, "wb") as f:
        f.write(b"NHM1"); f.write(struct.pack("<II", len(verts), len(tris)))
        f.write(struct.pack("<3f", *mn)); f.write(struct.pack("<3f", *sz))
        for p in verts:
            f.write(struct.pack("<3H", *(int(round((p[k] - mn[k]) / sz[k] * 65535)) for k in range(3))))
        for t in tris:
            f.write(struct.pack("<3I" if wide else "<3H", *t))
        for c in cols:
            f.write(bytes(c))


for name in sorted(os.listdir(src)):
    if not name.endswith(".nhm"):
        continue
    verts, tris, cols = read(os.path.join(src, name))
    if len(tris) <= budget:
        write(os.path.join(dst, name), verts, tris, cols)
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new("m")
    me.from_pydata(verts, [], tris)
    attr = me.attributes.new("col", "FLOAT_COLOR", "FACE")
    for i, c in enumerate(cols):
        attr.data[i].color = (c[0] / 255, c[1] / 255, c[2] / 255, 1)
    ob = bpy.data.objects.new("m", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    mod = ob.modifiers.new("d", "DECIMATE")
    mod.ratio = budget / len(tris)
    bpy.ops.object.modifier_apply(modifier="d")
    me = ob.data
    me.calc_loop_triangles()
    a = me.attributes["col"]
    out_v = [tuple(v.co) for v in me.vertices]
    out_t, out_c = [], []
    for lt in me.loop_triangles:
        out_t.append(tuple(lt.vertices))
        c = a.data[lt.polygon_index].color
        out_c.append(tuple(int(round(max(0, min(1, c[k])) * 255)) for k in range(3)))
    write(os.path.join(dst, name), out_v, out_t, out_c)
    print("DEC", name, len(tris), "->", len(out_t))
