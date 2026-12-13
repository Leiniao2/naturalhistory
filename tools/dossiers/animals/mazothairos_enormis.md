# Mazothairos enormis (Mazothairos)

## 1. Identity
- *Mazothairos enormis* Kukalova-Peck & Richardson, 1983. Insecta: Palaeodictyoptera (Palaeodictyopteroidea, the beaked "six-winged" Palaeozoic insects).
- A giant beaked insect with four broad wings held out flat, a pair of prothoracic winglets, a sucking beak and long cerci.
- Closest look-alikes: other palaeodictyopterans (*Stenodictya*, *Dunbaria*); no living descendants. Living analogue for the beak: cicadas/hemipterans; for the wings: mayflies/dragonflies (cannot fold).

## 2. Age
- Mazon Creek (Francis Creek Shale), Illinois, Moscovian, Late Carboniferous, ~309-307 Ma (Wikipedia, Mazon Creek). Game: Carboniferous-Carboniferous. OK.

## 3. Size
- Wingspan estimated ~55-56 cm (Wikipedia "Mazothairos"; Palaeodictyoptera article "approximately 55 cm"). Body length not known (holotype is a fragment of thorax, wing bases and beak parts).
- Game sizeCm 55 = wingspan. OK.

## 4. Sexes and life stages
- Unknown. Nymphs of palaeodictyopterans were terrestrial with wing pads. Model: adult.

## 5. Body plan and proportions
Mazothairos itself is fragmentary; proportions inferred from complete palaeodictyopterans:
- Stenodictya lobata (Brongniart reconstruction, top view): thorax width ~0.16 of full span; body (head-abdomen tip) ~1.3x half-span; very large rounded prothoracic winglets; stout abdomen almost as wide as thorax, tapering only at the end.
- Dunbaria fasciipennis (Commons reconstruction, top): body ~0.9x half-span, cerci ~2x abdomen, wings with broad round tips, fore- and hindwing similar.
- Mazothairos1.jpg (Commons speculative restoration, three-quarter): stout segmented body, broad abdomen, round-tipped wings, long cerci.
- Model target (half-span = 1): forewing chord 0.22, hindwing 0.26, body 0.85, thorax width ~0.2, abdomen radius 0.075 tapering 30 %, cerci 0.6.
- Beak: elongated stylets held vertically below the head (Palaeodictyoptera, Wikipedia). Antennae filiform, moderate. Eyes lateral, prominent.
- Wings held straight out, unable to fold (all sources). Prothoracic winglets "possibly" present in Mazothairos (Wikipedia: unverifiable on the holotype; Kukalova-Peck interpreted them).

## 6. Surface
- Sclerotised segmented body (shell detail). Wings: membranous with dense archedictyon venation (geometry ribbons + membrane).

## 7. Colour (inferred)
- Many palaeodictyopterans preserve banded/spotted wing patterns (Dunbaria, Stenodictya). Model: smoky brown membrane with pale crossbands, dark brown body with paler segment bands. Inferred.

## 8. Posture and movement
- Gliding/flapping flier, wings fixed outstretched; probably slow flight among tall plants. mapStyle Soar, wingBeat 3: fine.

## 9. Physiology and ecology
- Piercing-sucking feeding on plant sap, spores or seeds of cone-bearing plants (herbivore). Coal-swamp forests. OK.

## 10. References
- Side view: no true lateral restoration of Mazothairos found; inferred from the three-quarter view and other palaeodictyopterans (beak vertical below head).
- Three-quarter: https://commons.wikimedia.org/wiki/File:Mazothairos1.jpg (speculative restoration, CC BY-SA 4.0).
- Top: https://commons.wikimedia.org/wiki/File:Reconstruction_Dunbaria_fasciipennis.jpg (Dunbaria, related palaeodictyopteran).
- Top: Commons "Stenodictya lobata.png" (classic reconstruction, second independent source; big winglets, stout body).
- Size chart: https://commons.wikimedia.org/wiki/File:Largest_insects_size_comparison.png.
- Text: https://en.wikipedia.org/wiki/Mazothairos ; https://en.wikipedia.org/wiki/Palaeodictyoptera ; Kukalova-Peck & Richardson 1983, Can. J. Zool. 61.
- No front view found: inferred (flat wings, egg-section thorax).

## 11. Data problems
- None. sizeCm 55 (wingspan), ages, habitats, diet and description agree with sources. Winglets are stated as present in the description; sources call them probable but unverifiable (minor, left).

## Model log
- 2026-12-13: round 0 had truncated square wing tips, a pencil-thin body (thorax 0.135 wide vs ~0.3 in refs, body 0.6 vs ~1.0) and winglets hidden. Fixed in the species script: rounded elliptical wing tips (local wing_grid override), body_r 0.04->0.075, body_len 0.6->0.85, abd_taper 0.3 (new opt-in builder param), winglet 0.09->0.15, cerci 0.4->0.6, chords 0.2/0.25->0.22/0.26.
