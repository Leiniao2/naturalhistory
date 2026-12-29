# Acrophoca longirostris (swan-necked seal)

## 1. Identity
- Acrophoca longirostris de Muizon, 1981. Pinniped, Phocidae, Monachinae: a basal monk seal, close to
  Piscophoca (formerly placed near the lobodontines / leopard seal). Common name "swan-necked seal".
- A slender, long-necked, long-snouted earless seal of nearshore waters.
- Closest living look-alikes: monk seals (Monachus, Neomonachus) and the leopard seal (Hydrurga) for the head.

## 2. Age
- Late Miocene, ~7.2-5.3 Ma; Pisco Formation (Peru) and Bahia Inglesa Formation (Chile) (Wikipedia; PBDB).
- Game: Neogene-Neogene. OK.

## 3. Size
- About 1.5 m total length (Wikipedia; Naish 2006 "Swan-necked seals"; Shuker 2015 "about 5 ft").
- Game sizeCm was 180 -> fixed to 150.

## 4. Sexes and life stages
- Unknown dimorphism (monk seals: females slightly larger). Modelled as a generic adult.

## 5. Body plan and proportions (measured on the NMNH mount, lateral photo "Acrophoca longirostris (white
background)" and Ryan Somma's photo, checked on the Commons life restoration "Acrophoca.png")
- Skull ~16-17% of total length (mount: 210 / 1250 px); long, low skull with a narrow pointed rostrum,
  rostrum width ~1/4 skull length, rounded braincase, zygomatic width ~0.5 skull length (skull photo, dorsolateral).
- Neck: cervical column 329 mm vs 218-249 mm in living monachines; ~21% of the vertebral column vs 17-19%
  (Muizon 1981 via Naish). In flesh the neck is thick and blends into head and shoulders (restoration).
- Trunk slim spindle, deepest at mid-trunk; depth/length ~0.20 (mount) to 0.24 (restoration, plumper).
  Model: depth/length 0.18 excluding flippers, total height/length 0.29 with the raised head.
- Head carried raised on the neck (~25-30 deg) in both mounts and the restoration.
- Fore-limbs: phocid, short; free flipper ~12-14% of length, a clawed paddle with 5 digits (digit I longest),
  held down and back. Hind flippers: large fans ~14-18% of length, outer digits (I, V) longest (bilobed edge),
  trailing behind a stub tail. Pelvis everted; swimming mainly by the hind flippers (Wikipedia).
- Eyes large, ~60% back along the skull. No external ears.

## 6. Surface
- Short fur, smooth skin: normal map "skin". Claws on the fore-flipper digits as geometry.

## 7. Colour (inferred)
- Grey back, pale cream belly and throat, faint dark spots (restoration "Acrophoca.png"; monk/leopard seals).

## 8. Posture and movement
- Swims with lateral sweeps of the hind flippers (phocid); mapStyle Swim, mapSwim Tail: OK. colonySize 2 OK.

## 9. Physiology and ecology
- Fish and cephalopods, nearshore; long neck for sideways snapping (description OK).

## 10. References (viewpoints)
- side, life restoration: commons File:Acrophoca.png
- side, skeleton (NMNH mount): commons File:Acrophoca longirostris (white background).jpg; File:Acrophoca longirostris.jpg
- front three-quarter, skeleton: commons File:Acrophoca NMNH.jpg; File:Acrophoca skeleton at the National Museum of Natural History in Washington, D.C.jpg
- skull, dorsolateral (top proportions of the head): commons File:Acrophoca longirostris skull.jpg
- in-matrix specimen, oblique (Lima museum): commons File:Acrophoca.jpg
- top view of the whole animal: no top view found (searched Wikimedia Commons and web sources incl. Naish,
  Shuker); inferred from the skull dorsal view, the front-quarter mount (round rib cage) and monk seal body plan.
- Text: https://en.wikipedia.org/wiki/Acrophoca ; http://darrennaish.blogspot.com/2006/02/swan-necked-seals.html ;
  https://karlshuker.blogspot.com/2015/07/the-long-necked-seal-in-cryptozoology_29.html

## 11. Data problems
- sizeCm 180 -> 150 (fixed; ~1.5 m total length).
- Description: fine (Peru coast; also found in Chile but not wrong).

## Model notes (2026-12-13)
- Rebuilt: lofted egg-section body (allodesmus approach), neck lifted 0.065 and rostrum stretched 0.04 by
  head_pose(); short clawed phocid fore-flippers replace the long otariid wings; hind flippers are aerofoil
  fans with 5 digit lobes, outer ones longest. LOD0 10.8k tris.

## Face (2026-12-14)
- References: front face Mediterranean monk seal (commons File:Monachus_monachus_DSC_0274.jpg), side face Hawaiian
  monk seal (File:Neomonachus_schauinslandi_on_Oahu_-_2017.jpg), three-quarter (File:Monachus_schauinslandi.jpg),
  leopard seal head (File:Seal_Taronga_Zoo.jpg); long narrow rostrum kept from the Acrophoca skull/restoration.
- Old face scored 0: small bead eyes under cap-like lids on the head top, a tube snout ending in a black ball nose,
  no whisker pads, brow or cheeks.
- Rework: denser head loft (6 rows per station, 48 sides) with gaussian face relief (swollen whisker pads,
  shallow orbit, soft brow, stop, rounded forehead, cheeks, chin, gape groove); head spared by decimation.
  Large dark eyes (r 0.0175, ~7% of skull length) in a dark periocular ring, looking out and forward; blunt nose
  pad with a V of comma nostrils on its top front; pale pads with 3x5 whiskers and black root pores; two
  eyebrow whiskers; ear hole only (no pinna). LOD0 10.8k -> 16.1k tris.

## Re-audit 2026-12-28 (b20, 2 rounds)
- Refs: Wikipedia media list (Acrophoca.jpg life restoration, side, spotted grey; Acrophoca_NMNH mount; slab
  specimen) + iNaturalist Hydrurga leptonyx (obs photos: underwater three-quarter, beach side/face) for the face.
- Model already matched the mount; trunk made ~8 % deeper at the chest/mid-trunk (half-heights 0.144/0.146 ->
  0.155/0.163) toward the plumper restoration (depth/length 0.20 mount vs 0.24 restoration; now ~0.22), fore-flipper
  tip set further back and down (longer free paddle), dark spots made visible (threshold 0.42 -> 0.30, colour darker)
  as in the restoration and the leopard seal. 16100 tris unchanged. Face (long narrow rostrum, big eye, whisker pads,
  no pinna) matches restoration/leopard-seal head. Unverified in-game.
