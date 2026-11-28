# JAMMA Male Fingerboard Housing

Two-piece housing for the **male end of a JAMMA extension**: a bare 56-way edge PCB (about 110 × 24.5 × 1.5 mm) with the wires soldered on both faces and covered with hot glue. Without a housing, pulling the connector out of a stiff female JAMMA socket puts all the force on the solder joints. That is how the 20 cm extension in the photos broke.

![Side 1](imgs/Jamma%20Extension%2020cm%20Male%20Side1%20-%20defective.JPG)
![Side 2](imgs/Jamma%20Extension%2020cm%20Male%20Side2%20-%20defective.JPG)

How the housing works:

- **The gold fingers stick out 10 mm** at the front. The wires leave from the open back.
- **The PCB is clamped by its two short edges.** Lips of 1.2 mm on each half go over and under the edges, and the top half's pocket is 0.1 mm shallower than the PCB so the screws squeeze it.
- **Notch and key.** File a 3 × 1 mm notch into each short edge of the PCB. A key in the top half sits in each notch, so when you pull the housing, the PCB comes out with it instead of the wires.
- **Back stop.** The PCB's back corners rest against the end of the pocket, so pushing the connector in doesn't push the PCB into the housing.
- **Grip.** Pull with your fingers against the front of the **rear wings**, and push with your thumbs on their flat back. Grooves on the top and bottom faces help a pinch grip.
- **Strain relief.** Three zip-tie bridges in each half let you tie groups of wires to the housing.
- **Inside height:** 9.5 mm, which fits PCB plus wires plus glue up to 8 mm in total (3.25 mm per side), with 0.75 mm to spare on each side.

![Sections](sections.png)

## Parts

| File | Qty | What it is |
|---|---|---|
| `bottom.stl` | 1 | Lower half, holds the nuts |
| `top.stl` | 1 | Upper half, has the PCB pocket, the keys and the screw counterbores |
| `jamma_male_housing.py` | – | Parametric FreeCAD script that generates everything |
| `jamma_male_housing.FCStd` | – | FreeCAD model, assembled, with the PCB and the glue volume as reference |
| 4 × M3x10 + 4 × M3 nuts | – | Same hardware as the Hirose female housing |

Outside size: 142.6 × 28.5 × 14.3 mm (126.6 mm wide in front of the wings). It fits the A1 mini bed.

## Preparing the PCB

1. **File the notches.** Make one notch on each short edge, 3 mm long and 1 mm deep, centred **15 mm from the finger edge** (behind the end of the gold fingers). Pads 1 and 28 are about 1.5 mm from the edge, so stay within 1 mm. A small square or flat needle file works.
2. **Trim the hot glue** along the two short edges (a 1.2 mm strip on both faces) and at the front, where the glue ends near the fingers. There the front wall leaves only 1.2 mm above and below the PCB.

## Printing

| Setting | Value |
|---|---|
| Material | PETG (or PLA) |
| Layer height | 0.2 mm |
| Walls | 3–4 |
| Infill | 20–30 % |
| Supports | none |

Both STLs are already in print orientation, flat outer face on the bed and cavity facing up. The pulling force runs along the layers, not across them.

## Assembly

1. Push the 4 nuts into the hex pockets on the underside of the bottom half.
2. Lay the top half upside down. Put the PCB in its pocket, component/glue side first, with the notches on the keys.
3. Tie the wire groups to the bridges if you want, then close with the bottom half.
4. Turn it over and tighten the 4 M3x10 screws from the top.

## Before printing: check the measurements

Measure your PCB and change these at the top of the script if they differ:

| Parameter | Default | What to measure |
|---|---|---|
| `PCB_W` | 110.0 | PCB width along the pin row (most important) |
| `PCB_L` | 24.5 | depth, finger edge to back edge |
| `PCB_T` | 1.5 | thickness |
| `FINGER_OUT` | 10.0 | how much of the PCB must stay outside |
| `GLUE_TOP` / `GLUE_BOT` | 3.25 | highest wire/glue on each face |
| `NOTCH_Y`, `NOTCH_L`, `NOTCH_D` | 15 / 3 / 1 | where you filed the notch (`NOTCH = False` to leave it out) |

Fits: `CLR_X` / `CLR_Y` are the PCB clearances, `SQUEEZE` is how hard the halves clamp the edges, and `KEY_CLR` is the clearance of the key in the notch. `WING`, `WING_L` and `GROOVES` set the grip.

Then run:

```bash
/Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd jamma_male_housing.py
```

This regenerates the `.FCStd` and both STLs and prints the main sizes and an interference check (halves, PCB and glue).
