# Koelreuteria paniculata (Golden rain tree), plant id `koelreuteria`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Round, size 0.85, tall 0.95, wide 1.05, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("koelreuteria")

## 1 Identity
- Koelreuteria paniculata, golden rain tree.

## 3 Size
- 7-12 m; rounded crown.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/koelreuteria (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/koelreuteria 03/04 (Roztrzeplin trees, crown with panicles), 01 (bladder fruit)

Photo: rounded open crown W/H ~1.1, crown base ~0.25H, green pinnate foliage topped with yellow panicles (later papery pods). Model before: W/H 1.01, entire crown yellow. Changed width 0.9->1.05, slender 15, fork 0.28, clumps 15, blob 0.35. Scores: proportions 2, silhouette 2, anatomy 1, colour 1 (crown field paints canopy yellow; photo is green with yellow panicles: data), refinement 1.

Verdict: improved after 2 round(s). W/H 1.01->1.23 (all-vertex), clumps 12->15; colour needs data fix; tile 23854->19372 (single 3398->3486)
