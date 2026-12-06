# Pandora Base Plate

A flat plate that a Pandora box (Pandora DX / Saga Plus) is screwed onto. It replaces the thin hardboard panel the box came on (~185 × 120 × 3 mm).

- **Size:** 176 × 130 × 4 mm. It is a bit narrower than the old panel so it fits the A1 mini bed (180 × 180).
- **Rounded:** 8 mm corners seen from above, 1.5 mm rounding on the top edge, 0.4 mm chamfer on the bottom edge (against elephant foot).
- **Side notches:** a 5 mm deep, 40 mm long notch in the middle of each short side, through the whole thickness, with 2 mm rounded corners (`NOTCH_D`, `NOTCH_L`, `NOTCH_R`).
- **Edge thickness:** in the 5 mm band along the short sides (notches included) the plate is 4.0 mm thick from 1.5 mm in, and at least 3.6 mm from 0.5 mm in. Only the outer half millimetre, inside the top rounding and the bottom chamfer, is thinner. `base_plate.py` prints these values.
- **2 M3 screws:** they go down through the box's corner holes, at opposite corners of a 132 × 73 mm rectangle (back-left and front-right, ~151 mm apart). Under the plate, a hex pocket holds an M3 nut for each screw.
- **Symmetric:** the hole pattern is centred, so the plate can go either way round (rotated 180°). Only flipping it over matters: the nut pockets go underneath.

![Sections](sections.png)

## Parts

| File | Qty | What it is |
|---|---|---|
| `base_plate.stl` | 1 | The plate |
| `base_plate.py` | – | Parametric FreeCAD script that generates the STL and the FCStd |
| `render.py` | – | Regenerates `sections.png` |
| `base_plate.FCStd` | – | FreeCAD model |

Hardware: 2 × M3 screws (box height + 4 mm plate: check the length of the old ones), 2 × M3 hex nuts.

## Before printing: check these measurements

1. **Hole rectangle:** 132 × 73 mm, measured with a ruler. Check it with a caliper, centre to centre (`HOLES_X`, `HOLES_Y`).
2. **Which diagonal:** seen from above with the connectors towards you, the holes are back-left and front-right. If the box has them the other way, swap the sign of `HOLES_X`.
3. **Box position:** the holes are centred on the plate. To move the box (e.g. more margin on the connector side), use `HOLES_DX` / `HOLES_DY`.

## Printing (Bambu Lab A1 mini)

| Setting | Value |
|---|---|
| Material | PLA or PETG |
| Orientation | flat on the bed, as exported (nut pockets on the bed) |
| Layer height | 0.2 mm |
| Walls | 3 |
| Infill | 15–20 % |
| Supports | none (the hole over each nut pocket is a short bridge) |

## Installation

1. Press the 2 M3 nuts into the hex pockets underneath (a drop of glue keeps them from falling out).
2. Put the box on the plate and screw it down through its corner holes.

## Changing the design

All dimensions are parameters at the top of `base_plate.py` (`PLATE_W`, `PLATE_D`, `PLATE_T`, `CORNER_R`, `TOP_R`, holes and nuts). Then run:

```bash
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" base_plate.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render.py
```
