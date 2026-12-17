# Cock's comb, plant id `plocamium_cartilagineum`

Game data: group Red alga, Neogene-present, layer under, form Algae, size 0.9, tint #C83A40, terrains Seabed.
Builder: UWPlocamium, UWComb (Assets/Scripts/World/PlantShapesUnder.cs, case "plocamium_cartilagineum" in UnderWaterSpecies).

## 1 Identity
- Plocamium cartilagineum (Plocamiaceae, Plocamiales, Rhodophyta) - red alga. Group correct. https://en.wikipedia.org/wiki/Plocamium_cartilagineum
## 2 Age
- No fossil record; game Neogene kept.
## 3 Size
- Fronds 10-30 cm; axes compressed, ~1 mm wide (Wikipedia; seaweed.ie).
## 4 Life stages
- Modelled: the mature erect thallus (the form seen on shores and in photos).
## 5 Body plan
- Flat fronds branched repeatedly in one plane; branchlets in alternating unilateral series of 2-5, comb-like, the lowest of each series growing on into the next branch (photos 18824656, 305971128).
## 6/7 Surface and colour
- Bright crimson to rose red. Known.
## 8/9 Posture, ecology
- Rocky shores and shallow subtidal, temperate seas worldwide incl. Antarctica.
## 10 References
- https://en.wikipedia.org/wiki/Plocamium_cartilagineum ; https://www.seaweed.ie/descriptions/plocamium_cartilagineum.php
- Photos: iNaturalist research-grade observations (Commons rate-limited), one photo each, CC licences: 18824656 (cc-by-nc), 10114969 (cc-by-nc-sa), 397384873 (cc-by-nc), 305971128 (cc-by-nc), 208979796 (cc-by-nc), 10620608 (cc-by). Saved in $S/refs7j/plocamium_cartilagineum with sources.txt. Views: mixed side/quarter/top in situ; no true lab top view except where noted.
## 11 Data problems
- None found. Note: on water beds the Algae form is painted into the floor texture, so the tile shows only stones (by design).
## Model log
- Before: generic Algae form tuft. After: UWPlocamium/UWComb - flat crimson fronds branching in one plane with alternating one-sided comb series of 2-3 straight pointed teeth, depth 3. Real fronds are far denser (hundreds of branchlets); the comb pattern reads on close-up only. Tile is floor-painted (Algae form on water beds), unchanged. Specimen/tile tris 14614/1320 -> 36642/1320. Verdict: needs-work. Unverified in-game (preview harness only).

## Batch 8 rework (2026-12-14)
- Close-up only: 11 fronds (was 4) from the holdfast, axis width 0.010 H (was 0.020 H), branching depth 2 with 6/5/3 alternating comb series per axis order and 3-4 teeth per series; each tooth is now one flat two-sided triangle (2 tris, new helper UWTooth) whose size is tied to the axis width (about 7x), so the ultimate comb branchlets are the same size all over the frond, as in the photos. Colour lifted toward rose-crimson.
- Specimen (3-specimen build) 36.6k -> 36.5k tris; tile unchanged 1.3k (Algae form floor-painted on water beds).
- Remaining: the bush is a little flatter and wider than the rounded tufts in the rock-pool photos.
