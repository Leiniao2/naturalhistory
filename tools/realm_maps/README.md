# Realm maps

`make_maps.py` draws the range map that the encyclopedia shows for each realm
(`Assets/Resources/UI/Realms/<faction id>.png`, 1024x512, Robinson projection, no text) and
`modern.png`, today's eight realms together, for the "What a realm is" entry.

The maps are drawn per pixel (each pixel's place on the globe found once), so a map can be turned
to centre on any point: a realm or sea lying beyond 60 degrees (seas: 45) of latitude is shown on a
Robinson map turned to centre on it (the Mongol-Okhotsk Ocean, near the Jurassic North Pole);
the rest are ordinary Robinson maps centred on the realm's meridian.

Colours: the modern realms use the factions' `primaryColor` as is. The realms of the past use a
readable version of it with the same hue (`readable()`): continents at least mid-light, seas light
and translucent, each kept clear of the ocean blue and the beige land; a colour without hue
(Zealandia's near-black) takes the hue of its `secondaryColor`.

```
python3 -m venv venv && venv/bin/pip install pillow shapely pyshp pyproj numpy scipy
venv/bin/python -I make_maps.py --data /some/scratch/dir --fetch     # download once, then draw
venv/bin/python -I make_maps.py --data /some/scratch/dir --only tethys,iapetus
```

The downloaded data stay in the scratch directory and are not committed.

## Sources and attribution

- **Natural Earth** 1:50m `admin_0_countries` and `land` (naturalearthdata.com), public domain.
  Used for every map of today (the eight modern realms and Zealandia).
- **GPlates Web Service** (gws.gplates.org, EarthByte Group, University of Sydney): coastlines and
  static plate polygons reconstructed with the **MERDITH2021** plate model, the only model on the
  service that reaches 1000 Ma. Merdith, A. S., et al. (2021), *Extending full-plate tectonic models
  into deep time: Linking the Neoproterozoic and the Phanerozoic*, Earth-Science Reviews 214, 103477
  (CC BY 4.0). Its longitudes before ~320 Ma are not constrained by palaeomagnetism, so each map is
  centred on its realm.

The service returns polygons without properties, so the script gives each static polygon its plate
ID and present-day position by reverse-reconstructing a point inside it
(`reconstruct_points?...&reverse&fc`), and treats a polygon as continental if that point already
existed at 300 Ma (all older oceanic crust has been subducted). Continental crust is drawn as a pale
shelf, reconstructed present-day coastlines as land.

## Modern realms

WWF / Udvardy-style realms cut from Natural Earth countries, with these splits:

- Nearctic / Neotropic: Mexico at the Trans-Mexican Volcanic Belt and the Sierra Madres, with the
  Sinaloan and Tamaulipan lowlands and the Cape region of Baja California Neotropical; Florida south
  of 26 N Neotropical. Hawaii goes to Oceania.
- Palearctic / Indomalaya: the Kirthar-Sulaiman ranges in Pakistan, the crest of the Himalaya, the
  Hengduan Shan and the Qinling-Huai line in China (Tibet and the Hengduan heights Palearctic;
  Taiwan, Hong Kong, Macau, Hainan Indomalayan).
- Palearctic / Afrotropic: the Sahara is Palearctic, the line runs along about 16-17 N (Mauritania,
  Mali, Niger, Chad, Sudan); southwestern Arabia (Yemen, Asir, Dhofar) is Afrotropical.
- Indomalaya / Australasia: Wallace's Line (Bali|Lombok, Borneo|Sulawesi, south of Mindanao);
  the Philippines Indomalayan, Timor-Leste, Sulawesi, the Moluccas, New Guinea, the Solomons,
  Vanuatu and New Caledonia Australasian.
- Oceania: Micronesia, Polynesia, Fiji, Hawaii, Rapa Nui, Ogasawara (drawn with dots, as the islands
  are too small to see).
- Antarctic: Antarctica, South Georgia, Kerguelen and the French southern islands, Heard, Bouvet,
  Prince Edward, Macquarie, the Auckland and Campbell islands, Tristan da Cunha.
- Overseas parts follow their place: French Guiana and the French and Dutch Antilles Neotropical,
  Reunion and Mayotte Afrotropical.

Zealandia is shown today on the whole-world map like the others: its submerged crust plain in a
light teal, New Zealand and New Caledonia in a stronger one.
The crust is the MERDITH2021 polygons that already existed at 100 Ma (before the Tasman Sea opened)
of plates 813, 833, 868, 869 and 883-886 (Campbell Plateau-South Island-Chatham Rise, Lord Howe
Rise, Challenger Plateau, Dampier Ridge), plus the Norfolk Ridge-New Caledonia-Northland arm, which
the model does not carry back that far, traced by hand after Mortimer et al. (2017).

## The past (MERDITH2021 plate IDs)

| Realm | Age | Area |
| --- | --- | --- |
| Laurentia | 470 Ma | plates 101, 102, 107, 121, 303, 318 (North American craton, Greenland, Baffin, Arctic islands, NW Scotland, Rockall) |
| Baltica | 470 Ma | 302, 330 (East European craton, Denmark-S Sweden) |
| Avalonia | 460 Ma | 184, 185, 315 (Avalon/Meguma of Newfoundland-Nova Scotia, Carolinia, England-Wales-Belgium) |
| Siberia | 500 Ma | 401, 4012 |
| Cathaysia | 300 Ma | plates 60x/60xxx (North China, South China, Indochina, Hainan), not 603 (Sibumasu) or 606 (Qiangtang) |
| Gondwana | 500 Ma | plates 2xx, 5xx, 7xx, 8xx (South America, India, Arabia, Africa, Madagascar, Antarctica, Australia) and the Arabian-Nubian shield (59xx), not the Cimmerian blocks |
| Euramerica | 380 Ma | Laurentia + Baltica + Avalonia + 301, 309, 311 (Norwegian and Svalbard slivers) |
| Pangaea | 250 Ma | the largest connected mass of continental crust |
| Laurasia | 150 Ma | the largest connected mass of plates 1xx, 3xx, 4xx, 6xx (north of 6 S today) and the Cimmerian blocks and Tibet |
| Tethys | 180 Ma | sea between Laurasia and Gondwana |
| Panthalassa | 250 Ma | the open ocean: all sea outside the land after a 25 degree morphological closing, which fills the Tethys and the seas among the drifting blocks |
| Iapetus | 470 Ma | sea between Laurentia and Baltica + Avalonia |
| Rheic | 400 Ma | sea between Euramerica and Gondwana with Iberia, Armorica and the other peri-Gondwanan blocks of Europe and Florida |
| Ural Ocean | 380 Ma | sea between Baltica and Siberia + the Kazakh blocks |
| Mozambique Ocean | 650 Ma | sea between the African cratons (7xx) and India, Azania (Madagascar 77021-77023, 702; Somalia 5032) and East Antarctica (802, 803, 8031) |
| Mongol-Okhotsk Ocean | 200 Ma | sea between Siberia and Amuria (Mongolia, 4100, 4101, Bureya-Jiamusi-Khanka 430, 453-455) + North China (601, 6013) |

A sea "between" two groups is a soft field on a 0.5 degree grid: the sea inside a morphological
closing of all land and shelf (20-30 degrees on the globe, which fills gulfs and seaways but not
the open ocean) that is also within a set distance (30-45 degrees) of both groups' shores. It
follows the coasts on both sides and fades out over a few degrees where the sea opens to the wider
ocean; it is drawn translucent with no rim. Panthalassa is all sea less the Tethys gulf found the
same way between Pangaea's Laurasian and Gondwanan plates (largest open body only).

