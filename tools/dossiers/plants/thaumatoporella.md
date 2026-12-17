# Thaumatoporella, plant id `thaumatoporella`

Game data: Alga, now Triassic-Paleogene (was Triassic-Cretaceous), form Coralline, size 0.9, layer under, terrain Seabed.
Builder: UW9Crust (shell + perforate film + hollow tubes) in PlantShapesUnder.cs (batch 9 block). Known only from fossils (thin sections and slabs), so the reference images are paper plates and specimen photos.

## 1 Identity
- Thaumatoporella parvovesiculifera (Raineri 1922): incertae sedis (Schlagintweit et al. 2013). GROUP mismatch: Alga -> Problematicum.
## 2 Age
- Ladinian (Middle Triassic, possibly Anisian) to Lutetian (Eocene) (Schlagintweit et al. 2013, Geologia Croatica 66:155-182). FIXED: last age Cre -> Paleogene; the description now reads "from the Middle Triassic to the Eocene". (PBDB https://paleobiodb.org/data1.2/taxa/single.json?name=Thaumatoporella&show=app)
## 3 Size
- Thin-walled perforate vesicles 0.25-0.9 mm; pores 8-31 um.
## 5 Form
- Spherical, tubular and lobate thin perforate vesicles and crusts on grains and shells.
## 7 Colour
- Fossil.
## Map scale (what is drawn; known vs inferred)
- A pale shell half-covered by a thin, pored film, with a few small hollow tubes lying beside it.
- Known: the growth form, branching or chamber shape and the proportions, all from thin sections. Inferred: the 3D shape from 2D sections, the living colour, the magnification (sub-mm structures drawn at clump size) and the host rock (generic pale reef limestone, shell or pebble).
## 10 References
- refs9w_thaumatoporella/thaumatoporella_parvovesiculifera_schlagintweit2013_pl2.jpg
- refs9w_thaumatoporella/thaumatoporella_raineri1922_commons.jpg (PD)
- Sources: JM 2026 = J. Micropalaeontology 45:513 (2026), https://jm.copernicus.org/articles/45/513/2026/ (CC BY); Liu et al. 2016a, J. Syst. Palaeontol. 14:183-210, https://www.robertriding.com/pdf/liu-etal-2016-tarim.pdf; Liu, Wu, Jiang & Riding 2016b, Palaeo3 448:371-381, https://www.robertriding.com/pdf/liu-etal-2016-rivularia.pdf; Riding 2001, in Zhuravlev & Riding (eds) Ecology of the Cambrian Radiation, fig. 20.1, https://www.robertriding.com/pdf/riding2001.pdf; Riding & Fan 2001, Palaeontology 44:783-810, https://www.robertriding.com/pdf/riding-fan2001.pdf; Feng, Chen, Li & Riding 2010, J. Paleontol. 84:569-587, https://www.robertriding.com/pdf/fengetal2010.pdf; Krainer, Vachard & Schaffhauser 2019, Palaeontologia Electronica 22.3.67, doi 10.26879/931; Schlagintweit & Bover-Arnal 2013, Facies 59:59-73, https://diposit.ub.edu/dspace/handle/2445/160981.
## 11 Data problems
- lastAge -> Paleogene, text Middle Triassic-Eocene (plants.py + 9 translations).
## Model log
- Before: shared form shape (Coralline); specimen 8774, tile 89100.
- After (batch 9 r12): specimen 7974, tile 8560. Verdict capped at "improved" (only fossil references). Unverified in-game.

## Group fix (coordinator)
Alga -> Problematicum: incertae sedis per Schlagintweit et al. 2013 (Geologia Croatica 66). Description updated.
