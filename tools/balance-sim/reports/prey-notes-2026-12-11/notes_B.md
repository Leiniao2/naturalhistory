# Band B (Silurian, Devonian, Carboniferous) - prey list fixes

Check: `python3 tools/foodweb/prey_tool.py check-file prey/out_B.json` -> 0 problem(s). 85 hunters changed.
General rules applied: "Arthropod" (phylum tag) removed everywhere; "Marine arthropod" removed from all small hunters (it swept giant eurypterids); "Myriapod" -> latzelia_primordialis (or other small myriapod ids) in the Carboniferous (it swept Arthropleura); "Insect" -> small insect groups where it swept griffinflies, palaeodictyopterans, Bojophlebia; "Bony fish" -> elonichthys_peltigerus / rhabdoderma_elegans ids in the Carboniferous (the tag swept 7 m Rhizodus); "Placoderm" -> bothriolepis_canadensis or other small placoderm ids (it swept 6 m filter-feeding Titanichthys and Dunkleosteus); "Cartilaginous" dropped for small Devonian fish (it swept Cladoselache and Antarctilamna); "Crustacean" -> "Ostracod" for 0.5-4 cm Silurian hunters (it swept the 20 cm phyllocarid Ceratiocaris); "Chelicerate" dropped for tiny land arachnids (it swept eurypterids and big scorpions).

## Roachoids (key case)
- archimylacris_acadica, archimylacris_eggintoni, progonoblattina_clarkii, sysciophlebia_praepilata, anthracoblattina_ensifera - not predators: generalist saprophagous litter-dwellers. The 3D reconstruction of A. eggintoni showed cockroach-like mandibles, so it ate decaying leaves and dead insect matter. Dropped Insect and Myriapod (Meganeura, Mazothairos, Bojophlebia, Arthropleura and others). Because they are Omnivores the game needs some prey, so they keep only tiny soft prey or carrion: Early holometabolan (larva), Silverfish - https://en.wikipedia.org/wiki/Roachoid , https://en.wikipedia.org/wiki/Archimylacris , https://pmc.ncbi.nlm.nih.gov/articles/PMC2936155 , https://www.imperial.ac.uk/news/87901/creepy-crawly-cockroach-ancestor-revealed-3d/

## Silurian
- eosteus_chongqingensis, fanjingshania_renovata, xiushanosteus_mirabilis (3 cm fish) - tiny invertebrates - dropped Crustacean (Ceratiocaris 20 cm) -> Ostracod - https://en.wikipedia.org/wiki/Xiushanosteus
- proscorpius_osborni - small arthropods and worms - Crustacean -> Ostracod - https://en.wikipedia.org/wiki/Proscorpius
- offacolus_kingi (5 mm) - tiny benthic invertebrates - dropped Crustacean, Annelid, Worm (Ceratiocaris, Pseudobiceros, Kenostrychus) -> Ostracod, Macrostomid flatworm - https://en.wikipedia.org/wiki/Offacolus
- bunodes_lunula - small benthic invertebrates - Crustacean -> Ostracod - https://en.wikipedia.org/wiki/Bunodes
- deiphon_forbesi - small prey or plankton - Crustacean -> Ostracod - https://en.wikipedia.org/wiki/Deiphon
- guiyu_oneiros - small benthic invertebrates and fish - dropped Marine arthropod (Acutiramus 2 m) - https://en.wikipedia.org/wiki/Guiyu_oneiros
- psarolepis_romeri - small fish and invertebrates - dropped Cartilaginous (Cladoselache 1.5 m) - https://en.wikipedia.org/wiki/Psarolepis
- eurypterus_remipes - small soft prey: worms, small arthropods - dropped Marine arthropod (Acutiramus, Pterygotus, Slimonia) - https://en.wikipedia.org/wiki/Eurypterus
- parioscorpio_venator (2.5 cm) - small arthropods and worms - dropped Marine arthropod, Crustacean, Trilobite (eurypterids, Ceratiocaris, 18 cm trilobites) -> Ostracod, deiphon_forbesi, encrinurus_punctatus - https://en.wikipedia.org/wiki/Parioscorpio
- dawsonoceras_annulatum, phragmoceras_ventricosum - small benthic animals; Phragmoceras had a slit aperture - dropped Arthropod, Marine arthropod (eurypterids, Brontoscorpio) - https://en.wikipedia.org/wiki/Dawsonoceras , https://en.wikipedia.org/wiki/Phragmoceras
- palaeotarbus_jerami - tiny land arthropods - dropped Chelicerate and Trigonotarbid (eurypterids, scorpions). Kept Myriapod: 2 cm Kampecaris and Pneumodesmus are still 5x, but they are the only land prey alive in the Silurian - https://en.wikipedia.org/wiki/Palaeotarbus

