# Measures a model for the size/proportion check (model-iterate step B):
#   blender --background --python .claude/skills/model-iterate/measure.py -- <file.fbx|.glb|.ply> [hip fraction]
# Prints length (along the facing axis), height, width, their ratios, triangle count, and - for
# animals - the height above the ground of the belly (lowest point of the middle third) and
# leg length estimate (hip fraction x height, as species.json mapHip), to compare with the
# dossier's measured ratios. Species models face -Y with the pivot on the ground; plant PLYs
# from tools/flora/preview are Z-up as well.
import bpy, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
path = argv[0]
hip = float(argv[1]) if len(argv) > 1 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
ext = path.lower().rsplit(".", 1)[-1]
if ext == "fbx":
    bpy.ops.import_scene.fbx(filepath=path)
elif ext in ("glb", "gltf"):
    bpy.ops.import_scene.gltf(filepath=path)
elif ext == "ply":
    bpy.ops.wm.ply_import(filepath=path)
pts, tris = [], 0
for ob in bpy.context.scene.objects:
    if ob.type != "MESH":
        continue
    m = ob.matrix_world
    pts += [m @ v.co for v in ob.data.vertices]
    tris += sum(len(p.vertices) - 2 for p in ob.data.polygons)
lo = Vector([min(p[i] for p in pts) for i in range(3)])
hi = Vector([max(p[i] for p in pts) for i in range(3)])
L, W, H = hi.y - lo.y, hi.x - lo.x, hi.z - lo.z
print(f"MEASURE {path}")
print(f"  length (Y) {L:.3f}  width (X) {W:.3f}  height (Z) {H:.3f}  tris {tris}")
print(f"  height/length {H / L:.3f}  width/length {W / L:.3f}")
mid = [p for p in pts if lo.y + L / 3 <= p.y <= hi.y - L / 3 and abs(p.x - (lo.x + hi.x) / 2) < W * 0.15]
if mid:
    print(f"  belly clearance (lowest middle-third point above ground) / height {(min(p.z for p in mid) - lo.z) / H:.3f}")
if hip:
    print(f"  leg (hip {hip} x height) / length {hip * H / L:.3f}")
