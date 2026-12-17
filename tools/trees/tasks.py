#!/usr/bin/env python3
"""Gives every Functions (morphology.json) and Behaviors (ethology.json) item the moment a species
has to live through to acquire it (Progression/TreeTasks.cs): something its real counterpart evolved
it for, counted when it happens, never by sitting somewhere for some turns.

    "task": {"kind": "escape", "count": 3, "at": "water"}

  - the moment (kind): an attack, a kill, prey eaten, a foe poisoned or held; an attack lived
    through, a getaway, a fight with an equal, a close call (an attack lived through with under a
    quarter of its HP); poison or infection thrown off, food found again after going hungry, a
    bad wound rested off; a birth, a biowork built, a center settled; crossing between water and
    land, climbing onto a hill, reaching a new kind of ground; a special action used; most groups
    at once; another item (the one brings the other on at once); once: a group underground, on the
    seabed or on high ground, a group next to another of its species, a Behaviors item
  - where or how (at), checked as it happens: in water, fresh water, on land, in the cold, in dry
    country, on open plains, in forest, on high ground; at home or away from its territory; next
    to another of its groups; while starving; badly wounded; against a bigger animal; near some
    plants (grass, algae...) or some place (rivers, caves, volcanoes...) on or next to its tile
  - gills from getting away in water, lungs from finding food again in stagnant fresh water, live
    birth from giving birth in the cold, antifreeze from giving birth by an ice sheet, kidneys
    that save water from settling in the desert, siblicide from breeding while starving, pack
    hunting from howling, the rumen from finding food again among grasses...

KIND is how many of each a cost point is worth (an item's cost grows with its column and period:
4 for the first Ediacaran items, up to about 20), so the count is round(cost * per), smaller when
it has to happen somewhere (AT_FACTOR); at least 1. A moment a species can't have (prey for a
grazer, land for a sea creature) gives way to another in the game (TreeTasks.Kinds), and a place
it never reaches is dropped (the moment counts anywhere). The free root items (cost 0) have none.

Edits the two JSON files in place (they are hand-tuned, so build_trees.py isn't re-run); safe to
run again.   python3 tools/trees/tasks.py
"""

import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "Assets" / "Resources" / "Data"

# moment: count per cost point (keep the names in step with TreeTasks.cs)
KIND = {
    # fights
    "attack": 0.5, "kill": 0.3, "eat": 0.4, "subdue": 0.3, "defend": 0.5, "escape": 0.4,
    "rival": 0.4, "close_call": 0.2,
    # the body pulling through
    "cure": 0.12, "famine": 0.2, "heal": 0.3,  # cure: only venom, stings and disease poison a group
    # life events
    "reproduce": 0.4, "build": 0.25, "found": 0.12, "action": 0.5, "use": 0.4, "groups": 0.0, "item": 0.0,
    # going places
    "cross": 0.5, "climb": 0.3, "range": 0.25,  # climb: each step up onto high ground
    # where its groups are, what it has (once is enough): a group underground, on the seabed or on
    # high ground; a group next to another of its species; a Behaviors item beyond the free roots
    "burrow": 0.0, "kin": 0.0, "behavior": 0.0,
    # having lived in both dim light and bright light: the count is the two
    "light": 0.0,
}
ONCE = {"burrow", "kin", "behavior"}
AT_FACTOR = 0.6  # a moment that has to happen somewhere, or some way, is rarer
AT = {"water", "fresh", "land", "cold", "dry", "plains", "forest", "rough",
      "home", "away", "crowd", "hungry", "wounded", "bigger", "plants", "place"}
FIGHTS = {"attack", "kill", "eat", "subdue", "defend", "escape", "rival", "close_call"}  # the ones with a foe ("bigger")

LAND_PLANTS = ["Early land plant", "Early vascular plant", "Rhyniophyte", "Zosterophyll", "Moss", "Liverwort", "Lycopsid", "Trimerophyte"]
ALGAE = ["Green alga", "Red alga", "Brown alga", "Alga", "Calcimicrobe", "Cyanobacteria"]  # TreeTasks.PlantKinds widens these to every algal and microbial group
TREES_LATE_PALAEOZOIC = ["Lycopsid", "Horsetail", "Tree fern", "Cordaitale", "Seed fern"]
FORESTS = ["BroadleafForest", "ConiferForest", "Jungle"]
CLIFFS = ["Mountain", "Mesa", "Canyon", "Karst", "Danxia", "WhiteCliffs"]

