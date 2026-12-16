# Natural History mobile: 3D assets

The level board is drawn in real time with each platform's own renderer: OpenGL ES 3 on Android
and SceneKit on iOS. The models come from the main game:

- **Animals.** `models/<speciesId>.nhm`. `tools/mobile/export_models.py` (Blender, batch) makes them
  from the species' low-poly FBX: `Assets/Resources/Models/Species/<Model>_LOD2.fbx`, or the base
  FBX when there is no LOD2.
- **Plants and ground cover.** `flora/<age>_<Kind>_<variant>.nhm`. `Assets/Editor/MobileFloraExport.cs`
  (Unity, batch) makes them with the map's own flora builders (`MapFeatureMeshes`): each period's
  typical plants, per terrain kind.

Both are capped by `tools/mobile/decimate_nhm.py` (Blender): animals at 6,000 triangles, tiles at
5,000. Some of the map's plant tiles run to 300,000, and a board shows 30 tiles. They go in
`tools/mobile/pack/models` and `tools/mobile/pack/flora`, and `sync.sh` copies both folders into
the apps' `pack/`.

```sh
B=/Applications/Blender.app/Contents/MacOS/Blender
U=/Applications/Unity/Hub/Editor/6000.5.10f1/Unity.app/Contents/MacOS/Unity
$B -b --python tools/mobile/export_models.py -- tools/mobile/pack/pack.json /tmp/nh/models
$U -batchmode -quit -nographics -projectPath . -executeMethod NaturalHistory.EditorTools.MobileFloraExport.Run -floraOut /tmp/nh/flora
$B -b --python tools/mobile/decimate_nhm.py -- /tmp/nh/models tools/mobile/pack/models 6000
$B -b --python tools/mobile/decimate_nhm.py -- /tmp/nh/flora tools/mobile/pack/flora 5000
node tools/mobile/anim.js     # pack/models/anim.json: how each species moves, attacks and defends
tools/mobile/sync.sh
```

Flora files are named `<age index>_<TerrainKind>_<0|1>.nhm`. Fresh water has none, sea has only
variant 0 (a reef), and a mountain's tiles are a massif. A board picks variant `cell % 2` and falls
back to variant 0. It puts a reef on a sea cell only when `cell % 3 == 0`, so the sea stays open.

## The `.nhm` format (little-endian)

The models are flat-shaded, with one colour per triangle, so a model is positions, triangles and
face colours. Normals are computed on load, one per triangle.

| bytes | what |
|---|---|
| 4 | magic `NHM1` |
| 4 | `u32 nverts` |
| 4 | `u32 ntris` |
| 12 | `f32 min[3]`, the bounding box corner |
| 12 | `f32 size[3]`, the bounding box size (each ≥ 1e-6) |
| 6·nverts | `u16 q[3]` per vertex: `pos = min + q / 65535 · size` |
| 2·3·ntris (or 4·3·ntris if nverts > 65535) | triangle indices, `u16` (or `u32`) |
| 3·ntris | `u8 r, g, b` per triangle, sRGB |

Model conventions:

- Y is up and the model faces +Z (towards the viewer of the board).
- Its feet are at y = 0 and it is centred on x = z = 0.
- The units are the source model's. The apps scale every model to fit a hex, using `size`.
- Triangles wind counter-clockwise when seen from outside.
- Flora tiles are made for a hex of radius 1, centre to corner, pointy-top, centred on the origin.

## Loading

Each app expands the indexed mesh into one vertex per triangle corner (position, the triangle's
normal, the triangle's colour), so that flat shading needs no shader tricks. A model is loaded
once and drawn as many times as needed.
