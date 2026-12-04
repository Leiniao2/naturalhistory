# Faction emblems (族徽)

One picture per faction, named after its id in `Resources/Data/factions.json`, loaded by
`Players/Emblems.cs` with `Resources.Load<Texture2D>("Emblems/<id>")`:

    palearctic.png  nearctic.png   oriental.png    afrotropic.png  neotropic.png
    australasia.png oceanian.png   antarctic.png   laurentia.png   baltica.png
    avalonia.png    siberia.png    cathaysia.png   gondwana.png    euramerica.png
    pangaea.png     laurasia.png   tethys.png      panthalassa.png zealandia.png
    iapetus.png     rheic.png      paleotethys.png uralocean.png   paratethys.png (future factions)

- Square (about 1024 px; Unity's default import is fine, a Max Size of 512 is plenty), transparent
  or plain background. The map shows it cut to a circle over a pale disc, ringed in the player's
  colour (PlayerMarker), and the HUD chips and faction panel show it in place of the colour band.
- Keep the motif inside the central circle: the corners are cut off on the map.
- A faction without a picture gets a badge drawn in the player's two colours.
- The current set (minimal geometric shapes for geography, no animals) was made in Google Flow from
  `tools/emblems/prompts.md`; the white background was keyed out to transparency
  (`tools/emblems/key_white.py`) and each badge cropped and centred at 1024 px.
