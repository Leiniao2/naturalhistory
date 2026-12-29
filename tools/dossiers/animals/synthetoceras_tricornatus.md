# Synthetoceras tricornatus (dossier)

## 1. Identity
Synthetoceras tricornatus, "slingshot deer". Artiodactyla, Protoceratidae (Synthetoceratinae), sister group of camels
(Tylopoda). Deer-sized ruminant-like browser/grazer, the last and largest protoceratid. Closest living look-alike:
a pronghorn / white-tailed deer body with giraffe-like skin-covered bony horns.

## 2. Age
PBDB: Synthetoceras 12.5-4.7 Ma (Serravallian-Zanclean; mostly Clarendonian-Hemphillian, Late Miocene).
Game: Neogene-Neogene. OK.

## 3. Size
Head+body ~2 m (Wikipedia), sizeCm 200 OK. Withers 87-90 cm (Anton skeletal, AMNH "Extreme Mammals").
Mass 150-200 kg (Wikipedia; Anton ~200 kg for males). Skull (cranium TL) 46.5 cm (Anton's measurement table).

## 4. Sexes
Males: paired curved postorbital horns plus a long rostral horn forking into a transverse Y. Females: only short
paired horns over the orbits, no rostral horn (UF 16154 female skull, FLMNH). Modelled: adult male.

## 5. Body plan (Anton skeletal, red outline; Bogdanov restoration)
- nose-to-rump length : withers ~1.8; trunk (chest to buttock) ~1.25 x withers.
- belly clearance ~0.5 of withers (deep barrel); robust bones, slender cannons.
- skull ~0.52 withers, long, low, narrow snout; neck moderate (~0.45 withers), held ~45-50 deg; head pitched down ~40 deg.
- rostral horn: from the nasals just behind the nostrils (~80% along the skull), stem plus fork arms about as long as
  the skull (AMNH skull); arms ~30-40% of total, diverging transversely (V from the front; dorsal skull photo).
- postorbital horns: from behind the orbits, swept outward then curving up/in as crescents, ~0.5-0.6 skull length
  (AMNH, dorsal skull); Anton gives them knobbed/branched tips.
- unguligrade, two main digits (paraxonic), short tail (~to mid-thigh). Ears moderately large, pointed.

## 6-7. Surface and colour (inferred)
Short sleek coat (normal map only). Anton: tan-brown upper body, cream belly/throat/inner legs, pale lower legs,
dark face mask. Horns skin-covered bone (ossicone-like), darker brown-grey. All colour inferred.

## 8. Posture and movement
Walk/trot/gallop like a deer; herds (colonySize 3 OK). mapStyle Ground, mapLegs 2 (pairs), OK.

## 9. Ecology
Herbivore of open woodland/grassland, Nebraska, Texas, Florida (Love Bone Bed). Hypsodont-ish mixed feeder.

## 10. References
- Anton skeletal + life sketches (side, best proportions): https://chasingsabretooths.wordpress.com/2017/02/01/weird-and-wonderful-reconstructing-synthetoceras/ (side; skeleton lateral)
- Anton colour restoration (three-quarter front): same page, synthetoceras-color.jpg
- Commons "Synthetoceras AMNH.jpg" (skull, front three-quarter, male)
- Commons "Synthetoceras tricoronatus.jpg" (skull, lateral)
- Commons "Protoceratidae - Synthetoceras.jpg" (skull from above: top view of horns)
- Commons "Synthetoceras tricornatus FLMNH.jpg" (female skull, lateral)
- Commons "Synthetoceras BW.jpg" (Bogdanov, front three-quarter life restoration)
- Commons "Synthetoceras tricornatus.png" (paleoalberca head restoration, three-quarter)
- No full-body top view found (Commons + web search); body width inferred from deer/pronghorn.
- PBDB: https://paleobiodb.org/data1.2/taxa/single.json?name=Synthetoceras&show=app

## 11. Data problems
- mapHip 0.53 -> 0.38 (rebuilt model: belly 0.49 / height 1.36 incl. horns; hip socket ~0.44). Fixed.
- sizeCm 200, ages, description OK. Female (hornless snout) not modelled.

## Face
Face rework (2026-12-14), against Bogdanov's front three-quarter restoration (Commons "Synthetoceras BW"), the
paleoalberca head restoration (side), Anton's colour restoration, the lateral AMNH skull, and pronghorn face photos
(Commons "Pronghorn at Seedskadee NWR 48138928153" head-on; NIE 1905 pronghorn head, side) for the soft parts. The old
head was the builder's tube snout with a bead eye under a flat lid bar, no brow, cheeks, lips or nose, and small spike
ears (face score 0-1). Now a custom lofted head (head length 0.50 m, 28-sided rings): long, low, nearly straight dorsal
profile; depth 0.49 HL at the jaw angle tapering to 0.26 HL at the nostrils; widest (0.33 HL) across bulging orbits at
0.30 HL under a bony supraorbital rim; masseter cheeks; narrow muzzle (0.16 HL) with a nasal swelling at the rostral-horn
root, nostril wings, lip lobes, chin, gape line and lip cleft; long pointed ears (0.17 m) set behind the postorbital
horns; eyes r 1.7 cm. Colour (inferred, Anton/paleoalberca/pronghorn): dark brown band from forehead down the nose to a
black nose pad, pale masseter patch, cheeks and throat, white lips and chin, pale eye ring. Body, horns and proportions
unchanged. Tris 14.06k -> 14.26k.

## Round 2026-12-28 (batch re-audit, 3 rounds)
Refs: Commons "Synthetoceras BW.jpg" (Bogdanov, front 3/4), "Synthetoceras AMNH.jpg" (male skull, 3/4),
"Synthetoceras tricornatus.png" (paleoalberca head, side), "Synthetoceras tricornatus FLMNH.jpg" (female skull
UF 16154, side); Anton skeletal (side) from the earlier rounds.
- Legs were the builder's lumpy posts: replaced (in this script, monkeypatched at run time) by lean legs with
  arm/thigh masses inside the body line, tapering forearm/gaskin, flat knee and pointed hock at ~0.4 leg height,
  slender cannons (r 0.023 vs forearm 0.050), fetlock, pastern and two-toed hoof.
- Rostral fork: arms 0.19 -> 0.21 long and spread ~45 deg each side (was a narrow V of near-parallel tips);
  stem leans a little more forward (dir y -0.12 -> -0.22).
- Postorbital horns 0.24 -> 0.34 long, r 0.027 -> 0.031, more inward curl: tall crescents as on the AMNH skull.
- Female added (was missing although the female skull is known): --female builds SynthetocerasTricornatusFemale
  with no rostral horn and short postorbital knobs; species.json femaleModel set.
Left: barrel still slightly box-like from the side; ears small (builder-free custom head; Paleoalberca's are larger).
