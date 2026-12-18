# Safety cover for the terminal face of an arcade switching PSU (+5V 15A, +12V, -5V, voltage display).
# The PSU lies on its side on the cabinet wall and its terminal face (130 x 60) sticks out from it.
#   FRAME: fixed by the two screws (top and bottom) that already hold the PSU brackets. Its top part
#          has a window over the voltage display and the trimmer.
#   DOOR:  L-shaped (front + outer side), slides out sideways, away from the wall, and comes off.
#          A tooth on its lower edge drops into a notch: lift 1 mm, then pull.
# The frame goes back along the PSU for about a third of its length (SKIRT), with ventilation slits
# in its side. The cables run in the gap between the PSU and that side, and come out at the back or
# through a notch in the bottom wall, open to the back.
#
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" psu_cover.py
#
# The model is built with the wall on the left of the face, then mirrored if WALL_SIDE is "right".
# Coordinates (mm), before mirroring:
#                   X = away from the cabinet wall (0 = wall)
#                   Y = up, along the face (0 = bottom end, AC terminals; 130 = top, display)
#                   Z = out of the face (0 = face plane)
import os
import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ---------------- PARAMETERS ----------------
WALL_SIDE = "right"             # where the cabinet wall is, looking at the terminals
FACE_H, FACE_W = 130.0, 60.0    # PSU face (measured)
PSU_L    = 190.0                # length of the PSU body (ESTIMATED, MEASURE)
SKIRT    = round(PSU_L / 3)     # how far the cover goes back along the PSU
EXTRA_W  = 10.0                 # extra width for the cables (a finger is 12)
CLR      = 2.0                  # play above and below the face
DEPTH    = 32.0                 # room in front of the face for terminals and wires (CHECK)
BRK_T    = 1.5                  # bracket sheet: the cover stays this far off the wall
T        = 2.5                  # walls
T_END    = 4.0                  # top and bottom walls
DOOR_T   = 2.0                  # door plate
LIP      = 2.0                  # front lip and back ledge of the grooves
LEDGE    = 4.0                  # how far lip and ledge overlap the door
G        = 0.35                 # sliding play
LIFT     = 1.3                  # room above the door, to lift it off the tooth
TOOTH    = 1.0                  # height of the tooth
DIV_Y    = 91.0                 # divider between display and terminals (from the photo)
DIV_GAP  = 11.0                 # the divider stops this far from the face: a finger is 12
WIN      = (6.0, 57.0, 97.0, 128.0)   # display window: X0, X1, Y0, Y1 (from the photo)
NOTCH    = 30.0                 # cables going down: notch in the bottom wall beside the PSU, from the back
# room for the screws that fix the brackets to the PSU (from the photo): X0, X1, depth into the wall
RELIEF   = (13.0, 33.0, 2.5)
VENT     = (3.0, 8.0)           # ventilation slits in the side: width, pitch
# existing screws (ESTIMATED FROM THE PHOTO, MEASURE): distance beyond the end of the face,
# Z (negative = behind the face), slot length along Y
SCREW_TOP = (22.0, -5.0, 10.0)
SCREW_BOT = (12.0, -5.0, 6.0)
SCREW_D  = 5.0
TAB_T    = 4.0
TAB_W    = 16.0
# rounding
R_TOP, R_BOT = 6.0, 5.0         # outer corners, seen from the front
R_FRONT  = 3.0                  # front edges of frame and door
R_WIN    = 6.0                  # corners of the display window
C_WIN    = 1.5                  # flare of the window
R_NOTCH  = 4.0                  # corners of the cable notches
R_SMALL  = 1.2                  # tabs and grip

# ---------------- derived ----------------
X0, XI0 = BRK_T, BRK_T + T
XI1 = FACE_W + EXTRA_W
XO = XI1 + T
YB, YT = -CLR, FACE_H + CLR
FP = DEPTH + DOOR_T + G + LIP
GY0 = YB - 1.5                  # bottom of the lower groove: the door rests here
DY1 = DIV_Y + LEDGE             # top edge of the door
LEDGE_Z = DEPTH - 8             # back of the ledges behind the door


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r):
    b = box(x0, x1, y0, y1, z0, z1)
    return b.makeFillet(r, [e for e in b.Edges if e.BoundBox.ZLength > 1e-3])


