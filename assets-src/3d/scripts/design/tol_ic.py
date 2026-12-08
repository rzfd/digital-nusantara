"""Geometri simpang susun terompet jalan tol (lalu lintas kiri), dipakai bersama oleh jalan.py (mesh) dan layout (lalu lintas).
Koordinat lokal: sumbu tol = sumbu X (y = 0, permukaan z = TZ); gerbang tol di +Y. Lajur utara (y > 0) ke timur, selatan ke barat.
Jalan akses dua arah ("stem", x = 0) melintas di atas tol lewat jembatan (z = ZB), lalu di selatan terpecah:
  loop_wb  : keluar dari lajur barat (setelah lewat kolong jembatan), memutar 270 deg berlawanan jarum jam, naik ke lajur utara stem
  semi_wb  : lajur selatan stem turun memutar di luar loop, masuk ke lajur barat
  exit_eb  : keluar dari lajur timur sebelum jembatan, belok kiri ke utara menuju gerbang
  entry_eb : dari gerbang belok kiri, masuk ke lajur timur setelah jembatan
Tiap jalur = list (x, y, z, lebar) berurutan searah lalu lintas."""
import math

TZ = 0.9            # permukaan tol (timbunan)
ZB = 7.6            # permukaan jembatan akses
AZ = 0.03           # permukaan aspal di tanah
LX = 2.25           # sumbu lajur stem (+-)
RW = 4.6            # lebar ramp satu arah
SW = 9.5            # lebar stem dua arah
BR = 22.0           # setengah bentang jembatan (|y| <= BR)
YG = 140.0          # stem menyentuh tanah (awal plaza gerbang)
EDGE = 8.6          # tepi perkerasan tol tempat lajur percepatan/perlambatan menempel
RLOOP = 32.0
STEP = 3.0


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def stem_z(y):
    if y <= BR:
        return ZB
    return AZ + (ZB - AZ) * (1 - smooth((y - BR) / (YG - BR)))


def catmull(ctrl, step=STEP):
    P = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    out.append(tuple(ctrl[-1][:2]))
    return out


def taper(x0, x1, side):
    """Lajur melebar dari 1 m ke RW di tepi tol, dari x0 ke x1 (side = +1 utara / -1 selatan)."""
    n = max(2, int(abs(x1 - x0) / 5))
    out = []
    for k in range(n):
        t = k / n
        w = 1.0 + (RW - 1.0) * smooth(t)
        out.append((x0 + (x1 - x0) * t, side * (EDGE + w / 2), TZ + 0.012, w))
    return out


def cumlen(xy):
    L = [0.0]
    for a, b in zip(xy[:-1], xy[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return L


YE = EDGE + RW / 2          # sumbu lajur ramp saat menempel di tepi tol
XJ = SW / 2 + RW / 2 + 0.05  # sumbu ramp saat menempel di sisi stem


def paths():
    P = {}
    # ---- stem (dua arah), dari plaza gerbang (utara) ke ujung selatan jembatan
    ys = [YG - k * STEP for k in range(int((YG + BR) / STEP) + 1)]
    P["stem"] = [(0.0, y, stem_z(y), SW) for y in ys] + [(0.0, -BR, ZB, SW)]
    # ---- exit_eb: tol timur -> gerbang (menempel sisi barat stem)
    xy = catmull([(-250, YE), (-190, YE), (-140, YE + 2.5), (-95, 24), (-58, 45), (-30, 70), (-12, 96), (-XJ, 118), (-XJ, YG)])
    zj = stem_z(112.0)

    def z_n(y):
        if y >= 112.0:
            return stem_z(y)
        return TZ + 0.012 + (zj - TZ - 0.012) * smooth((y - YE - 2) / (112.0 - YE - 2))
    ex = taper(-300, -250, 1) + [(x, y, z_n(y), RW) for (x, y) in xy]
    P["exit_eb"] = ex
    P["entry_eb"] = [(-x, y, z, w) for (x, y, z, w) in reversed(ex)]
    # ---- loop_wb: tol barat -> lajur utara stem
    cx, cy = -LX - RLOOP, -YE - RLOOP
    pts = taper(80, 30, -1) + [(x, -YE, TZ + 0.012, RW) for x in (30, 15, 0, -15, cx + 6)]
    arc = []
    n = int(1.5 * math.pi * RLOOP / STEP)
    for k in range(n + 1):
        a = math.radians(90 + 270 * k / n)
        arc.append((cx + RLOOP * math.cos(a), cy + RLOOP * math.sin(a)))
    for k, (x, y) in enumerate(arc):
        pts.append((x, y, TZ + 0.012 + (ZB - TZ - 0.012) * smooth((k / n - 0.06) / 0.9), RW))
    y = cy + STEP
    while y < -BR:
        pts.append((-LX, y, ZB, RW))
        y += STEP
    pts.append((-LX, -BR, ZB, RW))
    P["loop_wb"] = pts
    # ---- semi_wb: lajur selatan stem -> tol barat (memutar di luar loop)
    xy = catmull([(LX, -BR), (LX, -50), (0, -72), (-12, -88), (-34, -94), (-60, -87), (-84, -69), (-106, -47), (-132, -27),
                  (-165, -15.5), (-205, -YE), (-250, -YE)])
    L = cumlen(xy)
    Lz = next(l for l, p in zip(L, xy) if p[0] < -165)
    sm = [(x, y, ZB + (TZ + 0.012 - ZB) * smooth(l / Lz), RW) for (x, y), l in zip(xy, L)]
    P["semi_wb"] = sm + [(x, y, z, w) for (x, y, z, w) in reversed(taper(-300, -250, -1))]
    return P


def heading(pts, i):
    a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
    return math.atan2(b[1] - a[1], b[0] - a[0])
