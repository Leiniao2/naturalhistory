# Band A (Ediacaran, Cambrian, Ordovician) prey-list fixes

Shorthand: SA = small Cambrian arthropods by id (marrella, canadaspis, isoxys, naraoia, waptia, leanchoilia, 2-6 cm); ST = small trilobites by id (agnostus, elrathia).
Why: "Arthropod" is both a group name and a clade tag, so the token "Arthropod" matches every arthropod, radiodonts included. "Marine arthropod" works the same way. Both are replaced by ids or narrow groups. The species id "trilobite" is also equal to the group name "Trilobite", so it matches the whole group and was not used as an id.

## Changed
- opabinia - small soft prey picked from sediment with its proboscis, so worms and tiny arthropods - dropped radiodonts, Pambdelurion, Paradoxides (Arthropod/Marine arthropod -> marrella, canadaspis) - https://en.wikipedia.org/wiki/Opabinia
- physalia_physalis - mostly larval and small fish (70-90%), plus shrimp, small cephalopods, chaetognaths and copepods - dropped Megalodon, Leedsichthys, giant squid, sharks, placoderms, eurypterids, tapeworms, Endoceras and the like (Fish/Cephalopod/Crustacean/Marine arthropod/Worm -> small plankton-sized fish, crustacean and cephalopod groups/ids for each period, Cambrian to Quaternary) - https://en.wikipedia.org/wiki/Portuguese_man_o%27_war ; https://animaldiversity.org/accounts/Physalia_physalis/
- redlichia - R. rex was a predator or scavenger with spiny legs; injuries suggest it ate other trilobites (cannibalism) - dropped Titanokorys, Pambdelurion and other radiodonts/stem arthropods (Marine arthropod -> Trilobite + SA) - https://en.wikipedia.org/wiki/Redlichia_rex (Holmes et al. 2020, Pap. Palaeontol.)
- orthoceras_regulare - orthocerids: small benthic and nektonic invertebrates - dropped Aegirocassis, Pentecopterus and all eurypterids (Marine arthropod -> Trilobite, Aglaspidid, furca_mauritanica) - https://en.wikipedia.org/wiki/Orthoceras
- lituites_lituus - same as Orthoceras: small invertebrates - dropped Aegirocassis and eurypterids - https://en.wikipedia.org/wiki/Lituites
- onychopterella_augusti - small swimming eurypterid, ate small arthropods and worms - dropped Aegirocassis, Pentecopterus and the larger eurypterids (-> Trilobite, Aglaspidid, Chasmataspidid, furca) - https://en.wikipedia.org/wiki/Onychopterella
- plectronoceras_cambrense - 1 cm earliest cephalopod, so only tiny benthic prey - dropped radiodonts, trilobites >1 cm, acorn worms, arrow worms, priapulids, Sabellidites (-> Annelid, agnostus, marrella, meiofauna, radiolarians) - https://en.wikipedia.org/wiki/Plectronoceras
- cothonion_sympomatum - cnidarian polyp eating microzooplankton - dropped all macro-arthropods (-> Radiolarian, Ciliate, agnostus) - https://en.wikipedia.org/wiki/Cothonion
- nailiana_elegans - small anemone-like polyp - dropped radiodonts, Pambdelurion, Paradoxides (-> tiny arthropod ids, plus its brachiopods and worms kept) - https://en.wikipedia.org/wiki/Nailiana
- yunnanoascus_haikouensis - 2 cm medusa eating zooplankton - dropped radiodonts, arrow worm, acorn worm, big arthropods (-> Radiolarian, Ciliate, agnostus, isoxys) - https://en.wikipedia.org/wiki/Yunnanoascus
- sanctacaris_uniformis - catches small arthropods with its raptorial head limbs - dropped Titanokorys, Pambdelurion (-> Trilobite + SA) - https://en.wikipedia.org/wiki/Sanctacaris
- ottoia_prolifica - generalist: gut contents hold hyoliths, brachiopods, small arthropods, polychaetes, wiwaxiids, other Ottoia; also scavenged - dropped Titanokorys, Pambdelurion, Amplectobelua (-> SA + ST; added wiwaxia_corrugata, which is in its gut contents) - https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0052200 (Vannier 2012) ; https://en.wikipedia.org/wiki/Ottoia
- waptia_fieldensis - small predator of soft prey and tiny arthropods - dropped radiodonts, Pambdelurion, Paradoxides - https://en.wikipedia.org/wiki/Waptia
- leanchoilia_superlata - predator or scavenger of small prey - dropped radiodonts, Pambdelurion, Paradoxides - https://en.wikipedia.org/wiki/Leanchoilia
- olenoides_serratus - predator or scavenger of worms and small invertebrates - dropped Titanokorys, Pambdelurion, Amplectobelua (-> SA + ST) - https://en.wikipedia.org/wiki/Olenoides
- lyrarapax_unguispinus - 6 cm radiodont grasping small soft-bodied prey - dropped the large radiodonts, Pambdelurion, Paradoxides - https://en.wikipedia.org/wiki/Lyrarapax
- tokummia_katalepsis - mandibulate predator of small prey - dropped Titanokorys, Pambdelurion (-> SA + ST) - https://en.wikipedia.org/wiki/Tokummia
- capinatator_praetermissus - arrow worm grabbing small swimmers with its spines - dropped Titanokorys, Pambdelurion (-> tiny arthropod ids; kept fish larvae and worms) - https://en.wikipedia.org/wiki/Capinatator
- nectocaris_pteryx - small nektonic predator - dropped radiodonts, Pambdelurion, Paradoxides - https://en.wikipedia.org/wiki/Nectocaris
- isoxys_auritus - 3 cm nektonic predator of tiny prey - dropped radiodonts, Pambdelurion, Paradoxides, Hurdia - https://en.wikipedia.org/wiki/Isoxys
- selkirkia_columbia - tube-dwelling priapulid ambushing small invertebrates - dropped radiodonts, Pambdelurion, Paradoxides (-> SA + ST) - https://en.wikipedia.org/wiki/Selkirkia
- haootia_quadriformis - stalked polyp taking small organisms - dropped Dickinsonia costata, Funisia, Yorgia (Proarticulate/Worm -> small proarticulate ids; Early bilaterian and Parvancorinomorph kept) - https://en.wikipedia.org/wiki/Haootia
- vendoconularia_triradiata - small conulariid-like polyp, micro-carnivore - dropped Dickinsonia, Funisia, Yilingia, Yorgia (-> tiny bilaterian and proarticulate ids) - https://en.wikipedia.org/wiki/Vendoconularia
- stanleycaris_hirpex - small raptorial radiodont - dropped Titanokorys, Pambdelurion, Amplectobelua (-> SA + ST) - https://en.wikipedia.org/wiki/Stanleycaris
- naraoia_compacta - predator or scavenger of small soft prey - dropped radiodonts, Pambdelurion, Paradoxides - https://en.wikipedia.org/wiki/Naraoia
- kylinxia_zhangi - small raptorial stem arthropod - dropped radiodonts, Pambdelurion, Paradoxides - https://en.wikipedia.org/wiki/Kylinxia
- mollisonia_plenovenatrix - 2.5 cm stem chelicerate eating tiny prey - dropped radiodonts, Pambdelurion, Paradoxides, Sidneyia - https://en.wikipedia.org/wiki/Mollisonia
- ctenorhabdotus_capulus - comb jelly eating zooplankton - dropped all macro-arthropods (-> Radiolarian, Ciliate, agnostus, marrella) - https://en.wikipedia.org/wiki/Ctenorhabdotus
- pseudobiceros_hancockanus - polyclad that eats small invertebrates living in sponges, plus tunicates; polyclads also take small molluscs and bivalves - dropped tapeworms, bootlace worm, eurypterids, Arthropleura, king crab, giant snails and earthworms (Arthropod/Marine arthropod/Worm/Gastropod/Sea snail/Annelid -> Bryozoan, Ostracod, small snail/annelid/bivalve ids for each period, spirobranchus for Triassic to Quaternary) - https://en.wikipedia.org/wiki/Pseudobiceros_hancockanus ; https://en.wikipedia.org/wiki/Pseudocerotidae

## Left alone on purpose
- actinophrys_sol - Paramecium is 5x its size, but heliozoans trap and engulf ciliates as large as Paramecium, and several cells fuse to share big prey. Real. https://en.wikipedia.org/wiki/Actinophrys

## Unsure
- Diets for most Cambrian soft-bodied predators are inferred from their anatomy. Only Ottoia (gut contents) and Redlichia (bite marks) have direct evidence, so the tiny-prey id sets are best guesses, kept close to what the old lists meant.
- Physalia and Pseudobiceros reach back to the Cambrian/Ordovician in the game. Their deep-time prey (ammonites, early fish, Palaeozoic snails) are stand-ins chosen by size and habitat.
