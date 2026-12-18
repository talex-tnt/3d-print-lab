# Board holders: one at each end of a board, hanging from a dock strip on a batten.
# Each holder has the dovetail tongue that drops into a dock, and a vertical channel that grips the
# end edge of the board from the top of the strip down towards the floor (as far as the printer allows).
# The board stands on the floor; gripped at both ends over ~17 cm of height, it cannot move or tilt.
# One holder per board end; a board of a different size only needs its own pair of holders.
#
# FreeCAD script: edit the parameters below and run it again
#   - from FreeCAD: Macro > Macros... > Execute
#   - from a terminal:
#     "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" board_holder.py
# All dimensions are in mm.
#
# Coordinates (same as dock_strip.py): X = along the batten, Y = out of the batten face (towards the
# board), Z = up. Origin = centre of the dock, on the batten face, at the bottom of the strip.

import os
import FreeCAD as App
import Part
import MeshPart

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
# dock parameters and tongue_profile() come from dock_strip.py, so the two always match
exec(open(os.path.join(HERE, "dock_strip.py")).read().split("STRIPS = ")[0])
V = App.Vector

# ------------- PARAMETERS (MEASURE BEFORE PRINTING!) -------------
LEDGE_H   = 145.0     # height of the plywood ledge top above the cabinet floor (measured ~14.5 cm)
SADDLE_FLOOR = 4.0    # batten bottom above the ledge top (FLOOR_T in batten_saddle.py)
STRIP_UP  = 0.0       # strip bottom above the batten bottom (strip as tall as the batten, flush)
FLOOR_GAP = 10.0      # holder bottom above the cabinet floor, if the holder can reach that far
MAX_H     = 175.0     # tallest holder that prints comfortably on the A1 mini (180 bed height)

FELT      = 1.0       # self-adhesive felt on each channel wall
PLAY      = 1.0       # total play across the board
WALL      = 6.0       # channel side walls
WEB_T     = 5.0       # plate that carries the tongue, against the strip face
STOP_T    = 5.0       # plate the end of the board rests against
GRIP      = 30.0      # how far the channel walls reach over the board end
CHAMF     = 3.0       # chamfer on the top inside edges of the walls (the board drops in from above)

# The battens sit in the saddle pockets, so the front and back batten are a whole number of pocket
# steps apart (STEP of batten_saddle.py, 24.1 mm). The holders' GAP takes up the rest.
BATTEN_STEPS = 14     # pockets between the front and the back batten
END_PLAY  = 1.0       # play at each end of the board, between the board and the stop
S12_LEN   = 266.4     # System 12 case, length on the floor (printables/namco_system_12_case_4p_re.3mf: 266.4 x 224.5 x 49)
CPS1_LEN  = 247.0     # CPS1 plexi case, length on the floor
CPS1_SHORT = 4.0      # cps1_short: stop this much closer to the strip. Two cps1 holders pushed the battens
                      # apart (the real board is longer than CPS1_LEN), so one end gets the short one.

_sad = {"__file__": os.path.join(HERE, "batten_saddle.py")}
exec(open(os.path.join(HERE, "batten_saddle.py")).read().split("X0 = ")[0], _sad)
SADDLE_STEP, BATTEN_T = _sad["STEP"], _sad["BATTEN_T"]
SPAN = BATTEN_STEPS * SADDLE_STEP - BATTEN_T - 2 * T     # between the two strip faces
G_HEAD = (SPAN - S12_LEN) / 2 - END_PLAY                 # strip face -> board end, at the head (front)

