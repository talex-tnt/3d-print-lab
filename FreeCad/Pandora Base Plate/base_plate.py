# Flat base plate that a Pandora box (Pandora DX / Saga Plus) is screwed onto, replacing the
# thin hardboard panel it came on. 2 M3 screws go down through the box's corner holes and into
# hex nuts trapped in the bottom of the plate.
#
# FreeCAD script: edit the parameters below and run it again
#   - from FreeCAD: Macro > Macros... > Execute
#   - from a terminal:
#     "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" base_plate.py
# All dimensions are in mm.
#
# Coordinates (seen from above, box on top): X = across, Y = front to back
# (-Y = front, the side with the connectors), Z = up. Origin = centre of the plate, on the bottom.

import os
import math
import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ------------- PARAMETERS (MEASURE BEFORE PRINTING!) -------------
PLATE_W   = 176.0     # width (X). The A1 mini bed is 180 x 180: stay below ~178
PLATE_D   = 130.0     # depth (Y)
PLATE_T   = 4.0       # thickness (the old hardboard was ~3; +1 for the nut traps)
CORNER_R  = 8.0       # corner radius seen from above
TOP_R     = 1.5       # rounding of the top edge

# --- notches in the middle of the 2 short sides (X ends), through the whole thickness ---
NOTCH_D   = 5.0       # depth into the plate (X)
NOTCH_L   = 40.0      # length along the side (Y)
NOTCH_R   = 2.0       # rounding of the notch corners (inside and at the edge)
BOT_CHAMF = 0.4       # chamfer on the bottom edge (elephant foot)

# --- the 2 screws: opposite corners of a 132 x 73 rectangle (diagonal ~151 mm) ---
# Back-left and front-right, as on the box (connectors at the front).
HOLES_X   = 132.0     # rectangle width (X)
HOLES_Y   = 73.0      # rectangle depth (Y)
HOLES_DX  = 0.0       # shift of the hole pattern from the plate centre (X)
HOLES_DY  = 0.0       # ... and (Y), + = towards the back
HOLE_D    = 3.4       # M3 clearance hole

# --- hex nut traps, open underneath ---
NUT_AF    = 5.5 + 0.35   # M3 nut across flats + clearance (press fit)
NUT_H     = 2.6          # pocket depth (M3 nut = 2.4)

OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
# ------------------------------------------------------------------------

HOLES = [(HOLES_DX - HOLES_X / 2, HOLES_DY + HOLES_Y / 2),     # back-left
         (HOLES_DX + HOLES_X / 2, HOLES_DY - HOLES_Y / 2)]     # front-right

rect = Part.Face(Part.makePolygon([V(-PLATE_W / 2, -PLATE_D / 2, 0), V(PLATE_W / 2, -PLATE_D / 2, 0),
                                   V(PLATE_W / 2, PLATE_D / 2, 0), V(-PLATE_W / 2, PLATE_D / 2, 0),
                                   V(-PLATE_W / 2, -PLATE_D / 2, 0)]))
plan = Part.Face(rect.OuterWire.makeOffset2D(-CORNER_R, 0).makeOffset2D(CORNER_R, 0))
for sx in (-1, 1):
    nx = sx * (PLATE_W / 2 - NOTCH_D) - (NOTCH_D + 10 if sx < 0 else 0)
    notch = Part.Face(Part.makePolygon([V(nx, -NOTCH_L / 2, 0), V(nx + NOTCH_D + 10, -NOTCH_L / 2, 0),
                                        V(nx + NOTCH_D + 10, NOTCH_L / 2, 0), V(nx, NOTCH_L / 2, 0),
                                        V(nx, -NOTCH_L / 2, 0)]))
    plan = plan.cut(notch).Faces[0]
w = plan.OuterWire                               # round the notch corners: open, then close
w = w.makeOffset2D(-NOTCH_R, 0).makeOffset2D(NOTCH_R, 0)
w = w.makeOffset2D(NOTCH_R, 0).makeOffset2D(-NOTCH_R, 0)
plan = Part.Face(w)
plate = plan.extrude(V(0, 0, PLATE_T))

top = [e for e in plate.Edges if e.BoundBox.ZMin > PLATE_T - 1e-6]
plate = plate.makeFillet(TOP_R, top)
bot = [e for e in plate.Edges if e.BoundBox.ZMax < 1e-6]
plate = plate.makeChamfer(BOT_CHAMF, bot)


def hexagon(af, h, x, y, z):
    r = af / math.sqrt(3)                       # circumradius
    pts = [V(x + r * math.cos(math.radians(60 * i)), y + r * math.sin(math.radians(60 * i)), z)
           for i in range(7)]
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, h))


for hx, hy in HOLES:
    plate = plate.cut(Part.makeCylinder(HOLE_D / 2, PLATE_T + 2, V(hx, hy, -1)))
    plate = plate.cut(hexagon(NUT_AF, NUT_H + 1, hx, hy, -1))
plate = plate.removeSplitter()

# ---------------- checks ----------------
bb = plate.optimalBoundingBox()
print("plate: %.1f x %.1f x %.1f mm" % (bb.XLength, bb.YLength, bb.ZLength))
if max(bb.XLength, bb.YLength) > 178:
    print("WARNING: wider than 178 mm, tight on the A1 mini bed (180 x 180)")
print("holes at", ["(%+.1f, %+.1f)" % h for h in HOLES],
      "diagonal %.1f mm" % math.hypot(HOLES_X, HOLES_Y))
for hx, hy in HOLES:
    edge = min(PLATE_W / 2 - abs(hx), PLATE_D / 2 - abs(hy)) - NUT_AF / math.sqrt(3)
    print("  nut trap %.1f mm from the nearest edge %s" % (edge, "OK" if edge >= 3 else "<-- TOO CLOSE"))
print("notches %.0f deep x %.0f long on the short sides" % (NOTCH_D, NOTCH_L))
# thickness in the 5 mm band along the short sides (also beside and inside the notches)
for d in (0.25, 0.5, 1.0, 1.5, 3.0, 5.0):
    ts = []
    for x0, y in ((PLATE_W / 2, 50.0), (PLATE_W / 2, 30.0), (PLATE_W / 2 - NOTCH_D, 0.0)):
        for sx in (-1, 1):
            line = Part.makeLine(V(sx * (x0 - d), y, -1), V(sx * (x0 - d), y, PLATE_T + 1))
            ts.append(sum(e.Length for e in plate.common(line).Edges))
    print("  thickness %.2f mm from the short-side edge: %.2f mm" % (d, min(ts)))
print("plastic above the nuts %.1f mm" % (PLATE_T - NUT_H))
print("volume %.1f cm3, solid valid: %s" % (plate.Volume / 1000, plate.isValid()))

mesh = MeshPart.meshFromShape(Shape=plate, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
mesh.write(os.path.join(OUT_DIR, "base_plate.stl"))
print("wrote base_plate.stl", mesh.CountFacets, "facets")

doc = App.newDocument("PandoraBasePlate")
doc.addObject("Part::Feature", "Plate").Shape = plate
doc.recompute()
doc.saveAs(os.path.join(OUT_DIR, "base_plate.FCStd"))
