# Dictyophyllum (Dipteridaceae umbrella fern), plant id `dictyophyllum`

## 1 Identity
- Dictyophyllum Lindley & Hutton 1834, Dipteridaceae (Gleicheniales); fossil foliage genus (D. nilssonii, D. acutilobum, D. kotakiense...).
- Closest living look-alike: Dipteris conjugata (SE Asia) - palmate fronds on long stipes from a creeping rhizome.
- Sources: en.wikipedia.org/wiki/Dictyophyllum; Wikipedia "Dipteridaceae"; Choo & Escapa 2018 (Dipteridaceae review) via the clathropteris dossier; PBDB taxon Dictyophyllum.

## 2 Age
- PBDB genus (297 occs): Anisian (247 Ma) - Aptian (113 Ma); only 4 Early Cretaceous records (3 undated "Early Cretaceous", 1 D. indicum Barremian-Aptian). Genus-level entry: game Triassic-Jurassic kept (Cretaceous tail too thin/possibly misassigned; flagged).

## 3 Size
| Part | Value | Source |
|---|---|---|
| Frond | palmate: 8-14+ segments from the stipe top, segments 15-40 cm, deeply pinnatifid with rounded/acute lobes, net venation between lobes | Wikipedia; refs a/01, a/04 |
| Stipe | long, bare (inferred from Dipteris: 0.3-1 m) | Dipteris refs |
| Plant | fronds ~0.5-1.5 m tall, spaced along a creeping rhizome (inferred from Dipteris) | refs clathropteris_dip |
- plants.json GroundFern size 1.2: fine.

## 4 Sexes and life stages
- Homosporous; small round exindusiate sori in rows on lower lamina. Sori too small for the map.

## 5 Body plan
- Fronds a little apart on a rhizome; each a stiff stipe ending in a wheel/fan of long segments joined at the base, held tilted like a half-open umbrella; segments comb-like (pinnatifid) with a strong midrib.

## 6 Surface
- Net venation: colour only.

## 7 Colour
- Inferred: mid-light fern green; brown stipes (as Dipteris).

## 8 Posture
- Upright stipes, wheels tilted 20-35 degrees toward the light, segment tips dipping.

## 9 Ecology
- Warm, humid Late Triassic-Early Jurassic floodplains and swamp margins (Europe, Greenland, E Asia). Terrains Wetland/Rainforest fine.

## 10 References
- refs/dictyophyllum_a/01 Commons "Dictyophyllum acutilobum": a pinnatifid segment, flat (top) - best segment view.
- refs/dictyophyllum_a/04 Commons "D. kotakiense" (National Museum of Nature and Science, Tokyo): segments, top.
- refs/dictyophyllum_a/02 D. nilssonii kz01 (faint), refs/dictyophyllum_a/03 Dictyophyllum + Coniopteris plate.
- refs/clathropteris_dip/01-02 Commons Dipteris conjugata stands: living analogue, side/3/4 and top.
- Fossil: no whole-plant photo; habit inferred from Dipteris.

## 11 Data problems
- Possible Early Cretaceous survival (4 PBDB records) - not changed, open question.

## Model
- Own shape AddDictyophyllum: 2-3 fronds along a line (rhizome), bare brown stipes, tilted wheel of 8-12 segments over ~240-310 degrees, each a midrib Rod + GPinna comb of 7 lobes a side. ~950 tris/plant, tile 22.6k.

**Age fix (2026-12-14, coordinator):** genus entry; PBDB's 4 Early Cretaceous records (to the Aptian) are more than a single outlier, so lastAge Jurassic → Cretaceous. Description now "known from the Triassic to the Early Cretaceous" (English + 9 translations). plants.py "gaps: none"; validate.py 0 errors.
