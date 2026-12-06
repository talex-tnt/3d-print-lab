# Two-piece housing for a JAMMA male fingerboard (56-way edge PCB of a JAMMA extension),
# with the wires soldered on both faces and covered by hot glue.
# The gold fingers stick out of the front by FINGER_OUT, the wires leave from the back.
# - The PCB short edges are clamped between the two halves (lips of EDGE_GRIP).
# - The two front screws pass through a round notch in each short edge of the PCB:
#   pulling the case pulls the PCB through a steel screw (and not through the solder joints).
#   The notch is drilled through the assembled case, so it lands exactly on the screw.
# - The back of the wire cavity narrows like a funnel, to bring the outer wires towards
#   the centre where the bundle is tied; the exit edges are rounded.
# - Rear wings and grip grooves give a hold for pulling, the flat back of the wings is
#   where you push with the thumbs.
# - Zip-tie bridges in the tail tie the wire groups to the case (strain relief).
# - Engraved labels: PARTS SIDE on the top (pins 1-28), SOLDER SIDE on the bottom (pins A-f),
#   and the power pins next to the pin 1 end, so the orientation is obvious at a glance.
# - Closed with 4 x M3x12 button head screws (ISO 7380) + nuts.
# FreeCAD script: edit the parameters below and run it again
#   - from FreeCAD: Macro > Macros... > Execute
#   - from a terminal: "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" jamma_male_housing.py
# All dimensions are in mm.
# Axes: X = along the pin row, Y = mating axis (finger edge at Y=0, wires leave at +Y),
#       Z = up (PCB bottom face at Z=0, which is also the split plane of the two halves).

import math
import os
import FreeCAD as App
import Part
import Mesh

# ------------- PARAMETERS -------------
# --- PCB (measure with a caliper) ---
PCB_W      = 113.0  # width along the pin row (measured with a caliper: 113.0)
PCB_L      = 24.5   # depth, finger edge to back edge
PCB_T      = 1.5    # thickness
FINGER_OUT = 10.0   # how much of the PCB sticks out of the case (gold fingers ~9 mm)
GLUE_TOP   = 3.25   # wires + hot glue above the PCB (worst board: 8 mm total)
GLUE_BOT   = 3.25   # wires + hot glue below the PCB

# --- fits ---
CLR_X      = 0.3    # PCB side clearance (each side)
CLR_Y      = 0.3    # PCB back edge clearance
SQUEEZE    = 0.1    # the PCB pocket is this much shallower than the PCB: the halves clamp it
GLUE_MARGIN = 0.75  # extra room over the glue, each side
EDGE_GRIP  = 1.2    # lips over/under the PCB short edges (keep the glue off these 1.2 mm)
FRONT_GAP  = 1.2    # front wall opening above/below the PCB, for the thin edge of the glue

# --- body ---
PLATE      = 2.4    # top and bottom plates
WALL_OUT   = 1.2    # plastic outside the screw heads / nuts
FRONT_T    = 2.0    # front wall
TAIL       = 14.0   # case length behind the PCB back edge (wire bend + zip ties)
FUNNEL_W   = 88.0   # width of the wire cavity at the back of the body (it is CAV_W at the PCB)
SNOUT_L    = 20.0   # snout behind the body: the funnel goes on for this length (0 = no snout)
SNOUT_W    = None   # width of the wire exit at the end of the snout (None: same funnel angle)
SNOUT_WALL = 2.4    # side walls of the snout
EXIT_ROUND = 1.5    # radius on the edges of the wire exit
WING       = 8.0    # rear wings: how far they stick out on each side
WING_L     = 12.0   # rear wings: length along Y
ROUND      = 2.0    # radius of the vertical corners
GROOVES    = (4.0, 8.0, 12.0)    # grip grooves on top/bottom faces, Y from the case front
GROOVE_W   = 2.0
GROOVE_D   = 0.8
GROOVE_X   = 60.0   # groove length (the ends of the front zone carry the power pin labels)

# --- zip ties (tie loops around a bridge of the plate) ---
TIE_X      = (-34.0, 0.0, 34.0)
TIE_SLOT_W = 2.2    # along X
TIE_SLOT_L = 4.5    # along Y (ties up to 4 mm wide)
TIE_BRIDGE = 5.0    # bridge between the two slots

