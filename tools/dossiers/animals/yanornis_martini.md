# Yanornis martini

## 1. Identity
- Yanornis martini Zhou & Zhang 2001; Ornithuromorpha (stem-bird lineage to modern birds),
  Songlingornithidae. Look-alike: a toothed tern/gull-like fish-eating bird.

## 2. Age
- Jiufotang Fm, Liaoning; Aptian ~120 Ma. Game Cretaceous: OK.

## 3. Size
- "The size of a chicken" (Wikipedia); no published length or wingspan found.
  Game sizeCm 35: kept. Soaring model shows wings spread; wingspan unsourced (open question;
  model span:length 2.04 -> ~70 cm if length 35).

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions
- Long skull, ~10 teeth upper / ~20 lower (Wikipedia); well-developed furcula and modern wing;
  short pygostyle with a fan of rectrices; fairly long neck.
- Model: span:length 2.20 -> 2.04, pointed wing, 8-feather tail fan.

## 6. Surface
- Feathers: ragged secondary fan along the arm + 10 separate primaries packed into a pointed tip.

## 7. Colour
- Unknown: grey-brown back, dark primary tips, white below, dark head (kept).

## 8. Posture and movement
- Active flapping flier over lakes. mapStyle Soar, wingBeat 3.0, mapAttack Dive: OK.

## 9. Physiology and ecology
- Fish in stomach and crop in several specimens: primarily piscivorous (Zheng, O'Connor et al.
  2014, PLoS ONE, PMC3986254). The "gastroliths" of one specimen reinterpreted as impacted
  sand; seasonal diet switching rejected.

## 10. References
- https://en.wikipedia.org/wiki/Yanornis ; https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3986254/
- Commons: Yanornis restoration (side), fossil slabs (dorsal/ventral skeleton); tern photos as
  flight top/front proxy. No flight top view of Yanornis itself.

## 11. Data problems
- Description "others hold many small stones swallowed to grind plant food, which suggests it
  changed its diet with the seasons" -> fixed to the 2014 reinterpretation (+9 translations,
  tools/newspecies/birds/mesozoic*.json). diet "Omnivore" might better be "Carnivore"
  (piscivore) - not changed, listed for the user.

## Model log
- 2026-12-13: slab membrane wing -> ragged secondary fan + 10 separate primaries in a pointed
  tip. 12048 -> 10272 tris. good.

- 2026-12-13 (user decisions): diet Omnivore -> Carnivore (stomach/crop fish; gastroliths reinterpreted as swallowed sand, Zheng/O'Connor et al. 2014); prey [Insect, Crustacean] -> [Bony fish, Crustacean, Insect] (prey_tool check: 0 problems). sizeCm 35 -> 70 = ESTIMATED wingspan (spread-wing rule): no published span; chicken-sized body ~35 cm x the skeletal span:length ratio ~2.0 (long modern wing, humerus+ulna+manus vs body) = ~70 cm.
