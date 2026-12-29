# Archaeotherium mortoni

## 1. Identity
- Archaeotherium mortoni Leidy 1850; Artiodactyla, Entelodontidae ("hell pigs"). A pig-like
  omnivore with a huge head. Look-alikes: wild boar / warthog (body), Daeodon (bigger relative).

## 2. Age
- Late Eocene to early Oligocene, 35-28 Ma, North America (White River Group) (Wikipedia).
  Game Paleogene: OK.

## 3. Size
- A. mortoni ~150 kg, skull ~47 cm (Wikipedia); body ~2 m long incl. head; shoulder ~1 m in the
  mounts (Royal Tyrrell, Field Museum style mounts). Game sizeCm 200: OK. The description's
  "about 1.2 m at the shoulder" is at the top end for A. mortoni (uncertain, kept; see 11).

## 4. Sexes and life stages
- Jugal flanges and chin tubercles vary, possibly sexual dimorphism. Model: adult male with
  flanges and tubercles.

## 5. Body plan and proportions (Royal Tyrrell skeleton, A. mortoni mounts; Horsfall and
  Harder restorations)
- Head ~0.23-0.25 of total length; long, narrow wedge snout; large canines; jugal flanges hang
  below the eyes; chin knobs under the mandible.
- Shoulder hump from long thoracic spines, back sloping to a lower rump; deep chest.
- Legs fairly long and slender (cursorial), two main toes, digitigrade/unguligrade;
  belly clearance ~0.4 of height. Short thin tail with a tuft. Short thick neck, head low.
- **Face landmarks:** skulls (refs/03, refs_common/04) + Harder/Horsfall restorations, boar/warthog as analogue: long snout with straight profile, jugal flanges under the eyes, chin tubercles, upper canine tips showing below the lip, pig-like nose disc, small eyes high, upright pointed ears (~0.28). Photos: refs_common/01, lf/pig/01.

## 6. Surface
- Coarse bristly hair (inferred, normal map).

## 7. Colour
- Unknown; dark brown with darker back and legs (kept).

## 8. Posture and movement
- Walks/trots; head low when rooting. Fixed: mapHip 0.4 -> 0.45, mapLegFront 0.44,
  mapLegRear 0.85 (measured from new FBX, snout = 0).

## 9. Physiology and ecology
- Omnivore: roots, carrion, cached small-camel (Poebrotherium) carcasses; face-biting fights.
  Diet Omnivore: OK.

## 10. References
- Side: Horsfall restoration (commons File:Archaeotherium.jpg); Harder restoration
  (File:Entelodon_Sp_Illustration.jpg, front-quarter).
- Skeleton lateral: File:Archaeotherium_sp_TMP_2019.003.0004_Royal_Tyrrell_Museum;
  File:Archaeotherium_mortoni.jpg (mount, three-quarter); File:Archaeotherium_mortoni_01.jpg.
- Skull: File:Archaeotherium_skull.jpg; Entelodont_skull.jpg.
- Top: no top view found (width inferred from the mounts and pigs).
- Text: https://en.wikipedia.org/wiki/Archaeotherium

## 11. Data problems
- Map fields fixed. Description "about 1.2 m at the shoulder": high for A. mortoni (150 kg);
  sources do not give a species value - left for the user.

## Model notes (2026-12-13)
- r0: narrow body (width 0.16), stick legs, cheek flanges sticking out sideways like ears,
  blunt hippo head. Final: width 0.24, thicker columnar-ish legs (nh_pal_pillar thick 0.85),
  taller (shoulder 0.98), flanges hanging down, narrower longer snout, upper+lower canines.

## Model log
- 2026-12-14 face rework: set eyes + brow, canine flews and upper lip, pig nose disc with slit nostrils, upper canine re-rooted so it no longer pokes through the snout top and its tip shows (0.3), muzzle hump flattened (sculpt), cupped pointed ears 0.28; score 1 -> 2

## Re-audit 2026-12-28 (model-iterate, 7 rounds)
- References re-fetched (Wikipedia media list): Horsfall restoration (side), 1894 Am. J. Sci. skeleton plate
  (lateral), A. mortoni skull (lateral), skull fragments plate, Royal Tyrrell TMP 2019.003.0004 mount (lateral, running).
  Measured on the 1894 skeleton: snout-rump / withers height ~2.0; shoulder-to-hip ~1.0 x withers height;
  skull ~0.47 x withers height (~0.24 of body length); ribcage floor ~0.5 of withers height (long cursorial legs).
- Before: trunk too deep (belly clearance 0.37 vs ~0.5), trunk too short (0.8 vs ~1.0 x shoulder), head ~0.65 x height
  (blunt hippo-like bulb snout), flanges small, fore legs plain posts.
- After: trunk 0.95 long / depth 0.23 (clearance 0.46), head_len 0.44 -> 0.38 as a straight-topped wedge
  ("carnivore" muzzle, laterally narrow, deep canine region), bigger hanging jugal flanges under the eyes,
  low chin knobs, deep lower jaw and masseter, larger upper canine; elbow / forearm muscle and carpal knobs.
- Map fields: mapLegFront 0.44 -> 0.37 (measured on the new FBX), mapLegRear 0.85, mapHip 0.45 unchanged.
- No top view found; width inferred from mounts and wild boar. Coat colour unknown (kept dark brown).
- Still differs: smooth (no bristle geometry), body still somewhat tube-like from above.
