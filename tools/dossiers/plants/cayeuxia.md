# Cayeuxia, plant id `cayeuxia`

Game data: Calcimicrobe, now Ordovician-Cretaceous (was Jurassic-Cretaceous), form Coralline, size 1.0, layer under, terrain Seabed.
Builder: UW9Bush (fan 0.85, on a shell) in PlantShapesUnder.cs (batch 9 block). Known only from fossils (thin sections and slabs), so the reference images are paper plates and specimen photos.

## 1 Identity
- Cayeuxia Frollo 1938: calcified sheath of a Rivularia-like cyanobacterium (Liu et al. 2016b). Older views: a codiacean green alga. Game Calcimicrobe: OK. The description says the affinity is "argued": fine.
## 2 Age
- Late Ordovician (Tarim, Liu et al. 2016b) to Late Jurassic-Early Cretaceous (type Upper Jurassic). PBDB 458-48 Ma. FIXED: first age Jur -> Ord. (PBDB https://paleobiodb.org/data1.2/taxa/single.json?name=Cayeuxia&show=app)
## 3 Size
- Radiating fans of tubes, mm to about 2 cm (Liu et al. 2016b fig. 5, bars 1-7 mm).
## 5 Form
- Fans and tufts of sinuous, loosely packed tubes that branch dichotomously and widen outward, often round a shell scrap.
## 7 Colour
- Pale tubes in darker micrite (fossil).
## Map scale (what is drawn; known vs inferred)
- Fan bundles of close forking tubes rising from a flat ribbed shell.
- Known: the growth form, branching or chamber shape and the proportions, all from thin sections. Inferred: the 3D shape from 2D sections, the living colour, the magnification (sub-mm structures drawn at clump size) and the host rock (generic pale reef limestone, shell or pebble).
## 10 References
- refs9w_cayeuxia/cayeuxia_hedstroemia_garwoodia_ordovician_liu2016_fig5.jpg (B, D, F, I, P)
- Sources: JM 2026 = J. Micropalaeontology 45:513 (2026), https://jm.copernicus.org/articles/45/513/2026/ (CC BY); Liu et al. 2016a, J. Syst. Palaeontol. 14:183-210, https://www.robertriding.com/pdf/liu-etal-2016-tarim.pdf; Liu, Wu, Jiang & Riding 2016b, Palaeo3 448:371-381, https://www.robertriding.com/pdf/liu-etal-2016-rivularia.pdf; Riding 2001, in Zhuravlev & Riding (eds) Ecology of the Cambrian Radiation, fig. 20.1, https://www.robertriding.com/pdf/riding2001.pdf; Riding & Fan 2001, Palaeontology 44:783-810, https://www.robertriding.com/pdf/riding-fan2001.pdf; Feng, Chen, Li & Riding 2010, J. Paleontol. 84:569-587, https://www.robertriding.com/pdf/fengetal2010.pdf; Krainer, Vachard & Schaffhauser 2019, Palaeontologia Electronica 22.3.67, doi 10.26879/931; Schlagintweit & Bover-Arnal 2013, Facies 59:59-73, https://diposit.ub.edu/dspace/handle/2445/160981.
## 11 Data problems
- firstAge Jurassic -> Ordovician (plants.py + description + 9 translations).
## Model log
- Before: shared form shape (Coralline red crust); specimen 18054, tile 199324.
- After (batch 9 r12): specimen 32154, tile 23024. Verdict capped at "improved" (only fossil references). Unverified in-game.
