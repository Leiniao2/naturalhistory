# Mirounga leonina — southern elephant seal — dossier

## 1. Identity
- *Mirounga leonina* (Linnaeus, 1758), Phocidae, Monachinae (Miroungini). Pinniped.
- The largest pinniped and carnivoran; bulls carry an inflatable proboscis. Look-alike: northern
  elephant seal (*M. angustirostris*, longer trunk).

## 2. Age
- Pleistocene-Recent. Game: Quaternary-present: OK.

## 3. Size (Wikipedia)
- Bulls 4.6-5.8 m (incl. hind flippers), 3,000-3,700 kg; cows 2.6-3 m, 350-900 kg. Game sizeCm 500
  (bull): OK.

## 4. Sexes, life stages
- Extreme dimorphism: bull 4-5x the cow's mass, with proboscis, massive neck/chest with a thick,
  creased, scarred neck shield (pinkish where scarred); cow: smooth rounded dog-like face with huge
  eyes, no proboscis, slimmer neck. Both modelled: main = bull, femaleModel = MiroungaLeoninaFemale
  (added to species.json). The game scales both by sizeCm (as for all femaleModels).
- Pups black at birth (lanugo), weaners silver-grey: same shape as the cow, not modelled.

## 5. Body plan and proportions
- Bull: a vast spindle, deepest at the chest; model SL : depth 1.37 : 0.44 = 3.1 (photos of bulls
  in water/beach ~3-3.3). Short tail, big bilobed hind fan; short clawed fore-flippers.
- Head broad, merging into the neck with no visible constriction; large round black eyes
  (~45% of head length from the muzzle); proboscis from the stop between the eyes over the muzzle,
  drooping just over the mouth (southern: shorter than northern), nostrils at its down-turned tip;
  transverse wrinkles; whisker pads either side under it; heavy jowls and chin.
- Cow (mir_head/02 front): short broad muzzle, swollen pads, V nostrils, eyes very large and dark.

## 6. Surface
- Short hair, moulting in sheets (mir/02); bull neck shield thick (geometry: 6 neck folds);
  proboscis wrinkles (geometry: 4 ridges).

## 7. Colour (known)
- Grey to brown (darker wet), paler below; bull neck shield pinkish grey with pale scars; flippers dark.

## 8. Posture and movement
- Swims with the hind flippers; deep diver (to 2,388 m). Game: Swim, mapSwim Tail, colonySize 1: OK
  (bulls solitary at sea).

## 9. Ecology
- Squid and fish. Game prey Bony fish, Squid: OK.

## 10. References
- bull head side, rearing: Commons "Bull southern elephant seal close up - DPLA - 25faa17b..." (refs mir_head/04).
- bulls fighting, side: "Male Southern Elephant Seals in combat" (mir_head/01).
- cow face front: "Female southern elephant seal close up - DPLA - 2662b973..." (mir_head/02).
- side bodies: "Seeelefant-male (Mirounga leonina)" (mir/05), "Mirounga leonina - henriqueandrades" (mir/07),
  "Seeelefanten (Mirounga leonina)" (mir/04, rearing pair); skeleton: "Mirounga leonina 01" (mir/03).
- top view: not found; inferred from the skeleton and side photos.
- Text: https://en.wikipedia.org/wiki/Southern_elephant_seal

## 11. Data problems
- Missing femaleModel for an extremely dimorphic species: added MiroungaLeoninaFemale.

## Model history
- 2026-12-28 (batch b09): rebuilt from the nh_vg_pinniped tube with a ball "proboscis" on
  `build_fine` (imagotaria_downsi.py): bull with drooping wrinkled proboscis, neck-shield folds and
  scarred paint, broad head, jowls, sunk round eyes, short clawed fore-flippers; new cow model.
  16.4k -> 17.9k (bull) / 16.4k (cow). quality.json mapSize 1024. 3 rounds.
