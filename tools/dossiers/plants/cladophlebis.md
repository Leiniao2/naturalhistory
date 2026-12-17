# Cladophlebis, plant id `cladophlebis`

Model target: a Jurassic osmundaceous ground fern bearing Cladophlebis foliage (whole plant as Todites, the fertile counterpart), drawn after living Osmundaceae for the habit.

## 1 Identity
- Cladophlebis: fossil form genus for sterile pinnate fern foliage; most belong to Osmundaceae (fertile = Todites); some to Dicksoniaceae etc. (plants.py description; Plazi treatment of C. patagonica).
- Living look-alike: Osmunda / Osmundastrum / Todea (Todea barbara: short-trunked clump).

## 2 Age
- Triassic-Cretaceous (worldwide incl. Antarctica): game Triassic-Cretaceous matches (description; Plazi). Some Permian records exist (Cladophlebis-type Permian Osmundaceae), not used.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Frond | ~1 m long, bi-/tripinnate | C. patagonica, Herbst 1966 (Plazi) |
| Pinnae | to ~12 cm | same |
| Pinnules | 13-33 x 3-9 mm, L:W 3.2-4.8, lanceolate, attached by whole base, decurrent, slightly falcate | same |
| Plant | inferred clump ~0.6-1 m tall, 1-1.5 m wide (Osmundaceae habit) | inferred |
| plants.json | size 1.2, tall 1.05, wide 1.1: fits |

## 4 Life stages
- Sporophyte; fertile Todites pinnae carry sporangia on contracted pinnules (clado_b/01 shows sporangia rows). Modelled: occasional frond with rusty fertile pinnae near its tip (40% of plants, one frond).

## 5 Body plan
- Fronds lanceolate in outline (clado_b/02: Todites denticulatus frond, width : length ~0.35, ~14-18 pinna pairs, pinnae at ~60-70 deg to rachis, longest at mid-frond, slightly shorter at base).
- Clump: inferred arching rosette, outer fronds spreading low (~30-50 deg), one young frond steeper.

## 6 Surface
- Leathery pinnules with midrib and once-forked veins (normal-map scale). Geometry: pinnae as narrow blades (cost; many clumps per tile).

## 7 Colour
- Inferred: mid to dark green (living Osmundaceae / Todea), fertile parts rusty brown (fruit #D8822E).

## 8 Growth habit
- Ground-layer fern in Mesozoic forests and fern prairies; probably clonal clumps on short rhizomes.

## 9 Ecology
- Moist floodplains and forest floors; abundant Jurassic undergrowth. Terrains FernPrairie/Rainforest/Wetland/Hill fine.

## 10 References
1. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/clado_b/02_Zhejiang_natural_museum_Hangzhou_20240803_114330_jpg.jpg - fossil frond Todites denticulatus (Cladophlebis-type), front view of frond.
2. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/clado_b/01_Todites_princeps_JPG.jpg - fertile Todites pinnae with sporangia (second source).
3. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/osmunda_side/04, 03 - living Osmunda clumps for the habit (analogue, side).
- No whole-plant fossil or reconstruction found; habit and top view inferred from Osmundaceae.
- Web: https://treatment.plazi.org/GgServer/html/03CDB84BA753FFB8C547CD9CB147CF22 ; https://en.wikipedia.org/wiki/Cladophlebis

## 11 Data problems
- None clear-cut (lookBasis "inferred" is right).

## Model status (2026-12-14, w00)
- Own shape AddCladophlebis (PlantShapesGround.cs, shared GFrond): 7-9 arching, spreading fronds, short stipe, 8 pairs of narrow pinnae at ~70 deg, lanceolate outline; occasional rusty fertile tip. Was the generic AddGroundFern flat star.
