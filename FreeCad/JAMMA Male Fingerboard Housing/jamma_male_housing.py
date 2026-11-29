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
PCB_W      = 110.0  # width along the pin row (28 x 3.96 = 110.9 pitch span: check it)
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
GROOVE_X   = 90.0   # groove length

# --- zip ties (tie loops around a bridge of the plate) ---
TIE_X      = (-34.0, 0.0, 34.0)
TIE_SLOT_W = 2.2    # along X
TIE_SLOT_L = 4.5    # along Y (ties up to 4 mm wide)
TIE_BRIDGE = 5.0    # bridge between the two slots

# --- screws: M3x12 button head (ISO 7380, head 5.7 x 1.65) + hex nut ---
SCREW_NOM  = 3.0    # screw shank, what bites into the PCB notch
SCREW_D    = 3.4    # clearance hole in the plastic
SCREW_IN   = 0.8    # how far the front screws cut into the PCB short edges (notch depth)
FRONT_SCREW_Y = 14.5  # Y of the front screws = centre of the PCB notches (from the finger edge)
REAR_SCREW_Y  = None  # None: in the middle of the wings
HEAD_D     = 6.2    # counterbore for the head
HEAD_DEPTH = 2.1    # counterbore depth (the head sits ~0.5 mm below the top face)
NUT_AF     = 5.7    # nut across flats + clearance (pocket open on the bottom face, nut flush)
# solid column around each front screw: it fills the glue space near the PCB edge, so the
# head and the nut have plastic under them. Keep wires and glue out of it.
BOSS_R     = 3.4    # radius around the screw
BOSS_GAP   = 0.5    # gap between the column and the PCB faces (room for solder on pads 1/28)

# --- panel voltmeters (optional): extra top halves with a window for the display ---
# The display is pushed through the window from inside, its PCB (wider than the display)
# stops against the inside of the top plate and stays in the cavity, over the wire bundle.
# disp = display height above its PCB, total = whole module height (display + PCB + parts
# or solder on the back), pcb = PCB footprint with the ears (only for the interference check).
VOLTMETERS = {
    "small": dict(w=22.5, h=10.0, disp=6.0, total=7.0, pcb=(30.0, 12.0)),   # 0.28", 2 wires
    "large": dict(w=22.5, h=14.0, disp=7.0, total=10.0, pcb=(30.0, 15.0)),  # 0.36", 3 wires
}
VM_CLR     = 0.15   # window clearance on each side (press fit of the display)
VM_CHAMFER = 0.4    # chamfer of the window on the outer face
VM_X       = 0.0    # window centre
VM_Y       = None   # None: middle of the snout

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
    return bottom.removeSplitter(), top.removeSplitter()


