# Saddle modules that sit on the top edge of the plywood ledge running along each side of the cabinet
# floor and hold the ends of the chipboard battens (19.5 x 70 mm, standing on their 19.5 mm edge).
# Each module has 4 pockets and a rib on ONE end only: laid end to end along the ledge, the next module's
# rib closes the last pocket of the previous one, so the pockets repeat every 24.1 mm along the whole row.
# The END module has a rib at both ends and closes the row. A batten drops into any pocket from above.
#
# Row on each ledge, from the front: a module with the front batten, CENTRAL modules, a module with the
# back batten. The central modules are spacers: lay them first, butt the two outer modules against them
# and screw those down; the centrals can then stay or come out. One more central module = battens 96.4 mm
# (4 pockets) further apart, for longer boards. The END module closes the open end of the row:
#   right ledge (as modelled, rib towards the door): END module at the front (it holds the front batten)
#   left ledge (turned 180 deg, rib towards the front): END module at the back (it holds the back batten)
#
# FreeCAD script: edit the parameters below and run it again
#   - from FreeCAD: Macro > Macros... > Execute
#   - from a terminal:
#     "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" batten_saddle.py
# All dimensions are in mm.
#
# Coordinates: X = across the ledge (+X = towards the middle of the cabinet), Y = along the ledge,
# Z = up. Origin = top inner edge of the ledge, at the rib end of the module (the rib is 0 < Y < RIB_W,
# the pockets follow towards +Y; the regular module is open at its +Y end).
# The ledge occupies -LEDGE_T < X < 0, Z < 0.

import os
import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ------------- PARAMETERS (MEASURE BEFORE PRINTING!) -------------
LEDGE_T   = 17.0      # thickness of the plywood ledge
LEDGE_CLR = 0.3       # play around the ledge (each side)

BATTEN_T  = 19.5      # chipboard batten thickness (goes in the pocket)
BATTEN_CLR = 0.6      # total play in the pocket (chipboard thickness varies)
N_POCKETS = 4         # pockets per module
RIB_W     = 4.0       # rib between two pockets (also between two modules)

FLOOR_T   = 4.0       # plastic between the ledge top and the bottom of the pockets
POCKET_H  = 66.0      # depth of the pockets: saddle top 4 mm below the top of the 70 mm batten
BACK_W    = 3.0       # wall at the outer end of the pockets (batten stop), above the ledge
SKIRT_T   = 4.0       # skirt hanging down the inner face of the ledge, if SKIRT_H > 0
SKIRT_H   = 0.0       # 0 = no skirt: the module is screwed into the top edge of the ledge instead
OUTER_H   = 0.0       # lip down the outer face of the ledge: 0 = none (ledge against the wall)
OUTER_T   = 3.0       # ... its thickness, if OUTER_H > 0
CHAMF     = 1.2       # chamfer on the pocket mouths (easier to drop the batten in)

SCREW_D   = 3.8       # 2 vertical holes for 3.5 x 25 mm wood screws into the top edge of the ledge,
SCREW_HEAD = 7.5      # countersunk flush in the floor of pockets SCREW_POCKETS (the batten rests on them)
SCREW_POCKETS = (0, 2)
WALL_SCREW_POCKETS = (0, 2)  # horizontal countersunk holes through the BACK_W wall into the cabinet wall,
WALL_SCREW_Z = None          # head flush in the back of these pockets; Z of the hole, None = middle of the pocket

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd(), "..", "stl")
# ------------------------------------------------------------------------

