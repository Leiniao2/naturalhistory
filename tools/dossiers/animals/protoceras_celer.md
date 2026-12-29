# Protoceras celer

## 1. Identity
- Protoceras celer Marsh 1891; Protoceratidae, Artiodactyla (tylopod-allied, distant camel
  relatives). Deer-sized browser with skin-covered bony head knobs. Look-alikes: a small deer
  or chevrotain with okapi-like ossicones; Syndyoceras/Synthetoceras (later relatives).

## 2. Age
- P. celer: early Oligocene (Orellan-Whitneyan, ~33-30 Ma, Brule Fm., S. Dakota); genus to early
  Miocene (Wikipedia: ~17 Myr span). Game Paleogene-Paleogene: OK for the species.

## 3. Size
- ~1 m long (Wikipedia). Shoulder ~0.5-0.6 m (inferred from the AMNH mount: shoulder ~0.64 of
  snout-rump length). Game sizeCm 100: OK.

## 4. Sexes and life stages
- Males: three pairs of knobs - tall, flat, flaring maxillary plates on the snout before the
  eyes, small supraorbital knobs, upright parietal knobs at the back of the skull - and
  tusk-like upper canines. Females: only the small rear pair (Wikipedia; Knight female).
  Model: adult male. Note: Wikipedia text calls the rear pair "longer", but the male skull photo
  (File:Protoceras_celer.jpg) shows the snout plates as the tallest and broadest; followed the
  skull, as the game description already does.

## 5. Body plan and proportions (AMNH mount photo; Knight restorations; male skull)
- Snout-rump : shoulder ~1 : 0.64; back nearly level, rump slightly higher.
- Legs slender, cursorial, unguligrade; four toes front (two functional + side toes), two
  hooves behind (Wikipedia: four functional toes in front).
- Neck medium, carried ~35-45 deg; head long, low, narrow snout; eye mid-side, behind the
  snout plates.
- Short tail.
- Face landmarks (Protoceras skull, Knight restoration; muntjac / roe deer as the living face analogue): large dark eyes high on a long narrow face, small dark rhinarium with side nostrils, short gape far forward, large pointed ears; bony knobs and snout flanges (kept as modelled).

## 6. Surface
- Short hair (normal map); knobs skin-covered like giraffe ossicones (geometry).

## 7. Colour
- Unknown. Knight: tawny-brown back, pale/white belly and rump. Knobs coat-coloured with worn
  paler tips (inferred).

## 8. Posture and movement
- Walk/trot, deer-like; small groups. Game Ground, mapLegs 2, colonySize 3: OK.
  mapHip 0.43 -> 0.48 (hip joint measured on the new FBX: rear belly 0.40, rump 0.75 of height,
  joint ~0.48-0.52; front ~0.45).

## 9. Physiology and ecology
- Browser in woodland/open forest. Game Herbivore: OK.

## 10. References
- File:Protoceras_skeleton.jpg - AMNH mount, side (best side reference; skeleton).
- File:Knight_Protoceras.jpg - Charles R. Knight, female and male, three-quarter/front.
- File:Dinictis_and_Protoceras.jpg - Knight, running, side.
- File:Protoceras_celer.jpg - male skull, three-quarter (horn shapes).
- No top view found; no second skeletal angle found. Commons searches rate-limited (429).

## 11. Data problems
- mapHip 0.43 -> 0.48 (measured). Description OK.

## Model log
- 2026-12-14 face rework (nh_pal_quad opt-in face fields + species shaping): set eyes (0.085) with lids/brow, nose pad + side nostrils, short lip line with upper-lip roll, cupped pointed ears. Face 1 -> 2. Tris 12.5k -> 15.1k.
- 2026-12-28 model-iterate (batch 28), 4 rounds. Refs (Wikipedia media): AMNH mount (side), male skull
  (three-quarter), Knight 1898 pair (three-quarter, female + male), Knight Dinictis chase (side, running).
  Fix: the maxillary plates were fat pale paddles at the snout tip (radius 0.2, 0.3 flat, fused); they are now
  thin crisp blades (built in the script's plates(): 0.46 head units tall, thickness 0.022, flaring to a rounded
  top) rising mid-snout in front of the eyes, splayed ~18 deg, coat-coloured with paler tips (skin-covered, as
  Knight paints them). Brow knobs moved down onto the skull (were floating above it). Detail skin -> fur.
  Tris 15050 -> 16258. Female (hornless) form not modelled: listed for later (femaleModel).
