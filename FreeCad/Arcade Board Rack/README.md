# Arcade Board Rack

Holds JAMMA boards standing up on the cabinet floor: up to 3 CPS1 (Street Fighter II, plexiglass case) and 3 System 12 (Tekken 3, printed case) side by side, about 52 cm wide in all.

Two chipboard battens (19.5 × 70 mm, standing on edge) run from side to side across the cabinet. One is just in front of the boards and one just behind them. Each batten rests on the top edge of the plywood ledges that run along both sides of the floor. Each board stands on the floor and is held at both ends by a holder that hangs from a batten and grips the board end over 17 cm of height. The saddles are screwed into the top edge of the ledges; nothing else touches the cabinet, and the battens lift out from above.

3D model of the whole rack in the cabinet (proposal F): https://claude.ai/artifact/RKNv8LJSX7Ce8P7jHW3PnQ

This folder will hold all the printed parts. Done so far:

| Part | Status |
|---|---|
| Batten saddle modules (4 per ledge) | ✅ `scripts/batten_saddle.py` |
| Dock strips screwed to the batten (6 and 4 docks) | ✅ `scripts/dock_strip.py` |
| Board holders (CPS1, System 12) | ✅ `scripts/board_holder.py` |
| Whole rack assembled in the cabinet | ✅ `scripts/assembly.py` → `rack_assembly.FCStd` |

## Batten saddle modules

A row of modules along the top edge of each plywood ledge holds the ends of the battens.

- **Modules of 4 pockets,** 20.1 mm wide (batten 19.5 + 0.6 play), with 4 mm ribs. Each module has a rib at one end only and is open at the other: laid end to end, the next module's rib closes the last pocket, so the pockets repeat every 24.1 mm along the whole row. The **end module** has one more rib and closes the row.
- **Row on each ledge (front to back):** a module holding the front batten, 2 central modules, a module holding the back batten: 389.6 mm. The central modules are spacers: lay them on the ledge, butt the two outer modules against them and screw those down; the centrals can stay or come out. One more central module puts the battens 96.4 mm (4 pockets) further apart, for longer boards. The rows do not need to fill the ledge; in the assembly they start 96.4 mm from the front wall (`ROW_START`).
- **End module:** it closes the open end of the row. On the right ledge it is the front module; on the left ledge, where the modules are turned round, it is the back one.
- **Battens:** the front batten in pocket 1 of the front module (centre 110 mm from the front wall), the back one in pocket 3 of the back module, 14 pockets further (448 mm). The holders are sized for that distance (`BATTEN_STEPS` in `board_holder.py`).
- **Pockets** are 66 mm deep, 4 mm less than the batten, open on top and towards the middle of the cabinet, with chamfered mouths. A 3 mm wall at the wall side stops the batten, so both ends of a batten sit the same way.
- **On the ledge:** the module sits on the 17 mm plywood edge and is fixed with 2 vertical 3.5 × 25 mm countersunk wood screws into the edge, in the floor of pockets 1 and 3 (flush: the batten rests on them). No skirt (`SKIRT_H = 0`); set `SKIRT_H` > 0 to get a skirt down the inner face instead. It can also be screwed to the cabinet side wall: 2 horizontal countersunk holes through the 3 mm wall at the back of pockets 1 and 3, halfway up (Z 37 mm, `WALL_SCREW_POCKETS`, `WALL_SCREW_Z`). The heads sit flush, so the batten end still rests on the wall. Use 3.5 × 16 mm screws there, not 25 mm: 13 mm go into the wall, so they do not come out the other side of an 18 mm panel.
- **Size:** 17.3 × 96.4 × 70 mm (end module 100.4 long), about 41 cm³.

![Sections](imgs/sections.png)

## Dock strips

Screwed flat on the face of a batten, the face towards the boards. Each dock is a vertical dovetail socket, open on top and closed at the bottom. A board holder, printed for its own board, has two matching tongues that go into two docks: it slides in from above and rests on the socket floor. To change a board you lift its holders out and drop the new ones in; the strips stay where they are.

- **Two sizes:** 6 docks (150 mm, the most that fits the A1 mini bed comfortably) and 4 docks (100 mm). The docks are 25 mm apart and sit 12.5 mm from the strip ends, so strips laid end to end keep the 25 mm pitch. The strips can go anywhere along the batten.
- **Dovetail:** 10 mm wide at the front, 16 mm at the back, 5 mm deep; its sides lean 31°, so it prints without supports. `tongue_profile()` in the script gives the matching tongue, with 0.1 mm play per face (chosen with the test print).
- **Strip:** 70 mm tall, as tall as the batten: lined up flush with its top and bottom edges, it goes on straight. 8.5 mm thick, 4 mm floor under the sockets.
- **Fixing:** 1 countersunk 4 × 16 chipboard screw at the back of each socket. A holder's tongue covers the head when the dock is used. The screw goes 12.5 mm into the 19.5 mm chipboard, so it does not come out the other side.
- **How many:** a CPS1 sits centred on a dock, a System 12 half way between two (see the tongues below), so boards are 100 mm apart between two CPS1, 87.5 between a CPS1 and a System 12, 75 between two System 12. The 6 boards take 511 mm: per batten, 3 strips of 6 and 1 of 4 end to end (550 mm, centred), 6 + 2 strips in all. You can also use fewer and put them only where the boards are.

