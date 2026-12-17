# Anax imperator (anax_imperator)

1. **Identity**: Anax imperator Leach 1815, emperor dragonfly; Aeshnidae (hawkers), Anisoptera, Odonata. Living species, used as the game's Jurassic dragonfly representative (age kept by user decision).
2. **Age**: living; Anisoptera from the Jurassic. Game firstAge Jurassic, lastAge "" (extant): kept as representative.
3. **Size**: length 73-82 mm, mean 78 mm; wingspan mean 104 mm (Wikipedia "Emperor dragonfly"; British Dragonfly Society gives hindwing ~45-51 mm). Spread-wing model, so sizeCm = wingspan: game 10 vs 10.4 -> OK. Length:span ~0.75 (model 0.75 after r1).
4. **Sexes**: male larger; male abdomen sky blue with black dorsal stripe, female green/blue-green. Male modelled.
5. **Body plan** (dorsal photo qtl2, side photo loz, flight photo Emperor-Dragonfly-(5)):
   - head almost all eyes; large blue eyes meet broadly on top; yellow-green frons.
   - thorax robust, sloping, apple green, about as wide as the head.
   - abdomen ~70% of length, swollen at S1-2, pinched at S3, then slender; anal appendages short.
   - four wings, clear, pterostigma brown-yellow; hindwing broader at base.
   - in flight the abdomen hangs slightly down (Wikipedia); legs folded forward under the thorax.
6. **Surface**: smooth cuticle; dense wing venation (geometry veins + net).
7. **Colour**: known - green thorax, blue abdomen with black dorsal line, blue eyes.
8. **Posture/movement**: fast hawking flight, patrols ponds. mapStyle Soar, wingBeat 8, colony 2: OK.
9. **Ecology**: carnivore, catches insects in flight; aquatic larvae.
10. **References** (Commons): dorsal File:Anax_imperator_qtl2.jpg; side File:Anax_Imperator_2(loz).JPG; three-quarter File:2017.06.05.-09-Anglerteiche-Rimbach--Grosse_Koenigslibelle-Weibchen_bei_Eiablage.jpg; front-ish in flight File:Emperor-Dragonfly-(5).jpg; female File:Libelule_Anax_imperator_femelle_Hamois_Luc_Viatour.jpg; wing venation plate (Biology of Dragonflies 1917). Wikipedia https://en.wikipedia.org/wiki/Emperor_dragonfly. No head-on photo beyond the flight shot.
11. **Data problems**: none (sizeCm 10 = wingspan 10.4 cm, group Dragonfly, description figures 8 cm / 10 cm OK).

## Model log (2026-12-14)
- r0 (19.3k tris): thorax small, abdomen a uniform thin tube, legs dangling, wings slightly short (length:span 0.80).
- r1 (18.8k): thorax 0.065/0.075 -> 0.078/0.088 radii; abdomen S1-2 swelling (0.034-0.046), S3 waist, body 0.022-0.023; slight droop (-0.056 at tip); legs folded forward; eyes 0.055 -> 0.062; wings 0.62/0.60 -> 0.66/0.64 (length:span 0.75).
