# JAMMA Male Fingerboard Housing

Two-piece housing for the **male end of a JAMMA extension**: a bare 56-way edge PCB (about 110 × 24.5 × 1.5 mm) with the wires soldered on both faces and covered with hot glue. Without a housing, pulling the connector out of a stiff female JAMMA socket puts all the force on the solder joints. That is how the 20 cm extension in the photos broke.

![Side 1](imgs/Jamma%20Extension%2020cm%20Male%20Side1%20-%20defective.JPG)
![Side 2](imgs/Jamma%20Extension%2020cm%20Male%20Side2%20-%20defective.JPG)

How the housing works:

- **The gold fingers stick out 10 mm** at the front. The wires leave from the open back.
- **The PCB is clamped by its two short edges.** Lips of 1.2 mm on each half go over and under the edges, and the top half's pocket is 0.1 mm shallower than the PCB so the screws squeeze it.
- **The front screws hold the PCB.** The two front screws pass through a round notch, 0.8 mm deep, in each short edge of the PCB. When you pull the housing, the steel screws pull the PCB, not the wires and not a plastic key. You make the notch by drilling through the assembled housing, so it lands exactly where the screw goes.
- **Screw columns.** Around each front screw, a solid column fills the glue space for 2.7 mm in from the PCB edge, so the screw head and the nut have plastic under them. The columns stop 0.5 mm short of the PCB faces, which leaves room for solder on pads 1/28.
- **Back stop.** The PCB's back corners rest against the end of the pocket, so pushing the connector in doesn't push the PCB into the housing.
- **Grip.** Pull with your fingers against the front of the **rear wings**, and push with your thumbs on their flat back. Grooves on the top and bottom faces help a pinch grip.
- **Funnel and snout.** Behind the PCB, the wire cavity narrows at about 36° per side: from 107.6 mm to 88 mm at the back of the body, then a 20 mm snout keeps the same angle down to a 59.4 mm exit. It guides the outer wires toward the centre, where the bundle is tied. The snout is a closed tube with 2.4 mm walls and tapers on the outside too, so the flat backs of the wings stay free for your thumbs. The edges of the exit are rounded.
- **Strain relief.** Three zip-tie bridges in each half let you tie groups of wires to the housing.
- **Inside height:** 9.5 mm, which fits PCB plus wires plus glue up to 8 mm in total (3.25 mm per side), with 0.75 mm to spare on each side.

![Sections](sections.png)

## Parts

