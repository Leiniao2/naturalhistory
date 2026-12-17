# Giant horsetail (Equisetites arenaceus), plant id `equisetites`

Model target: **Equisetites arenaceus**, Late Triassic (Carnian) Schilfsandstein of Germany, the best-known species of the genus.

## 1 Identity
- Equisetites, Equisetaceae (stem-group), Equisetales. A "wastebin" form genus for Equisetum-like fossil horsetails, almost certainly paraphyletic (en.wiki Equisetites).
- Closest living look-alike: Equisetum hyemale / E. giganteum (unbranched or sparsely branched jointed stems).

## 2 Age
- Genus range Westphalian (Late Carboniferous) to Maastrichtian, 319-66 Ma (en.wiki Equisetites). E. arenaceus: Middle-Late Triassic (Keuper).
- Game: Permian - Jurassic. The genus as a form taxon is longer (Carboniferous-Cretaceous); see section 11.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Height | up to ~6 m | Kelber (equisetites.de), BSPG "Stem of a horsetail" (bspg.snsb.de, Aug 2026) via search |
| Stem diameter | up to 20 cm (giant stems ~25 cm) | same; Rastier et al. 2025 postprint |
| Height : diameter | ~30-40 | derived |
| plants.json | size 1.6, tall 1.25, wide 1.1: drawn biggest of the batch, fits |

## 4 Life stages
- Sporophyte: erect aerial stems from creeping rhizomes; terminal cones (strobili) on fertile stems. Modelled: adult stand, cones on the tallest stems.

## 5 Body plan
- Stout, straight, unbranched (or with few small branches) jointed stems; internodes short relative to thickness in the lower stem (fossil equit_d/01: internode ~1-1.5 x diameter), longer above; leaf sheaths fused, with many free teeth at each node. Stands dense along rivers.
- Stem H:D ~30-40 (model ~35). Clump of 2-4 stems per individual, spaced.

## 6 Surface
- Longitudinally ribbed stems (fossil casts show ribs, equit_d/01); node sheaths with teeth (geometry: dark band + small teeth).

## 7 Colour
- Inferred from living Equisetum: mid-green stems, dark brown sheath teeth, tan-brown cones.

## 8 Growth habit
- Clonal rhizomatous stands ("reed beds") on river and lake margins; Schilfsandstein named for its abundant stem remains.

## 9 Ecology
- Riverbanks, deltas, lake shores (fluvial Schilfsandstein). Terrains FernPrairie/Wetland/Rainforest fine.

## 10 References
1. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/equit_d/01_Equisetites_arenaceus_4582_jpg.jpg - fossil stem cast, side (jointed, ribbed, thick).
2. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/equit_d/02_Equisetites_arenaceus_54645_jpg.jpg - fossil slabs (stems, sheaths) - museum display.
3. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/equis_b/02_Equiseto_de_invierno_Equisetum_hyemale_jard_n_bot_nico_alpin.jpg - living analogue stand (E. hyemale), side/oblique.
4. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/equis_b/04_Equisetum_hyemale_kz05_jpg.jpg - analogue stand (second source).
- No life restoration image found on Commons; no top view (inferred: separate vertical stems).
- Web: https://en.wikipedia.org/wiki/Equisetites ; https://www.equisetites.de/kelber.html ; https://bspg.snsb.de/august-2026-stem-of-a-horsetail/?lang=en

## 11 Data problems
- Age range: game Permian-Jurassic; the form genus spans Carboniferous-Cretaceous (en.wiki), while E. arenaceus is Triassic. Not changed (it depends on whether the entry is the genus or the species; description says "from the Permian to the Jurassic and later") - open question.

## Model status (2026-12-14, w00)
- Own shape AddGiantHorsetail (PlantShapesGround.cs): 2-4 stout unbranched jointed stems (H:D ~35, 6-7 internodes, dark toothed sheaths), cones on the tallest, pointed tips on the rest. Was the generic Jointed smooth cones (same as Equisetum).

**Age fix (2026-12-14, coordinator rule: species entry → species range):** the entry names the species *Equisetites arenaceus* (Triassic, Schilfsandstein/Keuper of Germany), so firstAge/lastAge Permian–Jurassic → Triassic–Triassic. The description's genus range corrected to "Late Carboniferous to the Cretaceous" (genus Equisetites, PBDB/literature ~319–66 Ma) in English and all 9 translations. plants.py "gaps: none"; validate.py 0 errors.