SLOT_W = BATTEN_T + BATTEN_CLR
STEP = SLOT_W + RIB_W                     # pocket step, also across module joints
LEN = N_POCKETS * STEP                    # regular module (the END module is RIB_W longer)
X0 = -LEDGE_T - LEDGE_CLR                 # outer face of the ledge (+ play)
X1 = LEDGE_CLR + SKIRT_T if SKIRT_H > 0 else 0.0   # inner side: skirt face, or flush with the ledge face


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def saddle(end):
    """Module from Y = 0 (rib) to Y = L. Regular: open at Y = L. END: one more rib there."""
    L = LEN + (RIB_W if end else 0)
    b = box(X0, X1, 0, L, 0, FLOOR_T + POCKET_H)                      # cap + pocket block
    if SKIRT_H > 0:
        b = b.fuse(box(LEDGE_CLR, X1, 0, L, -SKIRT_H, 0))            # inner skirt
    if OUTER_H > 0:
        b = b.fuse(box(X0 - OUTER_T, X0, 0, L, -OUTER_H, FLOOR_T))
    pockets = []
    for i in range(N_POCKETS):
        y = RIB_W + i * STEP
        pockets.append((y, y + SLOT_W))
        # open on top and towards the middle of the cabinet; closed by BACK_W on the outer end;
        # the last pocket of a regular module runs out of the end (the next module's rib closes it)
        y1 = y + SLOT_W if (end or i < N_POCKETS - 1) else L + 1
        b = b.cut(box(X0 + BACK_W, X1 + 1, y, y1, FLOOR_T, FLOOR_T + POCKET_H + 1))
    b = b.removeSplitter()
    # chamfer the pocket mouths on the ribs (not at the open end, where the next module butts on)
    ztop = FLOOR_T + POCKET_H
    mouth = [e for e in b.Edges
             if abs(e.BoundBox.ZMin - ztop) < 1e-6 and abs(e.BoundBox.ZMax - ztop) < 1e-6
             and e.BoundBox.YLength < 1e-6 and e.BoundBox.XLength > BACK_W + 1
             and any(abs(e.BoundBox.YMin - yy) < 1e-6 for p in pockets for yy in p)]
    b = b.makeChamfer(CHAMF, mouth)
    # vertical countersunk holes through the pocket floor, on the middle line of the ledge
    xs = -(LEDGE_T + 2 * LEDGE_CLR) / 2 + LEDGE_CLR
    for i in SCREW_POCKETS:
        y = (pockets[i][0] + pockets[i][1]) / 2
        b = b.cut(Part.makeCylinder(SCREW_D / 2, FLOOR_T + 2, V(xs, y, -1)))
        b = b.cut(Part.makeCone(SCREW_D / 2, SCREW_HEAD / 2, (SCREW_HEAD - SCREW_D) / 2,
                                V(xs, y, FLOOR_T - (SCREW_HEAD - SCREW_D) / 2 + 0.01)))
    # horizontal countersunk holes through the back wall, into the cabinet wall (the batten end rests on them)
    zw = FLOOR_T + POCKET_H / 2 if WALL_SCREW_Z is None else WALL_SCREW_Z
    xw = X0 + BACK_W                                  # inner face of the back wall
    sink = (SCREW_HEAD - SCREW_D) / 2
    for i in WALL_SCREW_POCKETS:
        y = (pockets[i][0] + pockets[i][1]) / 2
        b = b.cut(Part.makeCylinder(SCREW_D / 2, BACK_W + 2, V(X0 - 1, y, zw), V(1, 0, 0)))
        b = b.cut(Part.makeCone(SCREW_D / 2, SCREW_HEAD / 2, sink, V(xw - sink + 0.01, y, zw), V(1, 0, 0)))
    return b.removeSplitter(), pockets, L


body, POCKETS, L_MOD = saddle(False)
end_body, END_POCKETS, L_END = saddle(True)
Y0, Y1 = 0.0, LEN

# ---------------- checks ----------------
for name, b in (("module", body), ("end module", end_body)):
    bb = b.optimalBoundingBox()
    print("%s: %.1f (X) x %.1f (Y) x %.1f (Z) mm, %.1f cm3, valid %s"
          % (name, bb.XLength, bb.YLength, bb.ZLength, b.Volume / 1000, b.isValid()))
    if max(bb.YLength, bb.ZLength) > 178:
        print("WARNING: bigger than 178 mm, tight on the A1 mini bed (180 x 180)")
print("pockets: %d per module, %.1f mm wide, %.1f deep, ribs %.1f -> step %.1f mm, also across modules"
      % (N_POCKETS, SLOT_W, POCKET_H, RIB_W, STEP))
print("a row of n modules is n x %.1f + %.1f mm long; each central module adds %.1f mm between the battens"
      % (LEN, RIB_W, LEN))
print("batten bears on %.1f mm of saddle (X), %.1f mm of it over the ledge"
      % (X1 - X0 - BACK_W, LEDGE_T + LEDGE_CLR - BACK_W))
print("batten bottom %.1f mm above the ledge top" % FLOOR_T)

# export standing on its floor, pockets open upwards: no overhangs, no supports
# (with a skirt it would print lying on the inner face instead)
for name, b in (("batten_saddle", body), ("batten_saddle_end", end_body)):
    placed = b.copy()
    if SKIRT_H > 0:
        placed.rotate(V(0, 0, 0), V(0, 1, 0), 90)        # +X face -> -Z
    pb = placed.BoundBox
    placed.translate(V(-(pb.XMin + pb.XMax) / 2, -(pb.YMin + pb.YMax) / 2, -pb.ZMin))
    mesh = MeshPart.meshFromShape(Shape=placed, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
    mesh.write(os.path.join(OUT_DIR, name + ".stl"))
    print("wrote %s.stl" % name, mesh.CountFacets, "facets")
