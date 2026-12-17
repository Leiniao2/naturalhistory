# Durio (Durian), plant id `durio`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Tall, size 1.15, tall 1.1, wide 1.0, tint #A8D080.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("durio")

## 1 Identity
- Durio (durian).

## 3 Size
- 25-50 m; tall bole with buttresses, irregular oval crown.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/durio (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/durio_b 03/04 (Durio zibethinus orchard trees, side), 01 (bark/label)

Photo: dense dark crown W/H ~0.9-1.1 on cultivated trees (wild trees are taller with narrower oblong crowns), crown base ~0.3H, buttressed foot. Model before: narrow W/H 0.68 high crown from 0.43H. Changed width 0.6->0.8, crownBase 0.4->0.33, fork 0.45->0.35, slender 20, clumps 16, blob 0.34, leafC (0.22,0.40,0.16). Kept the emergent height. Scores: proportions 2, silhouette 2, anatomy 1, colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 0.68->0.93, crown base 0.43->0.36H; tile 139052->26193 (single 17902->3938)
