# Arcade Cabinet Seimitsu Stick Adapter

Two printed adapters to mount a **Seimitsu LS-32-01** joystick in an arcade cabinet without drilling the steel sheet of the control panel.

The panel is a 14.5 mm wood board with a 1.8 mm steel sheet on top, which comes off. The board has a through cut-out per player, with a different shape for P1 and P2. Each adapter goes in its cut-out, centred on the existing stick hole of the sheet:

- With the sheet off, the adapter drops into the cut-out from above. It is fixed with **6 wood screws driven sideways into the walls of the cut-out**, 3 per side. They start from the top face, pointing 25° down and out, so the screwdriver comes in from above with nothing in the way.
- The **stick body** (62.5 mm square) goes in from below through a 63.5 mm square hole. The adapter has two thicknesses:
  - Under the stick, in a 94 × 94 mm square that covers the PCB and the microswitch tabs, it is 11.95 mm thick: 10.3 mm under the plate, ending 0.6 mm above the PCB and microswitches (10.9 mm below the plate).
  - Outside that square, towards the walls, it is 14.4 mm thick and its bottom is flush with the bottom of the wood.
- The LS-32 **mounting plate** (98 × 65 × 1.85 mm) goes in from above into a pocket on the top face and is screwed to the stick body with its own 4 screws. The plate is **flush with the wood**, 0.1 mm proud, exactly as if it were mounted straight under the sheet. When the sheet goes back on, it holds the plate down.
- **Tabs under the wood** are a backup support: 3 on P1, 4 on P2. Each flat tab is screwed from below with one screw into the bottom of the wood and one into the bottom of the adapter, where it is full thickness. Even if the side screws work loose over time, the adapter can't drop. P1 has no tab on the screen side: there the full-thickness part is only 5 mm wide.

![P1](top_view_p1.png)
![P2](top_view_p2.png)

*Top view, as the player sees the panel (Y towards the screen). Brown: cut-out traced on the cardboard. Blue: adapter (the light blue rectangle is the plate pocket, the light blue shapes are the screwdriver openings on the top face). Green: screws where they cross the wall. Orange: nearby buttons and microswitches, estimated from the photos.*

## Stick orientation: two variants

The script builds two sets of files:

- **Square** (no suffix): the stick is square to the screen. These are the first adapters.
- **`_edge`**: each stick is turned to follow the slanted bottom edge in front of it, with UP pointing towards the middle of the panel. P1 turns 13.4° clockwise and P2 13.4° counter-clockwise, so both players get the same stick. The angle comes from the template (both slanted stretches of the edge are 13.36°, straight within 0.5 mm).

![Stick orientation](stick_orientation.png)

Aligning the sticks with the button rows was also looked at (`stick_orientation_buttons.png`). The rows are at 6.8° on P1 and 23.3° on P2, so the two sides would differ by 16.5°, and on P2 the turned plate would end up under the first button. The edge is the same on both sides and fits.

In the `_edge` variant the plate pocket, the square hole and the thinner area under the stick turn with the stick. The wood cut-outs and the sheet holes stay where they are. Other changes:

