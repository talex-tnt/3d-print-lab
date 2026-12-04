# Low-profile phone / tablet rest that replaces a screwed-on ashtray (2 screws, 90 mm apart)
# on a control panel that slopes 7 deg down towards the player, just in front of the monitor glass.
#
# It is a low cover plate with the footprint of the ashtray and a channel across it. Empty, it
# looks like a plain cover. To use it, stand a phone or a tablet in the channel and lean it back
# against the glass: the front lip stops its bottom edge from sliding out. The screws sit at the
# bottom of the channel, hidden under the device.
#
# FreeCAD script: edit the parameters below and run it again
#   - from FreeCAD: Macro > Macros... > Execute
#   - from a terminal:
#     "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" phone_holder.py
# All dimensions are in mm.
#
# Coordinates: the part sits flat on the panel. X = across the panel, Y = along the slope
# (+Y = up the slope, towards the monitor), Z = perpendicular to the panel.
# Origin = midway between the two screws.

import os
import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ------------- PARAMETERS (MEASURE BEFORE PRINTING!) -------------
HOLE_SPACING = 90.0   # centre to centre of the 2 ashtray screws (measured)

# --- plate (footprint seen from above) ---
PAD_W      = 104.0    # width (old ashtray plate ~100: covers it and its marks)
PAD_BACK   = 25.0     # from the screw line up to the back edge (towards the glass)
PAD_FRONT  = 30.0     # from the screw line down to the front edge (towards the player)
PAD_R      = 7.0      # corner radius seen from above
EDGE_Z     = 3.0      # height at the front and back edges
RIM_R      = 2.0      # rounding of the top rim

# --- channel (runs across the whole width, open at both ends: any device width fits) ---
CH_W       = 18.0     # channel width at the floor (Y): device + case, leaning back
CH_Y       = 0.0      # channel centre (on the screw line: the screws end up in its floor)
FLOOR_Z    = 5.5      # floor height above the panel (screw heads sit below it)
LIP_Z      = 12.5     # top of the front lip (holds the bottom edge of the device)
BACK_Z     = 8.0      # top of the back wall (lower: the device leans back over it to the glass)
LIP_T      = 6.0      # front lip thickness at the top
UNDERCUT   = 8.0      # the lip inner face leans back this many degrees: it hooks the device's edge
CH_R       = 2.0      # rounding of the channel bottom corners
EDGE_R     = 1.2      # rounding of the channel top edges

# --- screws (pan head, in the channel floor) ---
HOLE_D     = 4.3      # clearance hole
CB_D       = 9.0      # counterbore for the head
UNDER_HEAD = 2.5      # plastic left under the head (head top ends ~0.5 mm below the floor)

# --- bolt on the panel under the old ashtray (round head ~12-13 mm, 2-3 mm tall) ---
# Its position differs from panel to panel (one is >1 cm off sideways and ~5 mm along the slope),
# so the pocket under the plate is a wide rounded rectangle centred between the screws.
BOLT_HEAD  = 13.0     # head diameter
BOLT_H     = 3.6      # pocket depth (head 2-3 + clearance)
PLAY_X     = 14.0     # how far off-centre the bolt may be, across the panel (each way)
PLAY_Y     = 6.5      # ... and along the slope (each way)
POCKET_W   = BOLT_HEAD + 2 * PLAY_X + 1.0     # pocket size (X)
POCKET_L   = BOLT_HEAD + 2 * PLAY_Y + 1.0     # pocket size (Y)

OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
# ------------------------------------------------------------------------

import math

Y_F, Y_B = -PAD_FRONT, PAD_BACK
y_lip_in = CH_Y - CH_W / 2                    # lip inner face, at the floor
y_back_in = CH_Y + CH_W / 2                   # back wall inner face, at the floor
lip_lean = (LIP_Z - FLOOR_Z) * math.tan(math.radians(UNDERCUT))   # undercut: the top leans back
WIDE = 400.0


def yz(y, z):
    return V(0, y, z)


# ---------------- side profile: a soft hump, lip in front, low back ----------------
y_lip_top = y_lip_in + lip_lean               # inner top edge of the lip
front_pts = [(Y_F, EDGE_Z), (Y_F + 0.45 * (y_lip_top - LIP_T - Y_F), EDGE_Z + 0.65 * (LIP_Z - EDGE_Z)),
             (y_lip_top - LIP_T * 0.45, LIP_Z), (y_lip_top, LIP_Z)]
back_pts = [(y_back_in, BACK_Z), (y_back_in + 0.45 * (Y_B - y_back_in), EDGE_Z + 0.55 * (BACK_Z - EDGE_Z)),
            (Y_B, EDGE_Z)]

sf = Part.BSplineCurve(); sf.interpolate([yz(*p) for p in front_pts])
sbk = Part.BSplineCurve(); sbk.interpolate([yz(*p) for p in back_pts])
L = lambda a, b: Part.LineSegment(yz(*a), yz(*b)).toShape()
wire = Part.Wire([L((Y_B, EDGE_Z), (Y_B, 0)), L((Y_B, 0), (Y_F, 0)), L((Y_F, 0), (Y_F, EDGE_Z)),
                  sf.toShape(),
                  L((y_lip_top, LIP_Z), (y_lip_in, FLOOR_Z)),         # lip inner face (undercut)
                  L((y_lip_in, FLOOR_Z), (y_back_in, FLOOR_Z)),       # floor
                  L((y_back_in, FLOOR_Z), (y_back_in, BACK_Z)),       # back wall inner face
                  sbk.toShape()])
