# SMT 6in1 JAMMA Switcher Wall Mount

Wall mount for the SMT Repair "6 in 1 JAMMA Switcher" board (rev 25.2, 296/286 × 176.5 mm, 1.5 mm thick), screwed to a vertical panel inside the cabinet.

- The board sits 10 mm off the wall on an open grid frame. Nothing covers the top of the board, so the connectors and DIP switches stay reachable.
- Each of the 6 game connectors has a support wall on both sides. Where a wall runs under the solder joints (about 2 mm tall), it has a 3.5 mm deep notch.
- Rail guides on the two long sides: the board slides in under a 1.5 mm lip and stops against two end stops. The fit is loose: 2.1 mm under the lip and 0.5 mm at the side. The 296 mm side has no guides where the terminal blocks are.
- The JAMMA edge (X = 0) is left free for the harness connector.

## Parts

| File (`stl/`) | Qty | What it is |
|---|---|---|
| `supporto_meta_A.stl` | 1 | Frame, JAMMA-edge half (X 0–146) |
| `supporto_meta_B.stl` | 1 | Frame, far half (X 136–296), half-lap joint with A |
| `guida_lato286_1.stl`, `guida_lato286_2.stl` | 1 each | Rail guides, 286 mm side |
| `guida_lato296_1.stl`, `guida_lato296_2.stl` | 1 each | Rail guides, 296 mm side (between the terminal blocks) |
| `supporto_fermo_fine_corsa.stl` | 2 | End stop on the X = 296 side |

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

**Note:** the board's mounting holes were measured from a photo (±0.5 mm). Check them with calipers before printing. Expected spacings: TL–TR 278.2, BL–BR 288.9, TR–BR 169.2 mm.

## Editing the model

All dimensions live in the `Parametri` spreadsheet (height, wall positions `NSX1..6` / `NDX1..6`, mounting holes, rail clearances, joint, …). Change a cell and recompute (Ctrl+R).

Some choices are made by the script and do not update on recompute: which solder joints get a notch, which features belong to each half, and which side of a wall each wall screw goes on. For larger changes, edit `PARAMETRI` in the script and regenerate everything:

```bash
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd crea_supporto_freecad.py
```

## Printing

| Setting | Value |
|---|---|
| Printer | Bambu Lab A1 mini |
| Material | PETG or PLA |
| Orientation | Frame halves: wall side down (as exported). Guides: lying on their outer face. End stops: as exported. |
| Supports | none for the frame |
