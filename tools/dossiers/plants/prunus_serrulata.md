# Prunus serrulata (Japanese cherry), plant id `prunus_serrulata`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Round, size 0.95, tall 0.85, wide 1.15, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("prunus_serrulata")

## 1 Identity
- Prunus serrulata, Japanese flowering cherry (in flower).

## 3 Size
- 8-12 m; spreading vase-umbrella, wider than tall.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/prunus_serrulata (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/prunus_serrulata_b 01 (Kanzan cherry in bloom, park, side), 02 (leaves), 03 (double blossom)

Photo: broad spreading vase-dome W/H ~1.5, crown base ~0.25H, short stout trunk, crown a solid mass of pink. Model before: W/H ~1.2. Changed width 1.2->1.4, slender 14, clumps 16, blob 0.33. Scores: proportions 2, silhouette 2, anatomy 1 (blob blossom masses), colour 2, refinement 1.

Verdict: improved after 2 round(s). all-vertex W/H ~1.2->1.46, crown base 0.25H, clumps 12->16; tile 24461->19232 (single 3314->3418)
