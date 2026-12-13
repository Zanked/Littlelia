# Cozy Billboards (NeoForge 1.21.1)

Multi-block wall billboards that join into one big picture.

## Build
1. Install JDK 21.
2. In this folder run `./gradlew build` (Windows: `gradlew.bat build`).
3. The mod jar appears in `build/libs/`.

To test in a dev client: `./gradlew runClient`.

## Content
Billboards and LED screens are **full blocks that connect**, like MiniaTuria's facade blocks: place them one by
one, and blocks of the same kind next to each other (facing the same way) join into one board of any shape (up to 32×32).
A block placed against a block of the same kind takes its facing. The picture spreads over the whole board,
keeping its shape (on a board of another shape the middle of the picture shows), and the frame is drawn only
round the outside. Clicking the front of a board with the same block adds one on the side you clicked nearest.

- **Strawberry Milk Billboard**: wooden frame with a gold lip. Right-click lights the whole board up.
  Made for 3×2 (32 px per block). Recipe gives 6 blocks.
- **More billboards**: Pixel Pizza 3×2, Golden Carrot Juice 3×2, Cloud Nine Airlines 4×2, Mochi Cat Food 2×2,
  Diamond Dentist 3×2, Bee's Knees Honey 2×3 (`tools/ads_more.py`). Each recipe gives one full board.
- **LED Screen**: right-click switches the whole screen to the next animated ad (sneak: previous);
 screens are always on. Ads: Fizzberry Soda, Moonlit Theater, Café Lumière, Welcome to Littlelia (4×2 = 32 px per block).
- **Neon signs**: Open, Café, Heart, Star, Coffee Cup. Right-click switches them on/off.

## Paintings
31 painting variants (data-driven, `data/cozybillboards/painting_variant/`), 32 px per block with the frame painted in:
homages to public-domain masters (van Gogh, Hokusai, Monet, Vermeer, Munch), baroque still life, pop-art fruit,
one-line minimalism, Bauhaus, arthouse, landscapes, and roleplay posters (wanted, missing cat, help wanted,
for rent, bakery, gelato, jazz night, travel, movie, café menu, city map). Each one is its own item in the
Cozy Billboards creative tab; in survival they come up at random from an ordinary painting.
`tools/paintings.py` writes the JSON, tag, lang and `Paintings.java`; the textures come from
`tools/real_paintings.py` (MiniaTuria-like realistic manner, toolkit in `tools/real.py`).
Billboards and screen ads: `tools/real_ads.py`.

## Adding a billboard
Put a picture in `textures/ad/<name>.png` (32 px per block of the size it is drawn for), add an `Ads.Ad` in `Ads.java`
and one `billboard("<name>_billboard", Ads.MY_AD)` line in `CozyBillboards.java`; copy the strawberry milk
blockstate, item model, lang, loot and recipe.

## Adding a screen ad
Add a 128×(64·frames) png to `textures/ad/` (frames stacked vertically) and a line to `Ads.SCREEN`;
raise `Ads.SCREEN_COUNT`. `tools/screen_ads.py` renders the current ads.

All art in this mod is original; all brands are invented.
