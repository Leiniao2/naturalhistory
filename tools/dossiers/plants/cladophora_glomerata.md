# Blanket weed, plant id `cladophora_glomerata`

Game data: group Green alga, Neogene-present, layer under, form Algae, size 1.0, tint #90C858, terrains Lakebed.
Builder: UWCladoGlomerata (Assets/Scripts/World/PlantShapesUnder.cs, case "cladophora_glomerata" in UnderWaterSpecies).

## 1 Identity
- Cladophora glomerata (Cladophoraceae, Cladophorales, Chlorophyta) - green alga. Group correct. https://en.wikipedia.org/wiki/Cladophora_glomerata
## 2 Age
- No fossil record for the species; game Neogene kept.
## 3 Size
- Streaming tufts from cm to several metres in current (Wikipedia).
## 4 Life stages
- Modelled: the mature erect thallus (the form seen on shores and in photos).
## 5 Body plan
- Long branched filaments in tufts streaming downstream from stones, branchlets bunched near the tips; slack, they form cottony mats (photos 83767631, 258033660, 173530181).
## 6/7 Surface and colour
- Bright yellow-green to green. Known.
## 8/9 Posture, ecology
- Rivers, lakes, Baltic brackish water; eutrophication indicator.
## 10 References
- https://en.wikipedia.org/wiki/Cladophora_glomerata
- Photos: iNaturalist research-grade observations (Commons rate-limited), one photo each, CC licences: 83767631 (cc-by-nc), 107972147 (cc-by-nc), 196990016 (cc-by), 258033660 (cc-by-nc), 178425490 (cc-by-nc), 173530181 (cc-by-nc). Saved in $S/refs7j/cladophora_glomerata with sources.txt. Views: mixed side/quarter/top in situ; no true lab top view except where noted.
## 11 Data problems
- None found. Algae form: painted into the lakebed floor on tiles (by design).
## Model log
- Before: Cladophora weed + filament cloud (lay flat, nearly invisible). After: UWCladoGlomerata - 2.6x larger streaming tuft of frayed-ribbon strands bent downstream. Photos show metre-long masses and floating mats; specimen still a modest tuft. Tile floor-painted on lakebed. Specimen/tile tris 9318/40 -> 8894/40. Verdict: needs-work. Unverified in-game (preview harness only).

## Batch 8 rework (2026-12-14)
- Close-up rebuilt (UWBlanketWeed): a weed-coated stone upstream with 70-84 frayed ribbon strands combed out downstream 1.8-3.2x the clump height, lying low over the bed (0.03-0.4 H) and fanning out, side threads crowded toward paler, bleached tips; two loose cottony wads (lumpy domes with looping threads) where the threads pile up. Matches the streaming-mass photos (iNat 83767631, 173530181) and the tangled-wad photo (iNat 258033660). The specimen is now centred on the mass.
- Not modelled: floating surface mats (photo iNat 196990016) - a mat hovering above the specimen base would read wrongly in the encyclopedia.
- Specimen (3-specimen build) 8.9k -> 32.3k tris; tile unchanged (Algae form is floor-painted as AlgalTurf on lake/sea beds).
- Form: "Algae" (painted AlgalTurf) suits a bloom carpeting the bed, but the streaming masses are the species' signature; "Streamer" (as Fontinalis) would show them in 3D on tiles (the non-close branch of UWCladoGlomerata would then draw the tile props). Left for the coordinator.