side = Part.Face(wire)
body = side.extrude(V(WIDE, 0, 0))
body.translate(V(-WIDE / 2, 0, 0))

# round the bottom corners of the channel (along X)
low = [e for e in body.Edges if e.BoundBox.XLength > WIDE * 0.9 and abs(e.BoundBox.ZMax - FLOOR_Z) < 1e-6]
body = body.makeFillet(CH_R, low)
tops = [e for e in body.Edges if e.BoundBox.XLength > WIDE * 0.9
        and (abs(e.BoundBox.ZMax - LIP_Z) < 1e-3 and abs(e.BoundBox.YMax - y_lip_top) < 1e-3
             or abs(e.BoundBox.ZMax - BACK_Z) < 1e-3 and abs(e.BoundBox.YMin - y_back_in) < 1e-3)]
for z in (LIP_Z, BACK_Z):              # one at a time, smaller radius if it does not fit
    for r in (EDGE_R, EDGE_R * 0.66, EDGE_R * 0.4):
        e = [e for e in body.Edges if e.BoundBox.XLength > WIDE * 0.9 and abs(e.BoundBox.ZMax - z) < 1e-3
             and y_lip_in - 5 < e.BoundBox.YMin < y_back_in + 1]
        try:
            body = body.makeFillet(r, e[:1])
            break
        except Exception:
            continue
    else:
        print("channel top fillet skipped at Z", z)

# ---------------- plan outline ----------------
plan = Part.Face(Part.makePolygon([V(-PAD_W / 2, Y_F, 0), V(PAD_W / 2, Y_F, 0), V(PAD_W / 2, Y_B, 0),
                                   V(-PAD_W / 2, Y_B, 0), V(-PAD_W / 2, Y_F, 0)]))
plan = Part.Face(plan.OuterWire.makeOffset2D(-PAD_R, 0).makeOffset2D(PAD_R, 0))
holder = plan.extrude(V(0, 0, 50)).common(body).removeSplitter()

# soften the ends of the plate (where the channel and the hump meet the outline)
rim = [e for e in holder.Edges if e.BoundBox.ZMax > 1.0 and e.BoundBox.ZMin > 0.5
       and (e.BoundBox.XLength < 1e-3 or e.BoundBox.ZLength < 30) and
       (abs(abs(e.BoundBox.XMin) - PAD_W / 2) < PAD_R + 0.1 or abs(abs(e.BoundBox.XMax) - PAD_W / 2) < PAD_R + 0.1
        or abs(e.BoundBox.YMin - Y_F) < 1e-3 or abs(e.BoundBox.YMax - Y_B) < 1e-3)]
try:
    holder = holder.makeFillet(RIM_R, rim)
except Exception as ex:
    print("rim fillet skipped:", ex)
try:
    holder = holder.makeChamfer(0.4, [e for e in holder.Edges if e.BoundBox.ZMax < 1e-6])   # elephant foot
except Exception as ex:
    print("bottom chamfer skipped:", ex)

# ---------------- screws ----------------
for sx in (-HOLE_SPACING / 2, HOLE_SPACING / 2):
    holder = holder.cut(Part.makeCylinder(HOLE_D / 2, 60, V(sx, 0, -1)))
    holder = holder.cut(Part.makeCylinder(CB_D / 2, 60, V(sx, 0, UNDER_HEAD)))

# pocket underneath for the bolt head
pk = Part.makeBox(POCKET_W, POCKET_L, BOLT_H + 1, V(-POCKET_W / 2, -POCKET_L / 2, -1))
pk = pk.makeFillet(BOLT_HEAD / 2, [e for e in pk.Edges if e.BoundBox.ZLength > BOLT_H])
holder = holder.cut(pk)
holder = holder.removeSplitter()

# ---------------- checks ----------------
bb = holder.optimalBoundingBox()
print("plate: X %.1f..%.1f  Y %.1f..%.1f  max height %.1f" % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMax))
print("channel: floor Z %.1f, lip %.1f above the floor, back wall %.1f above the floor" % (
    FLOOR_Z, LIP_Z - FLOOR_Z, BACK_Z - FLOOR_Z))
roof = FLOOR_Z - BOLT_H
print("bolt pocket: %.0f x %.0f x %.1f mm (bolt may be off by +-%.0f / +-%.1f), plastic above it %.1f mm %s" % (
    POCKET_W, POCKET_L, BOLT_H, PLAY_X, PLAY_Y, roof, "OK" if roof >= 1.5 else "<-- TOO THIN"))
for sx in (-HOLE_SPACING / 2, HOLE_SPACING / 2):
    gap = abs(sx) - POCKET_W / 2 - CB_D / 2
    if gap < 2:
        print("WARNING: bolt pocket only %.1f mm from the screw hole at x=%+.0f" % (gap, sx))
print("screw heads: counterbore %.1f deep from the floor (pan head ~2.5)" % (FLOOR_Z - UNDER_HEAD))
if CB_D > CH_W - 2 * CH_R:
    print("WARNING: counterbore wider than the flat part of the floor")
print("volume %.1f cm3, solid valid: %s" % (holder.Volume / 1000, holder.isValid()))

mesh = MeshPart.meshFromShape(Shape=holder, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
mesh.write(os.path.join(OUT_DIR, "phone_holder.stl"))
print("wrote phone_holder.stl", mesh.CountFacets, "facets")

doc = App.newDocument("PhoneHolder")
doc.addObject("Part::Feature", "Holder").Shape = holder
doc.recompute()
doc.saveAs(os.path.join(OUT_DIR, "phone_holder.FCStd"))
