# Myriophyllum spicatum (Eurasian water milfoil), plant id `myriophyllum`

Game data: group Flowering plant, Paleogene-, under, form Whorl, size 1.0, tint #5A8A40, Lakebed.

## 1 Identity
- Myriophyllum spicatum, Haloragaceae, Saxifragales, eudicot (POWO). Group correct.
## 2 Age
- PBDB Myriophyllum: 48.1-37.7 Ma (Eocene) to Recent. Game Paleogene: matches.
## 3 Size
- Stems to 2-3 m; leaves 1.5-4 cm, in whorls of 4, each with 12-21 pairs of thread-like segments; emergent flower spike 5-10 cm (Wikipedia).
## 5 Body plan
- Whorls of 4 pinnate feathery leaves spaced on long stems, reddish stem tips, reddish flower spike just above water.
## 7 Colour
- Olive green leaves, reddish-brown tips and spike.
## 10 References
- No photos fetched (Commons rate-limited); description from Wikipedia / Flora of North America.
- Pass 2 photos ($S/p2refs/myriophyllum_inat/, 8 images): iNaturalist research-grade observations (api.inaturalist.org, CC-licensed, one photo per observation; obs ids + licences in sources.txt): whole shoots side/top, feather-leaf whorls. Files: 00.jpg, 01.jpg, 02.jpg, 03.jpg, 04.jpg, 05.jpg, 06.jpg, 07.jpg; sources.txt there.
- Pass 2 photos ($S/p2refs/myriophyllum_c/, 6 images): Commons Myriophyllum spicatum kz01 (1 photo). Files: 01_Myriophyllum_spicatum_kz01_jpg.jpg, 02_Myriophyllum_spicatum_Wyw_cznik_k_osowy_O_awa_2023_08_11_03_.jpg, 03_Myriophyllum_spicatum_Wyw_cznik_k_osowy_O_awa_2023_08_11_02_.jpg, 04_Spiked_Water_Milfoil_Myriophyllum_spicatum_Guelph_Ontario_20.jpg, 05_Myriophyllum_spicatum_Wyw_cznik_k_osowy_O_awa_2023_08_11_01_.jpg, 06_Myriophyllum_spicatum_National_Museum_of_Nature_and_Science_.jpg; sources.txt there.

## 11 Data problems
- None.
## Model log
- Before: shared Whorl, specimen 8694 / tile 95780.
- After (r4): UWWaterweed kind 3: feather leaves (midrib + paired thread segments), reddish tips, emergent spike with whorled flowers. Specimen 33146, tile 29064.

### B pass 2 (2026-12-14, re-scored vs real photos/plates)
Scores vs photos: proportions 1->2 (leaf length/internode was ~1, photos 2-3), silhouette 1->2 (sparse fishbone -> dense feathery bottlebrush), anatomy 2 (whorls of 4 feather leaves, 11 pairs of segments, red spike), posture 2, colour 1 (flat render darker), refinement 2. C: close-up whorls 9->13, leaf 0.11->0.16 h, angled up, segment pairs 8->11, segments 0.32->0.42 of leaf. Specimen 33.1k->69.7k tris (tile unchanged 29.1k).
Sheet: $S/myriophyllum/myriophyllum_before_after.png (top = photos, middle = old r1, bottom = new).

## Budget pass (batch 8, 2026-12-14)
- 3-specimen encyclopedia build 69.7k -> 39.9k tris (close-up only): each pair of leaf threads is now two thin two-sided slivers (UWTooth, 2 tris a side) standing across the leaf plane, instead of a 3-point ribbon (8 tris); thread count (11 pairs per leaf, 4 leaves a whorl) unchanged, so the dense bottlebrush look stays. Tile unchanged (29.1k).
