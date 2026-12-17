# Sphaerocodium, plant id `sphaerocodium`

Game data: Calcimicrobe, Silurian-Devonian, form Bubble, size 0.9, layer under, terrain Seabed.
Builder: UW9Crust (nodules, skin Lobes) in PlantShapesUnder.cs (batch 9 block). Known only from fossils (thin sections and slabs), so the reference images are paper plates and specimen photos.

## 1 Identity
- Sphaerocodium Rothpletz 1890. Type species S. bornemanni is a tubular microfabric in Middle-Late Triassic oncoids (Raibl beds). The Silurian "Sphaerocodium" (S. gotlandicum, Rothpletz 1908) is an intergrowth of Rothpletzella and Wetheredella (Wood 1948; Riding & Fan 2001). Affinity problematic.
## 2 Age
- Type species Middle-Late Triassic. The game Sil-Dev follows the old Palaeozoic usage, which the description itself says now goes to Rothpletzella. Disputed/nomenclatural: not changed, open question. (PBDB https://paleobiodb.org/data1.2/taxa/single.json?name=Sphaerocodium&show=app)
## 3 Size
- Oncoids mm to several cm.
## 5 Form
- Lobed, cauliflower-like oncoids of wavy layers of fine branching tubes.
## 7 Colour
- Fossil buff.
## Map scale (what is drawn; known vs inferred)
- Lobed nodules made of several merged lumps, with a fine radial grain.
- Known: the growth form, branching or chamber shape and the proportions, all from thin sections. Inferred: the 3D shape from 2D sections, the living colour, the magnification (sub-mm structures drawn at clump size) and the host rock (generic pale reef limestone, shell or pebble).
## 10 References
- refs9_sphaerocodium/01_Cyanobacteria_Sphaerocodium_kokeni_JPG.jpg (Commons; hand specimen of S. kokeni nodular rock, Triassic)
- Sources: JM 2026 = J. Micropalaeontology 45:513 (2026), https://jm.copernicus.org/articles/45/513/2026/ (CC BY); Liu et al. 2016a, J. Syst. Palaeontol. 14:183-210, https://www.robertriding.com/pdf/liu-etal-2016-tarim.pdf; Liu, Wu, Jiang & Riding 2016b, Palaeo3 448:371-381, https://www.robertriding.com/pdf/liu-etal-2016-rivularia.pdf; Riding 2001, in Zhuravlev & Riding (eds) Ecology of the Cambrian Radiation, fig. 20.1, https://www.robertriding.com/pdf/riding2001.pdf; Riding & Fan 2001, Palaeontology 44:783-810, https://www.robertriding.com/pdf/riding-fan2001.pdf; Feng, Chen, Li & Riding 2010, J. Paleontol. 84:569-587, https://www.robertriding.com/pdf/fengetal2010.pdf; Krainer, Vachard & Schaffhauser 2019, Palaeontologia Electronica 22.3.67, doi 10.26879/931; Schlagintweit & Bover-Arnal 2013, Facies 59:59-73, https://diposit.ub.edu/dspace/handle/2445/160981.
## 11 Data problems
- OPEN: is the game entry the Triassic genus (type) or the Silurian-Devonian intergrowth? If kept as a Palaeozoic oncoid-former, it duplicates Rothpletzella.
## Model log
- Before: shared form shape (Bubble); specimen 5834, tile 54940.
- After (batch 9 r12): specimen 17766, tile 26360. Verdict capped at "improved" (only fossil references). Unverified in-game.

## Age/name fix (coordinator decision)
Kept as its own entry. Ages Sil–Dev -> Triassic only (the genus proper): type species Sphaerocodium bornemanni Rothpletz 1890, Carnian (Late Triassic) of the Alps; PBDB S. bornemanni occurrences Julian–Tuvalian (Carnian), genus record to the Norian. The Ordovician–Devonian "Sphaerocodium" (most of PBDB's 72 occurrences) are now read as Rothpletzella–Wetheredella intergrowths; sciName set to Sphaerocodium bornemanni. Description rewritten (9 translations). Silurian–Devonian reef pools keep rothpletzella and wetheredella (both from the Ordovician), plus girvanella, renalcis, epiphyton, hedstroemia, garwoodia, cayeuxia. validate.py 0 errors.
