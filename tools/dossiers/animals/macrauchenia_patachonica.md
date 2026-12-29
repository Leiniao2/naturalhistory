# Macrauchenia patachonica - dossier

## 1. Identity
- *Macrauchenia patachonica* Owen, 1838; Macrauchenia. Litopterna, Macraucheniidae (South American native ungulate).
- A camel-shaped, long-necked, three-toed hoofed mammal about the size of a black rhino.
- Closest living look-alikes: guanaco/llama for body and neck; tapir/moose for the snout. Ancient collagen/mtDNA place litopterns as sister to perissodactyls (horses, rhinos, tapirs).

## 2. Age
- Late Pliocene to end-Pleistocene; last records ~12,000 years ago (Wikipedia; PBDB lists latest 0.0117 Ma).
- Game: Quaternary-Quaternary. Matches; not changed.

## 3. Size
- Body length 2.5-3 m (head-body), ~3.3 m nose to rump in Iofrida's 2023 skeletal (1 m scale bar); shoulder (withers) ~1.7-1.8 m; head top ~2.0-2.1 m with neck in resting pose; mass ~900-1,000 kg (Wikipedia).
- sizeCm 300 = typical total length. OK, unchanged.

## 4. Sexes and life stages
- No known sexual dimorphism from fossils. Adult modelled.

