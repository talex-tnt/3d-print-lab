# Arcade Cabinet PSU Cover

A safety cover for the terminal face (130 × 60 mm) of an arcade switching power supply, mounted on its side on the cabinet wall. The wall is on the **right** of the face, looking at the terminals (`WALL_SIDE = "left"` makes the mirrored version). The cover is held by the two screws that already fix the PSU brackets.

**Status: proposal, not printed yet.** The screw positions are estimated from a photo: measure them first (see below).

- **Frame** (fixed): a window leaves the voltage display, the LED and the trimmer in view. A divider separates them from the terminals. It goes back along the PSU for about a third of its body (`SKIRT`, 63 mm), with ventilation slits in the side.
- **Door** (removable): covers the terminals, front and side. Lift it 1 mm, then slide it out sideways. A tooth on its lower edge drops into a notch, so its own weight keeps it closed.
- **Cables:** they run in the 10 mm gap between the PSU and the side of the frame, and come out at the back, or downwards through a notch in the bottom wall. The notch is open to the back: lay the cables back along the PSU and slide the frame on from the front, without disconnecting any wire. The display window is separated from the terminals by the divider.

![On the PSU](on_psu.png)

![Overview](overview.png)

The outside edges are rounded: `R_TOP`, `R_BOT` (corners), `R_FRONT` (front edges), `R_WIN`, `C_WIN` (window), `R_NOTCH` (cable openings), `R_SMALL` (tabs).

## Measure before printing

| What | Parameter | Now |
|---|---|---|
| Top screw: distance above the PSU, and behind the face | `SCREW_TOP` | 22 / 5 mm (slot ±5) |
| Bottom screw: distance below the PSU, and behind the face | `SCREW_BOT` | 12 / 5 mm (slot ±3) |
| Room needed in front of the face by terminals and wires | `DEPTH` | 32 mm |
| Thickest cable (it must fit in the gap beside the PSU) | `EXTRA_W` | 10 mm |
| Length of the PSU body | `PSU_L` | 190 mm |
| Screws fixing the brackets to the PSU: distance from the wall, height of the head above the PSU | `RELIEF` | 13–33 mm, up to 4.5 mm high |

## Printing (Bambu Lab A1 mini)

| Part | Size on the bed | Orientation |
|---|---|---|
| `psu_cover_frame.stl` | 165 × 162 × 99 | as exported: front down, turned to fit the bed |
| `psu_cover_door.stl` | 39 × 100 × 68 | as exported: outer side down |

PETG, or better a flame-retardant (V-0) filament; not PLA, which softens near a warm PSU. 0.2 mm layers, 4 walls. The frame needs supports, **on build plate only**, under the 93 mm edge above the door opening; the grooves and the tabs have 45° slopes and need none. The door needs no supports.

## Fitting

**Unplug the cabinet from the mains and wait a few minutes** before touching the terminals or the screws. Remove one bracket screw at a time, so the PSU stays held. The screws go through 4 mm more than before: use longer ones if needed. The walls run beside the screws, so a screwdriver with a shaft of at least 80 mm is needed.

The cover protects against accidental contact only. It is not a certified enclosure.

## Files

`psu_cover.py` generates the STLs and `psu_cover.FCStd`; `render.py` makes the images. All dimensions are parameters at the top of `psu_cover.py`.

```bash
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" psu_cover.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render.py
```
