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
| `guida_lato286_1.stl`, `guida_lato286_2.stl` | 1 each | Rail guides, 286 mm side, with jumper parking (see below) |
| `guida_lato296_1.stl`, `guida_lato296_2.stl` | 1 each | Rail guides, 296 mm side (between the terminal blocks); n.1 has the P/B jumper parking |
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
- 14 × 2-pin pieces cut from a standard 2.54 mm straight male pin header, for the jumper parking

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

## Jumper parking

Each game slot has two ground-lift jumpers (27/Gnd and e/Gnd), removed when pin 27 or e is used as button 6.
The two top rails (286 side) have two seats per slot on the face towards the rear door, next to an engraved slot number
(slot 1 = the one next to the JAMMA edge, checked on the powered board).

- Cut 14 two-pin pieces from a straight 2.54 mm header. Push each one into a seat, short pins first, plastic base flush with the face; add a drop of glue if it is loose.
- A removed jumper goes on the pins of its slot's seat, like on the board.
- Seats sit beside their slot's connector, kept away from the rail screws, so some are a few millimetres to one side. The number is always on the left of its pair when you look from the rear door.
- The P1/B1 and P2/B2 jumpers pick the key combination for switching games. You take them off only if you switch with a dedicated Game Switch button, so they get two seats marked "P/B" on bottom rail n.1, close to where they sit on the board.
- Seat size and position: `JP_*`, `PARK1..6` and `PARK_PB` in `Parametri`.

## Game Switch button

A separate small model, `tasto_game_switch.FCStd` (script `crea_tasto_freecad.py`), mounts the tactile switch used as the Game Switch button (11.4 mm body).
The switch sits above a 18 mm wooden panel. You press it from underneath through an 8 mm hole, which is covered on the underside by a black perforated metal grille that is already fixed.

- `prolunga_tasto`: the extension. It rests on the grille and passes through the hole. Above the wood it ends in a ribbed grip.
  - The 6 mm shaft can move about 1 mm each way in the hole, as well as turn.
  - A single 1.2 mm pin, 0.9 mm off-axis, goes through a grille hole and sticks out 1.5 mm, so you can find the button by touch.
  - Holding the grip, you can always bring the pin over a grille hole: the nearest hole is never more than 1.73 mm from the centre, and the pin reaches 2.05 mm.
  - The top of the grip has a round recess for the yellow square stem, with a small pin that goes into the stem's hole. The grip is 0.8 mm taller than the first print: that is the 0.8 mm cap that removed the free play at fitting.
- `linguetta_tasto`: a bridge over the switch, held by two wood screws (3–3.5 mm), with a sloped ramp between each leg and its foot. Its height includes `LG_RIALZO`, a correction found at fitting: the first print needed two 1.6 mm washers under each foot (3.2 mm), and 0.8 mm of that now comes from the taller grip, so `LG_RIALZO` is 2.4. The bridge itself is the same height as with the washers. The switch rests upside down on the extension, between the bridge legs, with no glue. The switch legs stay free on the two open sides.
- Order:
  1. Drop the extension into the hole.
  2. Turn and shift it by the grip until the pin drops into a grille hole.
  3. Put the switch on it, with the stem in the recess and the wires already soldered.
  4. Screw down the bridge, centred over the switch.
- There is a 0.4 mm gap between the back of the switch and the bridge. Pressing lifts the extension and the switch by 0.4 mm, until the switch meets the bridge and clicks. The pin moves in by about 0.65 mm.
- Measure before printing and set in `Parametri`:
  - grille hole pitch `RETE_PASSO` (3.0 from the photo, hexagonal);
  - grille thickness `RETE_SP` (1.0);
  - actuator height above the switch body `ATT_SP` (1.85 from the photo).
- The STLs are already in print orientation:
  - The bridge lies on its side.
  - The extension stands upside down, grip on the bed and pin up.

## Cable clip

`fermacavi.FCStd` (script `crea_fermacavi_freecad.py`, STL `stl/fermacavi.stl`) is a clip that holds about ten 1–1.3 mm wires flat against the wood, in one row. It measures 26.5 × 28 × 4.4 mm.

- Profile like a U on its side: a shoulder, a 1.2 mm base under the wires, and a flexible 1.4 mm arm over them. The channel is 14 × 1.8 mm.
- Two ears beside the shoulder, one on each side along the wires, each with a countersunk wood screw. They stay behind the channel, so they do not get in the way of the wires leaving the clip.
- The far side is open. The lip at the end of the arm stops 0.3 mm above the base, with straight faces, so the wires cannot slip out and the clip stays closed on its own.
- To open it, lift the tab at the tip with a fingernail; it sits 3 mm above the wood. The arm bends about 1.8 mm, enough to slide the wires in from the side. Let go and it springs back.
- Number and size of the wires: `N_CAVI`, `CAVO_D` in `Parametri`.
- Print it flat, as mounted; the STL is already oriented. The arm prints as a bridge from the shoulder to the lip, and the tab has a 45° chamfer underneath, so no supports are needed. If the lip sticks to the base, lift the tab once to free it.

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
