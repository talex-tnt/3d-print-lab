# Rear cover for a round panel-mount mains socket with a switch (flange Ø102 on the front of an
# 18 mm wooden panel, body Ø76 in an Ø80 hole, terminals and switch sticking out of the back).
# The cover is a closed tube that goes through the hole in the panel together with the socket body.
# A thin lip at its front end is clamped between the flange and the wood, inside the circle of the
# flange screws: no holes, no screws of its own, and it can be turned to any angle.
# The tube fills the hole, so in the hole the cable can only run inside it. A slot as wide as the
# cable runs the whole length of the tube, from the lip to the back end, so the tube slides onto
# a cable that already goes through the hole, with the plug inside the cabinet and the socket
# still outside. The cable comes out of the slot just behind the panel, where a zip tie through
# two slots beside it holds the cable against the wall and takes the pull off the solder joints.
# Behind the cable the slot is closed from inside by a thin flexible STRIP, wider than the slot. It
# runs in two guides inside the tube, one on each side of the slot, that follow the wall and the
# rounded back end. A thin fin at its cable end sticks out through the slot, to grip it from outside.
# The strip goes in from inside, before the socket: it lies against the inside of the back end and
# its fin drops into the slot just past the end of the guides, where the slot still runs for a few
# mm. From outside the fin then pulls it along the guides, round the curve and down to the cable;
# its tail follows into the guides. The fin also sets the opening round the cable. The back end has
# no slit: the strip stays inside.
# In the x-z plane (y = 0) the guides follow the inside of the wall at fixed offsets ("bands").
#
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" socket_cover.py
#
# Coordinates (mm): Z = towards the back (0 = front face of the panel), axis = socket axis.
# The slot faces +X.
import math
import os
import FreeCAD as App
import Part
import MeshPart

V = App.Vector

# ---------------- PARAMETERS ----------------
PANEL_T  = 18.0                 # panel thickness (measured 17-18: the cable exit must clear the thicker)
HOLE_D   = 80.0                 # hole in the panel (measured)
BODY_D   = 76.0                 # socket body (measured)
REACH    = 60.0                 # highest component, from the back of the flange (measured)
FLANGE_D = 102.0                # flange (measured)
FLANGE_T = 3.2                  # flange thickness at its edge, square edge (measured)
SCREW_C  = 90.0                 # circle of the flange screws (from the measured 60 mm between holes)
SCREW_H  = 3.5                  # flange screw holes (measured)
AIR      = 10.0                 # room behind the highest component
CLR      = 0.3                  # play on the radius, against the body and against the hole
LIP_T    = 1.2                  # lip under the flange: the flange stands this much off the wood
LIP_D    = 85.0                 # stays inside the flange screws (Ø90 - 3.5 = 86.5)
TOP_T    = 2.0                  # closed back end, at the centre
DOME_H   = 10.0                 # extra length for the rounded back end
R_DOME   = 20.0                 # rounding of the back end, outside (inside: minus the wall)
CABLE_D  = 9.0                  # three-core mains cable (measured)
SLOT_W   = 9.6                  # slot for the cable
EXIT_GAP = 2.5                  # between the back of the panel and the cable, at the zip tie
TIE      = (5.5, 2.0)           # zip tie slots beside the exit: along Z, across (ties up to 4.8 x 1.3)
STRIP_T  = 0.6                  # flexible strip over the slot, inside (like the JAMMA shims)
STRIP_W  = 14.0                 #   its width: laps 2.2 mm over each side of the slot
CH_T     = 1.0                  # channel of the guides: room for the strip, thickness (generous)
CH_W     = 15.0                 #   and width (0.5 mm of play on each side)
CH_OFF   = 0.8                  #   distance in from the inside of the wall (it curves away at the sides)
GUIDE_W  = 8.8                  # guides reach out to this distance from the slot axis
LIP_IN   = 0.8                  # inner lip of the guides, beyond the channel
NOTCH_R  = CABLE_D / 2 + 0.3    # strip: round notch at the cable end, round the cable
END_Z    = 2.6                  #   its corners stop this far above the cable axis, clear of the zip tie
TAIL     = 3.0                  # strip: length past the end of the slot, with the fin down on the cable
FIN      = (2.0, 6.0, 5.0)      #   fin at the cable end: thickness along the strip, width, how far it
                                #   stands out of the tube (to grip it)
RING_CLR = 0.3                  # spacer ring round the lip, under the flange: play to the lip
RING_HOLE = SCREW_H + 2.5       #   its screw holes, generous, open towards the inside (U notches)
RIM_CLR  = 0.3                  #   raised rim round the edge of the flange: play to the flange
RIM_W    = 1.6                  #   its wall (it comes up flush with the front of the flange)
FREE     = 3.0                  # stretch of slot past the end of the guides, where the fin drops in