# Holders to export: name, board thickness, GAP = distance from the strip face to the board end,
# TONGUES = X offsets of the tongues from the channel centre (two tongues, in two docks, so the holder
# cannot twist; as far apart as the holder width allows), quantity.
# Every board is centred between the strips, so each kind needs one holder, the same at both ends
# (turned 180 deg at the back). The JAMMA edge is at a different place on every PCB anyway.
TWO_ADJ = (-PITCH / 2, PITCH / 2)     # two neighbouring docks: board centre half way between two docks
TWO_WIDE = (-PITCH, PITCH)            # one dock left free in between: board centre on a dock
HOLDERS = [
    ("s12",        49.0, G_HEAD, TWO_ADJ, 3),                                   # Tekken 3, System 12 case 266.4 x 224.5 x 49: plain end
    ("s12_io",     49.0, G_HEAD, TWO_ADJ, 3),                                   # System 12, end with the VGA / RCA / USB opening
    ("cps1",       68.5, (SPAN - CPS1_LEN) / 2 - END_PLAY, TWO_WIDE, 3),        # Street Fighter II, CPS1 plexi case, 68.5 between the plates
    ("cps1_short", 68.5, (SPAN - CPS1_LEN) / 2 - END_PLAY - CPS1_SHORT, TWO_WIDE, 3),   # other end: 4 mm more room
# CPS1 feet: 77.5 mm across the plates with the feet, less than 1 cm from the corners: below and above
# the part the holder grips (44..219 mm above the floor), so no notch is needed.
]

# System 12 case: one end has an opening in the top half with 2 VGA, 4 RCA, USB and a knob, sticking
# out 6-7 mm. The s12_io holder has a slot in its stop plate there, open up to the top: the board still
# drops in from above with the holder in its docks, the connectors sliding down the slot, and they end
# up in the gap between the stop and the web. Opening measured on the case model, 1 mm inside the end face,
# with the board standing JAMMA side up: (height above the floor from, to, depth from the case top face
# from, to). Seen from the holder, the case top face (hex vents, power window) is on the +X side.
CASE_T    = 49.0
IO_BANDS  = [(34.9, 109.7, 18.7, 36.0),   # 2 VGA
             (109.7, 141.2, 4.0, 36.0),   # 4 RCA
             (141.2, 180.0, 22.0, 36.0)]  # USB, knob
IO_OUT    = 7.0       # how far the connectors stick out of the case end
IO_MARGIN = 2.5       # window margin around the opening (board play, felt, print)
CUTS = {"s12_io": IO_BANDS}

OUT_DIR = os.path.join(HERE, "..", "stl")
# ------------------------------------------------------------------------

Z_BOT = max(-(LEDGE_H + SADDLE_FLOOR + STRIP_UP - FLOOR_GAP), STRIP_H - MAX_H)   # holder bottom, strip coords
Z_TOP = STRIP_H
Z_FLOOR = -(LEDGE_H + SADDLE_FLOOR + STRIP_UP)                                    # cabinet floor, strip coords


def io_box(band, margin, y0, y1, to_top=False):
    """Box over one opening band, X across the holder, Z in strip coords, Y from y0 to y1.
    to_top: up to above the holder (the path of the connectors while the board drops in)."""
    h0, h1, t0, t1 = band
    return box(CASE_T / 2 - t1 - margin, CASE_T / 2 - t0 + margin, y0, y1,
               Z_FLOOR + h0 - margin, Z_TOP + 1 if to_top else Z_FLOOR + h1 + margin)


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def holder(thick, gap, toffs, cuts=None):
    seat = thick + 2 * FELT + PLAY
    ow = seat + 2 * WALL
    ye = T + gap                                           # board end face
    h = box(-ow / 2, ow / 2, T, T + WEB_T, Z_BOT, Z_TOP)                         # web on the strip face
    h = h.fuse(box(-ow / 2, ow / 2, ye - STOP_T, ye, Z_BOT, Z_TOP))              # stop for the board end
    for s in (-1, 1):                                                            # side walls
        x0 = s * seat / 2
        h = h.fuse(box(min(x0, x0 + s * WALL), max(x0, x0 + s * WALL), T, ye + GRIP, Z_BOT, Z_TOP))
    # tongue in the dock, resting on the socket floor; its underside slopes up 45 deg away from the web
    # so it prints standing up without supports (only the edge at the web touches the floor)
    for toff in toffs:
        assert abs(toff) + DT_BASE / 2 <= ow / 2, "tongue outside the holder"
        tg = Part.Face(tongue_profile(toff)).extrude(V(0, 0, Z_TOP - FLOOR_T))
        tg.translate(V(0, 0, FLOOR_T))
        xw = toff - DT_BASE                                # wedge in the YZ plane, extruded across the tongue
        wedge = Part.Face(Part.makePolygon([V(xw, T + 0.01, FLOOR_T - 0.01), V(xw, BACK_T - 1, FLOOR_T - 0.01),
                                            V(xw, BACK_T - 1, FLOOR_T + (T - BACK_T) + 1),
                                            V(xw, T + 0.01, FLOOR_T - 0.01)])).extrude(V(2 * DT_BASE, 0, 0))
        h = h.fuse(tg.cut(wedge))
    for band in cuts or []:                                                      # window in the stop plate
        h = h.cut(io_box(band, IO_MARGIN, ye - STOP_T - 0.1, ye + 0.1, to_top=True))   # slot open on top
    h = h.removeSplitter()
    # chamfer the top inside edges of the side walls
    edges = [e for e in h.Edges if abs(e.BoundBox.ZMin - Z_TOP) < 1e-6 and abs(e.BoundBox.ZMax - Z_TOP) < 1e-6
             and e.BoundBox.XLength < 1e-6 and abs(abs(e.BoundBox.XMin) - seat / 2) < 1e-6
             and e.BoundBox.YMin > ye - 1e-6]
    if edges:
        h = h.makeChamfer(CHAMF, edges)
    return h, seat, ow, ye


