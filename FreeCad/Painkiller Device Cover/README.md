# Painkiller Device Cover

A replica of the snap-on front cover of a handheld stimulator remote (Curonix PDBT-869-2A). The new cover is **longer at the USB end (~100.5 mm instead of 81.7)**, so it also covers the micro-USB → USB-C adapter (deleyCON) that stays plugged into the device.

- **Like the original:** seen from the end, the face is a wide arch (R 95) across the width that turns down into the long walls through big rounded shoulders (R 4.5); along the length it is straight, with rounded ends. The inside follows it at 1.6 mm. The open middle of the antenna end is an arch with rounded top corners. This shape was fitted to an end photo of the original. On it sits a raised ellipse (66 × 47.8, 5.3 high) around the 3 buttons (+, power, −), with a ring around the power button. Its profile is convex all the way: crisp at the base, rounded over the top where the button openings are. Side walls with small hooks snap behind the step on the device sides: 4 at the corners, and 4 flexible tabs under the slots in the plate. The tabs reach further inwards than the original's ~1.0, so they still grip if the print comes out slightly wide: 2.0 mm on the USB half, 3.0 mm on the antenna half, where the cover lifted. The antenna end is open in the middle, like the original.
- **The extension:** the cover goes on from its full width, with no step at the joint, just past the adapter's USB-C face. It is solid and strongly rounded. Seen from the front, its far corners have a radius of 14 mm. Past the device end its underside drops 3.5 mm below the walls and takes the same shape as the face, upside down (arch R 95 and shoulders R 4.5), like the device's own back. It starts with a small step right at the device end, flush with the device's back, and blends in over 5 mm. That leaves a thick floor under the adapter, which sits low, towards the device's back. Inside, a closed tunnel (top, sides and floor) holds the adapter. At the far end a 1.5 mm stop wall catches 1 mm of each side of the adapter's USB-C face, so the adapter stays in when the cable is pulled. Its 10.4 mm opening, chamfered outside, lets the USB-C plug through to the adapter.

## Fitting it

The stop wall at the far end keeps the adapter from coming out that way, so it goes in from the inside:

1. Plug the adapter into the device.
2. Put the cover on, adapter end first: the cover flexes enough for the adapter to slip into the tunnel, up to the stop wall. Then snap the rest down.

To take it off, unclip the cover (antenna end first) and lift it off the adapter the same way.

If the USB-C plug's plastic body is wider than the opening, the plug can't reach the adapter fully: widen `STOP_W` (up to about 11.4, which still catches 0.5 mm per side).

![Overview](overview.png)

![On the device](on_device.png)

![Sections](sections.png)

![Dimensioned drawing](schema.png)

![Model next to the photos](compare.png)

`schema.png` (also `schema.pdf`) has every dimension on it, with Italian labels. Green: measured on the original with a caliper. Orange: estimated from photos. The orange contour lines show the height of the face every 1 mm. Grey: worked out from other measurements, or a design choice.

(Device and adapter in the pictures are grey/black dummies built from the estimated sizes.)

## Parts

| File | Qty | What it is |
|---|---|---|
| `device_cover.stl` | 1 | The extended cover |
| `device_cover.py` | – | Parametric FreeCAD script that generates the STL and the FCStd |
| `render.py` | – | Regenerates the preview images |
| `schema.py` | – | Regenerates the dimensioned drawing (`schema.png`, `schema.pdf`) |
| `compare.py` | – | Renders the plain replica from the viewpoints of the photos, next to them (`compare.png`) |
| `device_cover.FCStd` | – | FreeCAD model |
| `IMG_*.JPG` | – | Reference photos of the original cover, with a ruler (local only, not in the repo) |
| `new/IMG_*.JPG` | – | Caliper measurements of the original cover (local only, not in the repo) |

## Before printing: check these measurements

