# Betula (Birch), plant id `betula`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Slender, size 0.85, tall 1.05, wide 0.9, tint #E8FFB0.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("betula")

## 1 Identity
- Betula (birch).

## 3 Size
- 15-25 m; slender white trunk, narrow airy crown of small leaves.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/betula (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/betula_b 01 (solitary birch, side, leafless), 02 (group in leaf), 03. Photo: slender white trunk, oval crown W/H ~0.6, weeping twigs, crown from ~0.2H. Changed shape 1->0, crownBase 0.35->0.2, clumps 26, blob 0.25, core 0.35 (a big core mass looked like a lump), droop 0.3, leader. Measured W/H 0.72 (droop spreads it). Scores: proportions 2, silhouette 1 (blobby vs fine weeping twigs), anatomy 1, colour 2.

Verdict: improved after 4 round(s). photo B. pendula oval airy weeping crown from ~0.2H; narrow cone of few blobs (crown 0.36H) -> leader, 26 small drooping masses, crown 0.22-1.0H; tile 3.2k->10.0k
