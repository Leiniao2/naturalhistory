# Pseudolarix amabilis (Golden larch), plant id `pseudolarix`

Game data: group Conifer, Neogene-extant, layer canopy, form Conifer / shape Larch, size 0.95, tall 0.9, wide 1.15, tint #FFFFFF.
Builder: AddConiferTree (PlantShapesSpecies.cs), ConSpecFor("pseudolarix")

## 1 Identity
- Pseudolarix amabilis, golden larch.

## 2 Age
- Fossils from the Early Cretaceous/Paleogene; game Neogene - flagged.

## 3 Size
- 30-40 m; broad cone ~0.5 H wide.

## 5 Body plan and proportions
- Deciduous, needles on spur shoots, open horizontal branches; golden in autumn.

## 10 References
- refs/pseudolarix (Commons photos, where found); extinct species: inferred from living relatives, no species picture.

## 11 Data problems
- See Age where flagged; no clear-cut errors changed.

## Model log
- Old: generic tiers/blobs (shared form shape).
- New: ConSpec profile/foliage per species (see PlantShapesSpecies.cs).

## Age check (rule: species entry -> species range)
- Entry is the species Pseudolarix amabilis. PBDB has no species record (taxa/single.json?name=Pseudolarix amabilis -> 404); the genus runs Oxfordian-Piacenzian (161.5-2.58 Ma), but that is genus-level. No clear species-level evidence older than the Neogene, so firstAge Neogene is kept.

## Photo comparison (2026-12-14)

Refs: refs/pseudolarix_b 01 (Wroclaw botanic garden tree, side), 02/03 (foliage sprays)

Photo: broad open cone W/H ~0.65-0.7, level tiers of soft feathery foliage (gold in autumn, which the data crown colour shows). Model before: narrow sparse spire, all-vertex W/H 0.60, thin foliage. Changed width 0.5->0.65, density 1.2->2.4, tiers 9->12, crownAt 0.15->0.1, slender 22. Scores: proportions 2, silhouette 2, anatomy 2 (conifer tiers kept), colour 2, refinement 1.

Verdict: improved after 3 round(s). W/H 0.60->~0.77, density 1.2->2.4, tiers 9->12; tile 5817->16811 (single 857->2611)
