# Aclistochara, plant id `aclistochara`

Game data: group Charophyte, Jurassic-Cretaceous, under, form Charophyte, size 1.0, tint #90C068, Lakebed.

## 1 Identity
- Aclistochara, Charales (Porocharaceae in Grambast's system), Charophyceae (Charophyta, Streptophyta): a stonewort, a green alga, not a land plant. Known from gyrogonites only.
## 2 Age
- PBDB taxa/single (paleobiodb.org/data1.2/taxa/single.json?name=<Genus>&show=app), queried 2026-12-14: 154.8-72.2 Ma (Late Jurassic - Late Cretaceous). Game Jur-Cre: matches.
## 3 Size
- Gyrogonites (calcified egg cases) ~0.4-1 mm. Thallus size unknown; inferred 10-30 cm like living Chara.
## 5 Body plan
- KNOWN: gyrogonites with 5 sinistral (left-wound) spiral cells, typical Charales.
- INFERRED: the whole thallus (Chara-like body), colour.
- Modelled: UWCharophyte body (whorled, corticated, lime-crusted stonewort) with the genus's gyrogonite drawn a few times life size at the branchlet nodes (UWGyrogonite), so the ornament reads in the encyclopedia.
## 7 Colour
- Inferred from living Chara: grey-green, lime-crusted; gyrogonites drawn lime-white.
## 10 References
- No photos fetched.
- Pass 2 photos ($S/p2refs/aclistochara_treatise/, 1 images): Treatise Part B Charophyta (Feist et al. 2005), Fig. 64,3: Aclistochara gyrogonites lateral/apical SEM. Files: 01_aclistochara_fig64_3.png; sources.txt there.
- Pass 2 photos ($S/p2refs/chara_vulgaris_inat/, 6 images): closest living analogue Chara vulgaris, iNaturalist research-grade observations (api.inaturalist.org, CC-licensed, one photo per observation; obs ids + licences in sources.txt). Files: 00.jpg, 01.jpg, 02.jpg, 03.jpg, 04.jpg, 05.jpg; sources.txt there.

## 11 Data problems
- None.
## Model log
- Before: shared Charophyte, 4850 / 50876.
- After: UWCharophyte gyro 1 (5 sinistral cells). Specimen 20670, tile 27292.

### B pass 2 (2026-12-14, re-scored vs real photos/plates)
Shared UWCharophyte/UWGyrogonite pass 2 (all Chara-type fossil stoneworts): vs Chara vulgaris photos the old body read as a horsetail (thick stem 0.013 h, short spreading branchlets ~0.8 of the internode). C: stem 0.0095 h, branchlets 0.27-0.32 h (outreach the internode), angled up and curving in, close-up 3 segments and 6-7 nodes. Gyrogonite vs Treatise SEM figures: the old 10-row mesh showed a twisted rope (0.8 turn) with pointed poles; now rounded ellipsoid (sin^0.6), 26x34 grid, sinistral cells ~1.5 turns (7-9 low-angle ridges side-on, as Fig. 64,3/49,2/52,4), Moellerina 11 dextral cells 1.3 turns, Trochiliscus 9 dextral 1.2 turns; close-up gyrogonite frequency 0.3->0.09 to hold the budget. Specimen 20.7k->25.2k (clavator 25.3k->30.6k); tiles unchanged. Scores: proportions 2 (vs analogue), silhouette 2, anatomy 1-2 (thallus inferred), gyrogonite 1-2. Fossil: verdict capped at improved.
Sheet: $S/aclistochara/aclistochara_before_after.png (top = photos, middle = old r1, bottom = new).
