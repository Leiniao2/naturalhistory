"""Where each species lived, as the factions (realms, paleocontinents, ancient oceans) it belongs to.

Reads the fossil sites and places named in each species' description in species.json (Burgess
Shale, Liaoning, Patagonia, Karoo...) and writes Assets/Resources/Data/species_regions.json. The New
Game screen uses it to offer, among similar starting animals of a period (the same group), the one
from the player's realm (Players/StarterChoices.cs). Species with no place named get no factions.

    python3 tools/starters/regions.py          # writes the file and lists the starting candidates
"""
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
DATA = os.path.join(ROOT, "Assets", "Resources", "Data")

# Places named in descriptions → a region below. Whole words, case-sensitive.
PLACES = {
    "NA": ["North America", "North American", "Canada", "Canadian", "United States", "USA", "Burgess Shale", "British Columbia",
           "Alberta", "Ontario", "Quebec", "Québec", "Utah", "Wyoming", "Montana", "Texas", "Kansas", "Ohio", "New York", "Nebraska",
           "Colorado", "Arizona", "New Mexico", "Nevada", "California", "Oregon", "Washington", "Idaho", "Dakota", "Illinois",
           "Mazon Creek", "Indiana", "Iowa", "Kentucky", "Tennessee", "Pennsylvania", "Oklahoma", "Missouri", "Wisconsin",
           "Michigan", "Alaska", "Greenland", "Florida", "Maryland", "Virginia", "Carolina", "New Jersey", "Alabama",
           "Mississippi", "Louisiana", "Arkansas", "Cincinnati", "Hell Creek", "North Atlantic", "northern hemisphere", "Morrison", "Green River", "Rancho La Brea",
           "La Brea", "Yukon", "Nunavut", "Ellesmere", "Appalachian", "Rocky Mountains", "Great Plains", "Joggins", "Miguasha",
           "Gaspé", "Manitoba", "Saskatchewan", "Mexico", "Mexican", "Americas", "American"],
    "AVALONIA": ["Newfoundland", "Nova Scotia", "New Brunswick", "England", "English", "Wales", "Welsh", "Britain", "British",
                 "Belgium", "Belgian", "Mistaken Point", "Dorset", "Yorkshire", "Lyme Regis", "Shropshire", "Herefordshire",
                 "Isle of Wight", "Oxford", "Ireland", "Irish", "UK"],
    "SCOTLAND": ["Scotland", "Scottish", "Rhynie", "East Kirkton", "Orkney"],
    "WEUR": ["Germany", "German", "France", "French", "Italy", "Italian", "Switzerland", "Swiss", "Austria", "Spain", "Spanish",
             "Portugal", "Portuguese", "Czech", "Bohemia", "Poland", "Polish", "Netherlands", "Dutch", "Hungary", "Romania",
             "Romanian", "Transylvania", "Greece", "Greek", "Solnhofen", "Holzmaden", "Messel", "Bavaria", "Hunsrück", "Rhineland",
             "Europe", "European", "Eurasia", "Monte San Giorgio", "Alps", "Alpine", "North Atlantic", "northern hemisphere", "Croatia", "Slovakia", "Serbia", "Bulgaria", "Malta", "Crete",
             "Sardinia", "Sicily", "Gargano", "Hațeg", "Hateg"],
    "BALTICA": ["Sweden", "Swedish", "Norway", "Norwegian", "Estonia", "Latvia", "Lithuania", "Baltic", "Denmark", "Danish",
                "Finland", "Gotland", "Ural", "Urals", "Scandinavia"],
    "RUSSIA": ["Russia", "Russian"],
    "SIBERIA": ["Siberia", "Siberian", "Eurasian", "northern hemisphere", "Mongolia", "Mongolian", "Gobi", "Kazakhstan", "Kyrgyzstan", "Uzbekistan", "Yakutia", "Arctic"],
    "CHINA": ["China", "Chinese", "Chengjiang", "Yunnan", "Guizhou", "Liaoning", "Jehol", "Daohugou", "Inner Mongolia", "Sichuan",
              "Hubei", "Hunan", "Zhejiang", "Xinjiang", "Gansu", "Henan", "Shandong", "Anhui", "Chongqing", "Guangxi", "Tibet",
              "Kaili", "Qingjiang", "Haikou", "Luoping", "Korea", "Korean"],
    "JAPAN": ["Japan", "Japanese", "Hokkaido"],
    "INDIA": ["India", "Indian subcontinent", "Pakistan", "Himalaya", "Himalayas", "Siwalik", "Sri Lanka", "Nepal", "Bangladesh"],
    "SEASIA": ["Indo-Pacific", "Thailand", "Vietnam", "Myanmar", "Burma", "Burmese", "Laos", "Cambodia", "Indonesia", "Borneo", "Sumatra", "Java",
               "Malaysia", "Philippines", "Komodo", "Southeast Asia", "Asia", "Asian"],
    "NAFRICA": ["Morocco", "Moroccan", "Egypt", "Egyptian", "Tunisia", "Algeria", "Libya", "Sahara", "Kem Kem", "Fezouata",
                "North Africa", "Fayum", "Middle East", "Arabia", "Lebanon", "Israel", "Jordan", "Iran", "Turkey", "Anatolia"],
    "AFRICA": ["Africa", "African", "South Africa", "Karoo", "Kenya", "Tanzania", "Ethiopia", "Madagascar", "Lesotho", "Zimbabwe",
               "Namibia", "Botswana", "Malawi", "Zambia", "Niger", "Chad", "Congo", "Uganda", "Mozambique", "Angola", "Nigeria",
               "Cameroon", "Sudan", "Somalia", "Olduvai", "Mauritius", "Serengeti"],
    "SAMERICA": ["South America", "South American", "Central America", "Brazil", "Brazilian", "Argentina", "Argentine", "Patagonia",
                 "Patagonian", "Amazonian", "Chile", "Chilean", "Peru", "Peruvian", "Colombia", "Colombian", "Venezuela", "Bolivia", "Uruguay",
                 "Paraguay", "Ecuador", "Amazon", "Amazonia", "Andes", "Andean", "Caribbean", "Cuba", "Panama", "Dominican",
                 "Hispaniola", "Jamaica", "Puerto Rico", "Costa Rica", "Ischigualasto", "Cerrejón", "Neuquén", "Pampas", "Galápagos"],
    "AUSTRALIA": ["Australia", "Australian", "Queensland", "New South Wales", "Tasmania", "Ediacara", "Gogo", "Indo-Pacific", "Riversleigh",
                  "New Guinea", "Kimberley", "Naracoorte", "Murgon"],
    "NZ": ["New Zealand", "Zealandia", "Chatham"],
    "ANTARCTICA": ["Antarctica", "Antarctic", "Seymour Island", "South Georgia", "Southern Ocean"],
    "PACIFIC": ["Hawaii", "Hawaiian", "Polynesia", "Micronesia", "Fiji", "Pacific", "Indo-Pacific", "Tonga", "Samoa", "Guam", "Galápagos"],
    "MED": ["Mediterranean", "Tethys", "Tethyan"],
    "OCEANS": ["worldwide", "all oceans", "every ocean", "the world's oceans", "around the world", "across the globe", "oceans", "seas of the world",
               "tropical and subtropical seas", "open ocean"],
}