## Devonian
- tungsenia_paradoxa - small fish - dropped Cartilaginous (Cladoselache, Antarctilamna) - https://en.wikipedia.org/wiki/Tungsenia
- eusthenopteron_foordi, panderichthys_rhombolepis, holoptychius_nobilissimus, ventastega_curonica, tulerpeton_curtum - fish predators - Placoderm -> bothriolepis_canadensis (+coccosteus for Holoptychius), Bony fish / Lobe-finned -> cheirolepis_trailli (dropped Titanichthys 6 m and the 2-3 m lobe-fins) - https://en.wikipedia.org/wiki/Eusthenopteron , https://en.wikipedia.org/wiki/Holoptychius
- antarctilamna_prisca - fish - Placoderm -> groenlandaspis_antarcticus, bothriolepis_canadensis (Antarctic fauna); dropped Bony fish/Lobe-finned/Cartilaginous - https://en.wikipedia.org/wiki/Antarctilamna
- onychodus_jandemarrai - Gogo reef fish - Placoderm/Bony fish -> materpiscis, mcnamaraspis, mimipiscis, gogonasus ids - https://en.wikipedia.org/wiki/Onychodus
- cheirolepis_trailli - fish up to ~2/3 own length - dropped Bony fish (Hyneria, Tiktaalik) and Cartilaginous - https://en.wikipedia.org/wiki/Cheirolepis
- coccosteus_cuspidatus - fish - dropped Placoderm (Titanichthys, Dunkleosteus) -> bothriolepis_canadensis; dropped Bony fish (Hyneria, Tiktaalik) - https://en.wikipedia.org/wiki/Coccosteus
- acanthostega_gunnari - small fish and arthropods - dropped Bony fish / Lobe-finned fish (Hyneria) -> cheirolepis_trailli - https://en.wikipedia.org/wiki/Acanthostega
- mcnamaraspis_kaprios, gogonasus_andrewsae, mimipiscis_toombsi, miguashaia_bureaui - small fish and invertebrates - dropped Bony fish (Hyneria, Tiktaalik, Sauripterus...), Cartilaginous, Arthropod and Marine arthropod (Jaekelopterus) -> Gogo fish ids - https://en.wikipedia.org/wiki/Mcnamaraspis , https://en.wikipedia.org/wiki/Mimipiscis
- materpiscis_attenboroughi, gemuendina_stuertzi, griphognathus_whitei - durophagous benthic feeders - dropped Marine arthropod, Arthropod and Echinoderm (Jaekelopterus, Pterygotus, Stylonurus, Scyphocrinites 2 m) -> Brittle star, mimetaster id - https://en.wikipedia.org/wiki/Materpiscis , https://en.wikipedia.org/wiki/Gemuendina , https://en.wikipedia.org/wiki/Griphognathus
- helianthaster_rhenanus - slow benthic invertebrates - dropped Marine arthropod; Crinoid -> cupressocrinites_crassus - https://en.wikipedia.org/wiki/Helianthaster
- palaeoisopus_problematicus - sucks fluids from sessile animals - Crinoid/Echinoderm -> cupressocrinites_crassus (dropped Scyphocrinites 2 m) - https://en.wikipedia.org/wiki/Palaeoisopus
- phacops_latifrons, walliserops_trifurcatus - small soft benthic prey - dropped Arthropod, Marine arthropod (eurypterids, Terataspis, Palaeoisopus) - https://en.wikipedia.org/wiki/Phacops
- waeringoscorpio_hefteri, schinderhannes_bartelsi - small arthropods - dropped Arthropod, Marine arthropod and Trilobite (Terataspis 60 cm) -> small trilobite and mimetaster ids - https://en.wikipedia.org/wiki/Waeringoscorpio , https://en.wikipedia.org/wiki/Schinderhannes
- palmatolepis_gigas (conodont, key case) - zooplanktivore to primary consumer per Ca isotopes - dropped Arthropod, Marine arthropod, Crustacean (Jaekelopterus, Pterygotus, Stylonurus, Terataspis); kept Foraminifer only - https://hal.archives-ouvertes.fr/hal-02112869 , https://www.geochemicalperspectivesletters.org/article1912/
- palaeopalaemon_newberryi, weinbergina_opitzi, groenlandaspis_antarcticus - small benthic prey - dropped Arthropod, Marine arthropod - https://en.wikipedia.org/wiki/Palaeopalaemon , https://en.wikipedia.org/wiki/Weinbergina
- palaeocharinus_rhyniensis, attercopus_fimbriunguis, devonobius_delta, eophalangium_sheari - tiny land arthropods - dropped Chelicerate (eurypterids, Palaeoisopus, Weinbergina) - https://en.wikipedia.org/wiki/Palaeocharinus , https://en.wikipedia.org/wiki/Attercopus
- strudiella_devonica - generalist chewer, mainly detritivore - dropped Worm and Myriapod (Websteroprion 1 m, Eoarthropleura, Pseudobiceros) -> Nematode, Mite - https://en.wikipedia.org/wiki/Strudiella

