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
- **LED Screen**: right-click switches the whole screen to the next animated ad (sneak: previous);
  the first channel is "off". Ads: Fizzberry Soda, Moonlit Theater, Café Lumière, Welcome to Littlelia (4×2 = 32 px per block).
- **Neon signs**: Open, Café, Heart, Star, Coffee Cup. Right-click switches them on/off.

## Adding a billboard
Put a picture in `textures/ad/<name>.png` (32 px per block of the size it is drawn for), add an `Ads.Ad` in `Ads.java`
and one `billboard("<name>_billboard", Ads.MY_AD)` line in `CozyBillboards.java`; copy the strawberry milk
blockstate, item model, lang, loot and recipe.

## Adding a screen ad
Add a 128×(64·frames) png to `textures/ad/` (frames stacked vertically) and a line to `Ads.SCREEN`;
raise `Ads.SCREEN_COUNT`. `tools/screen_ads.py` renders the current ads.

All art in this mod is original; all brands are invented.
