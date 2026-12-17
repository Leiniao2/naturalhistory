# Hedstroemia, plant id `hedstroemia`

Game data: Calcimicrobe, now Ordovician-Permian (was Ordovician-Silurian), form Fingers, size 0.9, layer under, terrain Seabed.
Builder: UW9Bush (6 radiating stems, tilt 2.2) in PlantShapesUnder.cs (batch 9 block). Known only from fossils (thin sections and slabs), so the reference images are paper plates and specimen photos.

## 1 Identity
- Hedstroemia Rothpletz 1913: Rivularia-like cyanobacterium (Liu et al. 2016b). PBDB puts it in Bryopsidales (old view). Game Calcimicrobe: OK.
## 2 Age
- Possible Cambrian records (JM 2026 fig. 13C-D; Riding & Voronova 1985). Found "throughout the Palaeozoic" (Feng 2010), up to the Permian Capitan reef (Liu et al. 2016b). FIXED: last age Sil -> Per. First age Ord kept, since the Cambrian records are "possible". (PBDB https://paleobiodb.org/data1.2/taxa/single.json?name=Hedstroemia&show=app)
## 3 Size
- Nodules about 1-3 mm (Liu et al. 2016b fig. 5A, G, L).
## 5 Form
- Rounded nodules of closely packed radial tubes that branch in two at low angles and widen outward, like the living Rivularia.
## 7 Colour
- Pale tubes (fossil).
## Map scale (what is drawn; known vs inferred)
- Rounded tufts of many tubes radiating from points on a flat shell.
- Known: the growth form, branching or chamber shape and the proportions, all from thin sections. Inferred: the 3D shape from 2D sections, the living colour, the magnification (sub-mm structures drawn at clump size) and the host rock (generic pale reef limestone, shell or pebble).
## 10 References
- refs9w_hedstroemia/hedstroemia_garwoodia_cayeuxia_ordovician_liu2016_fig5.jpg
- refs9w_hedstroemia/hedstroemia_halimedoidea_rothpletz1913_commons.jpg (PD type plate)
- refs9w_hedstroemia/hedstroemia_bija_cambrian_jm2026_fig13.jpg
- Sources: JM 2026 = J. Micropalaeontology 45:513 (2026), https://jm.copernicus.org/articles/45/513/2026/ (CC BY); Liu et al. 2016a, J. Syst. Palaeontol. 14:183-210, https://www.robertriding.com/pdf/liu-etal-2016-tarim.pdf; Liu, Wu, Jiang & Riding 2016b, Palaeo3 448:371-381, https://www.robertriding.com/pdf/liu-etal-2016-rivularia.pdf; Riding 2001, in Zhuravlev & Riding (eds) Ecology of the Cambrian Radiation, fig. 20.1, https://www.robertriding.com/pdf/riding2001.pdf; Riding & Fan 2001, Palaeontology 44:783-810, https://www.robertriding.com/pdf/riding-fan2001.pdf; Feng, Chen, Li & Riding 2010, J. Paleontol. 84:569-587, https://www.robertriding.com/pdf/fengetal2010.pdf; Krainer, Vachard & Schaffhauser 2019, Palaeontologia Electronica 22.3.67, doi 10.26879/931; Schlagintweit & Bover-Arnal 2013, Facies 59:59-73, https://diposit.ub.edu/dspace/handle/2445/160981.
## 11 Data problems
- lastAge Silurian -> Permian (plants.py + description + 9 translations).
## Model log
- Before: shared form shape (Fingers); specimen 19166, tile 168772.
- After (batch 9 r12): specimen 39130, tile 19384. Verdict capped at "improved" (only fossil references). Unverified in-game.