# item: kind | (kind, at) | (kind, "plants"/"place", [which]) | ("item"/"use", [which], or)
T = {
    # ================================================================ Functions (morphology)
    # nervous
    "nerve_cords": "escape", "chemoreceptors": "kin", "cephalisation": "eat", "ganglia": "attack",  # chemoreceptors: smelling its own kind
    "compound_eyes": ("escape", "bigger"),                       # seeing the big one coming
    "dorsal_nerve_cord": "escape", "giant_axons": ("escape", "wounded"),
    "three_part_brain": "kill", "camera_eyes": ("attack", "bigger"),
    "lateral_line_organ": ("escape", "water"), "myelin": "escape", "cerebellum": "climb",
    "electroreceptors": ("eat", "water"), "pallium": "kill", "eardrums": ("escape", "land"),
    "large_brain": "range",                                      # big brains cope with new, changing surroundings
    "neocortex": "groups", "echolocating_ears": ("attack", "place", ["Cave", "Karst"]),
    "prefrontal_cortex": ("item", ["coalitions", "social_hierarchy", "tool_use"], "rival"),
    "electric_organs": ("subdue", "water"),
    # circulatory
    "pulsing_vessel": "close_call", "open_circulation": "defend", "closed_circulation": "attack",
    "haemocyanin": ("eat", "cold"),                              # copper blood works in cold, thin water
    "haemoglobin": "heal", "two_chambered_heart": "rival", "three_hearts": ("escape", "water"),
    "capillaries": "heal", "accessory_hearts": "defend", "red_blood_cells": "climb",
    "hepatic_portal": "famine", "three_chambered_heart": "cross", "blood_clotting": "close_call",  # hepatic portal: the liver stores the gut's food for lean times
    "four_chambered_heart": "kill", "coronary_arteries": "rival",
    "countercurrent_exchange": ("reproduce", "cold"), "high_blood_pressure": "climb",
    "diving_reflex": ("eat", "water"), "myoglobin_stores": ("kill", "water"),
    # digestive
    "through_gut": "famine", "filter_apparatus": ("reproduce", "plants", ALGAE + ["Haptophyte alga", "Prasinophyte"]),
    "radula": ("famine", "plants", ALGAE), "mandibles": "attack",
    "gizzard": ("famine", "plants", LAND_PLANTS + ALGAE), "venom_glands": ("subdue", "bigger"), "jaws": "attack",
    "gastroliths": ("famine", "plants", ["Conifer", "Cycad", "Bennettitale", "Ginkgophyte"]),
    "acid_stomach": "eat", "teeth": "attack", "spiral_valve": ("eat", "water"),
    "tooth_replacement": ("attack", "bigger"),
    "hindgut_fermentation": ("famine", "plants", ["Seed fern", "Fern", "Horsetail", "Cordaitale", "Gigantopterid"]),
    "differentiated_teeth": "range", "beak": ("reproduce", "plants", ["Cycad", "Bennettitale", "Conifer", "Flowering plant"]),
    "rumen": ("famine", "plants", ["Grass", "Sedge", "Lichen"]),  # gets by on poor food
    "dental_batteries": ("reproduce", "plants", ["Conifer", "Flowering plant", "Horsetail"]),
    "cusped_molars": "groups", "secondary_palate": "reproduce",  # teeth for many foods on many grounds; molars feed more mouths; the palate lets the young suckle and breathe
    # endocrine
    "neurosecretory_cells": "reproduce", "insulin_signalling": "famine", "diapause": ("famine", "dry"),
    "moulting_hormone": "heal", "pituitary": "reproduce", "pineal_clock": ("reproduce", "cold"),
    "antifreeze_proteins": ("reproduce", "place", ["IceSheet"]), "stress_hormones": "close_call",
    "thyroid": "groups", "sex_hormones": "reproduce", "juvenile_hormone": "reproduce",
    "prolactin": ("item", ["feeding_young"], "reproduce"), "aestivation": ("famine", "dry"),
    "metamorphosis_hormones": ("reproduce", "fresh"), "raised_metabolism": ("escape", "cold"),
    "oxytocin_bonding": ("item", ["pair_bonds"], "reproduce"), "endothermy_node": ("reproduce", "cold"),
    "brown_fat": ("heal", "cold"), "torpor": "famine", "hibernation_node": ("famine", "cold"),
    # excretory
    "osmoconformity": ("reproduce", "water"), "nephridia": "cure", "flame_cells": ("reproduce", "fresh"),
    "antennal_glands": ("heal", "water"), "ammonia_excretion": ("cure", "water"), "pronephros": ("found", "fresh"),
    "malpighian_tubules": ("reproduce", "dry"), "detox_liver": "famine",  # a hungry animal eats what is left, bitter and toxic food too
    "gill_salt_cells": ("reproduce", "place", ["Coast"]), "glomerular_kidney": ("found", "fresh"),
    "water_saving_rectum": ("famine", "dry"), "rectal_gland": ("eat", "water"), "urea_cycle": ("reproduce", "dry"),
    "urinary_bladder": ("found", "dry"), "metanephros": ("found", "dry"),
    "salt_glands": ("eat", "place", ["Coast", "SaltLake"]), "uric_acid": ("reproduce", "dry"),
    "loop_of_henle": ("famine", "dry"), "desert_kidneys": ("range", "dry"),  # spreading into dry country
    # immune: wounds, poison and infection lived through
    "antimicrobial_peptides": "heal", "pattern_receptors": "cure", "encapsulation": "cure",
    "variable_receptors": "cure", "complement": "close_call", "melanisation": "defend", "inflammation": "heal",
    "fever": "cure", "adaptive_immunity": "cure", "thymus": "famine", "antibodies": ("cure", "crowd"),  # thymus: shrinks when food runs short
    "spleen": "close_call", "mhc": "reproduce",                  # mates chosen by their MHC
    "immune_memory": "cure", "lymphatic_system": "heal", "bone_marrow": "close_call",
    "maternal_antibodies": "reproduce", "lymph_nodes": "cure", "germinal_centres": "cure",
    # integument
    "mucus_coat": "defend", "chitin_cuticle": "defend", "chromatophores": "escape",
    "dermal_armour": ("defend", "bigger"), "keratin_scales": ("reproduce", "land"), "warning_colours": "defend",
    "countershading": ("escape", "water"), "chemical_spray": "defend",
    "waterproof_cuticle": ("reproduce", "plants", ["Moss", "Liverwort", "Early land plant", "Early vascular plant", "Rhyniophyte"]),
    "spines": ("defend", "bigger"), "bioluminescence": ("escape", "place", ["DeepSeabed"]),
    "placoid_scales": ("defend", "water"), "toxic_skin": ("defend", "fresh"), "osteoderms": "close_call",
    "protofeathers": ("reproduce", "cold"), "fur_and_glands": ("heal", "cold"), "horns": "rival",
    "ink_cloud": ("escape", "water"), "mimicry": "escape", "quills": ("defend", "bigger"), "feathers": "climb",
    "sweat_glands": ("escape", "plains"), "blubber": ("famine", "cold"),  # sweat: cooling on a long run in open country; blubber: a store against lean times
    "structural_colour": ("item", ["courtship_dance"], "reproduce"),
    # locomotor
    "muscle_bands": "behavior", "segmentation": "escape", "coelom": "defend",  # muscle bands: to carry out a behavior
    "tail_weapons": ("use", ["tail_sweep", "tail_slap"], "defend"),
    "gliding": ("escape", "plants", ["Conifer", "Lycopsid", "Cordaitale", "Seed fern", "Gigantopterid"]),
    "exoskeleton": "defend", "notochord": "escape", "jointed_limbs": "attack", "myomeres": "escape",
    "vertebral_column": "rival", "terrestrial_legs": "cross", "tail_fin": ("eat", "water"),
    "endochondral_bone": "close_call", "insect_wings": ("escape", "plants", TREES_LATE_PALAEOZOIC),
    "paired_fins": ("escape", "water"), "weight_bearing_girdles": ("cross", "fresh"),  # lobe fins in shallow fresh water
    "hollow_bones": "climb", "lobe_fins": ("eat", "fresh"), "digits": "cross",
    "upright_stance": ("kill", "land"), "feathered_wings": "climb",
    # respiratory
    "gills": ("escape", "water"), "tracheae": ("reproduce", "land"), "pharyngeal_slits": ("famine", "water"),
    "book_gills": ("escape", "water"), "spiracles": "cross", "gill_arches": ("eat", "water"), "book_lungs": "cross",
    "plastron_gill": ("escape", "fresh"), "gill_cover": ("escape", "water"),
    "lungs": ("famine", "fresh"),                                # gulping air in stagnant fresh water
    "throat_pumping": "cross", "swim_bladder": ("escape", "water"), "larynx": ("reproduce", "crowd"),
    "labyrinth_organ": ("famine", "place", ["Wetland", "CoalSwamp"]), "rib_breathing": "rival",
    "diaphragm": ("kill", "land"), "air_sacs": "climb", "turbinates": "attack", "syrinx": "reproduce",  # turbinates: breathing hard in a warm-blooded chase
    # reproductive
    "budding": "kin", "planktonic_larvae": ("reproduce", "water"), "yolky_eggs": "famine",  # buds stay by the parent; yolk: the young's food store
    "hermaphroditism": "found", "parthenogenesis": ("reproduce", "away"), "regeneration_node": "close_call", "spermatophores": ("reproduce", "crowd"),  # hermaphrodites: any one they meet is a mate, so a few can settle new ground
    "internal_fertilisation": "rival", "egg_cases": ("defend", "water"),  # males vie to mate; capsules guard the embryo
    "aquatic_larvae": ("reproduce", "fresh"), "complete_metamorphosis": "range", "colonial_living": "groups",  # winged adults spread far from where the larvae fed
    "live_birth": ("reproduce", "cold"),                         # live bearers do best where eggs would chill
    "claspers": ("reproduce", "water"), "amniotic_egg": ("reproduce", "land"), "hard_eggshell": ("reproduce", "dry"),
    "temperature_sex": "build", "mammary_glands": "reproduce", "pouch": "defend", "placenta": "reproduce",  # the dug nest's warmth sets the sex; the young kept safe through attacks
    "long_childhood": ("item", ["feeding_young", "large_brain"], "reproduce"),  # young fed for years while a big brain grows

    # ================================================================ Behaviors (ethology)
    # agonistic
    "retreat": "escape", "overgrowth_fights": "rival", "threat_display": ("use", ["threat_display"], "defend"),
    "territoriality": ("rival", "home"), "siblicide": ("reproduce", "hungry"), "food_stealing": ("attack", "hungry"),
    "submission": ("rival", "wounded"), "ritualised_fighting": "rival", "rival_assessment": "rival",
    "dear_enemy": ("rival", "home"), "border_patrols": ("defend", "home"), "winner_effect": "kill",
    "male_combat": ("use", ["kick", "threat_display"], "rival"), "harems": "groups",
    "head_butting": ("item", ["horns"], "rival"), "antler_tournaments": ("item", ["horns"], "rival"),
    "rutting_season": ("reproduce", "cold"), "infanticide": ("attack", "crowd"),  # males who take over a group together kill the ousted one's young
    # antipredator
    "hiding": "escape", "burrowing_escape": "burrow", "rolling_up": ("item", ["exoskeleton", "dermal_armour"], "defend"),  # burrowing: down a hole or up a hill
    "autotomy": ("escape", "wounded"), "startle_escape": ("item", ["giant_axons"], "escape"),
    "freezing": ("defend", "bigger"), "selfish_herd": ("defend", "crowd"), "stotting": ("escape", "plains"),
    "playing_dead": ("escape", "wounded"), "group_vigilance": ("escape", "crowd"),
    "eyespot_display": ("defend", "bigger"), "mobbing": ("use", ["alarm_call"], "attack"),
    "distraction_display": ("defend", "home"),
    # communication
    "pheromones": "reproduce", "substrate_vibration": ("reproduce", "land"),
    "colour_signals": ("item", ["chromatophores", "structural_colour"], "reproduce"),
    "electric_signals": ("item", ["electric_organs"], "reproduce"), "scent_marking": ("rival", "home"),
    "stridulation": ("item", ["chitin_cuticle", "exoskeleton"], "reproduce"),
    "light_signals": ("item", ["bioluminescence"], "reproduce"), "display_postures": "rival",
    "waggle_dance": ("found", "plants", ["Flowering plant"]),
    "vocal_communication": ("item", ["larynx", "syrinx"], "defend"), "facial_expressions": ("rival", "crowd"),
    "learned_song": ("item", ["syrinx", "larynx"], "reproduce"), "alarm_calls": ("escape", "crowd"),
    "infrasound": ("use", ["threat_display", "stampede"], "reproduce"), "gestures": ("reproduce", "crowd"),
    "duets": ("reproduce", "home"), "referential_calls": ("defend", "crowd"),
    "whale_song": ("use", ["bubble_net", "lunge_feed", "tail_slap"], "reproduce"), "language": "groups",
    # foraging
    "scavenging": "famine", "active_predation": "eat", "patch_foraging": ("famine", "away"),
    "pursuit_hunting": ("eat", "plains"), "ambush_hunting": ("eat", "forest"),
    "plant_feeding": ("famine", "plants", LAND_PLANTS), "food_caching": "famine", "silk_traps": "build",
    "omnivory_node": "famine", "stalking": ("kill", "forest"),
    "nectar_feeding_node": ("reproduce", "plants", ["Flowering plant"]),
    "fruit_eating": ("famine", "plants", ["Flowering plant", "Palm"]),
    "fungus_farming": ("build", "plants", ["Fungus"]), "grass_grazing": ("reproduce", "plants", ["Grass", "Sedge"]),
    "tool_use": ("eat", "hungry"), "persistence_hunting": ("kill", "dry"),
    "pack_hunting": ("use", ["howl"], "kill"),
    # maintenance
    "moulting_behaviour": ("item", ["moulting_hormone"], "heal"), "basking": "kin",  # basking in piles (turtles, lizards)
    "antenna_grooming": "cure", "scratching": "cure", "cleaning_stations": ("cure", "water"),
    "nest_sanitation": ("cure", "home"), "shade_seeking": ("heal", "dry"), "wound_licking": "heal",
    "skin_rubbing": "cure", "preening": ("item", ["feathers"], "heal"), "huddling": ("heal", "crowd"),
    "latrines": ("defend", "home"), "self_medication": ("heal", "forest"),  # latrines: also the border's scent marks; self-medication: bitter forest leaves and clay
    "panting": ("escape", "dry"), "anting": "heal", "mud_wallowing": ("use", ["wallow"], "heal"),  # anting: the formic acid against parasites and sores
    "dust_bathing": "kin", "bathing": ("heal", "fresh"),  # dust baths are taken together
    # migration
    "light_following": "light", "home_range": "found", "facing_current": ("eat", "place", ["River"]),
    "vertical_migration": ("escape", "water"), "land_excursions": "cross", "seasonal_migration": ("famine", "away"),
    "sun_compass": ("item", ["compound_eyes", "camera_eyes"], "range"), "landmark_maps": ("eat", "away"),  # finding the way back from a far foraging trip
    "mass_dispersal": "groups", "natal_homing": ("reproduce", "place", ["River"]), "path_integration": ("found", "away"),
    "star_navigation": "range", "rafting": ("cross", "place", ["Coast"]),
    "nomadic_herds": ("use", ["stampede"], "found"), "altitudinal_migration": "climb", "ballooning": "range",
    "magnetic_navigation": "range", "ocean_migration": ("range", "water"),
    # nest building: building its bioworks (a reef, a mound, a web, a nest...)
    "tube_building": "defend", "burrow_systems": "burrow", "reef_building": "build", "rock_boring": ("defend", "water"),  # tubes and bored holes to pull back into
    "burrow_nests": "build", "silk_shelters": "build", "termite_mounds": ("build", "dry"),
    "dam_building": ("build", "place", ["River"]), "provisioned_cells": "subdue", "nesting": "build",  # prey stung still and sealed in for the larvae
    "mud_nests": ("build", "fresh"), "incubation": ("reproduce", "home"),
    "nest_defence": ("defend", "home"), "woven_nests": ("build", "plants", ["Grass", "Sedge", "Palm"]),
    "paper_nests": ("build", "forest"), "wax_combs": "groups", "bubble_nests": ("build", "fresh"),  # combs house a great colony
    "colonial_nesting": ("build", "crowd"), "bowers": "reproduce",  # built to win a mate
    # reproductive
    "synchronised_spawning": ("reproduce", "crowd"), "egg_sites": ("reproduce", "home"),
    "mate_guarding": ("rival", "crowd"), "egg_guarding": ("defend", "home"), "sperm_competition": ("reproduce", "crowd"),
    "courtship": "reproduce", "mouthbrooding": ("reproduce", "water"), "feeding_young": ("reproduce", "home"),
    "female_choice": "reproduce", "nuptial_gifts": ("eat", "crowd"), "courtship_dance": "reproduce",
    "pair_bonds": ("reproduce", "crowd"), "biparental_care": ("defend", "home"),
    "brood_parasitism": ("reproduce", "away"), "leks": "groups", "alloparenting": ("defend", "crowd"),
    "teaching": ("famine", "crowd"),  # showing the young where food is when it runs short
    # resting
    "daily_rhythm": "heal", "shelter_resting": "burrow", "sleep": "heal",
    "mucus_cocoon": ("famine", "dry"), "nocturnal_refuge": ("escape", "forest"),
    "roosting": ("heal", "crowd"), "crepuscular_activity": "escape",
    "winter_dens": ("famine", "home"), "deep_sleep": "heal",  # winter dens: the lean season sat out in its own den
    "hanging_roost": ("defend", "forest"), "communal_roosts": ("heal", "crowd"),  # hanging roosts: out of reach in caves and trees
    "sleeping_nests": ("build", "plants", ["Flowering plant", "Palm"]), "dreaming_sleep": "heal",
    "half_brain_sleep": ("escape", "water"), "rafting_rest": ("heal", "water"), "sentinels": ("defend", "crowd"),
    "sleeping_on_the_wing": ("item", ["feathered_wings"], "range"),
    # social
    "schooling": ("escape", "crowd"), "kin_recognition": ("reproduce", "crowd"), "family_groups": "reproduce",
    "herding": ("defend", "plains"), "cooperative_breeding": ("reproduce", "crowd"), "eusociality": "groups",
    "creches": ("defend", "crowd"), "mixed_species_flocks": ("escape", "crowd"), "social_hierarchy": "rival",
    "castes": "groups", "coalitions": ("attack", "crowd"), "social_grooming": ("heal", "crowd"),
    "superorganism": "groups", "fission_fusion": ("found", "away"), "reciprocal_altruism": ("famine", "crowd"),
    "matriarchs": ("famine", "dry"),                             # the old ones know the way to water
    "traditions": "groups", "large_societies": "groups",
}


