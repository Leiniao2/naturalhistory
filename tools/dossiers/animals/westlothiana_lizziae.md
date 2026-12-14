# Westlothiana lizziae — dossier

## 1. Identity
Westlothiana lizziae Smithson & Rolfe 1990 ("Lizzie"). Long hailed as the oldest reptile, later a
stem amniote / reptiliomorph; the comprehensive redescription by Igielman, Jenkins et al. 2026
(Nature, 30 Sep 2026; CT scans) found ossified internal gill arches, a primitive skull and a
mouth lined with thousands of tiny teeth, and placed it as a stem tetrapod close to Utaherpeton
and the limbless aistopods - an amphibious/aquatic animal, not a reptile (Wikipedia; AMNH press
release; ScienceAlert).
Closest living look-alike: a long-bodied salamander (e.g. Amphiuma with legs / a fire salamander shape).

## 2. Age
East Kirkton Limestone, West Lothian, Scotland, Viséan (Brigantian), 341 ± 3 Ma (Wikipedia; press
reports "about 345 Ma"). Game Carboniferous-Carboniferous OK; description "about 338 million" within error, kept.

## 3. Size
Adult < 20 cm total length (Wikipedia); skull 1.7 cm (digital reconstruction, Igielman et al. 2026).
Size chart (Commons Westlothiana_Scale.svg) ~20 cm. sizeCm 20 kept (typical adult ~ holotype size).

## 4. Sexes and life stages
Unknown. Adult modelled.

## 5. Body plan and proportions
- Skull 1.7 cm ≈ 0.09 of length; broad, blunt, triangular in dorsal view (Westlothiana_skull_diagram_update.png), low.
- 36 presacral vertebrae, only 4 cervicals: very long trunk, short neck.
- Forelimb about half the hindlimb length; five toes (pes 2-3-4-5-4).
- Tail ~0.45 of length; aquatic habits -> modestly deep (inferred).
- Heavy scales: dermal belly scales, thick overlapping dorsal scales.
Model (r3): head 0.12, neck 0.03, trunk 0.52, tail 0.54 on a 1.21 spine; head half-width 0.051,
trunk half-width 0.045 (egg section, trunk_h 0.78), tail z/x 1.45; legs front 0.034+0.030, hind
0.056+0.050; gentle S-bend in plan. Measured height/length 0.075, width/length 0.28.

## 6. Surface
Scaly (dorsal overlapping scales, ventral scutes) — normal-map "skin" kept (fine scale; a shared
agent is reworking the "scales" style, so not switched).

## 7. Colour
Unknown (inferred): grey-brown with dark cross-bands, paler belly, after the 2026 life restoration
(Westlothiana_render.png); Tamura's older restoration is green.

## 8. Posture and movement
Sprawling, body low, lateral undulation (salamander-like walking, swimming). mapStyle Ground,
mapLegs 2, mapHip 0.45: fit (hips low).

## 9. Physiology and ecology
Amphibious predator of small invertebrates around the East Kirkton volcanic lake; internal gills.

## 10. References
- Commons File:Westlothiana_Scale.svg — side silhouette with 20 cm scale (best side proportions).
- Commons File:Westlothiana_render.png — 2026 life restoration, three-quarter (front-ish view).
- Commons File:Westlothiana_BW.jpg (Nobu Tamura) — older side restoration.
- Commons File:Westlothiana_lizziae_model_Edimbourg.jpg — National Museum of Scotland sculpture, dorsal view (top view).
- Commons File:Westlothiana_skull_diagram_update.png — skull dorsal/lateral/palatal (Igielman et al. 2026).
- Commons File:Counterpart_of_Westlothiana_lizziae.png — type specimen.
- Wikipedia "Westlothiana"; AMNH press release https://www.amnh.org/about/press-center/oldest-reptile-fossil ;
  https://www.sciencealert.com/famous-fossil-thought-to-be-the-worlds-oldest-reptile-turns-out-to-be-something-else-entirely
- No true front view found: inferred from the skull diagram width and the 2026 restoration.

## 11. Data problems (fixed 2026-12-13)
- Description said "now seen as a close relative of the amniotes rather than a true reptile":
  outdated by Igielman et al. 2026. Rewritten (English + 9 translations): amphibious early tetrapod
  with internal gills, relative of the aistopods.
- group "Reptiliomorph" -> "Early tetrapod" (taxonomy.json already had Stegocephali).

## Group change check (2026-12-13)
- group Reptiliomorph -> "Early tetrapod" (Igielman et al. 2026: internal gills, stem tetrapod near the aistopods; coordinator approved).
- Tags: Reptiliomorph [Animal, Bilaterian, Chordate, Vertebrate, Jawed, Tetrapod] -> Early tetrapod adds "Amphibian"; none lost.
- No function/behavior item in trait_rules has a "!Amphibian" exclusion, so nothing becomes impossible.
- Its only evolution link (pholiderpeton_attheyi -> westlothiana_lizziae) needs digits, weight_bearing_girdles and hiding: all still allowed.
  The speciesDeny entry (gliding) is unchanged.
- Open: that link's shared label "The line of tetrapods leading to amniotes." no longer fits Westlothiana (it is not on the amniote line).
  The label is a shared localized string (used by 7 links), so I left it for the evolution-tree owner.
