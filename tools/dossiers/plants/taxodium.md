# Taxodium (Bald cypress), plant id `taxodium`

Game data: group Conifer, Paleogene-extant, layer canopy, form Conifer / shape Buttressed, size 1.0, tall 1.0, wide 1.0, tint #E0F0A8.
Builder: AddConiferTree (PlantShapesSpecies.cs), ConSpecFor("taxodium")

## 1 Identity
- Taxodium distichum, bald cypress.

## 2 Age
- Fossils from the Cretaceous/Paleogene; game Paleogene: OK.

## 3 Size
- 30-40 m; broad irregular crown on old trees; strongly buttressed foot; knees round it in water.

## 5 Body plan and proportions
- Deciduous feathery needles; flat-topped old trees; fibrous reddish bark.

## 10 References
- refs/taxodium (Commons photos, where found); extinct species: inferred from living relatives, no species picture.

## 11 Data problems
- See Age where flagged; no clear-cut errors changed.

## Model log
- Old: generic tiers/blobs (shared form shape).
- New: ConSpec profile/foliage per species (see PlantShapesSpecies.cs).

## Photo comparison (2026-12-14)

Refs: refs/taxodium 04 (open-grown park trees, side, autumn), 01-03 (knees). Photo: dense broad cone W/H ~0.6, foliage down to ~0.1H. Model before: sparse airy tiers, W/H 0.50, crown 0.27H up. foliage 3 density had little effect, so switched to foliage 0 (boughs), density 1.5, width 0.56, tiers 13, whorl 5, crownAt 0.15. Scores: proportions 2, silhouette 2, anatomy 1 (knees small in render), colour 1 (dark green vs autumn photo).

Verdict: improved after 4 round(s). photo dense broad pyramid W/H~0.6 foliage low; sparse airy tiers W/H 0.50 base 0.27H -> boughs foliage, W/H 0.64, base 0.10H; tile 7.9k->26.5k (single 3.8k)