- The sides of the adapter are those of the square adapter plus the turned ones, up to 60 mm from the stick. The side screws of the square version keep their material, and no thin fingers are left next to the buttons.
- The adapter keeps clear of the buttons where the template puts them, not of the old estimates: those are off by 3–19 mm, and the P1 black button estimate even ends up in the wood.
- The 30 mm buttons are Seimitsu PS-14-GN, screw-in, with the switch built in, so nothing sticks out to the side. From the [Arcade Express drawing](https://www.arcadexpress.com/en/buttons/671-12162-seimitsu-ps-14-gn-japanese-arcade-push-button-with-thread-30mm.html): bezel 2.8 + 3 mm above the sheet, thread Ø 29.8 × 17 mm under the bezel, a knurled nut 6 mm thick against the sheet underside (about Ø 35.5, scaled from the drawing), then the switch housing (about 16 mm wide) and the terminals, 17.3 mm. Under a 1.8 mm sheet it goes 32.4 mm down ([Paradise Arcade](https://paradisearcadeshop.com/collections/joystick-ball-tops-bat-tops/products/seimitsu-ps-14-gn-30-mm-screw-in-button-blue) gives 32.5 mm). Over the whole height of the adapter (14.4 mm) the nut and the thread are the widest part, so the adapter keeps 5 mm clear of the nut (room to turn it, and for the error of the template; the square version keeps 2 mm). The 24 mm start buttons keep the old keep-out, with the estimated microswitch of the P2 start.
- Screws and tabs either use the same holes in the wood as the square version or keep clear of all of them: at least 10 mm from a hole of the same kind, and 6 mm between a tab screw and the path of a side screw. So you can switch from one version to the other on the same panel. What moves:
  - P1: the left screw on the screen side, from x = −40 to −50, away from the turned plate.
  - P1 tabs: two on the left wall (y = 20, as before, and y = 5) and one on the screen-side wall (x = 30). On the player side the turned PCB runs parallel to the wall about 8 mm from it, which leaves no room for a tab.
  - P2: the fourth tab moves to the left of the screen-side wall (x = −50). The other screws and tabs reuse the same holes.
- Strips narrower than 10 mm between a keep-out and the wall are removed (no thin tips next to the buttons).
- 100 % (P1) and 98 % (P2) of the plate rests on the adapter. On P2 the plate corner next to the first lower button is left open.
- The PCB of the stick (72 × 73) stays inside the cut-out. The thinner area under the stick is kept at 94 × 94 for the microswitches. Turned, that square would just touch the wood at the screen-side left corner of P1, but the LS-32 microswitches are in the middle of the sides, not in the corners.

The script checks every variant and prints the thinnest plastic around each screw hole and tab pilot (at least `MIN_WALL` = 1.6 mm), and which holes in the wood are reused or new.

In the FreeCAD models the buttons are those of the template (*Panel template* group). `KeepOut…` holds the button bodies the adapter keeps clear of: it is hidden, because in the `_edge` model it sits on the template buttons, and in the square model it shows the old estimates. `Microswitches…` holds the microswitches that stick out (only the P2 start in the `_edge` model). The template buttons in the *Panel template* group are drawn as PS-14-GN: bezel, nut, thread and switch housing.

![Variant _edge](top_view_edge.png)

## Screws

Each screw is a 3.5 × 25 countersunk wood screw:

- The head sits 2 mm below the top face, 8 mm in from the adapter edge, outside the plate pocket, so it touches neither the plate nor the sheet.
- The screw goes out of the adapter side about 5.7 mm below the top of the wood, with 3.5 mm of adapter above the hole.
- About 15.5 mm of it ends up in the wood, and the tip stops 1.9 mm above the bottom of the board.

The hole through the adapter is a 3.8 mm clearance hole: the thread only bites in the wood, so it pulls the adapter against the wall. Above each head there is a 7.6 mm channel for the head and the screwdriver bit. Where it meets the plate pocket it only joins the empty pocket, without cutting the material under the plate.

The tabs (26.5 × 14 × 4 mm) take 3.5 × 16 countersunk wood screws, heads facing down:

- Wood side: 12 mm go into the wood, 8 mm past the wall, leaving 2.5 mm before the sheet.
- Adapter side: 12 mm go into a pilot hole 2.8 mm wide and 12.5 mm deep, 5 mm inside the adapter edge, clear of the side screws.

The ball ends up about 25.8 mm above the sheet.

## How the cut-outs were measured

The outlines come from the photos of the cardboard tracings (`IMG_2067`, `IMG_2068`, and `IMG_2070`/`IMG_2071` with the plate on the tracing):

1. Each full tracing photo is registered onto the photo with the plate (SIFT on the cardboard texture).
2. The pixel → mm mapping is a least-squares fit of the plate corners and the mm ticks of the ruler and of the set square. The residuals are 0.1–0.25 mm on the ticks.
3. The script holds the centre of the marker line. The line was drawn from inside the cut-out, so the wall is past its outer edge. The first P1 fit test, built on the line centre, came out 2–3 mm short per side. The wall is now taken at the outer edge of the line (half the measured width: 1.13 mm on P1, 1.46 mm on P2), plus `TRACE_EXTRA` = 1 mm. The adapter stays `WALL_CLR` = 0.5 mm inside that.
4. The photos show the cardboard flipped. Compared with the rear view of the panel (`IMG_2063`), they are mirrored in Y. The script holds the outlines already converted to the top view.

The plate size (98 × 65, against the 97 of the datasheet) was measured on `IMG_2075`. The buttons near P1 come from the photos and are only good to about ±5 mm. The adapter keeps clear of the yellow button and of its microswitch, which points towards the stick.

## Panel template (reference)

`panel_template/` holds a 1:1 template of the whole control panel, made from top photos (an A4 sheet on the panel as scale) and checked with a ruler. The script reads `panel_template/panel_template.svg` and puts the rest of the panel around the adapters, in the group *Panel template (reference)* of the FreeCAD model:

- the real panel outline (743 × 376 mm), used for both the steel sheet and the wood (the wood is assumed to have the same outline as the sheet)
- where the two sticks are on the panel (until now this was guessed)
- the 12 action buttons and the 2 start buttons, the 8 bolts and the 2 coin trays

The template doesn't change the square adapters. The buttons they keep clear of are still the old estimates (`BUTTONS`, objects `KeepOutP1` / `KeepOutP2` in the square model). The script prints how far each template button is from its estimate.

![Panel overview](panel_overview.png)

Ruler measurements behind the template (photos in `panel_template/ruler_photos`, with the readings drawn on them in `panel_template/ruler_readings`: red = edge read, green = ruler tick):

| Measurement | Ruler | Template | Photos |
|---|---|---|---|
| Width at the top, under the top bolts | 735.5 mm | 742.7 (not used, see below) | 10–11 |
| Width at the bottom, under the middle bolts | 743 mm | 742.7 | 12–13 |
| Top edge, step to step | 654 mm | | 04–05 |
| Left edge → P1 stick centre | 104.7 mm | 104.4 | 14–15 |
| Stick to stick (shaft centres) | 399.5 mm | 399.6 | 01–02 |
| P2 stick → right edge (check only) | 237.5 mm | 236.4 | 16–17 |

The sides of the panel are vertical, square to the top edge, so the template is 742.7 mm wide at the top too. The top width of 735.5 mm doesn't fit with straight sides and is taken as a misreading. It made the first template slightly flared towards the player, about 4 mm per side.

Also not used: photo 06 (P2 stick → edge, 242.5 mm), where the ruler wasn't straight and photos 16–17 replace it, and photos 07, 08 and 09, where the direction of the ruler is unclear. In the stick photos the zero is set by eye on the centre of the shaft. The outline, buttons and bolts come from the two photos in `panel_template/top_photos`. `panel_template_A4_print.pdf` is the same template split into A4 pages, to print at 100 %; its captions are still in Italian.

In the model the panel origin is the middle of the screen-side edge (X right, Y towards the screen), so the panel is at Y < 0. Things that are only assumed: the holes in the sheet for the buttons (30 / 24 mm), the bolt shanks (6 mm), and the height of the coin trays (20 mm).

## Parts

| File | Qty | What it is |
|---|---|---|
| `adapter_p1.stl` | 1 | P1 adapter, 113 × 117 × 14.4 mm |
| `adapter_p2.stl` | 1 | P2 adapter, 107 × 147 × 14.4 mm |
| `adapter_p1_edge.stl` | 1 | P1 adapter, `_edge` variant (stick turned 13.4° clockwise), 120 × 121 × 14.4 mm |
| `adapter_p2_edge.stl` | 1 | P2 adapter, `_edge` variant (stick turned 13.4° counter-clockwise), 120 × 149 × 14.4 mm |
| `tab.stl` | 7 | Support tab 26.5 × 14 × 4 mm (3 for P1, 4 for P2), countersunk on the bed side. The same in both variants |
| `fit_test_p1.stl`, `fit_test_p2.stl` | 1 + 1 | 1.6 mm outline of each adapter, to test the fit before the real print |
| `fit_test_p1_edge.stl`, `fit_test_p2_edge.stl` | 1 + 1 | The same for the `_edge` variant |
| `seimitsu_adapter.py` | – | Parametric FreeCAD script that generates everything |
| `seimitsu_adapter.FCStd` | – | FreeCAD model: wood, steel sheet, adapters, screws, tabs, a stick dummy and the buttons, in place, plus the panel template group |
| `seimitsu_adapter_edge.FCStd` | – | The same model for the `_edge` variant |
| `stick_orientation.py` | – | Draws the two stick orientation diagrams from the template |
| `panel_template/` | – | 1:1 panel template (SVG, A4 PDF) and the photos it comes from |

Hardware:

- 12 × 3.5 × 25 countersunk wood screws, 6 per adapter (sides)
- 14 × 3.5 × 16 countersunk wood screws, 2 per tab

## Printing (Bambu Lab A1 mini)

- **Print the fit tests first.** They take a few minutes. Drop each one into its cut-out: it must go in without forcing, and the stick hole must be centred in the square hole. If it is mirrored or out of place, don't print the adapters. Tell me, or change the parameters.
- Adapters: the STL is already in print orientation, bottom face on the bed. PETG or PLA, 4 walls, 20 % infill.
  - The thinner area under the stick starts 2.45 mm above the bed: turn on supports "on build plate only". They are low and come off easily.
  - The screw holes are slanted 25°: they print without supports, at most slightly oval.
- Tabs: flat, countersink on the bed side. PETG if you can.

## Assembly

1. Take the sheet off. Lay the panel on a flat table with the top of the wood facing up.
2. Drop the adapter into the cut-out: it rests on the table and its top face ends up flush with the wood (0.1 mm below).
3. Drill a 2.5 mm pilot in the wood through each screw hole, then drive the 6 screws through the openings on the top face.
4. Turn the panel over and screw on the tabs: first the screw into the adapter, then the one into the wood, after a 2.5 mm pilot through the tab hole. Their position is in the FreeCAD model of the variant you print (`TabsP1`, `TabsP2`).
5. Unscrew the plate from the stick. Push the body in from below through the square hole.
6. Put the plate in the pocket from above and screw it back onto the body.
7. Put the sheet back on.

## Parameters

Everything is at the top of `seimitsu_adapter.py`:

- Fits: `LINE_HALF`, `TRACE_EXTRA` (where the wall is compared with the traced line), `WALL_CLR`, `PLATE_FIT`, `HOUSING_FIT`
- Plate height: `PLATE_PROUD`, `TOP_GAP`
- Thinner area under the stick: `PCB_CLR` (gap above the PCB), `PCB_HALF` (size)
- Width along X: `HALF_W`
- Screws: position (`SCREWS`), length, angle and head (`SCREW_*`, `HEAD_Z`, `CHANNEL_D`)
- Tabs: position (`TABS`), size and screws (`TAB_*`, `PILOT_*`)
- Positions of the buttons to avoid: `BUTTONS`
- Variants: `VARIANTS` (stick angle per player, the screws and tabs that move with it), `TURNED_HALF_W`, `MIN_HOLE_GAP`, `MIN_TAB_TO_SCREW`, `MIN_WALL`

The panel and the steel sheet have the outline of the template, and the cut-outs are the measured ones. The template parameters (`TEMPLATE_*`, button holes, bolts, coin trays) only change the reference model.