# --- screws: M3x12 button head (ISO 7380, head 5.7 x 1.65) + hex nut ---
SCREW_NOM  = 3.0    # screw shank, what bites into the PCB notch
SCREW_D    = 3.4    # clearance hole in the plastic
SCREW_IN   = 0.8    # how far the front screws reach into the PCB short edges
NOTCH_DRILL = 3.5   # drill for the notches, on the screw axis: bigger than the screw, so the
                    # notch is deeper than SCREW_IN and the PCB width may be off by
                    # +-(NOTCH_DRILL - SCREW_NOM) without the screws hitting the PCB
FRONT_SCREW_Y = 14.5  # Y of the front screws = centre of the PCB notches (from the finger edge)
REAR_SCREW_Y  = None  # None: in the middle of the wings
HEAD_D     = 6.2    # counterbore for the head
HEAD_DEPTH = 2.1    # counterbore depth (the head sits ~0.5 mm below the top face)
NUT_AF     = 5.7    # nut across flats + clearance (pocket open on the bottom face, nut flush)
# solid column around each front screw: it fills the glue space near the PCB edge, so the
# head and the nut have plastic under them. Keep wires and glue out of it.
BOSS_R     = 3.4    # radius around the screw
BOSS_GAP   = 0.5    # gap between the column and the PCB faces (room for solder on pads 1/28)

# --- engraved labels ---
# Read with the wires towards you and the fingers pointing away. Looking at the parts side
# that way, pin 1 is on the RIGHT = -X here (as on a game board: parts side up, fingers away,
# power pins on the right); pin A is right under it.
PIN1_SIDE   = -1               # pin 1 / A end is at -X
LABEL_DEPTH = 0.6
LABEL_FONT  = "Ubuntu-B.ttf"   # from FreeCAD's fonts folder, or a full path to a .ttf
SIDE_LABELS = {                # face: [(text, cap height)], centred on the snout
    "top":    [("PARTS SIDE", 6.0), ("COMPONENT SIDE - TOP", 3.0)],
    "bottom": [("SOLDER SIDE", 6.0), ("BOTTOM", 3.0)],
}
POWER_LABELS = {               # next to the pin 1 / pin A end, between the grooves and the screws
    "top":    [("1-2 GND", 2.8), ("3-4 +5V", 2.8), ("6 +12V", 2.8)],
    "bottom": [("A-B GND", 2.8), ("C-D +5V", 2.8), ("F +12V", 2.8)],
}
POWER_LABEL_POS = None         # (x, y) centre, None: automatic

# --- drill clip for the PCB notches (drill_clip.stl) ---
# A small C-shaped clip you slide sideways onto a short edge of the PCB: the bottom of the C
# rests on the short edge (notch depth), a front stop rests on the finger edge (notch position).
# Its jaws reach only over the edge strip that the housing keeps free anyway (and further over
# the gold fingers), never over the wires. A guide through both jaws leads a 3.0 mm HSS drill.
# It is symmetric: turn it upside down for the other edge.
CLIP_GUIDE_D = NOTCH_DRILL + 0.15   # guide hole (printed holes come out ~0.1 mm small)
CLIP_JAW_T   = 5.0    # each jaw (= guide length on each side of the PCB)
CLIP_SLOT    = PCB_T + 0.05   # slot for the PCB (snug: the jaws flex a little)
CLIP_IN      = 2.5    # how far the jaws reach over the PCB next to the hole (keep-out is 2.7)
CLIP_IN_FRONT = 6.0   # ... and over the gold fingers
CLIP_FINGERS = 8.0    # length of the gold finger zone, from the finger edge
CLIP_OUT     = 3.0    # wall outside the guide
CLIP_FRONT   = 3.0    # front stop in front of the finger edge
CLIP_LEAD_IN = 0.8    # countersink at both ends of the guide

OUT_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.getcwd()
# --------------------------------------

