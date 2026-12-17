# Wisteria sinensis (Chinese wisteria), plant id `wisteria`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Spreading, size 0.75, tall 0.75, wide 1.1, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("wisteria")

## 1 Identity
- Wisteria sinensis grown as a standard/tree form (game canopy entry; the vine is 'wisteria_vine').

## 3 Size
- Low umbrella of hanging racemes.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/wisteria (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/wisteria 02 (climbing a tree in bloom), 04 (on a tree), 01 (bonsai standard)

Photo: a twining woody climber; as a free-standing/trained plant a low spreading canopy on twisted trunks with hanging lilac racemes. Model before: flat purple cap, W/H 1.18. Changed width 1.1->1.2, crownBase 0.35->0.3, droop 0.3->0.45, perClump 5, clumps 16, blob 0.3. Scores: proportions 2, silhouette 1 (no long pendant racemes: builder has no hanging-raceme option), anatomy 1, colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 1.18->1.29, droop 0.3->0.45; tile 24676->16471 (single 4489->3666)
