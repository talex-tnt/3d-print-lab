# Preview images, on a dummy PSU:
#   "/Applications/FreeCAD 1.1.0.app/Contents/Resources/bin/freecadcmd" render.py
import math
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

NO_EXPORT = True
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "psu_cover.py")).read())


def render(items, az, el, ax, title, size=(900, 1000)):
    """Orthographic z-buffer. Y is up; az = turn from the front (+Z) away from the wall."""
    W, H = size
    items = [(sided(s), c) for s, c in items]
    if WALL_SIDE == "right":
        az = -az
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


# ---- dummy PSU, brackets, screws, cabinet wall (positions from the photo) ----
psu = [(box(0, 60, 0, 130, -PSU_L, 0), "#3a3a3a"),
       (box(8, 24, 110, 124, 0, 0.6), "#ff5a36"),                                  # display
       (Part.makeCylinder(4, 9, V(38, 110, 0)), "#eee8cc"),                         # trimmer
       (Part.makeSphere(2.2, V(43, 124, 0.5)), "#c02020"),                          # LED
       (box(-3, 0, -35, 175, -PSU_L, 60), "#e4e2dc")]                                  # wall
for i in range(8):
    y = 6 + i * 80 / 7
    psu.append((box(28, 46, y - 4.5, y + 4.5, 0, 9), "#d43d2a" if i < 2 else "#c9a24a"))
for (ys, zs), y_end in zip(screws, (130, 0)):
    a, b = sorted((y_end, ys + (8 if ys > 0 else -8)))
    psu.append((box(0, BRK_T, a, b, zs - 7, zs + 4), "#a8adb2"))
    s = 1 if ys > 0 else -1                        # bracket leg on the PSU, with its screw
    a, b = sorted((y_end, y_end + s * 1.5))
    psu.append((box(0, 30, a, b, -14, -1), "#a8adb2"))
    psu.append((Part.makeCylinder(4, 4, V(23, y_end, -7), V(0, s, 0)), "#777777"))
    psu.append((Part.makeCylinder(4, 2.5, V(X0 + TAB_T, ys, zs), V(1, 0, 0)), "#777777"))

FR, DR = "#3a7bd5", "#f0a030"


def slid(d):
    s = door.copy()
    s.translate(V(d, TOOTH if d else 0, 0))
    return s


fig, axs = plt.subplots(1, 3, figsize=(18, 7.5))
render(psu + [(frame, FR), (door, DR)], 35, 15, axs[0], "closed: display and trimmer in view")
render(psu + [(frame, FR), (slid(45), DR)], 35, 15, axs[1], "door: lift 1 mm, slide out sideways")
render(psu + [(frame, FR)], 35, 15, axs[2], "door removed (red = mains terminals)")
plt.tight_layout()
plt.savefig(os.path.join(HERE, "on_psu.png"), dpi=90)
plt.close()

fig, axs = plt.subplots(1, 3, figsize=(18, 7.5))
render(psu + [(frame, FR), (door, DR)], 0, 0, axs[0], "from the front")
render(psu + [(frame, FR), (door, DR)], 55, -30, axs[1], "from below: notch for the cables going down")
render([(frame, FR), (slid(45), DR)], 150, 15, axs[2], "the two parts from behind")
clash = sum(frame.fuse(door).common(s).Volume for s, _ in psu)
print("overlap with PSU, brackets, screws, wall: %.3f mm3" % clash)
plt.tight_layout()
plt.savefig(os.path.join(HERE, "overview.png"), dpi=90)
plt.close()
print("images written")