## 5. Body plan and proportions (Iofrida 2023 skeletal, checked on the AMNH 14489 mount and the MACN/MLP mounts in Püschel & Martinelli 2023 fig. 3)
- Height (head top) : total length = 2.1 / 3.3 = 0.64 (model 0.66).
- Chest bottom at the shoulder ~0.93 m; trunk depth ~0.86 m; belly clearance / height 0.39 (model belly 0.83 m / 2.22 = 0.37).
- Shoulder-to-hip joint ~1.55 m; trunk width ~0.7 m (from the front-quarter mount view; deep, fairly narrow rib cage).
- Neck long (elongated cervicals), carried forward at ~30-35 deg above horizontal at rest (llama-like), very deep at the base; head ~0.55 m, pitched down ~30 deg, about withers height or a little above (Iofrida; Tamura's restoration carries it at withers height; the AMNH mount nearly horizontal).
- Withers slightly higher than the croup (1.8 vs 1.7 m).
- Limbs long and stout in the upper segments; humerus short, radius-ulna fused, tibia-fibula fused; unguligrade/subunguligrade, 3 functional toes on all feet (rhino-like feet).
- Short drooping tail ~0.5 m reaching about mid-thigh.
- Nostril opening on top of the skull between the orbits: classically a short trunk; Moyano & Giannini (2018) suggest an Alces-like prehensile lip instead. Model: a short (0.17 m) proboscis - a compromise that reads at map size.
- Eyes lateral, under the nasal opening region; small ears (inferred).

## 6. Surface
- Hair coat inferred (short, like guanaco). No geometry-level features; normal map "skin" (the "fur" bake gave a cracked look).

## 7. Colour (inferred)
- Sandy/grey brown with paler belly and lower legs in most restorations (Tamura: grey-brown; others reddish brown). Model: sandy brown, darker back, pale belly.

## 8. Posture and movement
- Cursorial, probably capable of sharp turns; walk/trot/gallop. Gregarious in restorations. Map: Ground, Run, 2 leg pairs, colonySize 2 - fine.
- Map fields: mapHip 0.47 was above the belly line (0.37-0.39), so the lower flank would swing as legs -> 0.38. Long neck makes evenly spaced legs wrong: measured on the model, front feet at 0.33-0.48 and hind feet at 0.81-0.93 of the length from the snout -> mapLegFront 0.40, mapLegRear 0.87.

## 9. Physiology and ecology
- Mixed feeder (browse and graze), open plains, steppe and savanna of Pleistocene South America.

## 10. References
- Side: Ivan Iofrida 2023 skeletal, Wikimedia "Macrauchenia patachonica Skeletal.png" (1 m bar) - primary for proportions.
- Three-quarter/side: Wikimedia "Macrauchenia skeleton at AMNH.jpg" (AMNH 14489 mount).
- Front-quarter and quarter: Püschel & Martinelli 2023, Swiss J. Palaeontology 142, doi 10.1186/s13358-023-00279-1, fig. 3 (MACN mount front-quarter, MLP mount, ROM mount).
- Life restorations: Nobu Tamura "Macrauchenia trunkless.jpg" (side); "Macrauchenia patachonica Life Reconstruction.png" (cartoon, three-quarter front); a hand drawing (not used).
- Text: https://en.wikipedia.org/wiki/Macrauchenia ; PBDB taxa/single Macrauchenia; Moyano & Giannini 2018 (Zool. Anz.) on proboscis characters.
- No top (dorsal) view found (Wikimedia searches rate-limited; web search for dorsal/front mount photos found only the paper figure). Width inferred from the front-quarter mount and the 1 t, rhino-sized build.

## 11. Data problems
- mapHip 0.47 -> 0.38; added mapLegFront 0.40, mapLegRear 0.87 (fixed).
- sizeCm 300 OK. Ages OK. Description OK (says "often shown with a short trunk"; extinction "about 10,000 years ago" is a loose round figure for ~12 ka, left).

## Face
- Face refs: front = Walk with Beasts exhibition head (Commons "Walk With Beasts exhibition.jpg"); side = Bonpland museum model (Commons "Museo de Ciencias Naturales Amado Bonpland 4.jpg"); three-quarter = Behety park statue (Commons "Parque María Behety Macrauquenia.jpg"); cartoon "Macrauchenia patachonica Life Reconstruction.png"; skull shape from Iofrida 2023 skeletal. All restorations agree on: a long horse-like head deep over the jaw angle, eyes high on the side under a brow behind the tooth row, rounded upright ears, a short thick proboscis rooted on the forehead (nasal opening between the orbits) running along the snout and hanging just past the lips (dark skin, ringed), a lower lip/chin under it, pale chin and throat.
- Face rework (2026-12-14): the builder's tube snout + thin trunk + spike ears + bead eye replaced by the species script's own head (HEAD loft: depth 0.52 HL over the jaw, 0.26 at the snout, cranium half width 0.19 HL), jaw-angle and masseter bulges, orbit bulge with brow rim, eye r 0.022->0.030 with a dark almond patch, proboscis (PROB, r 0.07-0.09 HL, to t 1.13 hanging to u -0.07) with a swollen nose disc, nostrils and wrinkle arcs, dark from mid-snout forward, lower lip/chin pad, gape line, rounded upright ears (0.28 HL, were spikes). Body unchanged; max_tris 7600->7000 to stay ~20k.

## Re-audit 2026-12-28 (batch 18)
- Refs re-fetched from the Wikipedia media lists: Macrauchenia_patachonica_Skeletal (Iofrida, SIDE), Macrauchenia.jpg
  (C. R. Knight-style drawing, SIDE), Macrauchenia_skeleton_at_AMNH (3-4), Life_Reconstruction (3-4 front),
  Macraucheniidae skulls; still no top view.
- Found: head carried too high (head top 2.26 m vs ~2.0-2.1 m in the skeletal); stovepipe hind legs; proboscis too wide from
  the front with many dark ring lines; orbit bulge stood out like a stalked eye.
- Changes: neck_angle 33 -> 27 (head top 2.17 m, height/length 0.67 -> 0.64); leg_r (0.12, 0.105) -> (0.115, 0.095),
  leg_taper 0.55 -> 0.52; proboscis width 1.3 -> 1.1; wrinkle rings halved and softened; orbit bulge set in (0.165 -> 0.15).
  Detail kept "skin" (fur bake cracked on this model). Tris 20.1k -> 19.9k.
- Verdict improved (trunk vs moose-lip remains debated; no top view).
