# Preview images, on a dummy panel and socket:
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render.py
# Model Z (towards the back of the panel) is drawn upwards.
import math
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

NO_EXPORT = True
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "socket_cover.py")).read())


def render(items, az, el, ax, title, size=(900, 1000)):
    """Orthographic z-buffer. Y is up; az = turn from the front (+Z) away from the wall."""
    W, H = size
    a, e = math.radians(az), math.radians(el)
    back = np.array([math.cos(e) * math.sin(a), math.sin(e), math.cos(e) * math.cos(a)])
    right = np.cross([0, 1, 0], back)
    right /= np.linalg.norm(right)
    R = np.array([right, np.cross(back, right), -back])
    light = R.T @ np.array([-0.4, 0.6, -1.0])
    light /= np.linalg.norm(light)
    data = []
    for shape, color in items:
        pts, faces = shape.tessellate(0.1)
        t = np.array([[p.x, p.y, p.z] for p in pts])[np.array(faces)]
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        data.append((t @ R.T, 0.35 + 0.65 * np.abs(n @ light), np.array(matplotlib.colors.to_rgb(color))))
    allp = np.concatenate([d[0].reshape(-1, 3) for d in data])
    lo, hi = allp.min(0), allp.max(0)
    s = 0.94 * min(W / (hi[0] - lo[0]), H / (hi[1] - lo[1]))
    img, zb = np.ones((H, W, 3)), np.full((H, W), 1e6)
    for cam, shade, base in data:
        X = (cam[:, :, 0] - (lo[0] + hi[0]) / 2) * s + W / 2
        Y = H / 2 - (cam[:, :, 1] - (lo[1] + hi[1]) / 2) * s
        for x, y, z, sh in zip(X, Y, cam[:, :, 2], shade):
            xa, xb = int(max(x.min(), 0)), int(min(x.max() + 2, W))
            ya, yb = int(max(y.min(), 0)), int(min(y.max() + 2, H))
            den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if xa >= xb or ya >= yb or abs(den) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(xa, xb) + 0.5, np.arange(ya, yb) + 0.5)
            p = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
            q = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
            zz = p * z[0] + q * z[1] + (1 - p - q) * z[2]
            m = (p >= -1e-6) & (q >= -1e-6) & (p + q <= 1 + 1e-6) & (zz < zb[ya:yb, xa:xb])
            zb[ya:yb, xa:xb][m] = zz[m]
            img[ya:yb, xa:xb][m] = base * sh
    edge = (np.abs(np.diff(zb, axis=0, prepend=zb[:1])) > 1.2) | (np.abs(np.diff(zb, axis=1, prepend=zb[:, :1])) > 1.2)
    img[edge] *= 0.3
    ax.imshow(np.clip(img, 0, 1))
    ax.set_axis_off()
    ax.set_title(title, fontsize=13)



def up(s):
    s = s.copy()
    s.rotate(V(0, 0, 0), V(1, 0, 0), -90)
    return s


def half(s):
    """Keep the half behind the X-Z plane: a section through the axis."""
    return s.common(Part.makeBox(400, 200, 400, V(-200, 0, -200)))


def moved(items, dz):
    out = []
    for s, c in items:
        s = s.copy()
        s.translate(V(0, 0, dz))
        out.append((s, c))
    return out


panel = Part.makeBox(240, 240, PANEL_T, V(-120, -120, 0)).cut(cyl(HOLE_D / 2, -1, PANEL_T + 1))
F = Z_FL                                                                        # back of the flange
socket = [(cyl(FLANGE_D / 2, F - FLANGE_T, F), "#2b2b2b"),
          (cyl(BODY_D / 2, F, F + 12), "#333333"),
          (Part.makeBox(30, 26, 24, V(-30, -6, F + 12)), "#222222"),             # switch
          (Part.makeBox(30, 22, 22, V(4, -14, F + 12)), "#3c3c3c"),              # socket block
          (Part.makeCylinder(7, REACH - 12, V(-2, 26, F + 12)), "#222222"),      # tallest part
          (Part.makeCylinder(7, REACH - 22, V(6, -26, F + 12)), "#222222")]
for x in (-24, -10, 10, 26):
    socket.append((Part.makeBox(1, 6, 8, V(x, 0, F + 34)), "#c9b26a"))         # fastons
for k in range(4):                                                              # flange screws
    a = math.radians(45 + 90 * k)
    x, y = SCREW_C / 2 * math.cos(a), SCREW_C / 2 * math.sin(a)
    socket.append((Part.makeCylinder(3.2, 1.5, V(x, y, F - FLANGE_T - 1.5)), "#888888"))   # head
    socket.append((Part.makeCylinder(1.5, 12, V(x, y, F)), "#888888"))                      # shank
