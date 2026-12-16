# Blender (batch): the pack's animals as .nhm models for the mobile apps (tools/mobile/ASSETS.md).
#   /Applications/Blender.app/Contents/MacOS/Blender -b --python tools/mobile/export_models.py -- \
#       <pack.json> <out dir> [species ids...]
# Takes each species' low-poly FBX (<Model>_LOD2.fbx, else <Model>.fbx), joins its meshes,
# triangulates, turns it Y-up facing +Z, sets its feet on y = 0, and writes positions, triangles and
# one colour per triangle (the average of its corners' vertex colours).
import bpy, bmesh, json, os, struct, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
args = sys.argv[sys.argv.index("--") + 1:]
pack_file, out_dir, only = args[0], args[1], set(args[2:])
os.makedirs(out_dir, exist_ok=True)

species_json = json.load(open(os.path.join(ROOT, "Assets/Resources/Data/species.json")))
models = {s["id"]: s.get("model") for s in species_json.get("species", species_json)}
pack = json.load(open(pack_file))
wanted = [i for i in pack["species"] if not only or i in only]


def fbx_for(species):
    m = models.get(species)
    if not m:
        return None
    base = os.path.join(ROOT, "Assets/Resources", m)
    for p in (base + "_LOD2.fbx", base + ".fbx"):
        if os.path.exists(p):
            return p
    return None


def srgb(c):  # linear → sRGB byte
    c = max(0.0, min(1.0, c))
    c = 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    return int(round(c * 255))


def export(species, path, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if not meshes:
        return "no mesh"
    deps = bpy.context.evaluated_depsgraph_get()
    verts, tris, cols = [], [], []
    for o in meshes:
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.transform(o.matrix_world)
        layer = None
        attr = me.color_attributes.active_color or (me.color_attributes[0] if len(me.color_attributes) else None)
        if attr is not None:
            if attr.domain == "CORNER":
                layer = ("loop", bm.loops.layers.float_color.get(attr.name) or bm.loops.layers.color.get(attr.name))
            else:
                layer = ("vert", bm.verts.layers.float_color.get(attr.name) or bm.verts.layers.color.get(attr.name))
        base = len(verts)
        for v in bm.verts:
            x, y, z = v.co
            verts.append((x, z, -y))  # Blender Z-up → Y-up
        for f in bm.faces:
            tris.append(tuple(base + l.vert.index for l in f.loops))
            if layer and layer[1] is not None:
                cs = [l[layer[1]] if layer[0] == "loop" else l.vert[layer[1]] for l in f.loops]
                cols.append(tuple(srgb(sum(c[k] for c in cs) / 3) for k in range(3)))
            else:
                mat = o.material_slots[f.material_index].material if o.material_slots else None
                c = mat.diffuse_color if mat else (0.6, 0.6, 0.6, 1)
                cols.append(tuple(srgb(c[k]) for k in range(3)))
        bm.free()
        ev.to_mesh_clear()
    # feet on y = 0, centred on x and z
    mn = [min(v[k] for v in verts) for k in range(3)]
    mx = [max(v[k] for v in verts) for k in range(3)]
    shift = ((mn[0] + mx[0]) / 2, mn[1], (mn[2] + mx[2]) / 2)
    verts = [(v[0] - shift[0], v[1] - shift[1], v[2] - shift[2]) for v in verts]
    mn = [min(v[k] for v in verts) for k in range(3)]
    size = [max(1e-6, max(v[k] for v in verts) - mn[k]) for k in range(3)]
    wide = len(verts) > 65535
    with open(out, "wb") as f:
        f.write(b"NHM1")
        f.write(struct.pack("<II", len(verts), len(tris)))
        f.write(struct.pack("<3f", *mn))
        f.write(struct.pack("<3f", *size))
        for v in verts:
            f.write(struct.pack("<3H", *(int(round((v[k] - mn[k]) / size[k] * 65535)) for k in range(3))))
        fmt = "<3I" if wide else "<3H"
        for t in tris:
            f.write(struct.pack(fmt, *t))
        for c in cols:
            f.write(struct.pack("<3B", *c))
    return f"{len(verts)}v {len(tris)}t"


done = missing = 0
for sid in wanted:
    out = os.path.join(out_dir, sid + ".nhm")
    path = fbx_for(sid)
    if not path:
        missing += 1
        print("MISSING", sid)
        continue
    try:
        print("OK", sid, export(sid, path, out))
        done += 1
    except Exception as e:  # keep going: one bad model shouldn't stop the batch
        print("FAIL", sid, e)
print(f"exported {done}, missing {missing}")