def along(shape, axis, test=lambda b: True):
    """Straight edges parallel to an axis that pass the test on their bounding box."""
    out = []
    for e in shape.Edges:
        b = e.BoundBox
        d = {"x": b.XLength, "y": b.YLength, "z": b.ZLength}
        if d.pop(axis) > 1e-3 and max(d.values()) < 1e-3 and test(b):
            out.append(e)
    return out


def near(a, b):
    return abs(a - b) < 0.01


def envelope():
    """Outside of the frame: rounded everywhere except on the wall side and towards the PSU."""
    b = box(X0, XO, YB - T_END, YT + T_END, -SKIRT, FP)
    b = b.makeFillet(R_TOP, along(b, "z", lambda q: near(q.XMin, XO) and q.YMin > 0))
    b = b.makeFillet(R_BOT, along(b, "z", lambda q: near(q.XMin, XO) and q.YMin < 0))
    b = b.makeFillet(R_FRONT, [e for e in b.Edges if near(e.BoundBox.ZMin, FP) and near(e.BoundBox.ZMax, FP)
                                  and e.BoundBox.XMax > X0 + 0.01])
    return b.makeFillet(R_SMALL, [e for e in b.Edges if near(e.BoundBox.ZMax, -SKIRT) and e.BoundBox.XMax > X0 + 0.01])


def tooth(h, play):
    """Ramp towards the wall (goes in), steep outwards (holds)."""
    x1 = XO - 6 + play
    pts = [V(x1 - 8 - 2 * play, GY0 + 0.01, DEPTH - play), V(x1, GY0 + 0.01, DEPTH - play),
           V(x1, GY0 - h, DEPTH - play), V(x1 - 3 - 2 * play, GY0 - h, DEPTH - play)]
    return Part.Face(Part.makePolygon(pts + pts[:1])).extrude(V(0, 0, DOOR_T + 2 * play))


# ---------------- frame ----------------
frame = box(X0, XI0, YB - T_END, YT + T_END, 0, FP)                     # along the wall
for p in (
    box(X0, XO, YB - T_END, YB, -SKIRT, FP),                                 # bottom
    box(X0, XO, YT, YT + T_END, -SKIRT, FP),                                 # top
    box(X0, XO, YB - T_END, YB + LEDGE, LEDGE_Z, FP),                   # lower groove
    box(X0, XO, DIV_Y, YT + T_END, DEPTH - LIP, FP),                    # display plate
    box(X0, XO, DIV_Y, DY1 + LIFT + 1, LEDGE_Z, FP),                    # upper groove
    box(X0, XO, DIV_Y, DIV_Y + T, DIV_GAP, FP),                          # divider
    box(XI1, XO, YB - T_END, YT + T_END, -SKIRT, 0),                    # side along the PSU
    box(XI1, XO, DIV_Y, YT + T_END, -1, FP),                            # outer side of the display part
):
    frame = frame.fuse(p)
frame = frame.common(envelope())

screws = []
for sign, (dist, zs, slot) in ((1, SCREW_TOP), (-1, SCREW_BOT)):
    ys = (FACE_H if sign > 0 else 0) + sign * dist
    yw = YT + T_END if sign > 0 else YB - T_END
    yf = ys + sign * (slot / 2 + SCREW_D / 2 + 5)
    za, zb = zs - TAB_W / 2, zs + TAB_W / 2
    y0 = yw - sign
    top = min(zb + abs(yf - yw), FP - R_FRONT - 1)           # where the 45 deg edge meets the wall
    p = [V(X0, y0, za), V(X0, yf, za), V(X0, yf, zb), V(X0, yf - sign * (top - zb), top), V(X0, y0, top)]
    tab = Part.Face(Part.makePolygon(p + p[:1])).extrude(V(TAB_T, 0, 0))
    tab = tab.makeFillet(6, along(tab, "x", lambda q: near(q.YMin, yf)))
    tab = tab.makeFillet(R_SMALL, [e for e in tab.Edges if near(e.BoundBox.XMin, X0 + TAB_T)
                                   and not (near(e.BoundBox.YMin, y0) and near(e.BoundBox.YMax, y0))])
    p = [V(X0 + 1, y0, 4), V(X0 + TAB_T + 5, y0, 4), V(X0 + TAB_T + 5, yw, 4),
         V(X0 + TAB_T, yw + sign * 5, 4), V(X0 + 1, yw + sign * 5, 4)]
    frame = frame.fuse(tab).fuse(Part.Face(Part.makePolygon(p + p[:1])).extrude(V(0, 0, 10)))   # stiffener
    for y in (ys - slot / 2, ys + slot / 2):
        frame = frame.cut(Part.makeCylinder(SCREW_D / 2, 10, V(X0 - 1, y, zs), V(1, 0, 0)))
    frame = frame.cut(box(X0 - 1, X0 + 9, ys - slot / 2, ys + slot / 2, zs - SCREW_D / 2, zs + SCREW_D / 2))
    screws.append((ys, zs))

