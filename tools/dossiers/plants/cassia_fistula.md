# Cassia fistula (Golden shower tree), plant id `cassia_fistula`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Open, size 0.95, tall 0.95, wide 1.05, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("cassia_fistula")

## 1 Identity
- Cassia fistula, golden shower tree.

## 3 Size
- 10-20 m; open ovoid crown, hanging yellow racemes.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/cassia_fistula (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/cassia_fistula_b 02, 04 (flowering trees, side), cassia_fistula_c 01. Photo: open rounded crown, W/H ~1, crown from ~0.3H, pendulous yellow racemes. Changed shape 5->0, width 0.8->0.95, crownBase 0.35->0.3, clumps 20, blob 0.26, droop 0.4. Scores: proportions 2, silhouette 2, anatomy 1 (chains are blobs), colour 2.

Verdict: improved after 2 round(s). photo golden shower: open rounded crown W/H~1 from ~0.3H, hanging yellow chains; sparse clumped (shape 5) -> ellipsoid, width 0.95, 20 masses, droop 0.4; tile 20.9k->19.0k
