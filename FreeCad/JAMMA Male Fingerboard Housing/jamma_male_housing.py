# Two-piece housing for a JAMMA male fingerboard (56-way edge PCB of a JAMMA extension),
# with the wires soldered on both faces and covered by hot glue.
# The gold fingers stick out of the front by FINGER_OUT, the wires leave from the back.
# - The PCB short edges are clamped between the two halves (lips of EDGE_GRIP).
# - A 1 mm notch filed into each short edge of the PCB takes a key of the top half,
#   so pulling the case pulls the PCB (and not the solder joints).
# - Rear wings and grip grooves give a hold for pulling, the flat back of the wings is
#   where you push with the thumbs.
# - Zip-tie bridges in the tail tie the wire groups to the case (strain relief).
# - Closed with 4 x M3x10 screws + nuts.
# FreeCAD script: edit the parameters below and run it again
#   - from FreeCAD: Macro > Macros... > Execute
#   - from a terminal: /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd jamma_male_housing.py
# All dimensions are in mm.
# Axes: X = along the pin row, Y = mating axis (finger edge at Y=0, wires leave at +Y),
#       Z = up (PCB bottom face at Z=0, which is also the split plane of the two halves).

import os
import FreeCAD as App
import Part
import Mesh

# ------------- PARAMETERS -------------
# --- PCB (measure with a caliper) ---
PCB_W      = 110.0  # width along the pin row (28 x 3.96 = 110.9 pitch span: check it)
PCB_L      = 24.5   # depth, finger edge to back edge
PCB_T      = 1.5    # thickness
FINGER_OUT = 10.0   # how much of the PCB sticks out of the case (gold fingers ~9 mm)
GLUE_TOP   = 3.25   # wires + hot glue above the PCB (worst board: 8 mm total)
GLUE_BOT   = 3.25   # wires + hot glue below the PCB

# --- notch filed into both short edges of the PCB ---
NOTCH      = True
NOTCH_Y    = 15.0   # notch centre, from the finger edge (inside the case, behind the fingers)
NOTCH_L    = 3.0    # notch length along Y
NOTCH_D    = 1.0    # notch depth into the PCB (pad 1 / 28 are ~1.5 mm from the edge)

# --- fits ---
CLR_X      = 0.3    # PCB side clearance (each side)
CLR_Y      = 0.3    # PCB back edge clearance
SQUEEZE    = 0.1    # the PCB pocket is this much shallower than the PCB: the halves clamp it
GLUE_MARGIN = 0.75  # extra room over the glue, each side
EDGE_GRIP  = 1.2    # lips over/under the PCB short edges (keep the glue off these 1.2 mm)
FRONT_GAP  = 1.2    # front wall opening above/below the PCB, for the thin edge of the glue
KEY_CLR    = 0.2    # clearance of the key in the notch (Y, and X at the tip)

# --- body ---
PLATE      = 2.4    # top and bottom plates
SIDE       = 8.0    # side walls (the screws go through them)
FRONT_T    = 2.0    # front wall
TAIL       = 14.0   # case length behind the PCB back edge (wire bend + zip ties)
WING       = 8.0    # rear wings: how far they stick out on each side
WING_L     = 12.0   # rear wings: length along Y
ROUND      = 2.0    # radius of the vertical corners
GROOVES    = (4.0, 8.0, 12.0)    # grip grooves on top/bottom faces, Y from the case front
GROOVE_W   = 2.0
GROOVE_D   = 0.8
GROOVE_X   = 90.0   # groove length

# --- zip ties (tie loops around a bridge of the plate) ---
TIE_X      = (-36.0, 0.0, 36.0)
TIE_SLOT_W = 2.2    # along X
TIE_SLOT_L = 4.5    # along Y (ties up to 4 mm wide)
TIE_BRIDGE = 5.0    # bridge between the two slots

