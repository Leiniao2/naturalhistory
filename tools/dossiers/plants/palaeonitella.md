# Palaeonitella cranii, plant id `palaeonitella`

Game data: group Charophyte, Devonian, under, size 0.8, tint #B0D080, Lakebed.

## 1 Identity
- Palaeonitella cranii (Kidston & Lang) Edwards & Lyon 1983, Rhynie chert; Nitella-like, Charophyceae (Charophyta, Streptophyta): a stonewort, a green alga, not a land plant.
## 2 Age
- PBDB taxa/single (paleobiodb.org/data1.2/taxa/single.json?name=<Genus>&show=app), queried 2026-12-14 genus: 413-411 Ma (Pragian) first. Rhynie chert ~407 Ma, Early Devonian. Game Dev: matches.
## 3 Size
- Gyrogonites (calcified egg cases) ~0.4-1 mm. Thallus size unknown; inferred 10-30 cm like living Chara.
## 5 Body plan
- KNOWN: ecorticate (no cortex) whorled thallus with forking branchlets, preserved in silica (Kelman et al. 2004). Gyrogonites/oogonia not known.
- INFERRED: colour; overall height.
- Modelled: UWCharophyte body (whorled, corticated, lime-crusted stonewort) with the genus's gyrogonite drawn a few times life size at the branchlet nodes (UWGyrogonite), so the ornament reads in the encyclopedia.
## 7 Colour
- Inferred from living Chara: grey-green, lime-crusted; gyrogonites drawn lime-white.
## 10 References
- No photos fetched (Rhynie chert thin-section figures in Kelman et al. 2004).
- Pass 2 photos ($S/p2refs/palaeonitella_treatise/, 1 images): Treatise Part B Charophyta, Fig. 11,1: Palaeonitella cranii thin section, Rhynie Chert (node with branchlet whorl, uncorticate). Files: 01_palaeonitella_fig11.png; sources.txt there.
- Pass 2 photos ($S/p2refs/nitella_flexilis_inat/, 6 images): analogue Nitella flexilis, iNaturalist research-grade observations (api.inaturalist.org, CC-licensed, one photo per observation; obs ids + licences in sources.txt). Files: 00.jpg, 01.jpg, 02.jpg, 03.jpg, 04.jpg, 05.jpg; sources.txt there.

## 11 Data problems
- None.
## Model log
- Before: shared Charophyte, 4850 / 51316.
- After: UWCharophyte(nitella: true): ecorticate forked branchlets, no egg cases. Specimen 2106, tile 17192.

### B pass 2 (2026-12-14, re-scored vs real photos/plates)
Scores vs Treatise Fig. 11 (Rhynie thin section) and Nitella photos: uncorticate stem with whorls of forked branchlets matches the Nitella analogue; the Rhynie branchlets are short and barrel-segmented (not modelled). Proportions 2, silhouette 2, anatomy 1. No change. Fossil: capped at improved.
Sheet: $S/palaeonitella/palaeonitella_before_after.png (top = photos, middle = old r1, bottom = new).
