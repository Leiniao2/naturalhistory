# Hymenaea (Courbaril), plant id `hymenaea`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Emergent, size 1.2, tall 1.05, wide 1.15, tint #98C878.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("hymenaea")

## 1 Identity
- Hymenaea (jatoba / courbaril).

## 3 Size
- 25-40 m emergent; pale bole, buttressed foot, broad dome.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/hymenaea (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/hymenaea_c 02 (park trees, side), 01 (wood), 03 (pods). Photo: broad spreading crown W/H ~1.3, big ascending limbs, crown from ~0.35H. Changed slender 22->20, fork 0.5->0.4, crownBase 0.5->0.4, width 0.9->1.15, clumps 22, blob 0.3. Scores: proportions 2, silhouette 2, anatomy 1, colour 2.

Verdict: improved after 2 round(s). photo courbaril: broad spreading dome W/H~1.3 on big limbs, crown from ~0.35H; W/H~1.0 -> width 1.15, fork 0.4, crownBase 0.4, 22 masses: W/H 1.23; tile 25.3k->28.6k
