# SMT 6in1 JAMMA Switcher Wall Mount

Wall mount for the SMT Repair "6 in 1 JAMMA Switcher" board (rev 25.2, 297/286 × 176.5 mm, 1.5 mm thick), screwed to a vertical panel inside the cabinet.

- The board sits 10 mm off the wall on an open grid frame. Nothing covers the top of the board, so the connectors and DIP switches stay reachable.
- Each of the 6 game connectors has a support wall on both sides. Where a wall runs under the solder joints (about 2 mm tall), it has a 3.5 mm deep notch.
- Rail guides on the two long sides: the board slides in under a 1.5 mm lip and stops against two end stops. The fit is loose: 2.1 mm under the lip and 0.5 mm at the side. The 296 mm side has no guides where the terminal blocks are.
- The JAMMA edge (X = 0) is left free for the harness connector.

## Parts

| File (`stl/`) | Qty | What it is |
|---|---|---|
| `supporto_meta_A.stl` | 1 | Frame, JAMMA-edge half (X 0–146) |
| `supporto_meta_B.stl` | 1 | Frame, far half (X 136–297), half-lap joint with A |
| `guida_lato286_1.stl`, `guida_lato286_2.stl` | 1 each | Rail guides, 286 mm side |
| `guida_lato296_1.stl`, `guida_lato296_2.stl` | 1 each | Rail guides, 296 mm side (between the terminal blocks) |
| `supporto_fermo_fine_corsa.stl` | 2 | End stop on the X = 297 side |
| `dima_fori_A.stl`, `dima_fori_B.stl` | 1 each | Hole-check templates: print these first (see below) |

| Other files | |
|---|---|
| `supporto_switcher.FCStd` | Parametric FreeCAD model, assembled, with the board outline for reference |
| `crea_supporto_freecad.py` | Script that generates the `.FCStd` and the STLs |
| `pins_f.npy` | Solder joint positions (X, Y, diameter), taken from a rectified photo of the solder side |
| `riferimento/` | Board photos, support zones drawn over the solder side, rail cross-section, wall screw layout, and the original CadQuery script |

Every part fits the Bambu Lab A1 mini bed (180 × 180 mm).

## Hardware

- 19 × M3 heat-set inserts (Ø4 hole, 6 mm deep): 7 for the board, 10 for the guides, 2 for the end stops
- 12 × M3 screws for the guides and end stops (counterbored heads, Ø6.2), plus 7 × M3 screws for the board
- 40 × countersunk wood screws, Ø4, for the wall. They go through the flanges, never under a wall.

**Note:** the board's mounting holes were measured from a photo (±0.5 mm), scaled to the long side. That side was first taken as 296 mm; the first templates were tight along it, and the calipers gave about 297 mm, so every X taken from the photo is now scaled by 297/296 (`LUNGO_MISURATO` in the script). Expected spacings: TL–TR 279.1, BL–BR 289.9, TR–BR 169.2 mm.

## Check the mounting holes first

Before printing the frame, print the two quick templates `dima_fori_A` and `dima_fori_B` (about 14 cm³ each, 2 mm bars).
Each one has Ø2.9 pegs exactly where the frame has its M3 inserts.
Both templates include the two middle holes (Tmid, Bmid), so between them all 7 holes are covered, including the spacing across the two halves.

1. Lay the board on a template, **solder side down**, so the pegs come up through the mounting holes. The pegs sit on 5 mm posts, so the solder joints clear the bars.
2. Every peg should drop in freely. The pegs are 0.5 mm smaller than the holes, so a peg that won't go in means that hole is more than about 0.25 mm off.
3. The stop on the template (X = 0 edge on A, X = 297 edge on B) should end up about 0.5 mm from the board edge. That is the same clearance the rails and end stops use.

If a hole is off, measure how far, fix `TL_X`, `TL_Y`, … in `PARAMETRI` in the script, then regenerate. The templates, the frame inserts and the guide cut-outs all use the same values.

## Installation and assembly order

The mount goes on the inner front panel of the cabinet (the one facing the rear door, below the monitor chassis), component side towards the door. Seen from the open rear door: JAMMA edge on the right, end stops on the left, 286 mm side at the top, terminal blocks at the bottom. Game boards sit on a shelf above the power supply; the Pandora stays on the left side wall and uses one of the six slots.

The board drops in from the front, not along the rails (the solder joints would catch on the walls):

1. Heat-set inserts in all parts, on the bench.
2. Half A to the panel first (on the joint it has the lower half), then half B, 20 wood screws each.
3. End stops and the two **bottom** rails (terminal-block side).
4. Tilt the board, slip its bottom edge under the bottom rails' lip, swing it against the panel so the solder joints drop into the notches, slide it to the end stops.
5. The two **top** rails (286 side): their 6 screws go in vertically from above, so check the clearance under the monitor chassis.
6. The 7 board screws, centre hole first. Do not push the board against a rail: the rails leave 0.5 mm per side, more than the screws have in the holes.

## Editing the model

All dimensions live in the `Parametri` spreadsheet (height, wall positions `NSX1..6` / `NDX1..6`, mounting holes, rail clearances, joint, …). Change a cell and recompute (Ctrl+R).

Some choices are made by the script and do not update on recompute: which solder joints get a notch, which features belong to each half, and which side of a wall each wall screw goes on. For larger changes, edit `PARAMETRI` in the script and regenerate everything:

```bash
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" crea_supporto_freecad.py
```

## Printing

| Setting | Value |
|---|---|
| Printer | Bambu Lab A1 mini |
| Material | PETG or PLA |
| Orientation | Frame halves: wall side down (as exported). Guides: lying on their outer face. End stops: as exported. |
| Supports | none for the frame |