# --- screws: M3x10 + hex nut ---
SCREW_D    = 3.4
HEAD_D     = 6.5
HEAD_FLOOR = 4.5    # Z of the counterbore floor (screw goes from here down 10 mm)
NUT_AF     = 5.7    # nut across flats + clearance
NUT_SEAT   = -3.0   # Z of the nut seat (nut pocket open from the bottom face up to here)

OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
# --------------------------------------

SLOT_W = PCB_W + 2 * CLR_X                  # PCB pocket width
CAV_W = PCB_W - 2 * EDGE_GRIP               # cavity width (lips over the PCB edges)
Z_BOT = -(GLUE_BOT + GLUE_MARGIN + PLATE)   # bottom face
Z_TOP = PCB_T + GLUE_TOP + GLUE_MARGIN + PLATE
CAV_Z0 = Z_BOT + PLATE
CAV_Z1 = Z_TOP - PLATE
Y0 = FINGER_OUT                             # case front
Y1 = PCB_L + TAIL                           # case back
OUT_W = SLOT_W + 2 * SIDE
SCREW_X = SLOT_W / 2 + SIDE / 2
SCREW_Y = (Y0 + 5.0, Y1 - WING_L / 2)
TIE_Y = PCB_L + CLR_Y + (TAIL - CLR_Y) / 2


def box(x0, y0, z0, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, App.Vector(x0, y0, z0))


def outer():
    h = Z_TOP - Z_BOT
    body = box(-OUT_W / 2, Y0, Z_BOT, OUT_W, Y1 - Y0, h)
    body = body.fuse(box(-OUT_W / 2 - WING, Y1 - WING_L, Z_BOT, OUT_W + 2 * WING, WING_L, h))
    body = body.removeSplitter()
    vert = [e for e in body.Edges
            if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > h - 0.01]
    body = body.makeFillet(ROUND, vert)
    # grip grooves across the top and bottom faces
    for g in GROOVES:
        for z in (Z_TOP - GROOVE_D, Z_BOT):
            body = body.cut(box(-GROOVE_X / 2, Y0 + g - GROOVE_W / 2, z, GROOVE_X, GROOVE_W, GROOVE_D))
    return body


def hexagon(x, y, z0, h):
    import math
    r = NUT_AF / math.sqrt(3)
    v = [App.Vector(x + r * math.cos(math.radians(30 + 60 * i)),
                    y + r * math.sin(math.radians(30 + 60 * i)), z0) for i in range(6)]
    return Part.Face(Part.makePolygon(v + [v[0]])).extrude(App.Vector(0, 0, h))


def cyl(x, y, z0, d, h):
    return Part.makeCylinder(d / 2, h, App.Vector(x, y, z0))


def common_cuts(body):
    # wire / glue cavity, from behind the front wall out through the back
    body = body.cut(box(-CAV_W / 2, Y0 + FRONT_T, CAV_Z0, CAV_W, Y1 - Y0, CAV_Z1 - CAV_Z0))
    # front wall opening: PCB + thin glue edge
    body = body.cut(box(-CAV_W / 2, Y0 - 1, -FRONT_GAP, CAV_W, FRONT_T + 2, PCB_T + 2 * FRONT_GAP))
    # zip-tie slots through both plates
    for tx in TIE_X:
        for sx in (-1, 1):
            x = tx + sx * (TIE_BRIDGE / 2 + TIE_SLOT_W / 2)
            body = body.cut(box(x - TIE_SLOT_W / 2, TIE_Y - TIE_SLOT_L / 2, Z_BOT - 1,
                                TIE_SLOT_W, TIE_SLOT_L, Z_TOP - Z_BOT + 2))
    # screws
    for sx in (-1, 1):
        for y in SCREW_Y:
            x = sx * SCREW_X
            body = body.cut(cyl(x, y, Z_BOT - 1, SCREW_D, Z_TOP - Z_BOT + 2))
            body = body.cut(cyl(x, y, HEAD_FLOOR, HEAD_D, Z_TOP))
            body = body.cut(hexagon(x, y, Z_BOT - 1, NUT_SEAT - Z_BOT + 1))
    return body


