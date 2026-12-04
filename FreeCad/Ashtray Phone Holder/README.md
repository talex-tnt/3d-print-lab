# Ashtray Phone Holder

A low-profile phone / tablet rest that silently takes the place of a screwed-on ashtray on a control panel, right in front of the monitor glass. It uses the same 2 screws (90 mm apart).

- **It doesn't stand out.** It is a 12.5 mm high cover plate with the footprint of the ashtray (104 × 55 mm, the ashtray is ~100 × 52) and a channel across it. Empty, it looks like a plain cover.
- **How you use it.** Stand a phone or a tablet in the channel, in portrait or landscape, and lean it back against the glass. The front lip (7 mm, with its inner face leaning back 8°) stops the bottom edge from sliding forward. The channel is open at both ends, so any width fits. The floor is 18 mm wide: devices with a thick case fit too.
- **Hidden screws.** The screws sit in the channel floor (Ø9 counterbores, heads ~0.5 mm below the floor), under the device.
- **The slope helps.** The channel floor goes down 7° towards the player, so the device slides forward until its bottom edge touches the lip. It always ends up in the same place, and the glass sets its lean.
- **Bolt underneath.** A round-head bolt (Ø12–13 mm, 2–3 mm tall) sits under the old ashtray, roughly in the middle. Its position differs from panel to panel: on one it is more than 1 cm off sideways and ~5 mm along the slope. So the plate has a wide pocket underneath: 42 × 27 × 3.6 mm, centred between the screws. It clears a bolt up to ±14 mm off-centre across the panel and ±6.5 mm along the slope (`PLAY_X`, `PLAY_Y`). The pocket leaves 1.9 mm of plastic above it, in the channel floor.
- **Left and right** are the same part: print it twice.

![Installation](install.png)

![Overview](overview.png)

![In use, leaning against the glass](in_use.png)

(The position and angle of the glass in this picture are guessed.)

![Sections](sections.png)

## Parts

| File | Qty | What it is |
|---|---|---|
| `phone_holder.stl` | 2 | The holder, one for each ashtray |
| `phone_holder.py` | – | Parametric FreeCAD script that generates the STL and the FCStd |
| `render.py` | – | Regenerates the preview images and the installation diagram (`install.png`) |
| `phone_holder.FCStd` | – | FreeCAD model |

## Before printing: check these measurements

The screw spacing (90.0 mm) was measured with a caliper. The rest is estimated from a photo:

1. **Room towards the glass:** the plate reaches 25 mm past the screw line (`PAD_BACK`), like the old plate. If there is less room, lower it.
2. **Screws:** the old screws went through ~0.8 mm of steel. Now there are 2.5 mm of plastic under the head (`UNDER_HEAD`), so they lose ~1.5 mm of grip. If they are short, use screws 3–5 mm longer. The holes are Ø4.3 mm.
3. **Bolt:** check that it sits within ±14 mm (across) / ±6.5 mm (along the slope) of the point midway between the screws. If not, raise `PLAY_X` / `PLAY_Y`.
4. **Lean angle:** it depends on how far the glass is: the device's bottom edge is ~35–40 mm from the back edge of the plate. If a phone ends up too reclined, you can move the channel towards the glass with `CH_Y`. The screws must stay inside the floor: the channel goes from `CH_Y - 9` to `CH_Y + 9`.

## Printing (Bambu Lab A1 mini)

| Setting | Value |
|---|---|
| Material | PETG or PLA, colour matched to the panel (or black/silver like the old ashtray) |
| Orientation | flat on the base, as exported |
| Layer height | 0.2 mm (0.12 mm for a smoother hump) |
| Walls | 3 |
| Infill | 15–20 % |
| Supports | none |

## Installation

1. Unscrew the ashtray.
2. Put the holder in its place, with the tall rounded lip **towards the player** and the low side towards the glass. The bolt in the middle goes into the pocket underneath: the plate must sit flat without rocking.
3. Screw it down with the 2 screws, in the bottom of the channel.
4. Optional: put a strip of thin felt in the channel, and a soft pad where the device touches the glass.

## Changing the design

All dimensions are parameters at the top of `phone_holder.py`:

- **Footprint:** `PAD_W`, `PAD_FRONT`, `PAD_BACK`.
- **Lip height:** `LIP_Z` (with `FLOOR_Z`).
- **Channel width:** `CH_W`.
- **Hook of the lip:** `UNDERCUT`.
- **Rounding:** `RIM_R`, `CH_R`, `EDGE_R`.

Then run:

```bash
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" phone_holder.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render.py
```
