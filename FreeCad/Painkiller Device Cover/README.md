# Painkiller Device Cover

A replica of the snap-on front cover of a handheld stimulator remote (Curonix PDBT-869-2A). The new cover is **longer at the USB end (~100.5 mm instead of 81.7)**, so it also covers the micro-USB → USB-C adapter (deleyCON) that stays plugged into the device.

- **Like the original:** seen from the end, the face is a wide arch (R 95) across the width that turns down into the long walls through big rounded shoulders (R 4.5); along the length it is straight, with rounded ends. The inside follows it at 1.6 mm. The open middle of the antenna end is an arch with rounded top corners. This shape was fitted to an end photo of the original. On it sits a raised ellipse (66 × 47.8, 5.3 high) around the 3 buttons (+, power, −), with a ring around the power button. Its profile is convex all the way: crisp at the base, rounded over the top where the button openings are. Side walls with small hooks snap behind the step on the device sides: 4 at the corners, and 4 flexible tabs under the slots in the plate. The tabs reach 2.0 mm inwards instead of the original's ~1.0, so they still grip if the print comes out slightly wide. The antenna end is open in the middle, like the original.
- **The extension:** the cover goes on from its full width, with no step at the joint, up to 0.5 mm before the adapter's USB-C face. It is solid and strongly rounded. Seen from the front, its far corners have a radius of 14 mm. Underneath, its lower edges go from almost square at the joint (like the walls) to R 8 at the tip, so around the adapter it is almost round. Inside, a closed tunnel (top, sides and floor) holds the adapter. The tunnel entry at the far end has a small chamfer, and the USB-C cable plugs in as before.

## Fitting it

The tunnel is closed underneath, so the cover can't drop over an adapter that is already plugged in. Fit it in this order:

1. Unplug the adapter from the device.
2. Snap the cover onto the device.
3. Push the adapter into the tunnel from the far end, micro-USB first, until it plugs into the device. The tunnel guides it.

To take the cover off, first pull the adapter out. It sticks out 0.5 mm: pull it with a fingernail or by the cable. If that is too hard to grip, raise `HOOD_SHORT`, so the adapter sticks out more.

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

The main sizes of the original cover were measured with a caliper (photos in `new/`): 81.7 × 53.9, depth 12.1 (17.4 with the dome), wall 1.6, hook 1.1, end opening 33.0, straight part of the ends 43.0, slots (10.0 long, 37.9 / 57.8 apart), ring 20.4. The rest is estimated from photos: it is orange in `schema.png`. Still to check:

1. **The orange numbers in `schema.png`**, especially the button opening and the dome, which must clear the buttons.
2. **Height of the straight part of the long walls**, from the bottom of the hooks to where the rounded shoulder starts. The model has 4.8 (12.1 in the middle of the face). If it differs, change `SHOULDER_R` or `ARCH_R`. The inside follows the same shape: the device is assumed to be curved like the cover.
3. **Adapter:** width `ADP_W` 12.4, thickness `ADP_T` 6.5, how far it sticks out past the device end `ADP_OUT` 21. Also `ADP_TOP` −2.4: how far its front face sits below the device's button face (lay a ruler across the button face and measure down to the adapter).
4. If the adapter is not centred across the device, set `ADP_Y`.

Points 3 and 4 matter most: the tunnel is closed and has to line up with the micro-USB port (clearance 0.4 mm at the sides and top, 0.3 mm underneath).

If in doubt, print it once in PLA as a fit test.

## Printing (Bambu Lab A1 mini)

| Setting | Value |
|---|---|
| Material | TPU 95A (forgiving fit, snaps on easily) or PETG |
| Orientation | open side down (wall edges on the bed), as exported: the button face comes out clean |
| Layer height | 0.16–0.2 mm |
| Walls | 3 |
| Infill | 20 % |
| Supports | yes, tree, **on build plate only**: they hold up the plate inside the walls and the rounded underside of the extension. The tunnel top bridges 13 mm and needs none. |

## Changing the design

All dimensions are parameters at the top of `device_cover.py`:

- **Outside of the original:** `COVER_L`, `COVER_W`, `COVER_H`, `TOTAL_H`, `END_FLAT`, `END_GAP`, `WALL`. The inside, the corner radius and the depth to the hooks are worked out from these.
- **Face:** `PLATE`, `ARCH_R` (arch across the width), `SHOULDER_R` (shoulders into the long walls), `END_R` (rounded ends), `GAP_R` (corners of the end opening). The shell is a loft of cross-sections along the length, the extension included.
- **Hooks and slots:** `LIP_T`, `LIP_IN` (corner hooks), `TAB_LIP_IN` (side tabs), `CORNER_HOOK`, `SLOT_OUT`, `SLOT_INN`, `SLOT_D`.
- **Buttons:** `OPEN`, `RING_OUT`, `RING_BAND`, `BRIDGE_W`, `LOBE_R`, and the raised ellipse `DOME_BASE`, `DOME_N` (profile), `DOME_SKIN`.
- **Extension:** `ADP_*` (adapter: its length `ADP_OUT` sets how long the cover gets), `HOOD_*` and `TUNNEL_R` (tunnel), `EXT_PLAN_R`, `EXT_BOT_R`, `EXT_TIP_R` (rounding). `BUILD_EXTENSION = False` builds the plain replica.

Then run:

```bash
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" device_cover.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" schema.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" compare.py
```