SLOT_W = PCB_W + 2 * CLR_X                  # PCB pocket width
CAV_W = PCB_W - 2 * EDGE_GRIP               # cavity width (lips over the PCB edges)
Z_BOT = -(GLUE_BOT + GLUE_MARGIN + PLATE)   # bottom face
Z_TOP = PCB_T + GLUE_TOP + GLUE_MARGIN + PLATE
CAV_Z0 = Z_BOT + PLATE
CAV_Z1 = Z_TOP - PLATE
Y0 = FINGER_OUT                             # case front
Y1 = PCB_L + TAIL                           # back of the body (back face of the wings)
Y2 = Y1 + SNOUT_L                           # end of the snout = wire exit
YF = PCB_L + CLR_Y                          # funnel start (PCB back edge)
F1 = FUNNEL_W / 2                           # cavity half width at Y1
F2 = (SNOUT_W / 2 if SNOUT_W is not None
      else F1 - (CAV_W / 2 - F1) / (Y1 - YF) * SNOUT_L)   # half width of the wire exit
SCREW_X = PCB_W / 2 + SCREW_NOM / 2 - SCREW_IN
NOTCH_D = NOTCH_DRILL / 2 - (SCREW_X - PCB_W / 2)          # notch depth into the PCB edge
NOTCH_HALF = math.sqrt((NOTCH_DRILL / 2) ** 2 - (SCREW_X - PCB_W / 2) ** 2)   # half its length at the edge
OUT_W = 2 * (SCREW_X + max(HEAD_D / 2, NUT_AF / 2) + WALL_OUT)
SCREW_Y = (FRONT_SCREW_Y, REAR_SCREW_Y if REAR_SCREW_Y is not None else Y1 - WING_L / 2)
TIE_Y = YF + (TAIL - CLR_Y) / 2
HEAD_FLOOR = Z_TOP - HEAD_DEPTH
BOSS_IN = SCREW_X - BOSS_R                  # inner face of the column (X)


def box(x0, y0, z0, dx, dy, dz):
    return Part.makeBox(dx, dy, dz, App.Vector(x0, y0, z0))


def cyl(x, y, z0, d, h):
    return Part.makeCylinder(d / 2, h, App.Vector(x, y, z0))


def prism(pts, z0, h):
    v = [App.Vector(x, y, z0) for x, y in pts]
    return Part.Face(Part.makePolygon(v + [v[0]])).extrude(App.Vector(0, 0, h))


