# Pteronarcys californica (pteronarcys_californica)

## 1. Identity
- *Pteronarcys californica* Newport 1848, giant salmonfly; Plecoptera, Pteronarcyidae (stonefly). Living species. Group "Stonefly": correct.
- Look-alikes: other Pteronarcys (P. dorsata, P. princeps).

## 2. Age
- Living; order Plecoptera from the Permian (stem Plecoptera/Grylloblattida-like taxa; crown stoneflies Permian-Triassic). Game firstAge Permian, lastAge "" (living): NOT changed (user rule for living species).

## 3. Size
- Adult body (excluding cerci) 40-50 mm in females, males noticeably smaller, ~30-40 mm (Wikipedia; iNaturalist guide; eopugetsound.org). Wings at rest reach beyond the abdomen tip; wingspan ~ 6-8 cm.
- sizeCm 5 = body length of a large female; typical adult 4-5 cm. Kept (rest model; body-length rule).

## 4. Sexes and life stages
- Female larger; otherwise alike. Nymphs aquatic, 3-4 years. Modelled: adult (female-sized) at rest + flight model.

## 5. Body plan and proportions (Commons photos 2544/2545/2546 by the same photographer; Pteronarcys princeps / reticulata adults, other photographers)
- Long, parallel-sided, somewhat flattened body; head broad and flat, about as wide as the pronotum; pronotum squarish, broad, flat; head+pronotum ~ 0.22 of body length.
- Antennae filiform, ~0.4-0.5 body length. Two short cerci (~0.08 body).
- Wings at rest: folded FLAT over the back, forewings overlapping along the midline, outer edges curling slightly down over the sides; wing pack ~1.5-2x abdomen width; tips ~15-20% beyond the abdomen.
- Legs: long, sprawling, three tarsomeres.
- Eyes small, at the head's sides; three ocelli.

## 6. Surface
- Soft, slightly glossy cuticle; wings membranous with a dense net of dark crossveins (geometry veins on the wing mesh).

## 7. Colour (known)
- Body dark brown-black; orange-red collar on the front of the pronotum and neck; orange-red intersegmental seams, abdominal side margins and underside. Wings smoky amber-brown, translucent, dark veins. Legs and antennae black-brown.

## 8. Posture and movement
- Rests flat on vegetation by rivers; heavy, clumsy flier with legs hanging. Map: Swarm + flightModel (perched at rest, flight model with wings out on take-off), as the dobsonfly and ladybird.

## 9. Physiology and ecology
- Nymphs shred leaf litter in cold, oxygen-rich rivers; adults barely feed. Diet Detritivore OK.

## 10. References
- File:Pteronarcys_californica_2545.jpg - side view (best).
- File:Pteronarcys_californica_2546.jpg - from above/front (top view).
- File:Pteronarcys_californica_2544.jpg - three-quarter.
- File:Pteronarcys_californica_2542.jpg - from below/side.
- File:Pteronarcys_californica_emerging.jpg; Giant stonefly (7882545922 etc., a different photographer) - nymph exuviae/nymph dorsal.
- File:Pteronarcys_reticulata_adult.jpg, Pteronarcys_princeps.jpg - congeneric adults (second source for proportions).
- No strict head-on photo found; front inferred from the top and three-quarter views.
- Wikipedia "Pteronarcys californica"; iNaturalist guide taxa 117853; eopugetsound.org species page (sizes).

## 11. Data problems
- Model was in flight with no rest pose although the swarm sits on vegetation; added "flightModel": "Models/Species/SalmonflyFlight" to species.json (map field) and made Salmonfly the resting adult.
- sizeCm, ages, description: OK.

## Model log (2026-12-13)
- r0: flight pose only (wings spread), 21652 tris.
- r2: rest model - broad flat head and squarish pronotum with orange collar, 10-segment abdomen with orange seams/side margins, two cerci, long antennae, six sprawling legs, four wings folded flat (fore 0.64 long x 0.145, overlapping 0.045 at the midline, edges curled down) in smoky amber; 20978 tris. Flight model SalmonflyFlight shares the new body, 23226 tris.
