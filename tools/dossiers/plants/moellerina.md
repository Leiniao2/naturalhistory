# Moellerina greenei, plant id `moellerina`

Game data: group Charophyte, Devonian, under, size 0.8, tint #88AC60, Lakebed.

## 1 Identity
- Moellerina greenei (Ulrich 1886), Moellerinales, Charophyceae (Charophyta, Streptophyta): a stonewort, a green alga, not a land plant.
## 2 Age
- PBDB taxa/single (paleobiodb.org/data1.2/taxa/single.json?name=<Genus>&show=app), queried 2026-12-14: no range. Literature: Middle-Late Devonian of North America; Moellerinales to the Permian. Game Dev: kept.
## 3 Size
- Gyrogonites (calcified egg cases) ~0.4-1 mm. Thallus size unknown; inferred 10-30 cm like living Chara.
## 5 Body plan
- KNOWN: gyrogonites <1 mm with many (~9-13) dextrally spiralled cells (Moellerinales; Feist et al. 2005).
- INFERRED: the thallus.
- Modelled: UWCharophyte body (whorled, corticated, lime-crusted stonewort) with the genus's gyrogonite drawn a few times life size at the branchlet nodes (UWGyrogonite), so the ornament reads in the encyclopedia.
## 7 Colour
- Inferred from living Chara: grey-green, lime-crusted; gyrogonites drawn lime-white.
## 10 References
- No photos fetched.
- Pass 2 photos ($S/p2refs/moellerina_treatise/, 1 images): Treatise Part B Charophyta, Fig. 44,1: Moellerina greenei gyrogonites. Files: 01_moellerina_fig44.png; sources.txt there.
- Pass 2 photos ($S/p2refs/moellerina_commons/, 3 images): Wikimedia Commons (J. St. John): M. greenei oogonia in Columbus Limestone, Ohio. Files: 01_Moellerina_greenei_fossil_charophyte_oogonia_in_limestone_Co.jpg, 02_Moellerina_greenei_fossil_charophyte_oogonia_in_fossiliferou.jpg, 03_Moellerina_greenei_fossil_charophyte_oogonia_in_fossiliferou.jpg; sources.txt there.
- Pass 2 photos ($S/p2refs/chara_vulgaris_inat/, 6 images): analogue Chara vulgaris, iNaturalist research-grade observations (api.inaturalist.org, CC-licensed, one photo per observation; obs ids + licences in sources.txt). Files: 00.jpg, 01.jpg, 02.jpg, 03.jpg, 04.jpg, 05.jpg; sources.txt there.

## 11 Data problems
- None (description does not state the spiral sense).
## Model log
- Before: shared Charophyte, 4850 / 51316.
- After: UWCharophyte gyro 3 (~11 dextral cells). Specimen 20670, tile 24104.

### B pass 2 (2026-12-14, re-scored vs real photos/plates)
Shared UWCharophyte/UWGyrogonite pass 2 (all Chara-type fossil stoneworts): vs Chara vulgaris photos the old body read as a horsetail (thick stem 0.013 h, short spreading branchlets ~0.8 of the internode). C: stem 0.0095 h, branchlets 0.27-0.32 h (outreach the internode), angled up and curving in, close-up 3 segments and 6-7 nodes. Gyrogonite vs Treatise SEM figures: the old 10-row mesh showed a twisted rope (0.8 turn) with pointed poles; now rounded ellipsoid (sin^0.6), 26x34 grid, sinistral cells ~1.5 turns (7-9 low-angle ridges side-on, as Fig. 64,3/49,2/52,4), Moellerina 11 dextral cells 1.3 turns, Trochiliscus 9 dextral 1.2 turns; close-up gyrogonite frequency 0.3->0.09 to hold the budget. Specimen 20.7k->25.2k (clavator 25.3k->30.6k); tiles unchanged. Matches the many-celled dextral gyrogonite of Fig. 44 well. Scores: proportions 2 (vs analogue), silhouette 2, anatomy 1-2 (thallus inferred), gyrogonite 1-2. Fossil: verdict capped at improved.
Sheet: $S/moellerina/moellerina_before_after.png (top = photos, middle = old r1, bottom = new).
