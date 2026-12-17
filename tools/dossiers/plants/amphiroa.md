# Amphiroa, plant id `amphiroa`

Game data: group Red alga, Paleogene-present, layer under, form Calcareous, size 0.9, tint #E0A0B0, terrains Seabed.
Builder: UWAmphiroa, UWAmphiroaFork (Assets/Scripts/World/PlantShapesUnder.cs, case "amphiroa" in UnderWaterSpecies).

## 1 Identity
- Amphiroa (Lithophyllaceae, Corallinales, Rhodophyta) - articulated coralline red alga. Group correct. https://en.wikipedia.org/wiki/Amphiroa
## 2 Age
- Fossil record reported from the Paleogene (description); game Paleogene kept.
## 3 Size
- Tufts a few cm (to ~10 cm); branches ~1 mm; segments long-cylindrical with dark uncalcified genicula (AlgaeBase).
## 4 Life stages
- Modelled: the mature erect thallus (the form seen on shores and in photos).
## 5 Body plan
- Stiff bushy tufts, dichotomous at wide angles, segments several times longer than wide (photos 50224342, 220008282, 308169329).
## 6/7 Surface and colour
- Whitish pink to mauve; bleaches white. Known.
## 8/9 Posture, ecology
- Rocks and reefs, warm and temperate seas; contributes carbonate sand.
## 10 References
- https://en.wikipedia.org/wiki/Amphiroa
- Photos: iNaturalist research-grade observations (Commons rate-limited), one photo each, CC licences: 50224342 (cc-by-nc), 200113909 (cc-by), 362318258 (cc-by-nc), 220008282 (cc-by-nc), 308169329 (cc-by-nc), 409954626 (cc-by). Saved in $S/refs7j/amphiroa with sources.txt. Views: mixed side/quarter/top in situ; no true lab top view except where noted.
## 11 Data problems
- Possible: PBDB lists Amphiroa from the Albian (Early Cretaceous, 113 Ma; Misra et al. 2006, Uttatur Group, India) vs game Paleogene; fossil assignments of corallines to living genera are debated, so left unchanged and reported.
## Model log
- Before: Calcareous form. After: UWAmphiroa/UWAmphiroaFork - stiff tufts forking at wide angles, long cylindrical segments with dark joints, whitish pink on a pink crust. Specimen/tile tris 7454/73480 -> 29964/18828. Verdict: improved. Unverified in-game (preview harness only).

## Age fix (coordinator rule)
firstAge Paleogene -> Cretaceous: PBDB has Amphiroa from two independent Cretaceous references (Albian, Guatemala, ref 76276: A. guatemalense, A. kaskaella; and Senonian, ref 50683), so it is not a single record. Description now says "known from the Cretaceous onward" (9 translations updated). Assigning fossil corallines to living genera is debated; noted.
