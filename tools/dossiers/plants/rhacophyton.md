# Rhacophyton, plant id `rhacophyton`

## 1 Identity
- Rhacophyton ceratangium Andrews & Phillips 1968, Rhacophytales (fern-like "preferns"/stem-group ferns or progymnosperm-like), Late Devonian.
- Look-alike: none living; a stiff stem carrying flat feathery fronds of leafless segments.
- Sources: Cornet, Phillips & Andrews 1976, Palaeontographica B 158:105-129 (morphology, reconstruction); paleoplant classification page "Rhacophytes" (sites.google.com/site/paleoplant); Scheckler 1986 (Red Hill thicket ecology, charcoal).

## 2 Age
- PBDB Rhacophyton: Givetian-Famennian (31 occs), R. ceratangium Famennian (Red Hill PA, WV, Belgium). Game Devonian-Devonian ok.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Main stem | 1-1.5 m, partly sprawling/rhizomatous with mats of adventitious roots | Cornet et al. 1976 |
| Laterals | to ~50 cm, quadriseriate: two vertical rows of alternating paired branches | Cornet et al. 1976 |
| Vegetative lateral | planar (biseriate) frond-like pinnae; ultimate segments flattened, narrow, forked, no lamina | paleoplant page |
| Fertile lateral | 2 elongate sterile pinnae + 2 highly branched fertile pinnae with clustered fusiform sporangia | paleoplant page |
- plants.json size 1.5, tall 1.2: ok (description "up to about a metre", Cornet gives 1-1.5 m - close).

## 4 Sexes and life stages
- Homosporous; none.

## 5 Body plan
- Sprawling rooting base, semi-erect main stem, paired laterals alternating left/right up the stem, planar feathery fronds, fertile clusters on upper laterals.

## 6 Surface
- No laminae: geometry as narrow segments.

## 7 Colour (inferred)
- Olive-green segments, dark stems, brownish sporangia (fruit #CC8A38).

## 8 Posture
- Dense, near-monotypic thickets on floodplains.

## 9 Ecology
- Floodplain/delta thickets, often burned (charcoal). Terrains Wetland/Mossland ok.

## 10 References
- No image found on Commons ("Rhacophyton", "Rhacophyton ceratangium", "Coenopteridales reconstruction"); the habit follows the text descriptions of the Cornet et al. 1976 reconstruction (two independent text sources above). No side/top/3/4 photo: all views inferred. (The before/after top row repeats the final zoomed render as a stand-in.)

## 11 Data problems
- Fixed: fruitForm Sori -> Sporangia (no sori: clustered sporangia on fertile pinnae). plants.py fruit table; plants.json regenerated.

## Model
- Own shape AddRhacophyton: sprawling base, semi-erect main stem (1, sometimes 2), 4-5 nodes each with a splayed pair of planar fronds (GFrond, narrow leafless segments) alternating sides, upper pairs partly fertile (shrunken brown pinnae), a rising tip frond. ~0.8k tris/plant, tile 25k.
