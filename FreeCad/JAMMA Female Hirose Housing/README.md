# JAMMA Female Hirose Housing

Two-piece housing for the **female end of a JAMMA extension**: a Hirose-style 56-way edge connector with eared ends, with the wires soldered to its back. This end goes on the game board. An optional panel voltmeter on top shows the 5 V that actually reaches the game board, after the cable losses.

It is the companion of the [JAMMA Male Fingerboard Housing](../JAMMA%20Male%20Fingerboard%20Housing/) and shares its features: a funnel and snout for the wires, rear wings, grip grooves, zip-tie bridges, engraved side labels and the same screws.

The connector interface (body room, ear slot, front stops) comes from [Straight JAMMA harness housing (Hirose ver)](../Straight%20JAMMA%20harness%20housing%20(Hirose%20ver)%20-%206613811%20-%20FIXED/) by TDLinux ([thing:6613811](https://www.thingiverse.com/thing:6613811), CC BY), which fits the connector. The rest of the housing is new.

How the housing works:

- **The connector ears sit in a slot** 6.7 mm wide that runs across the whole housing and is open on the sides, as in the TDLinux housing. When you unplug, the 5.6 mm **front stops** in front of the ears take the pull. When you plug in, the walls behind the ears take the push.
- **Connector room:** 119 × 11.4 mm, 20 mm deep from the mouth. Behind it the cavity is 12 mm high, which leaves room for the solder cups and the wires.
- **Funnel and snout.** From 32 mm behind the mouth, the wire cavity narrows at 36° per side, the same angle as the male housing: from 119 mm down to 98.7 mm at the back of the body, then through a 20 mm snout to a 69.6 mm exit. The exit edges are rounded.
- **Front cove.** The two front corners are cut away with a concave curve, so at the mouth the housing is only 121.4 mm wide (1.2 mm of wall beside the connector) and reaches its full 136.2 mm width 3 mm further back. It takes less room right where the housing meets the game board, next to other edge fingers. In front of the ears there is still at least 2.7 mm of front stop (5.6 mm at their inner end).
- **Grip.** Pull with your fingers on the front of the rear wings, and push with your thumbs on their flat back and on the back of the body. Grooves on the top and bottom faces help a pinch grip.
- **Strain relief.** Three zip-tie bridges in each half.
- **Engraved labels.** The top reads **PARTS SIDE / COMPONENT SIDE - TOP** and the bottom **SOLDER SIDE / BOTTOM**. Next to the pin 1 end, the top lists `1-2 GND`, `3-4 +5V` and `6 +12V`, and the bottom lists `A-B GND`, `C-D +5V` and `F +12V`. The labels read upright when the wires point toward you and the mouth points away. Seen that way, pin 1 is on the **left** of the parts side. That is the mirror of the male housing (and of a game board held parts side up with the fingers away, where pin 1 is on the right), because the two ends face opposite ways.
- **Voltmeter (optional).** A window on top of the snout takes the display of a small panel voltmeter (see below).

![Sections](sections.png)

## Parts

| File | Qty | What it is |
|---|---|---|
| `bottom.stl` | 1 | Lower half (solder side), holds the nuts |
| `top.stl` | 1 | Upper half (parts side), without voltmeter |
| `top_vm_small.stl` | (1) | Upper half with a window for the small voltmeter (0.28", 22.5 × 10 mm display, 2 wires) |
| `top_vm_large.stl` | (1) | Upper half with a window for the large voltmeter (0.36", 22.5 × 14 mm display, 3 wires, DSN-DVM-368) |
| `shim.stl` | (2) | Optional shim, 0.6 mm, for a connector lower than the 11.4 mm room (see below) |
| `jamma_female_housing.py` | – | Parametric FreeCAD script that generates everything |
| `jamma_female_housing.FCStd` | – | FreeCAD model, with the connector envelope and both voltmeters as reference |
| 4 × M3x12 button head (ISO 7380) + 4 × M3 nuts | – | Same as the male housing. The head sits in a 6.2 mm counterbore, 4 mm deep. |

Print **one** of the three top halves.

Outside size: 146.2 × 66.0 × 16.2 mm (121.4 mm wide at the mouth, 136.2 mm in front of the wings, 74.4 mm at the end of the snout). It fits the A1 mini bed.

## Voltmeter

- **Mounting.** Push the display through the window from inside (press fit, 0.15 mm clearance, 0.4 mm chamfer outside). Its PCB is wider than the display, so it stops against the inside of the top plate. A drop of hot glue holds it if the fit is loose. Insulate the back of its PCB with tape. The display stands 3.9 mm (small) or 4.9 mm (large) above the top face. Under the module, 11 mm (small) or 9 mm (large) of the 12 mm cavity stay free for the wire bundle.
- **Wiring.** Solder to the connector's solder cups at the pin 1 end, which is about 7 cm of wire.
  - Small (2 wires): red to +5 V (pin 3 or 4), black to GND (pin 1 or 2). It runs from the voltage it measures, which works at 5 V. If the 5 V drops a lot, the reading becomes unreliable.
  - Large (3 wires): black to GND, white (measure) to +5 V, red (supply) to **+12 V** (pin 6). The meter is then powered on its own and stays accurate even when the 5 V sags.
- **Calibration.** Set the trimmer against a multimeter before you mount the meter. Once mounted, the trimmer faces into the housing.
- The module sizes and the window position are in `VOLTMETERS`, `VM_X` and `VM_Y`.

## Printing

| Setting | Value |
|---|---|
| Material | PETG (or PLA) |
| Layer height | 0.2 mm |
| Walls | 3–4 |
| Infill | 20–30 % |
| Supports | none |

All STLs are already in print orientation, flat outer face on the bed and cavity facing up. The labels are engraved 0.6 mm into the bed face.

## Assembly

1. Push the 4 nuts into the hex pockets on the underside of the bottom half.
2. If you use a voltmeter, press its display into the window of the top half, then solder its wires to the connector.
3. Lay the top half upside down. Put the connector in with the row that carries **pins 1–28 toward the top half** (PARTS SIDE) and **pin 1 at the end with the power labels**. The ears go into the slot.
4. Tie the wire groups to the bridges if you want, close with the bottom half, and tighten the 4 M3x12 screws from the top.

## Shim for a lower connector

If the connector moves up and down in an already printed housing, print two `shim.stl` (0.6 mm, 132 × 19.8 mm) instead of a new housing. Each one is a flat plate under the connector body, with two wings that go under the ears in the ear slot, so it cannot slide. Put one in each half, so the connector stays centred. Two shims leave 10.2 mm for the connector, which fits a connector just under 10 mm high. For a different play, change `SHIM_T` and run the script again.

## Before printing: check the measurements

The connector dimensions come from the TDLinux housing. If your connector is different, measure it and change these at the top of the script:

| Parameter | Default | What to measure |
|---|---|---|
| `CONN_W` | 119.0 | body width between the ears, plus clearance |
| `CONN_H` | 11.4 | body height, plus clearance |
| `CONN_L` | 20.0 | body depth from the mouth |
| `FRONT_STOP` | 5.6 | from the mouth to the front face of the ears |
| `EAR_SLOT` | 6.7 | ear thickness along the mating axis, plus clearance |

`COVE_WALL`, `COVE_DEPTH` and `COVE_R` shape the front cove (`COVE_WALL = 0` removes it), `STRAIGHT`, `TAIL`, `FUNNEL_DEG` and `SNOUT_L` the wire cavity, `WING`, `WING_L` and `GROOVES` the grip, and `SIDE_LABELS`, `POWER_LABELS`, `LABEL_DEPTH` and `LABEL_FONT` the engraved text (Ubuntu Bold, which ships with FreeCAD).

Then run:

```bash
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" jamma_female_housing.py
```

This regenerates the `.FCStd`, all STLs and `sections.png`. It also prints the main sizes and an interference check (halves, connector envelope, screws, voltmeters).
