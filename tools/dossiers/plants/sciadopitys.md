# Sciadopitys (Umbrella pine), plant id `sciadopitys`

Game data: group Conifer, Jurassic-extant, layer canopy, form Conifer / shape Umbrella, size 0.95, tall 1.1, wide 0.8, tint #B0D8A8.
Builder: AddConiferTree (PlantShapesSpecies.cs), ConSpecFor("sciadopitys")

## 1 Identity
- Sciadopitys verticillata, Japanese umbrella pine.

## 2 Age
- Lineage Jurassic(?)-Cretaceous-extant. Game Jurassic: early, defensible (Sciadopityaceae from the Jurassic/Cretaceous).

## 3 Size
- 15-25 m; narrow cone ~0.3 H.

## 5 Body plan and proportions
- Needles in umbrella-like whorls at shoot ends; dense regular whorls.

## 10 References
- refs/sciadopitys (Commons photos, where found); extinct species: inferred from living relatives, no species picture.

## 11 Data problems
- See Age where flagged; no clear-cut errors changed.

## Model log
- Old: generic tiers/blobs (shared form shape).
- New: ConSpec profile/foliage per species (see PlantShapesSpecies.cs).

## Age check (rule: genus entry -> genus range)
- Entry is the genus Sciadopitys. PBDB genus range Bajocian-Calabrian (170.9-0.77 Ma, extant) = Middle Jurassic: game firstAge Jurassic matches; no change.

## Photo comparison (2026-12-14)

Refs: refs/sciadopitys 04 (open-grown garden tree, side), 01 (woodland, side), 02 (needle whorl). Photo: dense cone, W/H ~0.55, foliage to the ground, rounded tip. Model before: W/H 0.30, sparse fir-like tiers. Changed width 0.3->0.5, density 1.3->1.7, tiers 12->15, crownAt 0.08->0.03, brighter needle/tip. Scores: proportions 2, silhouette 2 (a little sparser than photo), anatomy 2, colour 1 (slightly dark), refinement 1.

Verdict: improved after 3 round(s). photo cone W/H~0.55 crown from ground; model 0.30 sparse spire -> 0.48 dense whorled cone, crown 0.05H; brighter green; tile 10.6k->27.0k (single 3.9k)
