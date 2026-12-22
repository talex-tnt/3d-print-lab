# Socket Rear Cover

A closed cup that covers the back of a round panel-mount mains socket with a switch. The socket's flange (Ø102) sits on the front of an 18 mm wooden panel, and its body (Ø76) sits in an Ø80 hole. The cover is screwed to the back of the panel and keeps fingers off the terminals. The three-core mains cable (Ø9) comes out of the top through an M16 cable gland.

**Status: proposal, not printed yet.**

![Overview](overview.png)

- **Size:** Ø120 × 60 mm. Inside it is Ø86 × 55 mm, which leaves 12 mm of air above the highest component (43 mm out of the panel).
- **Fixing:** 4 countersunk wood screws, 3.5 × 16 mm, on a Ø104 circle. The ring is 5 mm thick, so the screws go 11 mm into the wood and stay inside the panel.
- **Cable:** an M16 × 1.5 gland (cable range 5–10 mm) in an Ø16.5 hole, with its nut on the inside. The gland takes the pull, so the fastons don't.

## Measured

| What | Parameter | Value |
|---|---|---|
| Panel thickness | `PANEL_T` | 17 mm (measured 17–18; the thinner value is the safe one) |
| Hole in the panel | `HOLE_D` | 80 mm |
| Socket body | `BODY_D` | 76 mm |
| Highest component, from the back of the flange | `REACH` | 60 mm |
| Cable | `GLAND_D` | Ø9, M16 gland |

## Printing (Bambu Lab A1 mini)

`socket_cover.stl` is exported top down, which is how it prints. The ring is carried by a 45° skirt, so it needs no supports.

Use PETG or ASA, or better a flame-retardant (V-0) filament. Don't use PLA. Print 0.2 mm layers with 4 walls and at least 30 % infill.

## Fitting

**Unplug the socket from the mains first.** Thread the cable through the gland and the cover before connecting it to the socket. Before closing the cover, check that the earth wire (yellow-green) is tight. Tighten the gland last.

The cover protects against accidental contact only. It is not a certified enclosure.

## Files

`socket_cover.py` generates `socket_cover.stl` and `socket_cover.FCStd`, and `render.py` makes the image. All dimensions are parameters at the top of `socket_cover.py`.

```bash
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" socket_cover.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render.py
```
