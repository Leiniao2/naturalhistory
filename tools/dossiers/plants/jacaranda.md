# Jacaranda mimosifolia (Jacaranda), plant id `jacaranda`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Spreading, size 1.0, tall 1.05, wide 1.05, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("jacaranda")

## 1 Identity
- Jacaranda mimosifolia (in flower, purple crown in game data).

## 3 Size
- 10-15 m; broad umbrella of fine bipinnate leaves.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/jacaranda (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/jacaranda_b 01 (Lisbon, side), 04 (street tree in bloom), 02 (branching from below)

Photo: open irregular spreading crown W/H ~1.2, dark sinuous limbs showing through airy purple flower masses, crown base ~0.35H. Model before: dense umbrella of purple balls, W/H ~1.0. Changed shape umbrella->open clumped (5), width 1->1.2, core 0.7->0.3, clumps 18, blob 0.24, limbs 6. Scores: proportions 2, silhouette 2, anatomy 1, colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 1.0->1.21, open clumped crown with visible limbs; tile 24511->20831 (single 4189->3075)
