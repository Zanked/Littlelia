# Cozy Billboards (NeoForge 1.21.1)

Multi-block wall billboards that join into one big picture.

## Build
1. Install JDK 21.
2. In this folder run `./gradlew build` (Windows: `gradlew.bat build`).
3. The mod jar appears in `build/libs/`.

To test in a dev client: `./gradlew runClient`.

## Content
- **LED Screen**: place panels side by side on a wall in any rectangle (up to 24×24) — they join into one screen.
  Right-click cycles the animated ads (sneak + right-click goes back); the first channel is "off".
  Ads: Fizzberry Soda, Moonlit Theater, Café Lumière, Welcome to Littlelia.
- **Neon signs**: Open, Café, Heart, Star, Coffee Cup. Glow at night; right-click switches them on/off.
  Recipe: glass pane + glowstone dust + dye (shapeless).
- Billboards light up with a right-click (backlight for the whole board).

- **Strawberry Milk Billboard**: 3×2 blocks. Place it on a wall: the block you place becomes the bottom-middle tile,
  the board grows one block left, one right and one up. Breaking any tile removes the whole board and drops the item.
- Recipe: stick / paper / stick, sweet berries / milk bucket / sweet berries, stick / paper / stick.

## Adding a new billboard
1. Draw a picture of 192×128 px (3×2 blocks at 64 px per block, like MiniaTuria paintings).
2. Cut it into tiles `c{col}_r{row}.png` (col 0 = left, row 0 = bottom) in `textures/block/<name>/`.
3. Copy the strawberry milk models/blockstate/lang/loot/recipe files, renaming them.
4. Register another `Billboard3x2Block` in `CozyBillboards.java`.
For other sizes, copy `Billboard3x2Block` and change the ranges of `COL` and `ROW`.

## Adding a screen ad
Add a 256×(128·frames) png to `textures/screen/` (frames stacked vertically) and a line in `ScreenAds.java`;
raise `ScreenAds.COUNT`. `tools/screen_ads.py` renders the current ads.

All art in this mod is original; all brands are invented.