# door channel. Behind the door its sides open at 45 deg: no supports, and the door still can't be
# pushed in, because it wedges between the two slopes
t, d = DY1 + LIFT, DEPTH - G
p = [V(XI0, GY0, d), V(XI0, GY0, DEPTH + DOOR_T + G), V(XI0, t, DEPTH + DOOR_T + G), V(XI0, t, d),
     V(XI0, t - 8, d - 8), V(XI0, GY0 + 8, d - 8)]
frame = frame.cut(Part.Face(Part.makePolygon(p + p[:1])).extrude(V(XO + 1 - XI0, 0, 0)))
frame = frame.cut(tooth(TOOTH + 0.3, G))
frame = frame.cut(rbox(WIN[0], WIN[1], WIN[2], WIN[3], DEPTH - 5, FP + 1, R_WIN))
flare = rbox(WIN[0] - C_WIN, WIN[1] + C_WIN, WIN[2] - C_WIN, WIN[3] + C_WIN, FP - C_WIN, FP, R_WIN + C_WIN)
flare = flare.makeChamfer(C_WIN - 0.01, [e for e in flare.Edges if near(e.BoundBox.ZMax, FP - C_WIN)])
frame = frame.cut(flare)
n = box(FACE_W, XI1, YB - T_END - 1, YB + 0.5, -SKIRT - 5, -SKIRT + NOTCH)
frame = frame.cut(n.makeFillet(R_NOTCH, along(n, "y", lambda q: near(q.ZMin, -SKIRT + NOTCH))))
for y, s in ((YT, 1), (YB, -1)):                                        # relief, 45 deg sides
    a, b, d = RELIEF
    p = [V(a - d, y, -SKIRT - 1), V(b + d, y, -SKIRT - 1), V(b, y + s * d, -SKIRT - 1), V(a, y + s * d, -SKIRT - 1)]
    frame = frame.cut(Part.Face(Part.makePolygon(p + p[:1])).extrude(V(0, 0, SKIRT + 3)))
w, pitch = VENT
y = 12.0
while y < YT - 12:
    n = box(XI1 - 1, XO + 1, y, y + w, -SKIRT + 12, -8)
    frame = frame.cut(n.makeFillet(w / 2 - 0.01, along(n, "x")))
    y += pitch
frame = frame.removeSplitter()

# ---------------- door ----------------
door = box(XI0 + G, XO, GY0, DY1, DEPTH, DEPTH + DOOR_T)
door = door.fuse(box(XI1, XO, YB + LEDGE + G, DIV_Y - LIFT - 0.2, 0.5, DEPTH + 1))
door = door.fuse(box(XI1, XO, YB + G, YB + LEDGE + 1, 0.5, LEDGE_Z - G))
y1, y2 = YB + G, YB + LEDGE + G + 0.1                     # closes the corner above the sloped ledge
p = [V(XI1, y, z) for y, z in ((y1, DEPTH + 0.5), (y1, DEPTH - (y1 - GY0) + 0.2),
                               (y2, DEPTH - (y2 - GY0) + 0.2), (y2, DEPTH + 0.5))]
door = door.fuse(Part.Face(Part.makePolygon(p + p[:1])).extrude(V(T, 0, 0)))
ya, yb = YB + LEDGE + G, DIV_Y - LIFT - 0.2
p = [V(XI1 + 0.1, ya, DEPTH + 0.1), V(XI1 - 3, ya, DEPTH + 0.1), V(XI1 - 3, ya, DEPTH), V(XI1, ya, DEPTH - 3),
     V(XI1 + 0.1, ya, DEPTH - 3)]