def hexagon(x, y, z0, h):
    # flats facing X (so the nut is only NUT_AF/2 wide towards the cavity and the outside)
    r = NUT_AF / math.sqrt(3)
    pts = [(x + r * math.cos(math.radians(30 + 60 * i)),
            y + r * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
    return prism(pts, z0, h)


def font_path():
    if os.path.isabs(LABEL_FONT):
        return LABEL_FONT
    for d in (os.path.join(App.getResourceDir(), "..", "fonts"), os.path.join(App.getResourceDir(), "fonts"),
              "/System/Library/Fonts/Supplemental", "/usr/share/fonts/truetype/dejavu"):
        f = os.path.normpath(os.path.join(d, LABEL_FONT))
        if os.path.exists(f):
            return f
    raise FileNotFoundError(LABEL_FONT)


def text_faces(txt, cap):
    # makeWireString's size is not the letter height: scale on a capital H
    f = font_path()
    ref = Part.Compound(Part.makeWireString("H", f, 10.0, 0)[0]).BoundBox.YLength
    faces = [Part.Face(ch, "Part::FaceMakerBullseye") for ch in Part.makeWireString(txt, f, 10.0, 0) if ch]
    c = Part.Compound(faces)
    c.scale(cap / ref)
    return c


def label_block(lines):
    # lines stacked downwards, each centred; the block is centred on the origin, reading +X
    parts, y = [], 0.0
    for txt, cap in lines:
        c = text_faces(txt, cap)
        bb = c.BoundBox
        c.translate(App.Vector(-bb.Center.x, y - cap, 0))
        parts.append(c)
        y -= cap * 1.6
    blk = Part.Compound(parts)
    bb = blk.BoundBox
    blk.translate(App.Vector(-bb.Center.x, -bb.Center.y, 0))
    return blk


def engrave(body, lines, x, y, face, z_top=None, z_bot=None):
    blk = label_block(lines)
    if face == "top":        # seen from above, wires towards the reader: turn it 180 deg
        blk.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 180)
        z0, dz = (Z_TOP if z_top is None else z_top) - LABEL_DEPTH, LABEL_DEPTH + 1
    else:                    # seen from below after rolling the part over its long axis
        blk = blk.mirror(App.Vector(0, 0, 0), App.Vector(0, 1, 0))
        z0, dz = (Z_BOT if z_bot is None else z_bot) - 1, LABEL_DEPTH + 1
    blk.translate(App.Vector(x, y, z0))
    cut = Part.makeCompound([f.extrude(App.Vector(0, 0, dz)) for f in blk.Faces])
    return body.cut(cut)


def outer():
    h = Z_TOP - Z_BOT
    body = box(-OUT_W / 2, Y0, Z_BOT, OUT_W, Y1 - Y0, h)
    body = body.fuse(box(-OUT_W / 2 - WING, Y1 - WING_L, Z_BOT, OUT_W + 2 * WING, WING_L, h))
    if SNOUT_L > 0:
        a, b = F1 + SNOUT_WALL, F2 + SNOUT_WALL
        body = body.fuse(prism([(-a, Y1 - 1), (a, Y1 - 1), (b, Y2), (-b, Y2)], Z_BOT, h))
    body = body.removeSplitter()
    vert = [e for e in body.Edges
            if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > h - 0.01]
    body = body.makeFillet(ROUND, vert)
    # grip grooves across the top and bottom faces
    for g in GROOVES:
        for z in (Z_TOP - GROOVE_D, Z_BOT):
            body = body.cut(box(-GROOVE_X / 2, Y0 + g - GROOVE_W / 2, z, GROOVE_X, GROOVE_W, GROOVE_D))
    return body


def cavity():
    # straight part over the PCB, then the funnel to the back
    c = CAV_W / 2
    right = [(c, Y0 + FRONT_T), (c, YF), (F1, Y1)] + ([(F2, Y2)] if SNOUT_L > 0 else []) \
        + [(F2, Y2 + 1)]
    pts = right + [(-x, y) for x, y in reversed(right)]
    return prism(pts, CAV_Z0, CAV_Z1 - CAV_Z0)


def round_exit(body):
    # round the edges of the wire exit: first top and bottom (where the bundle bends),
    # then the sides with the largest radius that fits next to the outer corner rounds
    def exit_edges(shape, horizontal):
        out = []
        for e in shape.Edges:
            p = [v.Point for v in e.Vertexes]
            if len(p) != 2 or any(abs(q.y - Y2) > 1e-6 for q in p):
                continue
            if not all(abs(q.x) <= F2 + 1e-6 and CAV_Z0 - 1e-6 <= q.z <= CAV_Z1 + 1e-6 for q in p):
                continue
            if (abs(p[0].z - p[1].z) < 1e-6) == horizontal:
                out.append(e)
        return out
    def fillet(shape, r, edges):
        try:
            f = shape.makeFillet(r, edges)
            return f if f.isValid() else None
        except Exception:
            return None
    # all four edges at once, else top/bottom first and the sides as large as they fit
    f = fillet(body, EXIT_ROUND, exit_edges(body, True) + exit_edges(body, False))
    if f is not None:
        return f
    f = fillet(body, EXIT_ROUND, exit_edges(body, True))
    if f is None:
        print("exit rounding failed")
        return body
    for r in (1.0, 0.6):
        g = fillet(f, r, exit_edges(f, False))
        if g is not None:
            return g
    print("exit rounding: sides left sharp")
    return f


def bosses():
    s = None
    for sx in (-1, 1):
        for z0, z1 in ((CAV_Z0 - 0.01, -BOSS_GAP), (PCB_T + BOSS_GAP, CAV_Z1 + 0.01)):
            b = cyl(SCREW_X, FRONT_SCREW_Y, z0, 2 * BOSS_R, z1 - z0)
            b = b.fuse(box(BOSS_IN, Y0, z0, CAV_W / 2 - BOSS_IN + 0.5, FRONT_SCREW_Y - Y0, z1 - z0))
            if sx < 0:
                b = b.mirror(App.Vector(0, 0, 0), App.Vector(1, 0, 0))
            s = b if s is None else s.fuse(b)
    return s


def common_cuts(body):
    body = body.cut(cavity())
    body = round_exit(body)
    # front wall opening: PCB + thin glue edge
    body = body.cut(box(-CAV_W / 2, Y0 - 1, -FRONT_GAP, CAV_W, FRONT_T + 2, PCB_T + 2 * FRONT_GAP))
    # columns around the front screws
    body = body.fuse(bosses()).removeSplitter()
    # zip-tie slots through both plates
    for tx in TIE_X:
        for sx in (-1, 1):
            x = tx + sx * (TIE_BRIDGE / 2 + TIE_SLOT_W / 2)
            body = body.cut(box(x - TIE_SLOT_W / 2, TIE_Y - TIE_SLOT_L / 2, Z_BOT - 1,
                                TIE_SLOT_W, TIE_SLOT_L, Z_TOP - Z_BOT + 2))
    # screws: counterbore on top, nut pocket open on the bottom face
    for sx in (-1, 1):
        for y in SCREW_Y:
            x = sx * SCREW_X
            body = body.cut(cyl(x, y, Z_BOT - 1, SCREW_D, Z_TOP - Z_BOT + 2))
            body = body.cut(cyl(x, y, HEAD_FLOOR, HEAD_D, Z_TOP))
            body = body.cut(hexagon(x, y, Z_BOT - 1, CAV_Z0 - Z_BOT + 1))
    return body


def halves():
    full = common_cuts(outer())
    big = 400
    bottom = full.common(box(-big / 2, -big / 2, Z_BOT - 1, big, big, -Z_BOT + 1))
    top = full.common(box(-big / 2, -big / 2, 0, big, big, Z_TOP + 1))
    # PCB pocket in the top half, open at the front, closed at the back (back stop)
    top = top.cut(box(-SLOT_W / 2, Y0 - 1, 0, SLOT_W, YF - Y0 + 1, PCB_T - SQUEEZE))
    # the front screw holes go through the pocket too
    for sx in (-1, 1):
        top = top.cut(cyl(sx * SCREW_X, FRONT_SCREW_Y, -1, SCREW_D, PCB_T + 2))
    # labels: side names on the snout (or the tail), power pins at the pin 1 end
    ly = (Y1 + Y2) / 2 if SNOUT_L > 0 else Y1 - WING_L / 2
    px, py = POWER_LABEL_POS or (PIN1_SIDE * (GROOVE_X / 2 + SCREW_X - HEAD_D / 2) / 2, Y0 + 8.0)
    top = engrave(engrave(top, SIDE_LABELS["top"], 0, ly, "top"), POWER_LABELS["top"], px, py, "top")
    bottom = engrave(engrave(bottom, SIDE_LABELS["bottom"], 0, ly, "bottom"), POWER_LABELS["bottom"], px, py, "bottom")
    return bottom.removeSplitter(), top.removeSplitter()


def pcb():
    p = box(-PCB_W / 2, 0, 0, PCB_W, PCB_L, PCB_T)
    for sx in (-1, 1):   # notches = where the drill goes
        p = p.cut(cyl(sx * SCREW_X, FRONT_SCREW_Y, -1, NOTCH_DRILL, PCB_T + 2))
    glue = box(-CAV_W / 2 + 0.5, FINGER_OUT + FRONT_T, -GLUE_BOT, CAV_W - 1,
               PCB_L - FINGER_OUT - FRONT_T, PCB_T + GLUE_BOT + GLUE_TOP)
    # keep-out next to the front screws (only for what is taller than BOSS_GAP)
    for sx in (-1, 1):
        x0 = BOSS_IN if sx > 0 else -PCB_W / 2
        ko = box(x0, 0, -GLUE_BOT - 1, PCB_W / 2 - BOSS_IN, FRONT_SCREW_Y + BOSS_R, PCB_T + GLUE_BOT + GLUE_TOP + 2)
        ko = ko.cut(box(-PCB_W, -1, -BOSS_GAP, 2 * PCB_W, 100, PCB_T + 2 * BOSS_GAP))
        glue = glue.cut(ko)
    return p, glue


def screws():
    s = []
    for sx in (-1, 1):
        for y in SCREW_Y:
            s.append(cyl(sx * SCREW_X, y, HEAD_FLOOR - 12, SCREW_NOM, 12))
    return s


def drill_clip():
    # built for the +X edge, PCB mid-plane at Z = PCB_T / 2
    e = PCB_W / 2
    zc = PCB_T / 2
    h = CLIP_SLOT + 2 * CLIP_JAW_T
    z0 = zc - h / 2
    y_end = FRONT_SCREW_Y + BOSS_R                 # stays inside the keep-out zone
    x_out = SCREW_X + CLIP_GUIDE_D / 2 + CLIP_OUT
    c = box(e - CLIP_IN, -CLIP_FRONT, z0, x_out - e + CLIP_IN, CLIP_FRONT + y_end, h)
    c = c.fuse(box(e - CLIP_IN_FRONT, -CLIP_FRONT, z0, x_out - e + CLIP_IN_FRONT, CLIP_FRONT + CLIP_FINGERS, h))
    c = c.removeSplitter()
    # slot for the PCB, open towards the middle of the PCB and behind
    c = c.cut(box(e - 20, 0, zc - CLIP_SLOT / 2, 20, y_end + 1, CLIP_SLOT))
    # behind the gold fingers the jaws touch only the 1.2 mm edge strip (solder on pads 1/28)
    c = c.cut(box(e - 20, CLIP_FINGERS, zc - CLIP_SLOT / 2 - BOSS_GAP, 20 - EDGE_GRIP, y_end + 1,
                  CLIP_SLOT + 2 * BOSS_GAP))
    # lead-in at the slot mouth
    v = [App.Vector(e - CLIP_IN_FRONT - 0.01, -CLIP_FRONT - 1, zc + sz * (CLIP_SLOT / 2 + 0.6)) for sz in (1, -1)]
    v.insert(1, App.Vector(e - CLIP_IN_FRONT + 0.6, -CLIP_FRONT - 1, zc))
    v = [v[0], App.Vector(e - CLIP_IN_FRONT + 0.6, -CLIP_FRONT - 1, zc + CLIP_SLOT / 2),
         App.Vector(e - CLIP_IN_FRONT + 0.6, -CLIP_FRONT - 1, zc - CLIP_SLOT / 2), v[2]]
    lead = Part.Face(Part.makePolygon(v + [v[0]])).extrude(App.Vector(0, CLIP_FRONT + y_end + 2, 0))
    c = c.cut(lead.cut(box(e - 30, -CLIP_FRONT - 2, z0 - 1, 30, CLIP_FRONT + 2, h + 2)))
    # guide through both jaws, countersunk at both ends
    c = c.cut(cyl(SCREW_X, FRONT_SCREW_Y, z0 - 1, CLIP_GUIDE_D, h + 2))
    for zz, r0, r1 in ((z0 + h - CLIP_LEAD_IN, CLIP_GUIDE_D / 2, CLIP_GUIDE_D / 2 + CLIP_LEAD_IN),
                       (z0 - 0.01, CLIP_GUIDE_D / 2 + CLIP_LEAD_IN, CLIP_GUIDE_D / 2)):
        c = c.cut(Part.makeCone(r0, r1, CLIP_LEAD_IN + 0.01, App.Vector(SCREW_X, FRONT_SCREW_Y, zz)))
    return c.removeSplitter(), (x_out - e + CLIP_IN_FRONT, CLIP_FRONT + y_end, h)


b, t = halves()
p, g = pcb()
print(f"outside {OUT_W + 2 * WING:.1f} x {Y2 - Y0:.1f} x {Z_TOP - Z_BOT:.1f} mm "
      f"(front section {OUT_W:.1f} wide), case front at Y={Y0}")
print(f"cavity {CAV_W:.1f} wide, {CAV_Z1 - CAV_Z0:.2f} high (PCB + glue {PCB_T + GLUE_TOP + GLUE_BOT:.2f}), "
      f"{FUNNEL_W:.1f} wide at the back of the body ({math.degrees(math.atan((CAV_W / 2 - F1) / (Y1 - YF))):.0f} deg), "
      f"wire exit {2 * F2:.1f} wide after a {SNOUT_L:.0f} mm snout ({2 * (F2 + SNOUT_WALL):.1f} outside)")
print(f"screws x=+-{SCREW_X:.2f}, y={SCREW_Y[0]:.1f} / {SCREW_Y[1]:.1f}; "
      f"PCB notch ({NOTCH_DRILL} drill) {NOTCH_D:.2f} deep, {2 * NOTCH_HALF:.2f} long, "
      f"Y {FRONT_SCREW_Y - NOTCH_HALF:.1f}..{FRONT_SCREW_Y + NOTCH_HALF:.1f}; the screw reaches {SCREW_IN} in, "
      f"PCB width tolerance +-{NOTCH_DRILL - SCREW_NOM:.2f}")
print(f"keep-out for glue/wires: {PCB_W / 2 - BOSS_IN:.1f} mm from each short edge, "
      f"Y {Y0:.1f}..{FRONT_SCREW_Y + BOSS_R:.1f} (more than {BOSS_GAP} mm above/below the PCB)")
print(f"screw from counterbore floor {HEAD_FLOOR:.2f}: M3x12 ends at {HEAD_FLOOR - 12:.2f}, "
      f"nut {Z_BOT:.2f}..{CAV_Z0:.2f}, bottom face {Z_BOT:.2f}")
sc = screws()
print("valid:", b.isValid(), t.isValid(),
      "| overlap halves:", round(b.common(t).Volume, 3),
      "| PCB vs halves:", round(p.common(b).Volume, 3), round(p.common(t).Volume, 3),
      "| glue vs halves:", round(g.common(b).Volume, 3), round(g.common(t).Volume, 3),
      "| screws vs halves:", round(sum(s.common(b).Volume + s.common(t).Volume for s in sc), 3),
      "| screws in PCB:", round(sum(s.common(box(-PCB_W / 2, 0, 0, PCB_W, PCB_L, PCB_T)).Volume for s in sc), 3),
      "| screws vs notched PCB:", round(sum(s.common(p).Volume for s in sc), 3))
# PCB width tolerance: a PCB +-(NOTCH_DRILL - SCREW_NOM) wider/narrower, notched from its own edges
for dw in (-(NOTCH_DRILL - SCREW_NOM) + 0.01, NOTCH_DRILL - SCREW_NOM - 0.01):
    w = PCB_W + dw
    q = box(-w / 2, 0, 0, w, PCB_L, PCB_T)
    for k in (-1, 1):
        q = q.cut(cyl(k * (w / 2 + SCREW_X - PCB_W / 2), FRONT_SCREW_Y, -1, NOTCH_DRILL, PCB_T + 2))
    print(f"  PCB {w:.2f} wide, notched with the clip: screws vs PCB {round(sum(s.common(q).Volume for s in sc), 4)}")

clip, (cw, cl, ch) = drill_clip()
clip_l = clip.copy()                               # the same clip turned over, on the -X edge
clip_l.rotate(App.Vector(0, 0, PCB_T / 2), App.Vector(0, 1, 0), 180)
pcb_plain = box(-PCB_W / 2, 0, 0, PCB_W, PCB_L, PCB_T)
drill = [cyl(k * SCREW_X, FRONT_SCREW_Y, -20, NOTCH_DRILL, 40) for k in (-1, 1)]
print(f"drill clip: {cw:.1f} x {cl:.1f} x {ch:.1f} mm, slot {CLIP_SLOT:.2f}, guide {CLIP_GUIDE_D} through "
      f"2 x {CLIP_JAW_T:.0f} mm jaws; over the PCB: {CLIP_IN} mm along the edge, {CLIP_IN_FRONT} mm on the fingers")
print("clip valid:", clip.isValid(),
      "| vs PCB:", round(pcb_plain.common(clip).Volume, 3), round(pcb_plain.common(clip_l).Volume, 3),
      "| vs glue:", round(g.common(clip).Volume, 3), round(g.common(clip_l).Volume, 3),
      "| drill vs clip:", round(sum(d.common(clip).Volume + d.common(clip_l).Volume for d in drill), 3),
      "| notch cut by the drill:", round(sum(d.common(pcb_plain).Volume for d in drill), 3))

doc = App.newDocument("JammaMaleHousing")
for name, shp in (("Bottom", b), ("Top", t), ("PCB_reference", p), ("Glue_reference", g),
                  ("Drill_clip_right", clip), ("Drill_clip_left", clip_l)):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shp
doc.recompute()
doc.saveAs(os.path.join(OUT_DIR, "jamma_male_housing.FCStd"))

# print orientation: both halves on their flat outer face, cavity up
bp = b.copy()
bp.translate(App.Vector(0, 0, -Z_BOT))          # exact face, the BoundBox can be loose
Mesh.Mesh(bp.tessellate(0.02)).write(os.path.join(OUT_DIR, "bottom.stl"))
print("bottom.stl", bp.BoundBox)
tp = t.copy()
tp.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 180)
tp.translate(App.Vector(0, 0, Z_TOP))
Mesh.Mesh(tp.tessellate(0.02)).write(os.path.join(OUT_DIR, "top.stl"))
print("top.stl", tp.BoundBox)

