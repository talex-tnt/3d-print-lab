# JAMMA Male Fingerboard Housing

Two-piece housing for the **male end of a JAMMA extension**: a bare 56-way edge PCB (113 × 24.5 × 1.5 mm, measured) with the wires soldered on both faces and covered with hot glue. Without a housing, pulling the connector out of a stiff female JAMMA socket puts all the force on the solder joints. That is how the 20 cm extension in the photos broke.

![Side 1](imgs/Jamma%20Extension%2020cm%20Male%20Side1%20-%20defective.JPG)
![Side 2](imgs/Jamma%20Extension%2020cm%20Male%20Side2%20-%20defective.JPG)

How the housing works:

- **The gold fingers stick out 10 mm** at the front. The wires leave from the open back.
- **The PCB is clamped by its two short edges.** Lips of 1.2 mm on each half go over and under the edges, and the top half's pocket is 0.1 mm shallower than the PCB so the screws squeeze it.
- **The front screws hold the PCB.** The two front screws pass through a round notch in each short edge of the PCB. The notch is drilled with a 3.5 mm drill and is 1.05 mm deep. The M3 screw reaches 0.8 mm into it. When you pull the housing, the steel screws pull the PCB, not the wires and not a plastic key. You drill the notches with a small printed **drill clip** that slides onto each short edge.
- **Screw columns.** Around each front screw, a solid column fills the glue space for 2.7 mm in from the PCB edge, so the screw head and the nut have plastic under them. The columns stop 0.5 mm short of the PCB faces, which leaves room for solder on pads 1/28.
- **Back stop.** The PCB's back corners rest against the end of the pocket, so pushing the connector in doesn't push the PCB into the housing.
- **Grip.** Pull with your fingers against the front of the **rear wings**, and push with your thumbs on their flat back. Grooves on the top and bottom faces help a pinch grip.
- **Funnel and snout.** Behind the PCB, the wire cavity narrows at about 40° per side: from 110.6 mm to 88 mm at the back of the body, then a 20 mm snout keeps the same angle down to a 55 mm exit. It guides the outer wires toward the centre, where the bundle is tied. The snout is a closed tube with 2.4 mm walls and tapers on the outside too, so the flat backs of the wings stay free for your thumbs. The edges of the exit are rounded.
- **Strain relief.** Three zip-tie bridges in each half let you tie groups of wires to the housing.
- **Engraved labels.** The top reads **PARTS SIDE / COMPONENT SIDE - TOP** and the bottom **SOLDER SIDE / BOTTOM**, on the snout. Next to the pin 1 end, the top lists `1-2 GND`, `3-4 +5V` and `6 +12V`, and the bottom lists `A-B GND`, `C-D +5V` and `F +12V`. The labels read upright when the wires point toward you and the fingers point away. Pin 1 is then on the **right** of the parts side, as on a game board held parts side up with the fingers pointing away.
- **Inside height:** 9.5 mm, which fits PCB plus wires plus glue up to 8 mm in total (3.25 mm per side), with 0.75 mm to spare on each side.

![Sections](sections.png)

## Parts

| File | Qty | What it is |
|---|---|---|
| `bottom.stl` | 1 | Lower half (solder side), holds the nuts |
| `top.stl` | 1 | Upper half (parts side), has the PCB pocket and the screw counterbores |
| `drill_clip.stl` | 1 | Slide-on drill clip for the PCB notches (see below) |
| `jamma_male_housing.py` | – | Parametric FreeCAD script that generates everything |
| `jamma_male_housing.FCStd` | – | FreeCAD model, assembled, with the PCB and the glue volume as reference |
| 4 × M3x12 button head (ISO 7380) + 4 × M3 nuts | – | The head sits in a 6.2 × 2.1 mm counterbore |

Outside size: 139.0 × 48.5 × 14.3 mm (123.0 mm wide in front of the wings, 59.8 mm at the end of the snout). It fits the A1 mini bed.

## Preparing the PCB

1. **Trim the hot glue** along the two short edges (a 1.2 mm strip on both faces) and at the front, where the glue ends near the fingers. There the front wall leaves only 1.2 mm above and below the PCB.
2. **Clear the screw columns.** At both front corners, keep glue and wires out of a zone **2.7 mm from the short edge**, from the case front to **18 mm from the finger edge**, on both faces. Flat solder on the pads (up to 0.5 mm) is fine. Wires 1, 28, A and f must leave their pads toward the back, not toward the edge.
3. **Drill the notches with the clip** (next section).

## Drilling the notches

`drill_clip.stl` is a small C-shaped clip, 11.5 × 20.9 × 11.6 mm. You slide it sideways onto a short edge of the PCB, drill, and pull it off. It is symmetric, so turn it upside down for the other edge. Its sections are in [drill_clip.png](drill_clip.png).

