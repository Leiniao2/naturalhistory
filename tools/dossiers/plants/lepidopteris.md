# Lepidopteris (peltasperm seed-fern foliage), plant id `lepidopteris`

## 1 Identity
- Form genus for the foliage of Peltaspermaceae (Peltaspermales, seed ferns); whole plant = Lepidopteris fronds + Peltaspermum ovulate organs + Antevsia pollen organs (Townrow 1960; same plant as game id `peltaspermum`).
- Name: "lepidos" = scale, for the blister-like swellings on the rachis. No living relative; habit look-alike a bipinnate-leaved shrub.
- Sources: en.wikipedia.org/wiki/Lepidopteris; tools/dossiers/plants/peltaspermum.md; PBDB taxon 157186.

## 2 Age
- PBDB Lepidopteris (genus, 128 occs): Wordian (266.9 Ma) - Toarcian (174.7 Ma). L. callipteroides crosses the end-Permian extinction; L. ottonis Rhaetian-Hettangian.
- Entry is genus-level (description covers the genus): game Permian-Jurassic correct. Data fix: scientificName was "Lepidopteris ottonis" (a species whose own range is only Rhaetian-Hettangian) -> "Lepidopteris" to match the genus-level ages and text.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Plant | shrub/small tree ~1-3 m (inferred; reconstructions) | Wikipedia restoration (ref wp2/02) |
| Frond | bipinnate, ~20-50 cm; pinnae linear, pinnules small, broadly attached; intercalary pinnules on rachis | Anderson & Anderson; ref pelt_c/03 (L. callipteroides plate) |
- plants.json Shrub size 1.0: fine.

## 4 Sexes and life stages
- Seed (Peltaspermum) and pollen (Antevsia) organs; modelled as the fertile seed-bearing plant (shared shape).

## 5 Body plan
- Few woody stems; spirally set, arching bipinnate fronds; racemes of stalked peltate seed heads above the foliage.

## 6 Surface
- Thick-cuticled pinnules, rachis blisters: too small for geometry.

## 7 Colour
- Inferred: mid/pale green fronds, grey-brown stems, orange-brown ripe seed heads (fruit #D0602C).

## 8 Posture
- Upright bushy shrub, fronds arching outward.

## 9 Ecology
- Seasonally dry lowlands/uplands, Early Triassic recovery floras. Terrains FernPrairie/Hill fine.

## 10 References
- refs/pelt_wp2/02 Wikipedia: whole-plant reconstruction of L. ottonis with seed racemes, side - best side view.
- refs/pelt_wp2/01: Lepidopteris frond fossil (Wikipedia), flat/top of a frond.
- refs/pelt_c/01 Commons: L. stuttgardiensis frond, top.  refs/pelt_c/03 Commons: L. callipteroides leaf + Peltaspermum townrovii drawing, top.
- (fetched by the peltaspermum worker; my own "Lepidopteris" fetch timed out.) No whole-plant top view exists (fossil); inferred from frond arrangement.

## 11 Data problems
- Fixed: scientificName "Lepidopteris ottonis" -> "Lepidopteris".
- Minor: description says "Late Permian through the Triassic" while PBDB extends into the Early Jurassic (Toarcian); not wrong enough to rewrite (lastAge already Jurassic).

## Model
- Routed to AddPeltaspermum (the same plant): 2-3 leaning stems, arching finely bipinnate GFronds, 1-2 racemes of peltate seed shields. ~2130 tris/plant, tile 28.5k (= peltaspermum's approved tile).
