# Socket Rear Cover

A closed tube that covers the back of a round panel-mount mains socket with a switch, so fingers can't reach the soldered terminals. The socket's flange (Ø102) is screwed to the front of an 18 mm wooden panel, and its body (Ø76) sits in an Ø80 hole.

The tube goes through the hole together with the socket body. A thin lip at its front end is clamped between the flange and the wood. The lip stays inside the circle of the flange screws, so the cover has no holes or screws of its own and can be turned to any angle.

The tube fills the hole, so in the hole the cable can only run inside it. A slot as wide as the cable (Ø9) runs the whole length of the tube, open at both ends. The tube slides into the hole over a cable that already goes through it, with the plug inside the cabinet and the socket still outside. The cable comes out of the slot just behind the panel.

**Status: proposal, not printed yet.**

![Overview](overview.png)

- **Size:** Ø85 (lip) / Ø79.4 (tube) × 82 mm, of which 63 mm stand out of the back of the panel. Inside it is Ø76.6, with 10 mm of air behind the highest component before the rounding starts.
- **Back end:** rounded like an upturned dome (R20 outside), not square. It adds 10 mm to the length.
- **Tube wall:** 1.4 mm, the room between the socket body (Ø76) and the hole (Ø80), with 0.3 mm of play on each side.
- **Lip:** Ø85 × 1.2 mm. It is 0.75 mm from the flange screws (Ø3.5 on a Ø90 circle). The flange stands 1.2 mm off the wood.
- **Spacer ring** (`socket_cover_ring.stl`): Ø105.8 mm. Its flat base is 1.2 mm thick, as thick as the lip. It lies on the wood round the lip (0.3 mm of play) out to the edge of the flange, so the flange rests flat all round instead of on the lip alone. A raised rim (1.6 mm wall, 0.3 mm of play) goes round the edge of the flange, which is 3.2 mm thick with a square edge (`FLANGE_T`). It holds the flange centred and comes up flush with its front. Its screw holes are Ø6, wider than the screws, so they line up easily. They almost touch the lip, so they are open towards the inside (U notches). The solid band outside them is 3 mm wide, plus the rim.
- **Slot:** 9.6 mm wide. In the hole and under the flange it is hidden. Behind the panel, from the cable to the back end, the **strip** closes it from inside. It runs round the curve of the back end and stops 31 mm from the centre: the middle of the back end is closed, with no slit.
- **Strip** (`socket_cover_strip.stl`, orange): a flexible strip, 0.6 × 14 × 51 mm, like the shims of the JAMMA housing. It runs in two **guides** inside the tube, one on each side of the slot, which follow the wall and the rounded back end. The channel is 1.0 × 15 mm, so the strip slides easily. It is wider than the slot, so it can't come out sideways. Its cable end has a round notch (R4.8, `NOTCH_R`) that fits over the cable: its corners come down beside it, 2.6 mm above the cable axis (`END_Z`), clear of the zip tie. When it rests on the cable, its other end is 3 mm past the end of the slot (`TAIL`), so the whole slot is closed.
- **Fin:** on the strip just above the notch, a thin fin (2 × 6 mm) sticks out 5 mm through the slot, so it is easy to grip. From outside it slides the strip along the slot, to close the gap round the cable. The guides stop 3 mm before the end of the slot (`FREE`): in that stretch the fin drops into the slot when the strip goes in.
- **Strain relief:** a zip tie (up to 4.8 mm wide) goes through the two small slots beside the cable slot, 7.3 mm behind the panel, and round the cable inside. A pull on the cable doesn't reach the solder joints.

## Installation

![Installation](installation.png)

1. Solder the cable to the socket and fit the plug. Put heat-shrink tubing over every solder joint. Put the spacer ring on the wood round the hole, and pass the plug and the cable through it and through the hole into the cabinet. The socket stays outside.
2. Slide the cover into the hole from the front, with the cable in the slot. Turn the slot where you like. The lip rests on the wood, and the cable sits in the slot just behind the panel.
3. From the front, through the open cover, put the strip in against the inside of the back end, fin towards the wall, until the fin drops into the slot in the 3 mm past the end of the guides.
4. From outside, pull the fin towards the panel: the strip slides into the guides, its tail following. Stop with the notch on the cable.
5. Push the socket into the cover and screw the flange to the panel: it clamps the lip.
6. Put the zip tie through the two small slots, round the cable, and tighten it. The fin can still slide the strip from outside.

To remove it, do the same backwards. Nothing needs unsoldering.

`install_animation.html` shows the same steps as a 3D animation (three.js): open it in a browser, drag to turn the view.

## Measured

| What | Parameter | Value |
|---|---|---|
| Panel thickness | `PANEL_T` | 18 mm (measured 17–18; the cable exit must clear the thicker value) |
| Hole in the panel | `HOLE_D` | 80 mm |
| Socket body | `BODY_D` | 76 mm |
| Flange | `FLANGE_D`, `FLANGE_T` | Ø102 mm, 3.2 mm thick at the edge, square edge |
| Flange screws: 4 holes Ø3.5, 60 mm apart edge to edge between neighbours | `SCREW_C`, `SCREW_H` | Ø90 circle |
| Highest component, from the back of the flange | `REACH` | 60 mm |
| Cable | `CABLE_D` | Ø9 (slot `SLOT_W` 9.6) |

## Printing (Bambu Lab A1 mini)

`socket_cover.stl` is exported as it prints: the lip on the bed, the rounded back end on top. The flat middle of the back end (about Ø40) needs supports **on build plate only**, inside the tube. They don't touch the outside.

Keep the supports out of the guides: their channel is only 1 mm, and supports in it can't be removed. Paint a support blocker over the guides (inside, on both sides of the slot, up to the back end), or check in the preview that the tree supports don't reach them.

`socket_cover_strip.stl` prints flat, the fin up, without supports, 0.6 mm like the JAMMA shims: PLA bends well enough, PETG is more flexible.

`socket_cover_ring.stl` prints with the flat base on the bed and the rim up, without supports. If it slides too freely or too hard, change `CH_T` and `CH_W` (the channel) or `STRIP_T` and `STRIP_W` (the strip).

Use PETG or ASA, or better a flame-retardant (V-0) filament. Don't use PLA. Print 0.2 mm layers. Set the wall count so that the 1.4 mm wall is printed solid (3 walls with a 0.4 nozzle).

## Fitting

**Unplug the socket from the mains first.** Leave the earth wire (yellow-green) a little longer than the other two, so it is the last one to come off if the cable is torn out. Before closing the cover, check that the earth wire is tight.

The cover protects against accidental contact only. It is not a certified enclosure.

## Files

`socket_cover.py` generates `socket_cover.stl`, `socket_cover_strip.stl`, `socket_cover_ring.stl` and `socket_cover.FCStd`, and `render.py` makes the images. All dimensions are parameters at the top of `socket_cover.py`.

```bash
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" socket_cover.py
"/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render.py
```
