# Sphenopteris, plant id `sphenopteris`

Model target: a low, lacy ground fern/seed-fern bearing Sphenopteris foliage (Carboniferous coal-swamp type).

## 1 Identity
- Sphenopteris: form genus for finely divided foliage with small lobed pinnules narrowed to a wedge at the base; borne by true ferns and seed ferns (Lyginopteris: Lyginopteridaceae) (en.wiki Sphenopteris).
- Living look-alike: finely divided ferns (Asplenium/Davallia-like lacy fronds); Lyginopteris itself was a scrambling seed fern.

## 2 Age
- en.wiki: Devonian to Late Cretaceous for the form genus. Game Carboniferous-Jurassic: covers the main abundance (coal measures to Mesozoic). Not changed (form genus; see 11).

## 3 Size
| Part | Value | Source |
|---|---|---|
| Frond | up to ~50 cm (20 in), at least tripinnate | en.wiki Sphenopteris |
| Pinnules | small (few mm-1 cm), alternate, cuneate-deltoid, digitately lobed | Plazi treatments (S. elegans, S. taitiana) |
| plants.json | size 1.0, tall 1.0, wide 1.0 |

## 4 Life stages
- Sterile foliage; fertile organs vary by parent plant (seed ferns: cupules/seeds; ferns: sporangia). Not shown.

## 5 Body plan
- Fronds broadly ovate-triangular, lowest pinnae longest, pinnae at ~50-60 deg; pinnules lobed (sphen_a/01, 03: S. magdalenae, S. biturica fossils, front view of frond pieces).
- Habit inferred: low spreading clump of delicate fronds (seed-fern Lyginopteris scrambled; ground-fern parents formed low clumps).

## 6 Surface
- Thin, delicate pinnules; texture normal-map scale. Geometry: three-lobed pinnae (each pinna a central blade with a lobe each side).

## 7 Colour
- Inferred: soft mid to pale green.

## 8 Growth habit
- Undergrowth of coal-swamp forests; inferred clumps.

## 9 Ecology
- Coal swamps, wet lowland forest. Terrains FernPrairie/Rainforest/Wetland/CoalSwamp fine.

## 10 References
1. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/sphen_a/01_Sphenopteris_magdalenae_kz01_jpg.jpg - fossil frond, front.
2. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/sphen_a/02_Sphenopteris_Plant_Fossil_from_France_jpg.jpg - fossil frond (second source).
3. /private/tmp/claude-502/-Users-yin-orca-projects-NH/445f1460-2c31-4357-9a74-67e50f5d715e/scratchpad/ground/refs/sphen_a/03_Sphenopteris_biturica_kz01_jpg.jpg - fossil pinnae with wedge-based lobed pinnules.
- No whole-plant reconstruction or top/side view of a living plant; habit inferred.
- Web: https://en.wikipedia.org/wiki/Sphenopteris ; https://treatment.plazi.org/GgServer/html/03A187BCB035FFAE7496FCA2574FFED1

## 11 Data problems
- Age: form genus spans Devonian-Late Cretaceous (en.wiki) vs game Carboniferous-Jurassic. Left (form-genus range, not one plant) - open question.

## Model status (2026-12-14, w00)
- Own shape AddSphenopteris (PlantShapesGround.cs, shared GFrond): 8-10 low, spreading, broad fronds (lowest pinnae longest) of three-lobed pinnae, pale green - a lacy rosette. Was the generic Lacy rosette of plain blades (flat star).

**Age fix (2026-12-14, coordinator rule: genus entry → genus range):** genus-level entry (form genus for wedge-based fern-like foliage), so firstAge/lastAge Carboniferous–Jurassic → Devonian–Cretaceous (sourced Late Devonian–Late Cretaceous range). Description now says "occur from the Late Devonian to the Cretaceous, most abundantly in the Carboniferous coal swamps" (English + 9 translations); it already states it is a form genus. plants.py "gaps: none"; validate.py 0 errors.