The main sizes of the original cover were measured with a caliper (photos in `new/`): 81.7 × 53.9, depth 12.1 (17.4 with the dome; the model's dome is 1.6 mm lower, `DOME_LOWER`: the first print left about 1 mm too much room over the buttons, and the dome skin is now 1.2 thick instead of 1.8, taken off the top), wall 1.6, hook 1.1, end opening 33.0, straight part of the ends 43.0, slots (10.0 long, 37.9 / 57.8 apart), ring 20.4. The rest is estimated from photos: it is orange in `schema.png`. Still to check:

1. **The orange numbers in `schema.png`**, especially the button opening and the dome, which must clear the buttons.
2. **Height of the straight part of the long walls**, from the bottom of the hooks to where the rounded shoulder starts. The model has 4.8 (12.1 in the middle of the face). If it differs, change `SHOULDER_R` or `ARCH_R`. The inside follows the same shape: the device is assumed to be curved like the cover.
3. **Adapter:** width `ADP_W` 12.4, thickness `ADP_T` 6.5, how far it sticks out past the device end `ADP_OUT` 21. Also `ADP_TOP` −3.2: how far its front face sits below the device's button face (lay a ruler across the button face and measure down to the adapter). −2.4 was too high: the adapter could not line up with the port. −3.2 matches the end photo of the device: the micro-USB centre is about 6.4 mm below the button face, centred across the width. The tunnel leaves 1 mm of play above and below the adapter (`HOOD_CLR_T`, `HOOD_CLR_B`) in case the measurement is off: the micro-USB plug centres it by itself, and a shim can take up the play.
4. If the adapter is not centred across the device, set `ADP_Y`.

Points 3 and 4 matter most: the tunnel is closed and has to line up with the micro-USB port (clearance 0.4 mm at the sides and top, 0.3 mm underneath).

If in doubt, print it once in PLA as a fit test.

## Printing (Bambu Lab A1 mini)

| Setting | Value |
|---|---|
| Material | TPU 95A (forgiving fit, snaps on easily) or PETG |
| Orientation | open side down, as exported: the button face comes out clean. The extension's underside is the lowest point and touches the bed; the wall edges are 3.5 mm above it |
| Layer height | 0.16–0.2 mm |
| Walls | 3 |
| Infill | 20 % |
| Supports | yes, tree, **on build plate only**: they hold up the plate inside the walls and the wall edges (3.5 mm above the bed). The tunnel top bridges 13 mm and needs none. |

## Changing the design

All dimensions are parameters at the top of `device_cover.py`:

- **Outside of the original:** `COVER_L`, `COVER_W`, `COVER_H`, `TOTAL_H`, `END_FLAT`, `END_GAP`, `WALL`. The inside, the corner radius and the depth to the hooks are worked out from these.
- **Face:** `PLATE`, `ARCH_R` (arch across the width), `SHOULDER_R` (shoulders into the long walls), `END_R` (rounded ends), `GAP_R` (corners of the end opening). The shell is a loft of cross-sections along the length, the extension included.
- **Hooks and slots:** `LIP_T`, `LIP_IN` (corner hooks), `TAB_LIP_IN` (side tabs on the USB half), `TAB_LIP_IN_ANT` (side tabs on the antenna half, 3.0: 1 mm longer because the cover lifted there), `CORNER_HOOK`, `SLOT_OUT`, `SLOT_INN`, `SLOT_D`.
- **Buttons:** `OPEN`, `RING_OUT`, `RING_BAND`, `BRIDGE_W`, `LOBE_R`, and the raised ellipse `DOME_BASE`, `DOME_N` (profile), `DOME_SKIN`, `DOME_LOWER`.
- **Extension:** `ADP_*` (adapter: its length `ADP_OUT` sets how long the cover gets), `HOOD_*` and `TUNNEL_R` (tunnel), `EXT_PLAN_R`, `EXT_TIP_R` (rounding), `EXT_BELOW`, `EXT_BLEND`, `EXT_STEP` (underside). `BUILD_EXTENSION = False` builds the plain replica.

Then run:

```bash
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" device_cover.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" schema.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" compare.py
```