![Dock strip](imgs/dock_sections.png)

## Board holders

One at each end of a board. The two tongues drop into two docks; below it a vertical channel grips the end edge of the board, from the top of the strip (219 mm above the cabinet floor) down to 44 mm above the floor. The board stands on the floor: held at both ends over 175 mm of height, its foot cannot move. Each board has its own pair of holders, so a new board only needs a new pair.

- **Channel:** seat = board thickness + 3 (1 mm play + 1 mm self-adhesive felt on each wall), 6 mm walls reaching 30 mm over the board, 5 mm plate the board end rests against, 3 mm chamfer on top of the walls so the board drops in easily.
- **Distance from the strip:** the battens are 14 saddle pockets apart (337.4 mm), so 300.9 mm separate the two strip faces. The System 12 (266.4 mm) gets 16.3 mm at each end (1 mm of it is play); the CPS1 is 19 mm shorter and is centred too: 26 mm at one end (`cps1`), 22 mm at the other (`cps1_short`, `CPS1_SHORT`). With two `cps1` holders the real board pushed the battens apart (they bent), so one end gets the short holder, which gives 4 mm more room; if the board is then loose, put a shim on the stop. The JAMMA edge is at a different place on every PCB anyway, so lining up the board heads would gain nothing.
- **Two tongues,** in two docks, so the holder cannot twist: on the CPS1 holders 50 mm apart (the dock in between stays free), on the System 12 holder in two neighbouring docks, 25 mm apart (`TONGUES` in `HOLDERS`). Same profile as the docks (`tongue_profile()` from `dock_strip.py`). Their underside slopes up at 45° from the plate, so the holder prints standing up without supports; each rests on the socket floor along its front edge.
- **Height:** 175 mm (`MAX_H`), the most that prints comfortably on the A1 mini. The ledge top is ~145 mm above the floor (`LEDGE_H`), so the holder cannot reach the floor; it does not need to.
- **System 12 connector end (`holder_s12_io.stl`):** one end of the System 12 case (`printables/namco_system_12_case_4p_re.3mf`, 266.4 × 224.5 × 49) has an opening in the top half with 2 VGA, 4 RCA, USB and a knob, sticking out 6–7 mm. That end gets the `s12_io` holder: its stop plate has a slot over the opening (2.5 mm margin, `IO_BANDS`, `IO_MARGIN`), open all the way up. So the board still drops in from above with the holders already in their docks: the connectors slide down the slot and end up in the hollow behind it (11 mm from the case end to the plate on the strip). The script checks that 7 mm of connectors clear the holder in place and all the way up, wherever the board sits in its play. The case end rests on what is left of the stop: a 10 mm bar on the bottom-half side over the full height, and the outer side below the RCA. The slot is straight up, so the holder still prints standing without supports. It assumes the board stands JAMMA side up (the long open face of the case on top); seen from the holder, the case top face (hex vents, power socket) is then on the right. The other end gets the plain `s12` holder. The cables cannot stay plugged in: there is no room for the plugs.
- **CPS1 feet:** the plexi case is 68.5 mm across the plates, 77.5 with the feet. The CPS1 holder is 83.5 wide, so CPS1 boards side by side do not touch. The feet are less than 1 cm from the corners, and the holder spans 44–219 mm above the floor, so it never reaches them: no notch needed.

| Holder | Qty | Seat | Size (W × D × H) |
|---|---|---|---|
| `holder_s12.stl` (System 12 case 266.4 × 224.5 × 49), plain end | 3 | 52 | 64 × 51 × 175 |
| `holder_s12_io.stl`, connector end | 3 | 52 | 64 × 51 × 175 |
| `holder_cps1.stl` (CPS1 plexi 320 × 247 × 68.5) | 3 | 71.5 | 83.5 × 61 × 175 |
| `holder_cps1_short.stl`, other end, stop 4 mm closer to the strip | 3 | 71.5 | 83.5 × 57 × 175 |

![Board holders](imgs/holder_sections.png)

## Parts

