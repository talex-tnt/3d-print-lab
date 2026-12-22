# Preview images, on a dummy panel and socket:
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render.py
# Model Z (out of the panel) is drawn upwards.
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
    """Model Z (out of the panel) becomes Y (up on the image)."""
    s = s.copy()
    s.rotate(V(0, 0, 0), V(1, 0, 0), -90)
    return s


def half(s):
    """Keep the half behind the X-Z plane: a section through the axis."""
    return s.common(Part.makeBox(400, 200, 400, V(-200, 0, -200)))


panel = Part.makeBox(220, 220, PANEL_T, V(-110, -110, -PANEL_T)).cut(cyl(HOLE_D / 2, -PANEL_T - 1, 1))
socket = [(cyl(51, -PANEL_T - 3, -PANEL_T), "#2b2b2b"),                       # flange, on the front
          (cyl(BODY_D / 2, -PANEL_T, -PANEL_T + 12), "#333333"),            # body, inside the hole
          (Part.makeBox(30, 26, 24, V(-30, -6, -PANEL_T + 12)), "#222222"),    # switch
          (Part.makeBox(30, 22, 22, V(4, -14, -PANEL_T + 12)), "#3c3c3c"),     # socket block
          (cyl(7, -PANEL_T + 12, BEHIND, -2, 26), "#222222"),               # tall cylinders
          (cyl(7, -PANEL_T + 12, BEHIND - 10, 6, -26), "#222222")]
for x, y, z in ((-24, 2, 12), (-10, 2, 12), (10, -4, 10), (26, -4, 10)):
    socket.append((Part.makeBox(1, 6, 8, V(x, y, -PANEL_T + 12 + 22 + z - 10)), "#c9b26a"))  # fastons
cable = [(cyl(4.5, H - 14, H + 40), "#1d1d1d"),
         (cyl(9.5, H, H + 18), "#5a5a5a"),                                      # gland body
         (cyl(11, H_IN - 5, H_IN), "#5a5a5a")]                                  # gland nut, inside
WOOD, CV = "#d9b98c", "#3a7bd5"
scene = [(panel, WOOD)] + socket + cable

fig, axs = plt.subplots(1, 3, figsize=(18, 7))
render([(up(s), c) for s, c in scene + [(cover, CV)]], 30, 25, axs[0], "on the back of the panel")
render([(up(half(s)), c) for s, c in [(panel, WOOD), (cover, CV)] + cable] +
       [(up(s), c) for s, c in socket], 0, 0, axs[1], "section: %.0f mm of air above the components" % AIR)
render([(up(printed()), CV)], 30, 25, axs[2], "printing: top on the bed, no supports")
clash = sum(cover.common(s).Volume for s, _ in socket + [(panel, 0)])
print("overlap with panel and socket: %.3f mm3" % clash)
plt.tight_layout()
plt.savefig(os.path.join(HERE, "overview.png"), dpi=90)
plt.close()
print("images written")
