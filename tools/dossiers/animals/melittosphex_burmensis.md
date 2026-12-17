# Melittosphex burmensis

## 1. Identity
Melittosphex burmensis Poinar & Danforth 2006; first placed in Apoidea (Melittosphecidae, "oldest
bee"), now incertae sedis within Aculeata (Wikipedia, after later re-study). Game group "Early bee".
Living look-alike: small crabronid/ampulicid wasps.

## 2. Age
Burmese amber ~99-100 Ma (Cenomanian). Game Cretaceous-Cretaceous: OK.

## 3. Size
~3 mm long, about 1/5 of a honeybee (Wikipedia; Poinar & Danforth 2006). sizeCm 0.3: OK (at-rest
body length; flier modelled with wings raised but it is a wasp/bee -> body length rule).

## 4. Sexes
Single specimen; sex not stated. Modelled generic adult.

## 5. Body plan
Aculeate: transverse head with large oval eyes, elbowed antennae (scape + filiform flagellum),
oval hairy mesosoma, short petiole, ovoid metasoma; two pairs of clear wings (few cells, pterostigma);
slender wasp-like hind legs with branched hairs; legs coxa-femur-tibia-5 tarsomeres, paired claws.
Model r2: forewing 0.62 x body 1.0; legs fully jointed (were 2-segment sticks); eyes flush ovals.

## 6. Surface
Branched (plumose) hairs: colour/normal map; mesosoma faint fuzz (old lumpy fuzz reduced 0.006->0.0018).

## 7. Colour
Amber specimen dark reddish-brown (photo). Old honeybee-like broad tan bands removed; narrow paler
tergite margins (inferred, common in aculeates).

## 8. Movement
Swarm flier (wingBeat 14): OK.

## 10. References
- refs/01_Melittosphex_burmensis.jpg (Commons, CC BY-SA 3.0): holotype in amber, lateral-ish. Only image;
  reused in all four photo columns of the before/after sheet. No front/top view found.
- https://en.wikipedia.org/wiki/Melittosphex (3 mm, branched hairs, wasp hind legs, Aculeata incertae sedis)

## 11. Data problems
- **group "Early bee" is no longer exact**: the taxon is now Aculeata incertae sedis (not a bee).
  Not changed: re-grouping touches bioworks.json (bee nest groups), BioworkNests.cs (C#), trait_rules,
  phylogeny.py/rules.py and 9 localisations - reported to the user.

- 2026-12-14 (user decision): group "Early bee" -> new group "Aculeate wasp" (Hymenoptera/Aculeata; Wikipedia: Aculeata incertae sedis, no longer a bee). Wired in species.json, trait_rules.json (tags as Early bee, no bee-specific tags), rules.py, phylogeny.py (HOLO/Hymenoptera/Aculeata), 9 translations (new group key), balance-sim data.js, newspecies lists; removed from the beehive bioworks groups (no wasp nest type exists, so it builds none). Description: "...now thought to be a stinging wasp of uncertain family rather than a true bee" (+9 translations). Prey lists never named "Early bee".