| File | Qty | What it is |
|---|---|---|
| `stl/batten_saddle.stl` | 6 | Saddle module, standing on its floor: per ledge 2 central + 1 outer |
| `stl/batten_saddle_end.stl` | 2 | End module, 1 per ledge: front on the right, back on the left |
| `scripts/batten_saddle.py` | – | Parametric FreeCAD script that generates the STL |
| `scripts/render.py` | – | Regenerates `imgs/sections.png` |
| `stl/dock_strip_6.stl` | 6 | Strip of 6 docks, lying on its back face |
| `stl/dock_strip_4.stl` | 2 | Strip of 4 docks, one per batten |
| `scripts/dock_strip.py` | – | Parametric FreeCAD script for both strips (and the tongue profile for the holders) |
| `scripts/render_dock.py` | – | Regenerates `imgs/dock_sections.png` |
| `stl/holder_*.stl` | 12 | Board holders for 3 + 3 boards (table above), standing as they print |
| `scripts/board_holder.py` | – | Parametric FreeCAD script for the holders |
| `scripts/render_holder.py` | – | Regenerates `imgs/holder_sections.png` |
| `stl/test/test_dock_3.stl`, `test_tongue_c01/02/03.stl` | 1 each | Quick dovetail fit test: a 3-dock strip and two-tongue plates with 0.1 / 0.2 / 0.3 mm play per face (1–3 notches on the top edge). Set `TONGUE_CLR` in `dock_strip.py` to the one that fits, then run `board_holder.py` |
| `scripts/test_dovetail.py` | – | Generates the test pieces |
| `scripts/assembly.py` | – | Builds the whole rack in the cabinet from the three part scripts |
| `rack_assembly.FCStd` | – | The only FreeCAD model: every part, assembled in the cabinet |

Felt: self-adhesive, 1 mm, on the inner walls of the holders.

Hardware: 1 countersunk chipboard screw 4 × 16 mm per dock (44 for 6 strips of 6 and 2 of 4); 8 × countersunk wood screws 3.5 × 25 mm for the outer saddle modules (2 each; 8 more to screw the central ones too). Optional: countersunk wood screws 3.5 × 16 mm into the cabinet side walls, 2 per saddle module.

## Assembly

`assembly.py` loads the three part scripts and places every part in the cabinet: floor, side ledges, 2 battens, 2 rows of 4 saddle modules, 8 dock strips, 6 boards (as boxes) and 12 holders, each kind in its own group. It checks that no two parts overlap and writes `rack_assembly.FCStd`. The part scripts write only their STLs, so there is one FreeCAD model, not one per part.

Axes: X across the cabinet (+X = left as seen from the door), Y towards the front wall, Z up; origin on the floor, centred, on the line of the System 12 heads (the CPS1 boards, centred between the battens, start 9.7 mm further back); the System 12 connector ends are at the back. Board centres, from the right: −212.5, −112.5, −12.5 (CPS1), +75, +150, +225 (System 12) mm. Cabinet measured inside: 665 mm wall to wall (`INNER_W`, the outer faces of the ledges) and 565 mm deep (`FLOOR_D`). Between the ledges there are 631 mm; the 6 boards take 511. Battens: 657 mm long. Head line of the System 12 boards 145 mm from the front wall.

Run with `freecadcmd scripts/assembly.py`. Colours are not saved when the file is built headless.

## Before printing: check these measurements

1. **Ledge thickness:** about 17 mm (`LEDGE_T`). Measure it with a caliper at the points where the saddles will go.
2. **Batten thickness:** 19.5 mm (`BATTEN_T`). Chipboard varies a little: if the batten is tight in a test print, raise `BATTEN_CLR`.

## Print list (6 boards: 3 CPS1 + 3 System 12)

Folders: `stl/` parts to print, `stl/test/` fit-test pieces, `imgs/` section drawings, `scripts/` the FreeCAD scripts (run them from anywhere: they write into these folders); `rack_assembly.FCStd` stays at the top.

- [x] `stl/test/test_dock_3.stl` + `test_tongue_c01.stl` – fit test (done: 0.1 mm fits, `TONGUE_CLR = 0.1`)
- [x] `stl/batten_saddle_end.stl` × 2 – 1 per ledge
- [x] `stl/batten_saddle.stl` × 6 – per ledge 1 outer + 2 central
- [ ] `stl/dock_strip_6.stl` × 6 – 3 per batten
- [ ] `stl/dock_strip_4.stl` × 2 – 1 per batten
- [ ] `stl/holder_s12.stl` × 3 – plain end of each System 12 (2 printed)
- [ ] `stl/holder_s12_io.stl` × 3 – connector end of each System 12 (VGA / RCA / USB slot)
- [ ] `stl/holder_cps1.stl` × 3 – one end of each CPS1
- [ ] `stl/holder_cps1_short.stl` × 3 – other end of each CPS1 (4 mm more room)

Total: 28 parts (plus the test pieces). Print one holder first and slide it into a strip: the real tongues are 66 mm long, the test ones 21 mm.

## Printing (Bambu Lab A1 mini)

| Setting | Value |
|---|---|
| Material | PETG (PLA is fine too: the load is small) |
| Orientation | as exported. Saddle modules: standing on the floor, pockets open upwards. Dock strip: lying on its back face, sockets open upwards. Holders: standing, channel open upwards |
| Layer height | 0.2 mm |
| Walls | 4 |
| Infill | 30 % (holders: 15–20 % gyroid is enough, they are large) |
| Supports | none (the dovetail sides lean 31°) |

## Changing the design

All dimensions are parameters at the top of `batten_saddle.py`, `dock_strip.py` and `board_holder.py`. Then run:

```bash
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" scripts/batten_saddle.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" scripts/render.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" scripts/dock_strip.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" scripts/render_dock.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" scripts/board_holder.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" scripts/render_holder.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" scripts/assembly.py
```
