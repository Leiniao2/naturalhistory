# Caulerpa, plant id `caulerpa`

Game data: group Green alga, Jurassic-, layer under, form Feather, size 0.8, tint #80D070, terrain Seabed.
Builder: UWCaulerpa (PlantShapesUnder.cs).

## 1 Identity
- Caulerpa, Caulerpaceae, Bryopsidales, Ulvophyceae, Chlorophyta (siphonous green alga, one multinucleate cell). https://en.wikipedia.org/wiki/Caulerpa . GROUP correct.
## 2 Age
- No confirmed fossil Caulerpa (PBDB only Holocene: https://paleobiodb.org/data1.2/taxa/single.json?name=Caulerpa&show=app; "Caulerpites" fossils are not Caulerpa). Molecular dating: Caulerpa diversified into subgenera/sections after the Triassic-Jurassic extinction and species radiated after the K-Pg (Belton et al. 2014-type phylogeny summarised in Littler/EOL; https://www.eol.org/pages/3897/articles). Game "Jur" is therefore a molecular-clock age, not fossil; kept, flagged.
## 3 Size
- Stolons up to metres; fronds 2-30 cm (C. taxifolia 5-15 cm, ~1 cm wide).
## 5 Form
- Creeping stolon with rhizoid tufts; upright assimilators: flat pinnate feathers (C. taxifolia), stalks crowded with bead-like ramuli (C. racemosa, C. lentillifera, ref 04), or plain straps (C. prolifera, ref 01).
## 7 Colour
- Bright to dark grass-green.
## 10 References
- refs_caulerpa2/01 (C. prolifera herbarium, side), 02 (C. parvifolia in situ, quarter), 04 (sea grapes in hand), 03/05 (Haeckel plates).
## 11 Data problems
- firstAge Jur: molecular, no fossil - open question (kept).
## Model log
- Before: a few thin feather fronds; specimen 3486, tile 43900.
- After (r3): wandering runner with rhizoids, upright fronds of one kind per clump (feather 50%, sea grapes 30%, strap 20%); close-up feathers with paired upturned pinnules; tile fronds lean so they show from above. Specimen 34612 (single 4124), tile 17708.

## Age decision (coordinator)
firstAge Jurassic kept: no confirmed Caulerpa fossil, but molecular dating puts the genus's origin/diversification after the Triassic-Jurassic extinction and no fossil contradicts it (same rule as Poa).