# Regions → factions (factions.json ids). Ages are not looked at: a player of Laurentia still
# counts North American species as theirs in later periods.
FACTIONS = {
    "NA":         ["nearctic", "laurentia", "euramerica", "laurasia", "pangaea"],
    "AVALONIA":   ["avalonia", "euramerica", "palearctic", "laurasia", "pangaea"],
    "SCOTLAND":   ["laurentia", "euramerica", "palearctic", "laurasia", "pangaea"],
    "WEUR":       ["palearctic", "euramerica", "laurasia", "pangaea"],
    "BALTICA":    ["baltica", "euramerica", "palearctic", "laurasia", "pangaea"],
    "RUSSIA":     ["baltica", "siberia", "palearctic", "laurasia", "pangaea"],
    "SIBERIA":    ["siberia", "palearctic", "laurasia"],
    "CHINA":      ["cathaysia", "palearctic", "oriental", "laurasia"],
    "JAPAN":      ["palearctic", "laurasia"],
    "INDIA":      ["oriental", "gondwana"],
    "SEASIA":     ["oriental", "cathaysia"],
    "NAFRICA":    ["palearctic", "gondwana", "tethys", "pangaea"],
    "AFRICA":     ["afrotropic", "gondwana", "pangaea"],
    "SAMERICA":   ["neotropic", "gondwana", "pangaea"],
    "AUSTRALIA":  ["australasia", "gondwana"],
    "NZ":         ["zealandia", "australasia", "gondwana"],
    "ANTARCTICA": ["antarctic", "gondwana"],
    "PACIFIC":    ["oceanian", "panthalassa"],
    "MED":        ["tethys", "palearctic"],
    "OCEANS":     ["panthalassa", "tethys", "oceanian"],
}
# Sea animals from these coasts also count for the ancient oceans: Europe, North Africa, the Middle
# East and India faced the Tethys; the Americas' Pacific side, Japan and the open ocean Panthalassa.
SEA = {
    "WEUR": ["tethys"], "AVALONIA": ["tethys"], "NAFRICA": ["tethys"], "INDIA": ["tethys"], "CHINA": ["tethys"], "MED": ["tethys"],
    "JAPAN": ["panthalassa"], "PACIFIC": ["panthalassa"], "NA": ["panthalassa"], "SAMERICA": ["panthalassa"],
}