door = door.fuse(Part.Face(Part.makePolygon(p + p[:1])).extrude(V(0, yb - ya, 0)))    # fills the rounded corner
side = box(X0, XO, GY0 - 1, YT + 1, -SKIRT - 1, DEPTH + DOOR_T)
side = side.makeFillet(R_FRONT, along(side, "y", lambda q: near(q.XMin, XO) and near(q.ZMin, DEPTH + DOOR_T)))
door = door.common(side).common(envelope())
door = door.fuse(tooth(TOOTH, 0))
ym = (YB + DIV_Y) / 2
# grip: a ridge on the front, steep towards the wall (push here), 45 deg on the other side
p = [V(XI1 - 16, ym - 22, DEPTH + 1), V(XI1 - 16, ym - 22, DEPTH + DOOR_T + 5),
     V(XI1 - 13.5, ym - 22, DEPTH + DOOR_T + 5), V(XI1 - 7.5, ym - 22, DEPTH + 1)]
grip = Part.Face(Part.makePolygon(p + p[:1])).extrude(V(0, 44, 0))
grip = grip.makeFillet(R_SMALL - 0.1, [e for e in grip.Edges if e.BoundBox.ZMax > DEPTH + DOOR_T + 4])
door = door.fuse(grip)
door = door.removeSplitter()


def sided(s):
    """Built shape -> real one, on the chosen side."""
    return s.mirror(V(), V(1, 0, 0)) if WALL_SIDE == "right" else s.copy()


def printed(name):
    if name == "frame":       # front on the bed, turned to fit 180 x 180
        s = frame.copy()
        s.rotate(V(), V(0, 1, 0), 180)
        def size(a):
            c = s.copy()
            c.rotate(V(), V(0, 0, 1), a)
            q = c.optimalBoundingBox(False)
            return max(q.XLength, q.YLength)
        s.rotate(V(), V(0, 0, 1), min(range(-60, 61, 5), key=size))
    else:                     # outer side on the bed
        s = door.copy()
        s.rotate(V(), V(0, 1, 0), 90)
    s = sided(s)              # a mirrored print layout is the mirrored part, same face on the bed
    b = s.optimalBoundingBox(False)
    s.translate(V(-b.XMin, -b.YMin, -b.ZMin))
    return s


# ---------------- checks ----------------
def moved(s, x, y, z):
    c = s.copy()
    c.translate(V(x, y, z))
    return c


def main():
    for n, s in (("frame", frame), ("door", door)):
        b = s.BoundBox
        print("%s: valid %s, solids %d, %.1f x %.1f x %.1f" % (n, s.isValid(), len(s.Solids),
                                                               b.XLength, b.YLength, b.ZLength))
    print("overlap, door closed: %.3f mm3" % frame.common(door).Volume)
    worst = 0
    for i in range(0, 81, 2):
        d = door.copy()
        d.translate(V(i, TOOTH + 0.1, 0))
        worst = max(worst, frame.common(d).Volume)
    print("overlap while sliding out, lifted: %.3f mm3" % worst)
    d = door.copy()
    d.translate(V(2, 0, 0))
    print("overlap if pulled without lifting: %.3f mm3 (must be > 0)" % frame.common(d).Volume)
    push = 0.0                # how far in the door goes when pressed, at whatever height it slips best
    while push < 6 and any(frame.common(moved(door, 0, h / 10, -push - 0.1)).Volume < 1e-4 for h in range(0, 14)):
        push += 0.1
    print("door pushed in stops after: %.1f mm" % push)
    psu = box(0, FACE_W, 0, FACE_H, -PSU_L, 0)
    print("overlap with the PSU: %.3f mm3" % psu.common(frame.fuse(door)).Volume)
    for n in ("frame", "door"):
        s = printed(n)
        m = MeshPart.meshFromShape(Shape=s, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
        m.write(os.path.join(HERE, "psu_cover_%s.stl" % n))
        b = m.BoundBox
        print("%s STL: %.1f x %.1f x %.1f, watertight %s" % (n, b.XLength, b.YLength, b.ZLength, m.isSolid()))
    doc = App.newDocument("PSUCover")
    doc.addObject("Part::Feature", "Frame").Shape = sided(frame)
    doc.addObject("Part::Feature", "Door").Shape = sided(door)
    doc.recompute()
    doc.saveAs(os.path.join(HERE, "psu_cover.FCStd"))


HERE = os.path.dirname(os.path.abspath(__file__))
if not globals().get("NO_EXPORT"):
    main()
