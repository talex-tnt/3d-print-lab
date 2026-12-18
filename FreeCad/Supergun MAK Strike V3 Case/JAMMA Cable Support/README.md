# JAMMA Cable Support (MAK Strike V3 Case)

One add-on support for the **JAMMA cable** of the MAK Strike V3 supergun case, made to fit a case that is **already printed**. The male JAMMA connector of the cable is heavy. The female connector on the MAK board is the only thing that holds it, so the cable connector tilts down. The support is a shelf along the whole cable bay. It fills the ~7 mm gap between the bottom cover of the bay and the underside of the cable connector, so the connector rests on it.

![Sections](sections.png)

How it works:

- **Hooks at both ends.** At each end of the female connector there is a **window**: the opening between the top of the low wall (board side / cable bay) and the MAK Belt above it. Each end of the support hooks into one window.
- **Lips.** In each window a 1.6 mm lip drops 2.5 mm behind the low wall, so the support cannot slide out of the case.
- **Shelf.** The shelf rests on the **MAK Bottom Cover Back** along the whole bay, 175.4 mm long and 23.9 mm deep. Its top is 7 mm above the cover (`GAP`), under the whole width of the cable connector. The outer top edge is chamfered so the cable connector slides on when you plug it in.
- **Clearance.** 0.3 mm to the case walls and to the MAK connector. Under the belt, 3.5 mm is left free so you can lift the lips over the wall when you fit the support.

## Parts

| File | Qty | What it is |
|---|---|---|
| `support.stl` | 1 | The support, 175.4 × 28.1 × 19.5 mm, oriented for printing |
| `jamma_cable_support.py` | – | Parametric FreeCAD script: it reads the case model, checks the clearances and writes everything |
| `jamma_cable_support.FCStd` | – | The support, in the case coordinates |

## Fitting

1. Unplug the JAMMA cable.
2. Slide the support into the cable bay from the open side, lips towards the board, holding it a little raised. Push it until both lips are past the low wall, then lower it. The lips drop behind the wall and the shelf rests on the bottom cover.
3. Plug the cable in. The connector slides onto the shelf.

## Before printing

Measure the gap between the bottom cover and the underside of the cable connector while it is plugged in and held level. Set `GAP` to that value and run the script again:

```
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" jamma_cable_support.py
```

If the connector should be pushed up slightly, add 0.2–0.3 mm to `GAP`.

## Printing

| Setting | Value |
|---|---|
| Material | PETG or PLA |
| Orientation | As in the STL: flat on the face that rests on the bottom cover. Place it diagonally on a 180 mm bed (A1 mini). |
| Supports | **On build plate only**, needed under the two lips (they start ~7 mm above the plate) |
| Layer | 0.2 mm |
| Walls / infill | 3 walls, 20–30 % |