- **Where it rests.** The bottom of the C rests on the short edge, which sets the notch depth (1.05 mm). A front stop rests on the finger edge, which puts the notch 14.5 mm from the finger edge, so the fingers stick out exactly 10 mm.
- **What it covers.** Its jaws reach 6 mm over the gold fingers, where there is no glue. Behind the fingers they reach only 2.5 mm over the PCB, inside the zone the housing keeps clear anyway (2.7 mm, see above). There they touch only the outer 1.2 mm of the edge and stay 0.5 mm off the faces, which leaves room for solder on pads 1/28. They never go over the wires.
- **Guide.** A 3.65 mm printed hole runs through both 5 mm jaws, countersunk at both ends. The slot is 1.55 mm, so the clip holds by a snug fit. While you drill, hold it pushed against the edge and against the finger edge.
- **Drill bit:** a **3.5 mm HSS metal drill**, not a wood bit. A brad-point wood bit centres on its tip, and here the hole axis lies 0.7 mm outside the PCB edge, so the tip has nothing to bite. Its outer spurs also tear the fibreglass and the copper and chew up the guide. Fibreglass dulls wood bits quickly anyway.
- **Why 3.5 mm and not 3.0.** Each notch is placed from its own edge, while the housing screws sit at a fixed distance from the centre (`PCB_W / 2 + 0.7`). The notch is 0.5 mm wider than the screw, so the screws still go in when the real PCB is up to **±0.5 mm** off `PCB_W`. The script checks both ends of that range. Measure the PCB width anyway and set `PCB_W` before you print. The price is up to about 0.5 mm of play of the screw in the notch along the mating axis, so the fingers stick out 10 to 10.5 mm. The notch may nick pads 1, 28, A and f, which are all ground, so that does no harm. `NOTCH_DRILL` sets the drill; with 3.0 the tolerance is gone.

Steps: put the PCB on a scrap board, slide the clip onto the edge until it seats against the edge and the finger edge, and drill straight down at low speed with light pressure. Turn the clip over and do the other edge. Vacuum the fibreglass dust away, because it irritates.

Print the clip standing on its front stop, as the STL is oriented. The slot is then a vertical slit, and it prints true. If it is too tight or too loose, change `CLIP_SLOT`.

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
2. Lay the top half upside down. Put the PCB in its pocket with the power pins (the black, red and yellow wires: GND, +5 V, +12 V) at the end with the power labels. Its **parts side** goes down, toward the half that reads PARTS SIDE. Don't go by the printed pin numbers: this PCB has 1–28 printed on both faces. The parts side is the face that, with the fingers pointing away from you, has the power pins on the **right**, as on a game board. Push the PCB against the back stop.
3. Tie the wire groups to the bridges if you want, and close with the bottom half.
4. Tighten all 4 M3x12 screws from the top. The front screws pass through the PCB notches.

Without the clip, you can also drill through the assembled housing with a 3.0 mm drill. Tighten only the 2 rear screws and drill down through the front screw holes. Those holes are 3.4 mm, though, so the guide is looser.

## Before printing: check the measurements

Measure your PCB and change these at the top of the script if they differ:

| Parameter | Default | What to measure |
|---|---|---|
| `PCB_W` | 113.0 | PCB width along the pin row (most important) |
| `PCB_L` | 24.5 | depth, finger edge to back edge |
| `PCB_T` | 1.5 | thickness |
| `FINGER_OUT` | 10.0 | how much of the PCB must stay outside |
| `GLUE_TOP` / `GLUE_BOT` | 3.25 | highest wire/glue on each face |
| `FRONT_SCREW_Y`, `SCREW_IN`, `NOTCH_DRILL` | 14.5 / 0.8 / 3.5 | where the front screws bite the PCB edge, how far they reach in, and the notch drill |

Fits: `CLR_X` / `CLR_Y` are the PCB clearances, and `SQUEEZE` is how hard the halves clamp the edges. `BOSS_R` / `BOSS_GAP` set the size of the screw columns, `FUNNEL_W` is the cavity width at the back of the body, `SNOUT_L` the snout length (0 = no snout; a shorter snout gives a wider exit), `SNOUT_W` an exit width other than the one the funnel angle gives, and `EXIT_ROUND` the exit rounding. `WING`, `WING_L` and `GROOVES` set the grip. `SIDE_LABELS`, `POWER_LABELS`, `LABEL_DEPTH` and `LABEL_FONT` set the engraved text (the font is Ubuntu Bold, which ships with FreeCAD).

Then run:

```bash
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" jamma_male_housing.py
```

This regenerates the `.FCStd`, all the STLs (housing and clip) and `sections.png` and prints the main sizes, the keep-out zone and an interference check (halves, PCB, glue and screws; clip on both edges, PCB, glue and drill). The clip settings are the `CLIP_*` parameters.
