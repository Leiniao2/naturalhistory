# Zalophus californianus — California sea lion — dossier

## 1. Identity
- *Zalophus californianus* (Lesson, 1828), Otariidae (eared seals). Pinniped.
- The familiar "circus seal": a slim, long-necked eared seal that swims with its long fore-flippers.
- Look-alikes: Galápagos sea lion (*Z. wollebaeki*), fur seals (*Arctocephalus*).

## 2. Age
- Pleistocene-Recent (Wikipedia). Game: Quaternary-present: OK.

## 3. Size (Wikipedia; ADW)
- Male 2.5-2.7 m (max), ~350 kg (record 660 kg); female ~2.1 m (1.8-2 m typical), ~100 kg.
- Game sizeCm 220: OK (between the sexes; males 240 typical).

## 4. Sexes, life stages
- Strong dimorphism: adult male: thick neck, massive chest and shoulders, high domed forehead
  (sagittal crest) tufted with pale/tan hairs, dark brown (to black) coat, face partly tan; female:
  slim, flat forehead, tawny/golden brown (silver-grey after moult), paler belly.
- Modelled: main model = adult male; `femaleModel` = ZalophusCalifornianusFemale (added to species.json).
- Pups: black/dark brown — same shape as the female, not modelled separately.

## 5. Body plan and proportions
- Swimming side (zal/03, zal_swim/02): standard length : depth ~4.5-5 : 1; model body 1.46 : 0.34 (male) / 0.31 (female).
- Head ~14% of SL; long narrow muzzle; neck long (male thick, female slender).
- Fore-flippers ~25-30% SL, wing-like, naked dark skin, held out and back when swimming;
  hind flippers trailing, toes with long cartilage flaps; short tail.
- Face (zal_head/02 side, zal_swim/01 front-quarter, zal/01 female): eye ~55% from nose tip to ear,
  large and dark under a soft brow; whisker pads swollen, pale tan in males; nose pad blunt with
  comma nostrils at the tip; small rolled pointed ear pinna behind the eye pointing back;
  5-6 rows of long pale whiskers (~1/2 head length); male crest a high bump behind the eyes.

## 6. Surface
- Short sleek fur (normal map, "skin"); flippers naked. No geometry folds needed.

## 7. Colour (known)
- Male: dark brown, crest tan-tufted, muzzle tan; female: tawny/golden brown, paler belly;
  flippers dark brown-black; whiskers pale; eyes black.

## 8. Posture and movement
- Fore-flipper "flight" swimming, porpoises at speed; colonies on rocks/beaches. Game: Swim,
  wingBeat 0.5 / wingRoot 0.35, colonySize 3: consistent.

## 9. Ecology
- Fish and squid (anchovy, sardine, hake, market squid). Coastal NE Pacific.

## 10. References
- side, swimming: Commons "Zalophus californianus (Otarie de Californie) - 411" (refs zal/03).
- side head (male): "California Sea Lion VA 03" (zal_head/02).
- front-quarter head swimming: "Zalophus californianus Earth is Blue" (zal_swim/01).
- female body: "California sea lion in La Jolla (70568)" (zal/01).
- skeleton: "Zalophus californianus 01" (zal/02).
- underwater: zal_swim/02 (ventral-lateral). True top view: not found; inferred from skeleton and swimming photos.
- Text: https://en.wikipedia.org/wiki/California_sea_lion

## 11. Data problems
- Missing femaleModel for a strongly dimorphic species: added ZalophusCalifornianusFemale.

## Model history
- 2026-12-28 (batch b09): rebuilt on `build_fine` (imagotaria_downsi.py) — male with crest, thick
  neck, tan muzzle; new female model. 16.1k -> 19.1k tris (each sex). 4 rounds.