# drill clip: standing on its front stop (the slot is then a vertical slit, printed true)
cp = clip.copy()
cp.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), -90)
bb = cp.BoundBox
cp.translate(App.Vector(-bb.Center.x, -bb.Center.y, -bb.ZMin))
Mesh.Mesh(cp.tessellate(0.01)).write(os.path.join(OUT_DIR, "drill_clip.stl"))
print("drill_clip.stl", cp.BoundBox)


# ------------- section sheet (sections.png) -------------
def section_sheet(path, panels, xlim):
    """Sections through the model: panels = [dict(title, axis 'z'|'y', val, objs=[(shape, colour, alpha)], ylim[, xlim, h])]."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.path import Path
        from matplotlib.patches import PathPatch
    except ImportError:
        print("matplotlib missing: sections.png not updated")
        return
    big = 1000

    def cut(shape, axis, val):
        if axis == "z":
            pts, ax = [(-big, -big, val), (big, -big, val), (big, big, val), (-big, big, val)], (0, 1)
        else:
            pts, ax = [(-big, val, -big), (big, val, -big), (big, val, big), (-big, val, big)], (0, 2)
        v = [App.Vector(*q) for q in pts]
        return shape.common(Part.Face(Part.makePolygon(v + [v[0]]))), ax

    n = len(panels)
    hs = [p.get("h", 1.0) for p in panels]
    fig, axs = plt.subplots(n, 1, figsize=(10, sum(hs) * 3.3), gridspec_kw={"height_ratios": hs})
    for a, p in zip(axs, panels):
        for shape, colour, alpha in p["objs"]:
            sec, ax = cut(shape, p["axis"], p["val"])
            for f in sec.Faces:
                verts, codes = [], []
                for w in [f.OuterWire] + [w for w in f.Wires if not w.isSame(f.OuterWire)]:
                    xy = [(q[ax[0]], q[ax[1]]) for q in w.discretize(Deflection=0.02)]
                    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(xy, xy[1:] + xy[:1]))
                    if (area > 0) != w.isSame(f.OuterWire):
                        xy = xy[::-1]
                    verts += xy + [xy[0]]
                    codes += [Path.MOVETO] + [Path.LINETO] * (len(xy) - 1) + [Path.CLOSEPOLY]
                a.add_patch(PathPatch(Path(verts, codes), facecolor=colour, edgecolor="#333", lw=0.4, alpha=alpha))
        a.set_aspect("equal")
        a.set_xlim(*p.get("xlim", xlim))
        a.set_ylim(*p["ylim"])
        a.grid(alpha=0.3)
        a.set_title(p["title"], fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)
    print("sections.png written")


G, L, PCBC, GLUEC = "#808080", "#a6a6a6", "#4caf50", "#ffd54f"
section_sheet(os.path.join(OUT_DIR, "sections.png"), [
    dict(title="bottom half, section Z=-2 (cavity, funnel, screw columns)", axis="z", val=-2,
         objs=[(b, G, 1)], ylim=(-2, 62)),
    dict(title="top half, section Z=0.7 (PCB pocket, screw holes through the notches) + PCB", axis="z", val=0.7,
         objs=[(t, L, 1), (p, PCBC, 0.7)], ylim=(-2, 62)),
    dict(title="top half, section Z=7.6: engraved labels (drawn fingers down; they read upright with the wires towards you)",
         axis="z", val=Z_TOP - LABEL_DEPTH / 2, objs=[(t, L, 1)], ylim=(-2, 62)),
    dict(title="bottom half: engraved labels (seen from above, through the part)", axis="z",
         val=Z_BOT + LABEL_DEPTH / 2, objs=[(b, G, 1)], ylim=(-2, 62)),
    dict(title=f"section Y={FRONT_SCREW_Y} (XZ) through the front screws", axis="y", val=FRONT_SCREW_Y, h=0.45,
         objs=[(t, L, 1), (b, G, 1), (g, GLUEC, 0.7), (p, PCBC, 1)], ylim=(-8, 9)),
    dict(title="section Y=34 (XZ) through the funnel and the rear screws", axis="y", val=34, h=0.45,
         objs=[(t, L, 1), (b, G, 1)], ylim=(-8, 9)),
], (-72, 72))