# ---------------- derived ----------------
RI = BODY_D / 2 + CLR
RO = HOLE_D / 2 - CLR
Z_FL = -LIP_T                               # back face of the flange
Z_IN = Z_FL + REACH + AIR + DOME_H          # inside of the back end, at the centre
Z_BACK = Z_IN + TOP_T
EXIT_Z = PANEL_T + EXIT_GAP + SLOT_W / 2    # cable axis at the zip tie
TIE_Y = SLOT_W / 2 + 1.5 + TIE[1] / 2       # tie slots, either side of the cable slot


def cyl(r, z0, z1):
    return Part.makeCylinder(r, z1 - z0, V(0, 0, z0))


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def rounded(r, z0, z1, rr):
    c = cyl(r, z0, z1)
    return c.makeFillet(rr, [e for e in c.Edges if abs(e.BoundBox.ZMin - z1) < 1e-3])


def shell():
    return rounded(RO, Z_FL, Z_BACK, R_DOME).cut(rounded(RI, Z_FL - 1, Z_IN, R_DOME - (RO - RI)))


def build():
    c = shell().fuse(cyl(LIP_D / 2, Z_FL, 0).cut(cyl(RI, Z_FL - 1, 1)))
    # slot: the whole length, from the lip to the back end
    c = c.cut(box(RI - 7, LIP_D / 2 + 1, -SLOT_W / 2, SLOT_W / 2, Z_FL - 1, Z_BACK + 1))
    c = add_guides(c)
    for y in (-TIE_Y, TIE_Y):
        c = c.cut(box(RI - 3, RO + 1, y - TIE[1] / 2, y + TIE[1] / 2, EXIT_Z - TIE[0] / 2, EXIT_Z + TIE[0] / 2))
    return c.removeSplitter()


RI_R = R_DOME - (RO - RI)                   # inside rounding of the back end
CXI, CZI = RI - RI_R, Z_IN - RI_R           # its centre in the x-z plane
A_END = math.acos((RI - 7 - CXI) / RI_R)    # where the slot ends on the inside of the back end
Z_STRIP = EXIT_Z + END_Z                    # cable end of the strip (its corners), down on the cable
FIN_U = NOTCH_R - END_Z + 0.5               # fin front face from the cable end, just past the notch
R_MID = RI_R - CH_OFF - CH_T / 2            # radius of the strip's path round the back end
A_G = A_END - FREE / R_MID                  # the guides stop FREE mm before the end of the slot
HOOK = (CZI - Z_STRIP) + R_MID * A_G + 0.5  # fin front face (along the path) when it drops into the slot


def band(d0, d1, z0, y0, y1, tangent=0.0, a_end=None):
    """Region between offsets d0 and d1 in from the inside of the wall, from z0 up the straight part
    and round the back end to a_end (A_END), then straight on along the tangent; extruded from y0 to y1."""
    a_end = A_END if a_end is None else a_end
    def pt(d, a):
        return V(CXI + (RI_R - d) * math.cos(a), 0, CZI + (RI_R - d) * math.sin(a))
    tdir = V(-math.sin(a_end), 0, math.cos(a_end))
    edges = []
    for d, rev in ((d0, False), (d1, True)):
        e = [Part.LineSegment(V(RI - d, 0, z0), V(RI - d, 0, CZI)).toShape(),
             Part.Arc(pt(d, 0), pt(d, a_end / 2), pt(d, a_end)).toShape()]
        if tangent:
            e.append(Part.LineSegment(pt(d, a_end), pt(d, a_end) + tdir * tangent).toShape())
        edges.append(e)
    end0 = edges[0][-1].Vertexes[-1].Point
    end1 = edges[1][-1].Vertexes[-1].Point
    w = Part.Wire(Part.__sortEdges__(edges[0] + edges[1] + [
        Part.LineSegment(V(RI - d0, 0, z0), V(RI - d1, 0, z0)).toShape(),
        Part.LineSegment(end0, end1).toShape()]))
    f = Part.Face(w)
    f.translate(V(0, y0, 0))
    return f.extrude(V(0, y1 - y0, 0))


def add_guides(c):
    z0 = EXIT_Z + CABLE_D / 2 + 0.8                          # just above the cable
    for sgn in (-1, 1):
        y0, y1 = sorted((sgn * SLOT_W / 2, sgn * GUIDE_W))
        c = c.fuse(band(-0.6, CH_OFF + CH_T + LIP_IN, z0, y0, y1, a_end=A_G).common(rounded(RO, Z_FL, Z_BACK, R_DOME)))
    c = c.cut(band(CH_OFF, CH_OFF + CH_T, z0 - 1, -CH_W / 2, CH_W / 2))
    return c


