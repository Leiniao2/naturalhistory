# Utricularia vulgaris (greater bladderwort), plant id `utricularia`

Game data: group Flowering plant, Paleogene-, under, form Feather, size 1.0, tint #6A9A40, Lakebed.

## 1 Identity
- Utricularia vulgaris, Lentibulariaceae, Lamiales, eudicot (POWO). Group correct.
## 2 Age
- PBDB Utricularia: Pleistocene only. Lentibulariaceae crown age estimated Eocene-Oligocene (molecular). Game Paleogene: unsupported by PBDB but plausible; listed as open question, not changed.
## 3 Size
- Rootless floating stems to 1-2 m; leaves 2-8 cm, much divided; bladders 2-5 mm; flower stalk 10-30 cm, yellow flowers 12-18 mm (Wikipedia).
## 5 Body plan
- Horizontal floating stems, alternate finely forked leaves carrying bladders; erect leafless flower stalks above water with yellow two-lipped spurred flowers.
## 7 Colour
- Green to olive stems/leaves; bladders greenish-translucent; flowers yellow with orange-streaked palate.
## 10 References
- No photos fetched (rate limit).
- Pass 2 photos ($S/p2refs/utricularia_commons/, 5 images): Wikimedia Commons: U. vulgaris shoots with bladders (top view), UK pond mat, Yercaud specimens. Files: 01_Utricularia_vulgaris_002_JPG.jpg, 02_Utricularia_vulgaris_1_bsi_yercaud_salem_India_JPG.jpg, 03_Utricularia_vulgaris_2_bsi_yercaud_salem_India_JPG.jpg, 04_Utricularia_vulgaris_3_bsi_yercaud_salem_India_jpg.jpg, 05_Uk_pond_bladderwort_jpg.jpg; sources.txt there.
- Pass 2 photos ($S/p2refs/utricularia_inat/, 8 images): iNaturalist research-grade observations (api.inaturalist.org, CC-licensed, one photo per observation; obs ids + licences in sources.txt): flowers and racemes (side). Files: 00.jpg, 01.jpg, 02.jpg, 03.jpg, 04.jpg, 05.jpg, 06.jpg, 07.jpg; sources.txt there.

## 11 Data problems
- Age (open question).
## Model log
- Before: shared Feather, 4716 / 47696.
- After (r3): UWBladderwort: floating stems, forked thread leaves with bladder beads, yellow flower racemes. Specimen 19006, tile 21740.

### B pass 2 (2026-12-14, re-scored vs real photos/plates)
Scores vs photos (before): proportions 1, silhouette 1 (thin line with tiny forks vs bushy feathery cord in Commons top views), anatomy 2. C: close-up leaves 14->22 per stem, forks 2->3, lower flower lip bead 0.016->0.022 h. After: proportions 2, silhouette 2 from above, anatomy 2, refinement 1 (flowers are blobs). Specimen 19.0k->47.0k tris; tile 21.7k unchanged.
Sheet: $S/utricularia/utricularia_before_after.png (top = photos, middle = old r1, bottom = new).

## Budget pass (batch 8, 2026-12-14)
- 3-specimen encyclopedia build 47.0k -> 38.7k tris (close-up only): bladders on 55% of leaf segments (was 70%; the bladder beads were most of the cost) and 20 leaves per stem (was 22). Bushy feathery cords, bladders and flower stalks kept. Tile unchanged (21.7k).