def count(kind, cost, at):
    if kind == "groups":
        return 3 + round(cost / 4)  # groups alive at once: 4 for the first items, up to 8
    if kind == "light":
        return 2
    if kind in ONCE:
        return 1
    return max(1, round(cost * KIND[kind] * (AT_FACTOR if at else 1.0)))


def task(spec, cost):
    if isinstance(spec, str):
        return {"kind": spec, "count": count(spec, cost, None)}
    kind = spec[0]
    if kind in ("item", "use"):
        _, what, fallback = spec
        n = 1 if kind == "item" else count("use", cost, None)
        return {"kind": kind, "count": n, "what": what, "or": fallback}
    at = spec[1]
    t = {"kind": kind, "count": count(kind, cost, at), "at": at}
    if at in ("plants", "place"):
        t["what"] = spec[2]
    return t


def check(item, spec):
    if isinstance(spec, str):
        spec = (spec,)
    kind = spec[0]
    if kind not in KIND:
        return f"{item}: unknown moment {kind}"
    if kind in ("item", "use"):
        return None if spec[2] in KIND and spec[2] not in ("item", "use") else f"{item}: bad or {spec[2]}"
    if len(spec) > 1:
        at = spec[1]
        if at not in AT:
            return f"{item}: unknown at {at}"
        if at == "bigger" and kind not in FIGHTS:
            return f"{item}: 'bigger' needs a fight, not {kind}"
        if (at in ("plants", "place")) != (len(spec) == 3):
            return f"{item}: {at} needs a list"
    return None


def main():
    errors = [e for e in (check(i, s) for i, s in T.items()) if e]
    if errors:
        raise SystemExit("\n".join(errors))
    seen = set()
    for tree in ("morphology", "ethology"):
        path = DATA / f"{tree}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        missing = []
        for node in data["nodes"]:
            seen.add(node["id"])
            if node.get("cost", 0) <= 0:
                node.pop("task", None)
                continue
            if node["id"] not in T:
                missing.append(node["id"])
                continue
            node["task"] = task(T[node["id"]], node["cost"])
        if missing:
            raise SystemExit(f"{tree}: no task for {missing}")
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    stale = sorted(set(T) - seen)
    if stale:
        raise SystemExit(f"tasks for unknown items: {stale}")


if __name__ == "__main__":
    main()
