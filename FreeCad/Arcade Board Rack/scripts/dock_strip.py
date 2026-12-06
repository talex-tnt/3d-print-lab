# Strip of generic docks, screwed flat on the face of a chipboard batten (the face towards the boards).
# Each dock is a vertical dovetail socket, open on top and closed at the bottom: a board holder printed
# for its own board has a matching dovetail tongue, slides in from above and rests on the socket floor.
# Strips of 6 and 4 docks are exported; put as many as you need along the batten.
#
# FreeCAD script: edit the parameters below and run it again
#   - from FreeCAD: Macro > Macros... > Execute
#   - from a terminal:
#     "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" dock_strip.py
# All dimensions are in mm.
#
# Coordinates: X = along the batten, Y = out of the batten face (towards the boards), Z = up.
# Origin = middle of the strip, on the batten face (Y = 0), at the bottom of the strip.

import os
import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ------------- PARAMETERS (MEASURE BEFORE PRINTING!) -------------
SIZES     = (6, 4)    # strips exported: number of docks in each
PITCH     = 25.0      # distance between dock centres
END_EXTRA = 0.0       # extra plastic at each end: 0 keeps the 25 mm pitch across two strips laid end to end
STRIP_H   = 70.0      # height = the batten: flush top and bottom, so the strip goes on straight
BACK_T    = 3.5       # plastic between the batten and the socket (screw heads sink into it)
FLOOR_T   = 4.0       # socket floor: the holder rests on it

# dovetail socket (the holder's tongue is the same profile minus TONGUE_CLR on each face)
DT_NECK   = 10.0      # width at the front face of the strip
DT_BASE   = 16.0      # width at the back of the socket (undercut)
DT_DEPTH  = 5.0       # depth of the socket (Y)
TONGUE_CLR = 0.1      # play per face, for the holders (0.1 chosen with the test_dovetail.py print)
MOUTH_CH  = 1.0       # chamfer on the socket mouth, on top

# 1 countersunk screw at the back of each socket, hidden by the holder's tongue
SCREW_D   = 4.4       # 4 mm chipboard screws, 4 x 16 (BACK_T + 12.5 in the 19.5 chipboard)
SCREW_HEAD = 8.2      # countersink diameter
SCREW_Z   = 35.0      # height of the screws

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd(), "..", "stl")
# ------------------------------------------------------------------------

T = BACK_T + DT_DEPTH                     # strip thickness


def strip(n):
    L = n * PITCH + 2 * END_EXTRA
    body = Part.makeBox(L, T, STRIP_H, V(-L / 2, 0, 0))
    centres = [-L / 2 + END_EXTRA + (i + 0.5) * PITCH for i in range(n)]
    for cx in centres:
        # trapezoid in the XY plane: wide at the back (Y = BACK_T), narrow at the front (Y = T)
        prof = Part.makePolygon([V(cx - DT_BASE / 2, BACK_T, 0), V(cx + DT_BASE / 2, BACK_T, 0),
                                 V(cx + DT_NECK / 2, T + 0.01, 0), V(cx + DT_NECK / 2, T + 1, 0),
                                 V(cx - DT_NECK / 2, T + 1, 0), V(cx - DT_NECK / 2, T + 0.01, 0),
                                 V(cx - DT_BASE / 2, BACK_T, 0)])
        sock = Part.Face(prof).extrude(V(0, 0, STRIP_H - FLOOR_T + 1))
        sock.translate(V(0, 0, FLOOR_T))
        body = body.cut(sock)
        # chamfered mouth on top: a wedge that opens the socket a little
        mouth = Part.makePolygon([V(cx - DT_NECK / 2 - MOUTH_CH, T + 0.01, STRIP_H + 0.01),
                                  V(cx + DT_NECK / 2 + MOUTH_CH, T + 0.01, STRIP_H + 0.01),
                                  V(cx + DT_NECK / 2, T + 0.01, STRIP_H - MOUTH_CH),
                                  V(cx - DT_NECK / 2, T + 0.01, STRIP_H - MOUTH_CH),
                                  V(cx - DT_NECK / 2 - MOUTH_CH, T + 0.01, STRIP_H + 0.01)])
        body = body.cut(Part.Face(mouth).extrude(V(0, -DT_DEPTH - 0.02, 0)))
        # screw through the back, countersunk from the socket side
        body = body.cut(Part.makeCylinder(SCREW_D / 2, BACK_T + 2, V(cx, -1, SCREW_Z), V(0, 1, 0)))
        body = body.cut(Part.makeCone(SCREW_D / 2, SCREW_HEAD / 2, (SCREW_HEAD - SCREW_D) / 2,
                                      V(cx, BACK_T - (SCREW_HEAD - SCREW_D) / 2 + 0.01, SCREW_Z), V(0, 1, 0)))
    return body.removeSplitter(), centres, L


def tongue_profile(cx=0.0):
    """Dovetail tongue for a holder, matching the sockets (with TONGUE_CLR per face)."""
    c = TONGUE_CLR
    return Part.makePolygon([V(cx - DT_BASE / 2 + c, BACK_T + c, 0), V(cx + DT_BASE / 2 - c, BACK_T + c, 0),
                             V(cx + DT_NECK / 2 - c, T, 0), V(cx - DT_NECK / 2 + c, T, 0),
                             V(cx - DT_BASE / 2 + c, BACK_T + c, 0)])


STRIPS = {n: strip(n) for n in SIZES}

# ---------------- checks ----------------
import math
for n, (body, centres, L) in STRIPS.items():
    bb = body.optimalBoundingBox()
    print("strip of %d: %.1f x %.1f x %.1f mm (on the bed: %.1f x %.1f, %.1f tall)"
          % (n, bb.XLength, bb.YLength, bb.ZLength, bb.XLength, bb.ZLength, bb.YLength))
    if max(bb.XLength, bb.ZLength) > 178:
        print("  WARNING: bigger than 178 mm, tight on the A1 mini bed (180 x 180)")
    print("  dock centres:", ["%+.1f" % c for c in centres])
    print("  volume %.1f cm3, solid valid: %s" % (body.Volume / 1000, body.isValid()))
side = math.degrees(math.atan((DT_BASE - DT_NECK) / 2 / DT_DEPTH))
print("dovetail: neck %.1f, base %.1f, depth %.1f -> sides %.1f deg from square (overhang printable if < 45)"
      % (DT_NECK, DT_BASE, DT_DEPTH, side))
print("thinnest wall between sockets: %.1f mm (at the back), %.1f at the front" % (PITCH - DT_BASE, PITCH - DT_NECK))
print("strip %.1f mm thick; screw 4 x 16 goes %.1f mm into the 19.5 chipboard" % (T, 16 - BACK_T))

for n, (body, centres, L) in STRIPS.items():
    # export lying on the back face (the one against the batten): sockets open upwards, no supports
    placed = body.copy()
    placed.rotate(V(0, 0, 0), V(1, 0, 0), 90)          # +Y (front) -> +Z: back face on the bed
    pb = placed.BoundBox
    placed.translate(V(-(pb.XMin + pb.XMax) / 2, -(pb.YMin + pb.YMax) / 2, -pb.ZMin))
    mesh = MeshPart.meshFromShape(Shape=placed, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
    mesh.write(os.path.join(OUT_DIR, "dock_strip_%d.stl" % n))
    print("wrote dock_strip_%d.stl" % n, mesh.CountFacets, "facets")