def halves():
    full = common_cuts(outer())
    big = 400
    bottom = full.common(box(-big / 2, -big / 2, Z_BOT - 1, big, big, -Z_BOT + 1))
    top = full.common(box(-big / 2, -big / 2, 0, big, big, Z_TOP + 1))
    # PCB pocket in the top half, open at the front, closed at the back (back stop)
    pocket = box(-SLOT_W / 2, Y0 - 1, 0, SLOT_W, PCB_L + CLR_Y - Y0 + 1, PCB_T - SQUEEZE)
    if NOTCH:
        # keys left standing in the pocket, they sit in the PCB notches
        kl = NOTCH_L - 2 * KEY_CLR
        kd = NOTCH_D - KEY_CLR + CLR_X
        for sx in (-1, 1):
            x0 = SLOT_W / 2 - kd if sx > 0 else -SLOT_W / 2
            pocket = pocket.cut(box(x0, NOTCH_Y - kl / 2, -1, kd, kl, PCB_T + 2))
    top = top.cut(pocket)
    return bottom.removeSplitter(), top.removeSplitter()


def pcb():
    p = box(-PCB_W / 2, 0, 0, PCB_W, PCB_L, PCB_T)
    if NOTCH:
        for sx in (-1, 1):
            x0 = PCB_W / 2 - NOTCH_D if sx > 0 else -PCB_W / 2 - 0.01
            p = p.cut(box(x0, NOTCH_Y - NOTCH_L / 2, -1, NOTCH_D + 0.01, NOTCH_L, PCB_T + 2))
    glue = box(-CAV_W / 2 + 0.5, FINGER_OUT + FRONT_T, -GLUE_BOT, CAV_W - 1,
               PCB_L - FINGER_OUT - FRONT_T, PCB_T + GLUE_BOT + GLUE_TOP)
    return p, glue


b, t = halves()
p, g = pcb()
print(f"outside {OUT_W + 2 * WING:.1f} x {Y1 - Y0:.1f} x {Z_TOP - Z_BOT:.1f} mm "
      f"(front section {OUT_W:.1f} wide), case front at Y={Y0}")
print(f"cavity {CAV_W:.1f} wide, {CAV_Z1 - CAV_Z0:.2f} high (PCB + glue {PCB_T + GLUE_TOP + GLUE_BOT:.2f})")
print(f"screw length from counterbore floor to bottom: {HEAD_FLOOR - Z_BOT:.1f} mm, nut z {NUT_SEAT - 2.4:.1f}..{NUT_SEAT}")
print("valid:", b.isValid(), t.isValid(),
      "| overlap halves:", round(b.common(t).Volume, 3),
      "| PCB vs halves:", round(p.common(b).Volume, 3), round(p.common(t).Volume, 3),
      "| glue vs halves:", round(g.common(b).Volume, 3), round(g.common(t).Volume, 3))

doc = App.newDocument("JammaMaleHousing")
for name, shp in (("Bottom", b), ("Top", t), ("PCB_reference", p), ("Glue_reference", g)):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shp
doc.recompute()
doc.saveAs(os.path.join(OUT_DIR, "jamma_male_housing.FCStd"))

# print orientation: both halves on their flat outer face, cavity up
bp = b.copy()
bp.translate(App.Vector(0, 0, -bp.BoundBox.ZMin))
tp = t.copy()
tp.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 180)
tp.translate(App.Vector(0, 0, -tp.BoundBox.ZMin))
Mesh.Mesh(bp.tessellate(0.02)).write(os.path.join(OUT_DIR, "bottom.stl"))
Mesh.Mesh(tp.tessellate(0.02)).write(os.path.join(OUT_DIR, "top.stl"))
print("bottom.stl", bp.BoundBox, "\ntop.stl", tp.BoundBox)
