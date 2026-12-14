# Magicicada septendecim (periodical cicada) — dossier

## 1. Identity
- *Magicicada septendecim* (Linnaeus, 1758), 17-year periodical cicada; Cicadidae, Hemiptera
  (Auchenorrhyncha). Game group "Cicada": matches. Living species.

## 2. Age
- Living. Game firstAge Triassic (cicadomorph lineage), lastAge empty: not touched (living rule).

## 3. Size
- Adults roughly 2.5-3.3 cm body length, about 3.5-4 cm to the wing tips at rest; the largest
  Magicicada (Cicada Mania; Marshall & Cooley 2000). sizeCm 3.5 sits between body and wing-tip
  length; the game mesh (at rest) spans head to wing tips. Not clearly wrong: left unchanged.

## 4. Sexes and life stages
- Males with tymbals and a blunter abdomen; females with an ovipositor. Nymphs underground 17 years.
  Model: generic adult.

## 5. Body plan and proportions
- Stout black body, broad short head, widely set bulging red eyes, three ocelli; forewing ~1.2x
  body length, hindwing ~0.65x forewing. At rest the wings fold back over the abdomen like a steep
  roof meeting along the mid-line behind the black thorax, tips well past the abdomen and a
  little lower. Legs orange-red, the front femora thick.
- Model (r4): forewing 0.78 on a body 0.65 (1.2x), hind 0.50; roof roll 46 deg.

## 6. Surface
- Glossy black cuticle with fine hairs (normal map); wing veins as geometry ribbons.

## 7. Colour (known)
- Black body; red eyes; orange wing veins and costal margins, membranes clear with an amber
  tint; dark "W" mark near the forewing tip; orange legs; orange stripes on the underside of the
  abdomen and an orange patch on the thorax side between eye and wing base (Wikipedia).

## 8. Posture and movement
- Sits in dense aggregations on trunks and twigs; flies short distances. mapStyle Swarm: now
  perched (rest model) with flightModel PeriodicalCicadaFlight for flight, like the ladybird.

## 9. Physiology and ecology
- Xylem-sap feeder (nymphs on roots, adults on twigs); predator satiation by synchronous emergence.

## 10. References
- Side: Commons "Magicicada septendecim-mating.jpg"; "Magicicada septendecim.jpg" (pair on leaves, side/three-quarter).
- Front/three-quarter: Commons "Pharaoh Cicada.jpg".
- Top (wings spread, specimen): Commons "Magicicada tredecassini NC XIX male dorsal trim.jpg"
  (congener, same body plan), "Magicicada septendecim TPopp.jpg".
- No dorsal photo at rest obtained; resting roof inferred from the side/three-quarter photos.

## 11. Data problems
- Model was flight-only although sizeCm (3.5) is a body/at-rest length: added a rest model and
  species.json `flightModel: Models/Species/PeriodicalCicadaFlight` (perched Swarm).
- Orange thoracic side patch not modelled (minor).
