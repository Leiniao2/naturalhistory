# Runcaria heinzelinii, plant id `runcaria`

## 1 Identity
- Runcaria heinzelinii Stockmans 1968, redescribed Gerrienne et al. 2004 (Science 306: 856-858) and Gerrienne, Meyer-Berthaud & Fairon-Demaret
  2005 (Carnets de Géologie); a seed-plant precursor (preovule), placed near the progymnosperms. Look-alike: none living.

## 2 Age
- Givetian, Middle Devonian (~385 Ma), Belgium (Wikipedia). Game Dev-Dev: fine.

## 3 Size
- Preovule: radially symmetrical megasporangium in a laciniate integument 4.7-5.2 mm long of at least 16 thread-like lobes (to 0.1 mm wide)
  free to the base; a cupule of segments 1.1-1.7 mm wide, each split into halves, edges decurrent as rims on the stalk; megasporangium with an
  unopened distal (nucellar) extension, likely for wind pollination; borne on short, branched stalks (Gerrienne et al. 2005, via search
  abstract). Whole plant unknown. Game Shrub size 1.0: plausible (inferred).

## 4 Sexes / stages
- Only the megasporangiate (ovule-like) organs known; microsporangia/pollen organs unknown. No other form can be modelled.

## 5 Body plan
- Known: dichotomously branched fertile axes ending in stalked cupules with a fringed preovule and a protruding tubular extension.
  Inferred: a low clump of leafless forked axes like its contemporaries (aneurophyte progymnosperms, trimerophytes).

## 6 Surface / 7 Colour
- Inferred: green axes, ochre/tan cupules (plants.py fruit #C89038), paler integument lobes.

## 8 Posture / 9 Ecology
- Middle Devonian coastal lowlands. Terrains Mossland, Wetland: fine.

## 10 References
- No image found on Commons ("Runcaria heinzelinii", "Runcaria"); Gerrienne et al. 2004 Fig. 1 reconstruction not freely downloadable.
  Wikipedia https://en.wikipedia.org/wiki/Runcaria (text only). No reference image.

## 11 Data problems
- None (description text matches the papers).

## Model log (mi-g2, 2026-12-17)
- r1 generic Shrub/Twiggy (AddShapedShrub): a broadleaf-like shrub of dark foliage blobs on brown stems with orange dots - wrong body plan for
  a leafless Devonian plant. Scores: proportions 1, silhouette 0, anatomy 0. Specimen 5758, tile 26297.
- r2 own AddRuncaria: 4-6 leafless forked axes, 3 fork levels, 2-3 cupules per fertile tip: right look but tile 92964 tris -> cut.
- r3 3-4 axes, 2 fork levels, 1-2 cupules per tip, cupule = 8 split segments flaring as a vase + 8 thread lobes + megasporangium with a
  tubular extension standing out. Scores 2/2/2 so far as known. Specimen 4096, tile 19110. Unverified in-game; no reference image.