## Carboniferous
- hylonomus_lyelli, petrolacosaurus_kansensis, anthracodromeus_longipes, brachydectes_newberryi - insects and millipedes - Myriapod -> latzelia_primordialis (dropped Arthropleura 2 m) - https://en.wikipedia.org/wiki/Hylonomus
- westlothiana_lizziae, eucritta_melanolimnetes - small arthropods - Myriapod -> latzelia; dropped Chelicerate (Hibbertopterus) - https://en.wikipedia.org/wiki/Westlothiana
- amphibamus_grandiceps (12 cm) - small insects - Insect -> Roachoid, Silverfish, Bristletail, Early holometabolan; Myriapod -> latzelia (dropped Meganeura, Arthropleura) - https://en.wikipedia.org/wiki/Amphibamus
- eophrynus_prestvicii, weygoldtina_anglica, latzelia_primordialis, helenodora_inopinata - small arthropods - Insect/Myriapod/Chelicerate -> Roachoid, Silverfish, Bristletail, Early holometabolan (+ small arachnid groups) - https://en.wikipedia.org/wiki/Eophrynus , https://en.wikipedia.org/wiki/Amblypygi
- palaeothele_montceauensis (1 cm mesothele) - ambush insect prey, like Liphistius - kept only the 2.5-3.5 cm roachoid ids plus small insects (dropped griffinflies, Arthropleura and others) - https://en.wikipedia.org/wiki/Palaeothele
- gigantoscorpio_willsi - arthropods, maybe fish - Bony fish -> elonichthys; Myriapod -> latzelia, acantherpestes (dropped Rhizodus, Arthropleura) - https://en.wikipedia.org/wiki/Gigantoscorpio
- pederpes_finneyae, keraterpeton_galvani, spinoaequalis_schultzei, sagenodus_inaequalis, rhabdoderma_elegans, tullimonstrum_gregarium, essexella_asherae, syllipsimopodi_bideni, iniopteryx_rushlaui - small fish and invertebrates - Bony fish -> elonichthys_peltigerus (and rhabdoderma) ids (dropped Rhizodus 7 m, Sagenodus) - https://en.wikipedia.org/wiki/Tullimonstrum , https://en.wikipedia.org/wiki/Sagenodus
- elonichthys_peltigerus - small invertebrates and fish - dropped Bony fish (no smaller bony fish exists in its period) - https://en.wikipedia.org/wiki/Elonichthys
- bransonella_tridentata, akmonistion_zangerli, falcatus_falcatus, stethacanthus_altonensis - small fish, cephalopods, crustaceans - Bony fish -> fish ids; dropped Cartilaginous and Marine arthropod (Rhizodus, Edestus, Hibbertopterus) - https://en.wikipedia.org/wiki/Akmonistion , https://en.wikipedia.org/wiki/Stethacanthus
- echinochimaera_meltoni - durophagous - Marine arthropod -> Horseshoe crab (dropped Hibbertopterus) - https://en.wikipedia.org/wiki/Echinochimaera
- esconites_zelus - predatory polychaete - Annelid/Worm -> Polyclad and Macrostomid flatworms plus Crustacean (dropped Lineus 5 m) - https://en.wikipedia.org/wiki/Esconites

## Long-lived species (Carboniferous to Quaternary)
- schmidtea_mediterranea (key case) - small freshwater invertebrates: small worms, crustaceans, insect larvae - dropped Arthropod, Marine arthropod, Annelid, Worm, Crustacean (~100 giants: tapeworms, Lineus, eurypterids, Arthropleura, king crab...) -> Ostracod, Macrostomid flatworm, Rotifer, Caddisfly, halicephalobus_mephisto - https://en.wikipedia.org/wiki/Schmidtea_mediterranea
- bipalium_kewense - earthworms, also slugs and snails - dropped Worm (tapeworms, Lineus, Riftia) - https://en.wikipedia.org/wiki/Bipalium_kewense
- galeodes_arabs - insects, arachnids, scorpions, small lizards - Insect -> small insect groups plus Holometabolous; Chelicerate -> spider groups; Scorpion -> leiurus; Myriapod -> latzelia; Lizard -> phrynosoma, xianglong, megachirella (dropped Komodo dragon, iguana, Saniwa, griffinflies, Arthropleura, eurypterids, Phobaeticus) - https://en.wikipedia.org/wiki/Solifugae
- mastigoproctus_giganteus - insects, millipedes, scorpions, small arachnids - same insect and arachnid replacement - https://en.wikipedia.org/wiki/Mastigoproctus_giganteus

## Left alone on purpose
- haliestes_dasos - sea spiders suck fluids from sponges and bryozoans much larger than themselves, so the 5-8 cm sponge and bryozoan prey is real - https://en.wikipedia.org/wiki/Haliestes
