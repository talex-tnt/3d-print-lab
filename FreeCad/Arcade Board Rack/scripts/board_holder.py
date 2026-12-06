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
S12_LEN   = 265.0     # System 12 case, length on the floor
CPS1_LEN  = 247.0     # CPS1 plexi case, length on the floor

_sad = {"__file__": os.path.join(HERE, "batten_saddle.py")}
exec(open(os.path.join(HERE, "batten_saddle.py")).read().split("X0 = ")[0], _sad)
SADDLE_STEP, BATTEN_T = _sad["STEP"], _sad["BATTEN_T"]
SPAN = BATTEN_STEPS * SADDLE_STEP - BATTEN_T - 2 * T     # between the two strip faces
G_HEAD = (SPAN - S12_LEN) / 2 - END_PLAY                 # strip face -> board end, at the head (front)

# Holders to export: name, board thickness, GAP = distance from the strip face to the board end,
# TONGUES = X offsets of the tongues from the channel centre (two tongues, in two docks, so the holder
# cannot twist; as far apart as the holder width allows), quantity.
# All boards line up at the head; the shorter CPS1 gets a longer GAP at the tail.
TWO_ADJ = (-PITCH / 2, PITCH / 2)     # two neighbouring docks: board centre half way between two docks
TWO_WIDE = (-PITCH, PITCH)            # one dock left free in between: board centre on a dock
HOLDERS = [
    ("s12",        49.0, G_HEAD, TWO_ADJ, 6),                                   # Tekken 3, System 12 case 265 x 220 x 49
    ("cps1_head",  68.5, G_HEAD, TWO_WIDE, 3),                                  # Street Fighter II, CPS1 plexi case, 68.5 between the plates
    ("cps1_tail",  68.5, SPAN - CPS1_LEN - 2 * END_PLAY - G_HEAD, TWO_WIDE, 3), # CPS1 is 18 mm shorter than the System 12
# CPS1 feet: 77.5 mm across the plates with the feet, less than 1 cm from the corners: below and above
# the part the holder grips (44..219 mm above the floor), so no notch is needed.
]

OUT_DIR = os.path.join(HERE, "..", "stl")
# ------------------------------------------------------------------------

Z_BOT = max(-(LEDGE_H + SADDLE_FLOOR + STRIP_UP - FLOOR_GAP), STRIP_H - MAX_H)   # holder bottom, strip coords
Z_TOP = STRIP_H


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def holder(thick, gap, toffs):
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
    h = h.removeSplitter()
    # chamfer the top inside edges of the side walls
    edges = [e for e in h.Edges if abs(e.BoundBox.ZMin - Z_TOP) < 1e-6 and abs(e.BoundBox.ZMax - Z_TOP) < 1e-6
             and e.BoundBox.XLength < 1e-6 and abs(abs(e.BoundBox.XMin) - seat / 2) < 1e-6
             and e.BoundBox.YMin > ye - 1e-6]
    if edges:
        h = h.makeChamfer(CHAMF, edges)
    return h, seat, ow, ye


PARTS = {name: holder(t, g, o) + (q,) for name, t, g, o, q in HOLDERS}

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

for name, (h, seat, ow, ye, q) in PARTS.items():
    placed = h.copy()
    pb = placed.BoundBox
    placed.translate(V(-(pb.XMin + pb.XMax) / 2, -(pb.YMin + pb.YMax) / 2, -pb.ZMin))   # standing, bottom on the bed
    mesh = MeshPart.meshFromShape(Shape=placed, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
    mesh.write(os.path.join(OUT_DIR, "holder_%s.stl" % name))
    print("wrote holder_%s.stl" % name, mesh.CountFacets, "facets")

