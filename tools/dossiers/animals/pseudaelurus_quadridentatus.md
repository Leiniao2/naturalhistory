# Pseudaelurus quadridentatus

## 1. Identity
- *Pseudaelurus quadridentatus* (Blainville, 1843); Felidae, type species of *Pseudaelurus*. Type locality Sansan (Gers, France). *P. marini* is a junior synonym (Robles et al. 2013, C. R. Palevol 12: 101-113).
- The genus was split: North American species -> *Hyperailurictis*, smaller European species -> *Styriofelis*; *P. quadridentatus* (with *P. romieviensis*) stays in *Pseudaelurus* s.s. and is placed near the origin of the sabre-toothed Machairodontinae (Robles et al. 2013; Wikipedia).
- Closest living look-alike: a puma (*Puma concolor*) with shorter legs and a longer, lower body (fossa-like build); clouded leopard is also a good build analog.

## 2. Age
- MN4-MN9, ~17-10 Ma (early Middle to early Late Miocene); Sansan is MN6 (~14 Ma); survived to MN9 (Robles et al. 2013). PBDB genus 23-0.8 Ma (broad, includes misassigned material).
- Game Neogene-Neogene: OK.

## 3. Size
- ~30 kg, "about the size of a cougar" (en/de Wikipedia); largest European species of the genus.
- Inferred from puma-size: head-body ~100-115 cm, tail ~55-70 cm, shoulder height ~45-55 cm (lower than a puma's 60-70 cm because of the short "viverrid-like" legs).
- Game sizeCm 120: OK as head-body (slightly generous).

## 4. Sexes / life stages
- Not documented. Felids: males ~1.3-1.5x heavier; canines larger in males (inferred). No distinct forms; cubs probably spotted (felid norm, inferred).

## 5. Body plan and proportions
(from skull/mandible material; whole-body proportions inferred from Wikipedia "slender proportions... short, viverrid-like legs" and *Styriofelis*/puma analogs)
- Head-body : shoulder height ~2.1-2.3 : 1 (long, lithe, low body).
- Leg length ground-to-elbow ~0.5 of shoulder height; belly clearance ~0.42-0.48 of shoulder height.
- Head length ~0.18 of head-body (skull ~18-20 cm, puma-like); neck medium, head carried at or a little below back level.
- Tail long, ~0.55-0.65 of head-body, thick, carried low with an upturned tip.
- Highest point: hips/loins ~equal to or slightly above the shoulders; back nearly level, slight lumbar arch.
- Feet digitigrade (cat-like), 5 fore digits (pollex short, dewclaw), 4 hind toes; claws fully or largely retractile (felid).
- Canines: upper canines laterally compressed and relatively long for a "conical-toothed" cat (sabre-tooth-like features, Beaumont 1978; Robles et al. 2013), but still hidden or just showing below the lip line.
- **Face landmarks** (puma analog + skull): round-faced cat head but slightly longer snout than a puma; eyes large, forward-facing (~25° off-axis), at ~0.35 of head length from the nose (eye-to-nose ~0.35 head length); eye spacing ~0.5 head width; soft brow ridge, shallow stop; muzzle short-moderate, broad; cat nose pad (inverted triangle, split philtrum); mouth line curving down from whisker pads, upper canine tips just behind the lip edge; cheeks full (wide zygomatic arches); ears small-medium, rounded, set wide on top-sides, ear length ~0.3 of head length; dense whisker pads with long white whiskers. Puma facial pattern (pale muzzle/chin, dark whisker-pad spot, dark tear line) is a fair analog.

## 6. Surface
- Short dense fur; tail fully furred; bare nose and pads.

## 7. Colour
- Unknown. Inferred woodland felid: tawny to grey-brown, plain or with faint rosettes/spots (forest-dwelling small felids often spotted), pale belly, dark tail tip.

## 8. Posture / movement
- Agile climber and stalk-and-pounce hunter (Wikipedia: "agile tree climber"). mapGait Run, mapAttack Pounce, mapHip 0.35 OK.

## 9. Physiology / ecology
- Hypercarnivore; prey small deer (*Dorcatherium*, small moschids), pigs, rodents. Forest-woodland habitats of Middle Miocene Europe. Diet OK.

## 10. References
- https://en.wikipedia.org/wiki/Pseudaelurus ; https://de.wikipedia.org/wiki/Pseudaelurus
- Robles J.M. et al. 2013. New *Pseudaelurus* and *Styriofelis* remains from Abocador de Can Mata. C. R. Palevol 12: 101-113 (https://sciencepress.mnhn.fr/sites/default/files/articles/pdf/comptes-rendus-palevol2013v12f2a05.pdf)
- PBDB https://paleobiodb.org/data1.2/taxa/single.json?name=Pseudaelurus&show=app
Local photos (prefix /private/tmp/claude-502/-Users-yin-orca-projects-NH/61b339f6-bace-4cf9-97c7-1198a15f4529/scratchpad/mammals/b03/): see the final list at the end of this file.

## 11. Data problems vs species.json
- Description "living in Eurasia and North America": true for the old broad genus; *P. quadridentatus* itself is European (North American species are now *Hyperailurictis*).
- Description "short, only slightly enlarged upper canines": this species is the one with the most sabre-tooth-like, laterally flattened, relatively long canines in the genus (Beaumont 1978; Robles et al. 2013) - wording is arguable, not clearly wrong.
- "Lineages of this genus gave rise to both the modern cats and the sabre-toothed cats": acceptable for the broad genus; *P. quadridentatus* sits on the sabre-tooth side.

## Model log
- 2026-12-28 (model-iterate, 2 rounds): kept the shared cat builder (nh_sabretooth); made it
  lither and puma-like: withers 0.74 -> 0.70, girth 0.86 -> 0.78, limbs 0.9 -> 0.8, head 0.82 ->
  0.78, longer thicker tail (~0.6 HB) low with an upturned tip, canines 0.03 -> 0.04; species-
  script larger rounded ears and bigger hazel eyes. mapHip 0.35 -> 0.34; prey tag "Small animals"
  (invalid) removed. Tris 20.4k -> 10.6k. Remaining: the shared big-cat face (pale muzzle, small
  bead eyes, no dark whisker-pad spots) only loosely matches a puma; unverified in-game.

- Reference photos actually used for the 2026-12-28 model (scratchpad /private/tmp/claude-502/-Users-yin-orca-projects-NH/61b339f6-bace-4cf9-97c7-1198a15f4529/scratchpad/mammals/b03): refs_cougar/ (Puma: 04 side, 01 three-quarter, 05 face front, 02 skull) + refs_pseu/01 restoration.