# Hand-set where the description names no place (or the wrong one)
CURATED = {
    "pikaia": ["NA"], "marrella_splendens": ["NA"], "wiwaxia_corrugata": ["NA"], "anomalocaris": ["NA", "CHINA", "AUSTRALIA"],
    "trilobite": ["NA"], "physalia_physalis": ["OCEANS"], "cameroceras": ["NA", "BALTICA"], "dunkleosteus_terrelli": ["NA", "NAFRICA"],
    "arthropleura_armata": ["NA", "SCOTLAND", "WEUR"], "mosquito": ["SEASIA"], "apis_mellifera": ["WEUR", "AFRICA"],
    "enchodus_petrosus": ["NA", "NAFRICA", "MED"], "bactrites_gracilis": ["WEUR", "NAFRICA"], "bunodes_lunula": ["BALTICA"],
    "furca_mauritanica": ["NAFRICA"], "tremaglaspis_unite": ["AVALONIA"], "caryocaris_wrightii": ["AVALONIA", "AUSTRALIA"],
    "protasterina_flexuosa": ["NA"], "palaeoscolex_piscatorum": ["AVALONIA"], "leperditia_fabulites": ["NA"],
    "aulacoceras_sulcatum": ["WEUR", "MED"], "balaenoptera_musculus": ["OCEANS"], "carcharodon_carcharias": ["OCEANS"],
    "architeuthis_dux": ["OCEANS"], "enhydra_lutris": ["NA", "JAPAN"],
    "gypaetus_barbatus": ["WEUR", "NAFRICA", "AFRICA", "INDIA", "CHINA"],
}

LAND = {"FreshWater", "Wetland", "Plain", "Hill", "Mountain", "Rainforest", "Savanna", "Steppe", "Desert", "Tundra", "Forest",
        "Taiga", "Grassland", "Swamp", "IceSheet"}


def named(place, text):
    return re.search(r"(?<![\w-])" + re.escape(place) + r"(?![\w-])", text) is not None


def regions_of(species):
    if species["id"] in CURATED:
        return CURATED[species["id"]]
    text = " ".join([species.get("description", ""), species.get("commonName", "")])
    found = []
    for region, places in PLACES.items():
        for p in places:
            if named(p, text):
                found.append(region)
                break
    # "Inner Mongolia" is China, not the Mongolian steppe; a named country beats a vague "Asia"/"American"
    if "CHINA" in found and "Inner Mongolia" in text and not re.search(r"(?<!Inner )Mongolia", text):
        found = [r for r in found if r != "SIBERIA"]
    if len(found) > 1 and "SEASIA" in found and not re.search(r"Thailand|Vietnam|Myanmar|Burm|Laos|Cambodia|Indonesia|Borneo|Sumatra|Java|Malaysia|Philippines|Komodo|Southeast Asia", text):
        found.remove("SEASIA")
    if len(found) > 1 and "NA" in found and not any(named(p, text) for p in PLACES["NA"] if p not in ("Americas", "American")):
        found.remove("NA")
    return found


def factions_of(species):
    marine = not any(h in LAND for h in species.get("habitats", []))
    out = []
    for region in regions_of(species):
        for f in FACTIONS[region] + (SEA.get(region, []) if marine else []):
            if f not in out:
                out.append(f)
    if not marine:
        out = [f for f in out if f not in ("tethys", "panthalassa")]
    return out


def main():
    species = json.load(open(os.path.join(DATA, "species.json"), encoding="utf-8"))["species"]
    factions = {f["id"] for f in json.load(open(os.path.join(DATA, "factions.json"), encoding="utf-8"))["factions"]}
    rows = []
    for s in species:
        fs = factions_of(s)
        bad = [f for f in fs if f not in factions]
        if bad:
            sys.exit(f"{s['id']}: unknown factions {bad}")
        if fs:
            rows.append({"species": s["id"], "factions": fs})
    out = {"notes": "Factions each species belongs to by where its fossils (or it) are found, read from the places named in its description. Generated by tools/starters/regions.py; used to offer, among similar starting animals, the one from the player's realm.",
           "regions": rows}
    with open(os.path.join(DATA, "species_regions.json"), "w", encoding="utf-8") as f:
        f.write("{\n  \"notes\": " + json.dumps(out["notes"], ensure_ascii=False) + ",\n  \"regions\": [\n")
        f.write(",\n".join("    " + json.dumps(r, ensure_ascii=False) for r in rows))
        f.write("\n  ]\n}\n")
    print(f"{len(rows)} of {len(species)} species placed")
    if "-v" in sys.argv:
        for s in species:
            print(s["id"], s["firstAge"], regions_of(s), factions_of(s))


if __name__ == "__main__":
    main()