PARTS = {name: holder(t, g, o, CUTS.get(name)) + (q,) for name, t, g, o, q in HOLDERS}

# ---------------- checks ----------------
print("holder height %.1f mm: from %.0f mm above the cabinet floor up to the top of the strip (%.0f above the floor)"
      % (Z_TOP - Z_BOT, Z_BOT + LEDGE_H + SADDLE_FLOOR + STRIP_UP, Z_TOP + LEDGE_H + SADDLE_FLOOR + STRIP_UP))
print("battens %d pockets apart (%.1f mm centre to centre): %.1f mm between the strip faces, GAP head %.2f"
      % (BATTEN_STEPS, BATTEN_STEPS * SADDLE_STEP, SPAN, G_HEAD))
for name, (h, seat, ow, ye, q) in PARTS.items():
    bb = h.optimalBoundingBox()
    print("%-10s x%d: seat %.1f, %.1f x %.1f x %.1f mm (printed standing: %.1f x %.1f on the bed, %.1f tall)"
          % (name, q, seat, bb.XLength, bb.YLength, bb.ZLength, bb.XLength, bb.YLength, bb.ZLength))
    if bb.ZLength > 178:
        print("  WARNING: taller than 178 mm, does not fit the A1 mini (lower LEDGE_H or split the holder)")
    print("  board end %.1f mm from the strip face, volume %.1f cm3, solid valid: %s"
          % (ye - T, h.Volume / 1000, h.isValid()))

# connectors: the opening pushed IO_OUT out of the case end, with the board against this stop
# (worst case) and anywhere in its play across the seat, in place and all the way up while the board
# drops in: must not touch the holder
for name, bands in CUTS.items():
    h, seat, ow, ye, q = PARTS[name]
    for dx in (-(seat - CASE_T) / 2, 0, (seat - CASE_T) / 2):
        for band in bands:
            c = io_box(band, 0, ye - IO_OUT, ye, to_top=True); c.translate(V(dx, 0, 0))
            c = c.common(box(-99, 99, -99, 99, Z_BOT, Z_TOP))
            assert c.Volume < 1e-6 or h.common(c).Volume < 1e-6, "connectors hit the holder"
    print("%s: connectors (%.0f mm out of the case) clear the holder, in place and while the board drops in"
          % (name, IO_OUT))

for name, (h, seat, ow, ye, q) in PARTS.items():
    placed = h.copy()
    pb = placed.BoundBox
    placed.translate(V(-(pb.XMin + pb.XMax) / 2, -(pb.YMin + pb.YMax) / 2, -pb.ZMin))   # standing, bottom on the bed
    mesh = MeshPart.meshFromShape(Shape=placed, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
    mesh.write(os.path.join(OUT_DIR, "holder_%s.stl" % name))
    print("wrote holder_%s.stl" % name, mesh.CountFacets, "facets")

