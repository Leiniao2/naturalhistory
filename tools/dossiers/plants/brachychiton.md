# Brachychiton acerifolius (Illawarra flame tree), plant id `brachychiton`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Oval, size 1.05, tall 1.2, wide 0.85, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("brachychiton")

## 1 Identity
- Brachychiton acerifolius, Illawarra flame tree.

## 3 Size
- 15-30 m; pyramidal with a leader, scarlet in flower.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/brachychiton (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: none: all fetches failed (rate-limited)

Reference form (Illawarra flame tree, from description): upright pyramidal-oval crown W/H ~0.55-0.65, leafless when in scarlet bloom (data crown colour), crown from ~0.2H. Model before: W/H 0.59. Changed width 0.55->0.6, crownBase 0.25->0.2, fork 0.25, slender 18, clumps 16. Not verified against photos.

Verdict: needs-work after 2 round(s). W/H 0.59->0.64, clumps 12->16; needs photo check; tile 138036->23739 (single 17254->3471)

## Model log (mi-g4, 2026-12-17)
Whole-tree photos fetched: w_ground4/refs/brachy2/01, 03, 04 (B. acerifolius in flower, red crowns; refs/brachychiton was B. populneus, discarded). The red flowering crown is right; crown slightly fuller: width 0.6->0.72, slender 18->16 (looks.json still says pyramidal, kept the cone). Stand 28562->29395. Unverified in-game.