# cable: from the terminals (socket pulled out by dz) to the slot just behind the panel, then
# sideways along the back of the panel towards the plug
def cable_at(dz):
    a, m, b = V(12, 0, F + 42 + dz), V(RI - 12, 0, EXIT_Z), V(RI - 2, 0, EXIT_Z)   # straight into the slot
    out = [(Part.makeCylinder(CABLE_D / 2, (m - a).Length, a, m - a), "#1d1d1d"),
           (Part.makeSphere(CABLE_D / 2, m), "#1d1d1d"),
           (Part.makeCylinder(CABLE_D / 2, (b - m).Length, m, b - m), "#1d1d1d"),
           (Part.makeCylinder(CABLE_D / 2, 75, b, V(1, 0, 0)), "#1d1d1d"),
           (Part.makeSphere(CABLE_D / 2, b), "#1d1d1d"),
           (Part.makeSphere(CABLE_D / 2, a), "#1d1d1d")]
    return out + [(Part.makeBox(22, 16, 30, V(RI + 75, -8, EXIT_Z - 15)), "#e8e8e8")]   # the plug


cable = cable_at(0)

# zip tie round the cable just inside the wall, out through the two slots
tie = [(Part.makeBox(TIE[1] * 0.7, 2 * TIE_Y + 3, 4.5, V(RI - 3, -TIE_Y - 1.5, EXIT_Z - 2.25)), "#f4f4f0")]
tie.append((Part.makeBox(6, 3, 6, V(RO + 0.2, TIE_Y - 0.5, EXIT_Z - 3)), "#f4f4f0"))      # tie head

WOOD, CV, FL, RG = "#d9b98c", "#3a7bd5", "#f0a030", "#5f8fd0"
RING = ring_installed()


def away(s, d):
    s = s.copy()
    s.translate(V(d, 0, 0))
    return s

OUT = -110                                      # socket pulled out in front of the panel
sock = socket + cable

FRONT, BACK = -25, 22
STRIP = strip_installed().fuse(fin_installed())


HOOKED = strip_at(HOOK - FIN_U).fuse(fin_at(HOOK))     # fin just dropped into the slot, strip inside the back end
steps = [
    ("1. spacer ring on the wood round the hole; pass the plug\nand the cable through it into the cabinet; the socket stays outside",
     [(panel, WOOD), (RING, RG)] + moved(socket, OUT) + cable_at(OUT), FRONT),
    ("2. slide the cover into the hole from the front, with\nthe cable in the slot; turn the slot where you like",
     [(panel, WOOD), (RING, RG)] + moved(socket, OUT) + cable_at(OUT) + moved([(cover, CV)], -45), FRONT),
    ("3. before the socket, from the front, put the strip in the\ncover, against the back end; the fin drops into the slot past the guides",
     [(panel, WOOD), (RING, RG)] + moved(socket, OUT) + cable_at(OUT) + [(cover, CV), (HOOKED, FL)], BACK),
    ("4. pull the fin towards the panel: the strip runs in\nthe guides, round the curve, down to the cable",
     [(panel, WOOD), (RING, RG)] + moved(socket, OUT) + cable_at(OUT) + [(cover, CV), (STRIP, FL)], BACK),
    ("5. push the socket into the cover and screw\nthe flange: it clamps the lip of the cover",
     [(panel, WOOD), (RING, RG)] + sock + [(cover, CV), (STRIP, FL)], FRONT),
    ("6. zip tie through the two small slots, round the cable;\nthe fin still slides the strip from outside",
     [(panel, WOOD), (RING, RG)] + sock + [(cover, CV), (STRIP, FL)] + tie, BACK),
]
fig, axs = plt.subplots(3, 2, figsize=(14, 21))
for i, (ax, (title, items, el)) in enumerate(zip(axs.flat, steps)):
    render([(up(s), c) for s, c in items], {2: 70, 3: 70, 5: 70}.get(i, 35), el, ax, title)
plt.tight_layout()
plt.savefig(os.path.join(HERE, "installation.png"), dpi=80)
plt.close()

fig, axs = plt.subplots(1, 3, figsize=(18, 7.5))
render([(up(half(s)), c) for s, c in [(panel, WOOD), (RING, RG), (cover, CV)]] + [(up(s), c) for s, c in sock + tie],
       0, 0, axs[0], "section: lip and spacer ring between flange and wood")
zone = Part.makeBox(45, 50, 70, V(15, -25, 12))
render([(up(sh.common(zone)), c) for sh, c in [(cover, CV), (STRIP, FL)] + cable + tie if sh.common(zone).Volume > 0],
       75, 15, axs[1], "close-up: strip in the guides, its notch round the cable;\nthe slot goes on %.0f mm past the guides, for the fin" % FREE)
render([(up(printed()), CV)], 35, 25, axs[2], "printing: lip on the bed, supports inside under the top")
clash = sum(cover.common(s).Volume for s, _ in socket + [(panel, 0)])
print("ring overlap with panel, socket and screws: %.3f mm3" % sum(RING.common(s).Volume for s, _ in socket + [(panel, 0)]))
print("overlap with panel and socket: %.3f mm3" % clash)
print("strip overlap with the dummy socket, cable and zip tie: %.3f mm3" % sum(STRIP.common(s).Volume for s, _ in socket + cable + tie))
plt.tight_layout()
plt.savefig(os.path.join(HERE, "overview.png"), dpi=90)
plt.close()
print("images written")
