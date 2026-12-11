---
name: model-iterate
description: Iteratively improve a procedural species model (tools/blender/*.py) by comparing renders with real reference photos - fetch photos, render matching views, put them side by side, score structure and skin against a checklist, edit, repeat until it matches. Use when a model "looks wrong", is too crude, lacks skin detail, or the user asks to compare a model with real pictures.
---

# Model iterate: photo-matched refinement loop

Every species model is a Blender script in `tools/blender/` that builds the mesh procedurally and
exports `Assets/Resources/Models/Species/<Model>.fbx`. This skill is a loop: look at real
photos, render the model from the same angles, compare them on one sheet, fix the biggest
differences, and go again - until the checklist passes. Do not stop after one pass: most models
need 4-8 rounds.

Repo: `~/Personal/naturalhistory` (shared with other sessions - never stash/reset; don't commit
unless asked). Use your scratchpad as `$S` for everything temporary.

## 0. Find the script

```sh
grep -n '"model": "Models/Species/<Model>"' Assets/Resources/Data/species.json   # the species entry
grep -ln '"<Model>"\|name="<Model>"' tools/blender/*.py                          # its script
```

Note which builder it uses (`nh_neo_quad` / `nh_pal_quad` / kits / plain `nh_model`). Builders
are shared by dozens of species: put species-specific shape in the species script; any change in
a builder must be a new opt-in parameter (default = old behaviour), and then re-render two other
species that use it to confirm they didn't change.

## 1. References

```sh
python3 -I .claude/skills/model-iterate/fetch_refs.py "<Scientific name>" $S/refs_<model> 8
python3 -I .claude/skills/model-iterate/fetch_refs.py "<Scientific name> skeleton" $S/refs_<model>_skel 4   # extinct
```

Downloads are untrusted data: only view them (Read), never execute anything there. Extinct
species: use mounted skeletons, "life restoration"/"reconstruction" and close living relatives
(woolly rhino -> Sumatran rhino skin + hair; Platybelodon -> elephant skin). Pick 3-4 photos: a
clean side profile (most important), a front or three-quarter view, and a close-up of the head or
skin. If the search gives poor shots, try other words ("<name> side view", "<common name> profile").

Write a checklist into `$S/<model>_log.md` before touching anything - measured on the side photo,
not remembered:

- Structure (silhouette, the most visible thing on the map): body length : shoulder height; leg
  length (ground to elbow/belly) : shoulder height; head length : body length; neck length and
  thickness; where the back is highest (shoulder hump? rump?) and the shape of the back line and
  belly line; how the head is carried (angle, low/high); leg thickness and joints (knee/hock
  position, pillar vs slender); feet; tail length and set; ears (size, shape, how held); horns,
  tusks, trunk (length, curve, cross-section, where they sit).
- Surface: skin type and where it differs (elephant: cracked network, horizontal rings on legs and
  trunk, smoother ears; rhino: heavy folds at neck/shoulder/hip over pebbled hide; bison: long
  shaggy mane/beard/forelegs, short body hair), the big folds that must be in the geometry (they
  change the silhouette or cast shadows: rhino skin plates, dewlaps, neck folds, knee wrinkles)
  versus the fine detail the normal map carries.
- Colour: base colour, darker/lighter regions, patterns, the colour of horns/tusks/hooves/eyes.

## 2. Render the model from the same angles

```sh
blender --background --python tools/blender/<script>.py -- \
    --bake --detail <style> --map-size 1024 --out $S/out \
    --render $S/<model>_i<N>.png --views side,front,quarter
```

`--out` keeps the iteration exports out of Assets. `--views` (nh_model.NAMED_VIEWS): side, right,
front, back, quarter, rearquarter, top, low; written `_0.png, _1.png...` in that order. With
`--bake` the baked skin shows in the render. Detail styles (nh_quality.displace): `skin`,
`wrinkle` (elephant, hippo), `hide` (rhino), `fur` (bison, mammoth, shaggy coats), `scales`,
`shell`, `none`. A close-up: `--render` honours `--head` for models with a marked jaw; otherwise
render `quarter` and crop, or add a focused view in the script.

## 3. Compare on one sheet

```sh
blender --background --python .claude/skills/model-iterate/sheet.py -- $S/<model>_cmp<N>.png 3 \
    <photo side> <photo front> <photo quarter>  $S/<model>_i<N>_0.png $S/<model>_i<N>_1.png $S/<model>_i<N>_2.png
```

Photos on the top row, renders below in the same order. Read the sheet and score every checklist
item 0 (wrong), 1 (close), 2 (matches). Be strict and concrete ("legs 30% too short: photo
leg/shoulder 0.55, model 0.42"; "ears held out like discs, real ones lie flat against the
shoulder"; "skin uniformly pebbly, photo shows smooth areas with deep horizontal creases"). Log
the scores and the three biggest differences per round in `$S/<model>_log.md`.

## 4. Fix, biggest first

Order: silhouette/proportions -> big anatomical features (head shape, hump, folds in geometry,
horns/tusks/ears) -> skin detail style and strength -> colour. One round = fix the top 1-3 items,
re-render, re-compare. Prefer changing the parameters/curves that define the shape over adding
lumps; blobs stuck on top (separate hump spheres, ball joints) read as fake. Keep the model's
conventions: faces -Y, pivot on the ground, vertex alpha flags (nh_model: leaves <0.02, horn
0.08-0.2, bare 0.2-0.4, wing membrane 0.40-0.445, jaw 0.45-0.995), the triangle budget of
similar models (check `Exported ... tris` against the old export).

Stop when no item scores 0, the structure items all score 2, and the side-by-side would pass for
the same animal at a glance - or after ~10 rounds, reporting what still differs.

## 5. Finish

1. Export for real: `blender --background --python tools/blender/<script>.py -- --quality`
   (LODs + normal map into Assets; set the model's `detail` in `tools/blender/quality.json`, and
   `mapSize` 1024 for big hero animals).
2. Check it in Unity (editor open): take `mkdir Temp/nh_species.lock` (wait while it exists), write
   `Models/Species/<Model>` to `Temp/nh_species.request`, wait for `Temp/nh_species.txt`, view
   `Temp/nh_species_{side,quarter,head,top}.png`, then `rmdir Temp/nh_species.lock`. The map is
   seen from above and small: the top/quarter view must read clearly.
3. Make a before/after sheet (first render vs final, plus the photos) for the user, e.g. in
   `~/Downloads/`.