def strip_length():
    return (CZI - Z_STRIP) + R_MID * A_END + TAIL


def path_at(u, d=CH_OFF + CH_T / 2):
    """The strip's path, u mm from Z_STRIP (measured at R_MID), d in from the inside of the wall: up
    the straight part, round the back end, then flat across the inside of it. Point, tangent, normal."""
    L1, L2 = CZI - Z_STRIP, R_MID * math.pi / 2
    r = RI_R - d
    if u <= L1:
        return V(RI - d, 0, Z_STRIP + u), V(0, 0, 1), V(1, 0, 0)
    if u <= L1 + L2:
        a = (u - L1) / R_MID
        return (V(CXI + r * math.cos(a), 0, CZI + r * math.sin(a)), V(-math.sin(a), 0, math.cos(a)),
                V(math.cos(a), 0, math.sin(a)))
    return V(CXI - (u - L1 - L2), 0, CZI + r), V(-1, 0, 0), V(0, 0, 1)


def strip_at(s0):
    """The strip with its cable end s0 mm along the path (0 = on the cable), without the fin."""
    L1, L2 = CZI - Z_STRIP, R_MID * math.pi / 2
    s1 = s0 + strip_length()
    cuts = [s0] + [k for k in (L1, L1 + L2) if s0 < k < s1] + [s1]
    d0, d1 = CH_OFF + (CH_T - STRIP_T) / 2, CH_OFF + (CH_T + STRIP_T) / 2
    edges = {d0: [], d1: []}
    for d in (d0, d1):
        for a, b in zip(cuts, cuts[1:]):
            if L1 < (a + b) / 2 < L1 + L2:
                edges[d].append(Part.Arc(path_at(a, d)[0], path_at((a + b) / 2, d)[0], path_at(b, d)[0]).toShape())
            else:
                edges[d].append(Part.LineSegment(path_at(a, d)[0], path_at(b, d)[0]).toShape())
    w = Part.Wire(Part.__sortEdges__(edges[d0] + edges[d1] + [
        Part.LineSegment(path_at(s0, d0)[0], path_at(s0, d1)[0]).toShape(),
        Part.LineSegment(path_at(s1, d0)[0], path_at(s1, d1)[0]).toShape()]))
    f = Part.Face(w)
    f.translate(V(0, -STRIP_W / 2, 0))
    st = f.extrude(V(0, STRIP_W, 0))
    p, t, n = path_at(s0)
    c = p - t * (Z_STRIP - EXIT_Z) - n * 5                 # the notch: round the cable, across the strip
    return st.cut(Part.makeCylinder(NOTCH_R, 10, c, n))


def strip_installed():
    return strip_at(0)


def fin_h():
    """Fin height above the strip: through the channel play and the wall, then FIN[2] outside."""
    return (CH_OFF + (CH_T - STRIP_T) / 2) + (RO - RI) + FIN[2]


def build_strip():
    """Printed flat, the fin up. X = along the strip from the cable end, Z = towards the wall."""
    L = strip_length()
    s = box(0, L, -STRIP_W / 2, STRIP_W / 2, 0, STRIP_T)
    s = s.makeFillet(2.0, [e for e in s.Edges if e.BoundBox.ZLength > STRIP_T - 0.01 and e.BoundBox.XMin > L - 0.01])
    s = s.cut(Part.makeCylinder(NOTCH_R, 4, V(-END_Z, 0, -1)))
    k = box(FIN_U, FIN_U + FIN[0], -FIN[1] / 2, FIN[1] / 2, STRIP_T - 0.01, STRIP_T + fin_h())
    k = k.makeFillet(0.8, [e for e in k.Edges if e.BoundBox.ZMax > STRIP_T + fin_h() - 0.01
                           and e.BoundBox.ZMin > STRIP_T + fin_h() - 0.01])
    return s.fuse(k).removeSplitter()


def fin_at(u):
    """The fin with its front face u mm along the path (FIN_U when the strip rests on the cable)."""
    p, t, n = path_at(u)
    g = box(0, FIN[0], -FIN[1] / 2, FIN[1] / 2, STRIP_T / 2 - 0.01, STRIP_T / 2 + fin_h())
    m = App.Matrix(t.x, 0, n.x, p.x, t.y, -1, n.y, p.y, t.z, 0, n.z, p.z, 0, 0, 0, 1)
    return g.transformGeometry(m)


def fin_installed():
    return fin_at(FIN_U)