| File | Qty | What it is |
|---|---|---|
| `bottom.stl` | 1 | Lower half, holds the nuts |
| `top.stl` | 1 | Upper half, has the PCB pocket and the screw counterbores |
| `top_vm_small.stl` | (1) | Upper half with a window for the small voltmeter (0.28", 22.5 × 10 mm display, 2 wires) |
| `top_vm_large.stl` | (1) | Upper half with a window for the large voltmeter (0.36", 22.5 × 14 mm display, 3 wires, DSN-DVM-368) |
| `jamma_male_housing.py` | – | Parametric FreeCAD script that generates everything |
| `jamma_male_housing.FCStd` | – | FreeCAD model, assembled, with the PCB and the glue volume as reference |
| 4 × M3x12 button head (ISO 7380) + 4 × M3 nuts | – | The head sits in a 6.2 × 2.1 mm counterbore |

Outside size: 136.0 × 48.5 × 14.3 mm (120.0 mm wide in front of the wings, 64.2 mm at the end of the snout). It fits the A1 mini bed.

## Preparing the PCB

1. **Trim the hot glue** along the two short edges (a 1.2 mm strip on both faces) and at the front, where the glue ends near the fingers. There the front wall leaves only 1.2 mm above and below the PCB.
2. **Clear the screw columns.** At both front corners, keep glue and wires out of a zone **2.7 mm from the short edge**, from the case front to **18 mm from the finger edge**, on both faces. Flat solder on the pads (up to 0.5 mm) is fine. Wires 1, 28, A and f must leave their pads toward the back, not toward the edge.
3. **Drill the notches through the housing** (see Assembly). Nothing to measure or file.

## Optional voltmeter

The two `top_vm_*` halves have a window in the top of the snout for a small panel voltmeter, so you can read the 5 V right at the game board end of the extension (cable losses included). Print one of them instead of `top.stl`.

- **Mounting.** Push the display through the window from inside (press fit, 0.15 mm clearance). Its PCB is wider than the display, so it stops against the inside of the top plate. A drop of hot glue holds it if the fit is loose. Insulate the back of its PCB with tape. The display stands 3.6 mm (small) or 4.6 mm (large) above the top face. Under the module, 8.5 mm (small) or 6.5 mm (large) of the 9.5 mm cavity stays free for the wire bundle, and the snout is about 70 mm wide at that point.
- **Wiring.** Both meters connect to the pads on the pin-1 end of the fingerboard, which is about 5 cm of wire.
  - Small (2 wires): red to +5 V (pin 3 or 4), black to GND (pin 1 or 2). It runs from the voltage it measures. That works at 5 V, but if the 5 V drops a lot, the reading becomes unreliable.
  - Large (3 wires): black to GND, white (measure) to +5 V, red (supply) to **+12 V** (pin 6 or F). The meter is then powered on its own and stays accurate even when the 5 V sags. Red on +5 V together with the white also works.
- **Calibration.** Set the trimmer against a multimeter before you mount the meter. Once mounted, the trimmer faces into the case.
- The window position and the module sizes are in `VOLTMETERS`, `VM_X` and `VM_Y` at the top of the script.

## Printing

| Setting | Value |
|---|---|
| Material | PETG (or PLA) |
| Layer height | 0.2 mm |
| Walls | 3–4 |
| Infill | 20–30 % |
| Supports | none |

All STLs are already in print orientation, flat outer face on the bed and cavity facing up. The pulling force runs along the layers, not across them.

## Assembly

1. Push the 4 nuts into the hex pockets on the underside of the bottom half.
2. Lay the top half upside down. Put the PCB in its pocket, component/glue side first, pushed against the back stop.
3. Close with the bottom half and tighten **only the 2 rear screws**.
4. **Drill the notches:** with a 3.0 mm drill, at low speed, drill down through each **front** screw hole. The hole guides the drill, and the drill cuts a 0.8 mm notch into the PCB edge exactly where the screw will sit. The edge pads (1, 28, A, f) are ground, so nicking them does no harm. Fibreglass dust is an irritant, so vacuum it away.
5. Open the housing, clean out the dust, tie the wire groups to the bridges if you want, and close it again.
6. Tighten all 4 M3x12 screws from the top. The front screws now pass through the PCB notches.

## Before printing: check the measurements

Measure your PCB and change these at the top of the script if they differ:

| Parameter | Default | What to measure |
|---|---|---|
| `PCB_W` | 110.0 | PCB width along the pin row (most important) |
| `PCB_L` | 24.5 | depth, finger edge to back edge |
| `PCB_T` | 1.5 | thickness |
| `FINGER_OUT` | 10.0 | how much of the PCB must stay outside |
| `GLUE_TOP` / `GLUE_BOT` | 3.25 | highest wire/glue on each face |
| `FRONT_SCREW_Y`, `SCREW_IN` | 14.5 / 0.8 | where the front screws bite the PCB edge, and how deep |

Fits: `CLR_X` / `CLR_Y` are the PCB clearances, and `SQUEEZE` is how hard the halves clamp the edges. `BOSS_R` / `BOSS_GAP` set the size of the screw columns, `FUNNEL_W` is the cavity width at the back of the body, `SNOUT_L` the snout length (0 = no snout; 10 mm gives a 73.7 mm exit, 15 mm gives 66.5 mm), `SNOUT_W` an exit width other than the one the funnel angle gives, and `EXIT_ROUND` the exit rounding. `WING`, `WING_L` and `GROOVES` set the grip.

Then run:

```bash
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" jamma_male_housing.py
```

This regenerates the `.FCStd` and both STLs and prints the main sizes, the keep-out zone and an interference check (halves, PCB, glue and screws).
