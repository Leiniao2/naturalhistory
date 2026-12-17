# Tamarindus indica (Tamarind), plant id `tamarindus`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Dome, size 1.05, tall 0.9, wide 1.2, tint #B0D888.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("tamarindus")

## 1 Identity
- Tamarindus indica, tamarind.

## 3 Size
- 12-25 m; broad spreading dome of fine pinnate leaves.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/tamarindus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/tamarindus_c (pods, seedling): no whole-tree photo. Form from general knowledge: dense rounded dome, W/H ~1.2-1.5, crown from ~0.25H. Changed width 1.1->0.82, clumps 20, blob 0.3. Scores: proportions 2 (unverified), silhouette 2, anatomy 1, colour 2.

Verdict: improved after 2 round(s). tamarind: dense broad dome W/H~1.2-1.5 from ~0.25H (fetched refs were only pods/seedling, form from knowledge); flat sparse plate W/H 1.76 -> width 0.82 (wide 1.2 scales it), 20 masses: W/H 1.51; tile 24.7k->19.1k