def build_ring():
    """Spacer ring as thick as the lip, from the lip out to the edge of the flange, so the flange
    rests flat all round, with a rim round the edge of the flange, flush with its front, that holds
    it centred. The screw holes almost touch the lip, so they are open towards the inside."""
    ro = FLANGE_D / 2 + RIM_CLR + RIM_W
    r = cyl(ro, 0, LIP_T + FLANGE_T).cut(cyl(FLANGE_D / 2 + RIM_CLR, LIP_T, LIP_T + FLANGE_T + 1))
    r = r.cut(cyl(LIP_D / 2 + RING_CLR, -1, LIP_T + FLANGE_T + 1))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        u = V(math.cos(a), math.sin(a), 0)
        h = Part.makeCylinder(RING_HOLE / 2, LIP_T + 2, u * (SCREW_C / 2) + V(0, 0, -1))
        n = box(0, SCREW_C / 2, -RING_HOLE / 2, RING_HOLE / 2, -1, LIP_T + 1)
        n.rotate(V(0, 0, 0), V(0, 0, 1), 45 + 90 * k)
        r = r.cut(h.fuse(n))
    return r.removeSplitter()


def ring_installed():
    """Printed with the base on the bed; fitted base on the wood, rim towards the front, round the flange."""
    return ring.mirror(V(0, 0, 0), V(0, 0, 1))


cover = build()
strip = build_strip()
ring = build_ring()


def printed():
    """Lip on the bed. The flat part of the rounded back end needs supports inside, from the plate."""
    s = cover.copy()
    s.translate(V(0, 0, -Z_FL))
    return s


def main():
    b = cover.BoundBox
    print("cover: valid %s, solids %d, %.1f x %.1f x %.1f" % (cover.isValid(), len(cover.Solids),
                                                              b.XLength, b.YLength, b.ZLength))
    print("tube wall %.1f, lip %.1f wide, lip to screw holes %.2f mm"
          % (RO - RI, LIP_D / 2 - RO, (SCREW_C - SCREW_H - LIP_D) / 2))
    rr = R_DOME - (RO - RI)
    print("inside: rounding starts %.1f mm behind the highest component, at the wall"
          % (Z_IN - rr - (Z_FL + REACH)))
    print("behind the panel: %.1f mm; cable (zip tie) %.1f mm behind the panel"
          % (Z_BACK - PANEL_T, EXIT_Z - PANEL_T))
    si = strip_installed().fuse(fin_installed())
    us = [HOOK - k * 0.5 for k in range(int((HOOK - FIN_U) / 0.5) + 1)] + [FIN_U]
    worst = max(fin_at(u).common(cover).Volume for u in us)
    print("fin sliding from where it drops in (%.1f mm) down to the cable: worst overlap with the cover %.3f mm3"
          % (HOOK, worst))
    hooked = strip_at(HOOK - FIN_U)
    print("strip hooked, lying inside the back end: overlap with the cover %.3f mm3, inner end at x = %.1f"
          % (hooked.common(cover).Volume, hooked.BoundBox.XMin))
    print("strip end past the end of the slot (inside of the wall): %.1f mm" % TAIL)
    print("strip: %.0f x %.0f x %.1f mm; installed, overlap with the cover: %.3f mm3"
          % (strip_length(), STRIP_W, STRIP_T, si.common(cover).Volume))
    print("guides reach %.1f mm in from the wall" % (CH_OFF + CH_T + LIP_IN))
    rb = ring.BoundBox
    print("ring: valid %s, solids %d, %.1f x %.1f x %.2f; band outside the screw holes %.2f mm (+ rim); "
          "overlap with the cover %.3f mm3" % (ring.isValid(), len(ring.Solids), rb.XLength, rb.YLength,
                                               rb.ZLength, FLANGE_D / 2 - SCREW_C / 2 - RING_HOLE / 2,
                                               ring_installed().common(cover).Volume))
    for n, sh in (("socket_cover", printed()), ("socket_cover_strip", strip), ("socket_cover_ring", ring)):
        m = MeshPart.meshFromShape(Shape=sh, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
        m.write(os.path.join(HERE, n + ".stl"))
        b = m.BoundBox
        print("%s.stl: %.1f x %.1f x %.1f, watertight %s" % (n, b.XLength, b.YLength, b.ZLength, m.isSolid()))
    doc = App.newDocument("SocketCover")
    doc.addObject("Part::Feature", "Cover").Shape = cover
    doc.addObject("Part::Feature", "Strip").Shape = strip_installed().fuse(fin_installed())
    doc.addObject("Part::Feature", "Ring").Shape = ring_installed()
    doc.recompute()
    doc.saveAs(os.path.join(HERE, "socket_cover.FCStd"))


HERE = os.path.dirname(os.path.abspath(__file__))
if not globals().get("NO_EXPORT"):
    main()