def vm_window(vm):
    w, h = vm["w"] / 2 + VM_CLR, vm["h"] / 2 + VM_CLR
    y = VM_Y if VM_Y is not None else (Y1 + Y2) / 2
    cut = box(VM_X - w, y - h, CAV_Z1 - 1, 2 * w, 2 * h, Z_TOP - CAV_Z1 + 2)
    c = VM_CHAMFER

    def rect(a, b, z):
        v = [App.Vector(VM_X + sx * a, y + sy * b, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return Part.makePolygon(v + [v[0]])
    return cut.fuse(Part.makeLoft([rect(w, h, Z_TOP - c), rect(w + c + 0.01, h + c + 0.01, Z_TOP + 0.01)], True))


def vm_module(vm):
    y = VM_Y if VM_Y is not None else (Y1 + Y2) / 2
    d = box(VM_X - vm["w"] / 2, y - vm["h"] / 2, CAV_Z1, vm["w"], vm["h"], vm["disp"])
    px, py = vm["pcb"]
    back = vm["total"] - vm["disp"]
    return d.fuse(box(VM_X - px / 2, y - py / 2, CAV_Z1 - back, px, py, back))


def pcb():
    p = box(-PCB_W / 2, 0, 0, PCB_W, PCB_L, PCB_T)
    for sx in (-1, 1):   # notches = where the drill goes
        p = p.cut(cyl(sx * SCREW_X, FRONT_SCREW_Y, -1, SCREW_NOM, PCB_T + 2))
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


b, t = halves()
p, g = pcb()
print(f"outside {OUT_W + 2 * WING:.1f} x {Y2 - Y0:.1f} x {Z_TOP - Z_BOT:.1f} mm "
      f"(front section {OUT_W:.1f} wide), case front at Y={Y0}")
print(f"cavity {CAV_W:.1f} wide, {CAV_Z1 - CAV_Z0:.2f} high (PCB + glue {PCB_T + GLUE_TOP + GLUE_BOT:.2f}), "
      f"{FUNNEL_W:.1f} wide at the back of the body ({math.degrees(math.atan((CAV_W / 2 - F1) / (Y1 - YF))):.0f} deg), "
      f"wire exit {2 * F2:.1f} wide after a {SNOUT_L:.0f} mm snout ({2 * (F2 + SNOUT_WALL):.1f} outside)")
print(f"screws x=+-{SCREW_X:.2f}, y={SCREW_Y[0]:.1f} / {SCREW_Y[1]:.1f}; "
      f"PCB notch {SCREW_IN} deep, {2 * math.sqrt((SCREW_NOM / 2) ** 2 - (SCREW_NOM / 2 - SCREW_IN) ** 2):.2f} long, "
      f"Y {FRONT_SCREW_Y - math.sqrt((SCREW_NOM / 2) ** 2 - (SCREW_NOM / 2 - SCREW_IN) ** 2):.1f}.."
      f"{FRONT_SCREW_Y + math.sqrt((SCREW_NOM / 2) ** 2 - (SCREW_NOM / 2 - SCREW_IN) ** 2):.1f}")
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
      "| screws in PCB:", round(sum(s.common(box(-PCB_W / 2, 0, 0, PCB_W, PCB_L, PCB_T)).Volume for s in sc), 3))

tops = {"top": t}
refs = []
for name, vm in VOLTMETERS.items():
    tv = t.cut(vm_window(vm)).removeSplitter()
    m = vm_module(vm)
    tops[f"top_vm_{name}"] = tv
    refs.append((f"Voltmeter_{name}_reference", m))
    print(f"voltmeter {name}: window {vm['w'] + 2 * VM_CLR:.2f} x {vm['h'] + 2 * VM_CLR:.2f}, display "
          f"{vm['disp'] - PLATE:.1f} mm above the top face, {m.BoundBox.ZMin - CAV_Z0:.1f} mm free under it "
          f"for the wires | valid: {tv.isValid()} | module vs top/bottom: "
          f"{round(m.common(tv).Volume, 3)} {round(m.common(b).Volume, 3)}")

doc = App.newDocument("JammaMaleHousing")
objs = [("Bottom", b)] + [(n.replace("top", "Top"), s) for n, s in tops.items()] \
    + [("PCB_reference", p), ("Glue_reference", g)] + refs
for name, shp in objs:
    o = doc.addObject("Part::Feature", name)
    o.Shape = shp
    if App.GuiUp and (name.startswith("Top_vm") or name.startswith("Voltmeter")):
        o.Visibility = False
doc.recompute()
doc.saveAs(os.path.join(OUT_DIR, "jamma_male_housing.FCStd"))

# print orientation: both halves on their flat outer face, cavity up
bp = b.copy()
bp.translate(App.Vector(0, 0, -Z_BOT))          # exact face, the BoundBox can be loose
Mesh.Mesh(bp.tessellate(0.02)).write(os.path.join(OUT_DIR, "bottom.stl"))
print("bottom.stl", bp.BoundBox)
for name, shp in tops.items():
    tp = shp.copy()
    tp.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 180)
    tp.translate(App.Vector(0, 0, Z_TOP))
    Mesh.Mesh(tp.tessellate(0.02)).write(os.path.join(OUT_DIR, f"{name}.stl"))
    print(f"{name}.stl", tp.BoundBox)
