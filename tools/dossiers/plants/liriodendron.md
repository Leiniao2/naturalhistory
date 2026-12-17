# Liriodendron (Tulip tree), plant id `liriodendron`

Game data: group Flowering plant, Cretaceous-extant, layer canopy, form Broadleaf / shape Tall, size 1.1, tall 1.2, wide 0.85, tint #E8F8A8.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("liriodendron")

## 1 Identity
- Liriodendron (tulip tree).

## 3 Size
- 30-50 m; tall straight leader, narrow pyramidal-oval crown.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/liriodendron (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/liriodendron_c 04 (Schenley Park tulip tree, trunk + lower crown), 02/03 (leaves/forest), refs/liriodendron_b 02 (fruit)

Photo (weak refs): tall straight excurrent bole, oval-pyramidal crown W/H ~0.55, crown base ~0.3H. Model before: W/H 0.53 narrow cone, yellowish-green. Changed width 0.5->0.55, crownBase 0.3->0.28, slender 22->20, clumps 16, blob 0.36, leafC (0.32,0.52,0.20). Scores: proportions 2, silhouette 2, anatomy 1 (blob foliage), colour 2, refinement 1. Better open-grown photo still wanted.

Verdict: improved after 2 round(s). W/H 0.53->0.58, clumps 12->16; tile 141708->24218 (single 17662->3423)
