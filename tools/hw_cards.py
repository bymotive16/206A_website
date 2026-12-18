"""Illustrations for the Hardware page, drawn as SVG (no renders).

usage: python hw_cards.py <out dir>
writes  hw_ur7e.svg  hw_hande.svg  hw_d435i.svg  hw_thin.svg  hw_thick.svg  hw_markers.svg
        zh_cell.svg  en_cell.svg  zh_poses.svg  en_poses.svg
"""
import math
import os
import sys

import cv2
import numpy as np

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
INK, MUTED, RULE, TAPE, BRONZE = "#16181d", "#5b616b", "#c9d0d8", "#2a5ea6", "#8a5b3b"
THIN, THICK = ("#b7865f", "#9a6a47", "#7d5538"), ("#a3a8b0", "#858b94", "#6c727b")   # top, front, side
JOINT, CAP, LINK = "#2f343b", "#8fb3d9", "#e7eaee"
FONT = "'Inter','Helvetica Neue',Arial,'Microsoft YaHei','PingFang SC','Noto Sans SC',sans-serif"
DEFS = (f'<defs><marker id="dm" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M1,1 L9,5 L1,9" fill="none" stroke="{TAPE}" stroke-width="1.6"/></marker></defs>')


def svg(w, h, body, label):
    return (f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{label}" '
            f'font-family="{FONT}">{DEFS}{body}</svg>')


def write(name, text):
    with open(os.path.join(out, name), "w", encoding="utf-8") as f:
        f.write(text)


def t(x, y, s, a="middle", c=MUTED, fs=13, w=500):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" font-size="{fs}" font-weight="{w}" fill="{c}">{s}</text>'


def dim(x1, y1, x2, y2, label, lx, ly, a="middle"):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{TAPE}" stroke-width="1.3" '
            f'marker-start="url(#dm)" marker-end="url(#dm)"/>' + t(lx, ly, label, a, TAPE, 15, 650))


def box(x, y, w, h, d, faces, k=0.55, ang=30):
    """Oblique box: front face w x h with its bottom-left corner at (x, y); depth d recedes up and right."""
    dx, dy = d * k * math.cos(math.radians(ang)), -d * k * math.sin(math.radians(ang))
    top, front, side = faces
    pts = lambda p: " ".join(f"{a:.1f},{b:.1f}" for a, b in p)  # noqa: E731
    s = f'<polygon points="{pts([(x, y - h), (x + w, y - h), (x + w + dx, y - h + dy), (x + dx, y - h + dy)])}" fill="{top}"/>'
    s += f'<polygon points="{pts([(x + w, y), (x + w + dx, y + dy), (x + w + dx, y - h + dy), (x + w, y - h)])}" fill="{side}"/>'
    s += f'<rect x="{x:.1f}" y="{y - h:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{front}"/>'
    return s, dx, dy


# ---------- UR7e: side view in a working pose, UR styling (grey tubes, dark joint housings, blue caps) ----------
GRAD = ('<defs><linearGradient id="tube" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4f6f8"/>'
        '<stop offset="0.55" stop-color="#dde2e8"/><stop offset="1" stop-color="#c3cad3"/></linearGradient>'
        '<linearGradient id="tubev" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#f4f6f8"/>'
        '<stop offset="0.55" stop-color="#dde2e8"/><stop offset="1" stop-color="#c3cad3"/></linearGradient>'
        '<linearGradient id="dark" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4a515c"/>'
        '<stop offset="1" stop-color="#262a31"/></linearGradient>'
        '<linearGradient id="cap" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#b9d2ec"/>'
        '<stop offset="1" stop-color="#6f9cc9"/></linearGradient></defs>')


def joint(x, y, r):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#dark)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r * 0.68:.1f}" fill="url(#cap)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r * 0.68:.1f}" fill="none" stroke="#ffffff" stroke-opacity="0.35" stroke-width="1.2"/>')


def tube(x1, y1, x2, y2, w):
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    L = math.hypot(x2 - x1, y2 - y1)
    return (f'<g transform="translate({x1} {y1}) rotate({ang:.2f})">'
            f'<rect x="0" y="{-w / 2}" width="{L:.1f}" height="{w}" rx="{w * 0.18:.1f}" fill="url(#tube)"/>'
            f'<rect x="0" y="{-w / 2}" width="{L:.1f}" height="{w}" rx="{w * 0.18:.1f}" fill="none" stroke="#b7bfc9" stroke-width="0.8"/></g>')


def ur7e():
    sx, sy = 78, 112      # shoulder
    ex, ey = 168, 58      # elbow
    wx, wy = 236, 104     # wrist 1
    b = [GRAD,
         '<ellipse cx="78" cy="197" rx="46" ry="6" fill="#d9dee5"/>',
         # base: mounting plate, base housing with blue band
         '<rect x="50" y="184" width="56" height="10" rx="3" fill="#aab2bc"/>',
         '<rect x="58" y="150" width="40" height="36" rx="5" fill="url(#tubev)" stroke="#b7bfc9" stroke-width="0.8"/>',
         '<rect x="56" y="140" width="44" height="14" rx="5" fill="url(#dark)"/>',
         '<rect x="56" y="140" width="44" height="5" rx="2.5" fill="url(#cap)"/>',
         tube(sx, 140, sx, sy + 4, 30).replace("rotate(-90.00)", "rotate(-90.00)"),
         tube(sx, sy, ex, ey, 24),
         tube(ex, ey, wx, wy, 19),
         joint(sx, sy, 19), joint(ex, ey, 16),
         # wrist 2 (axis vertical: seen as a short housing) and wrist 3, flange, gripper, camera bracket
         joint(wx, wy, 13),
         f'<rect x="{wx - 11}" y="{wy + 10}" width="22" height="22" rx="4" fill="url(#dark)"/>',
         f'<rect x="{wx - 11}" y="{wy + 28}" width="22" height="5" rx="2" fill="url(#cap)"/>',
         f'<rect x="{wx - 10}" y="{wy + 33}" width="20" height="8" rx="2" fill="#c6ccd4"/>',
         f'<rect x="{wx - 12}" y="{wy + 41}" width="24" height="24" rx="4" fill="#2b2f36"/>',
         f'<rect x="{wx - 9}" y="{wy + 65}" width="5" height="16" rx="1.5" fill="#aab1ba"/>',
         f'<rect x="{wx + 4}" y="{wy + 65}" width="5" height="16" rx="1.5" fill="#aab1ba"/>',
         f'<rect x="{wx + 10}" y="{wy + 36}" width="30" height="5" rx="2" fill="#8d96a1"/>',
         f'<rect x="{wx + 34}" y="{wy + 32}" width="14" height="14" rx="3" fill="#2b2f36"/>',
         '<line x1="20" y1="203" x2="292" y2="203" stroke="#cfd5dc" stroke-dasharray="3 4"/>']
    return svg(300, 212, "".join(b), "UR7e")


# ---------- Robotiq Hand-E: front view, fingers open ----------
def hande():
    b = [GRAD,
         '<rect x="112" y="14" width="76" height="14" rx="4" fill="#c6ccd4"/>',
         '<rect x="104" y="28" width="92" height="10" rx="3" fill="#8d96a1"/>',
         '<path d="M98,38 H202 V112 Q202,124 190,124 H110 Q98,124 98,112 Z" fill="url(#dark)"/>',
         '<rect x="112" y="52" width="76" height="3" rx="1.5" fill="#5b636e"/>',
         '<circle cx="186" cy="46" r="3" fill="url(#cap)"/>',
         '<rect x="102" y="124" width="96" height="14" rx="3" fill="#3a3f47"/>',
         '<rect x="108" y="138" width="16" height="48" rx="2.5" fill="url(#tubev)" stroke="#9aa3ad" stroke-width="0.8"/>',
         '<rect x="176" y="138" width="16" height="48" rx="2.5" fill="url(#tubev)" stroke="#9aa3ad" stroke-width="0.8"/>',
         dim(124, 196, 176, 196, "50 mm", 150, 216),
         dim(232, 14, 232, 186, "146 mm", 240, 104, "start"),
         f'<line x1="196" y1="186" x2="236" y2="186" stroke="{RULE}"/><line x1="192" y1="14" x2="236" y2="14" stroke="{RULE}"/>']
    return svg(300, 226, "".join(b), "Robotiq Hand-E")


# ---------- RealSense D435i: front view ----------
def d435i():
    b = [f'<rect x="146" y="58" width="8" height="14" rx="1" fill="#8a9099"/>',
         f'<rect x="132" y="66" width="36" height="10" rx="2" fill="#5b616b"/>',
         f'<rect x="30" y="76" width="240" height="62" rx="18" fill="#2b2f36"/>',
         f'<rect x="40" y="84" width="220" height="46" rx="12" fill="#1c1f24"/>']
    for x, r, col in ((72, 12, "#0e2a4a"), (118, 6, "#5a1d22"), (168, 12, "#0e2a4a"), (226, 10, "#16324f")):
        b.append(f'<circle cx="{x}" cy="107" r="{r}" fill="{col}" stroke="#3c434d" stroke-width="2"/>')
        b.append(f'<circle cx="{x - r * 0.35:.1f}" cy="{107 - r * 0.35:.1f}" r="{max(r * 0.22, 1.5):.1f}" fill="#9fb6cf" opacity="0.6"/>')
    b += [t(72, 162, "IR", fs=13), t(118, 162, "IR 投射器" if False else "projector", fs=13), t(168, 162, "IR", fs=13), t(226, 162, "RGB", fs=13),
          dim(30, 184, 270, 184, "90 mm", 150, 204)]
    return svg(300, 214, "".join(b), "RealSense D435i")


# ---------- blocks: one card each ----------
def block(L, W, T, faces, name):
    s = 2.7
    shape, dx, dy = box(78, 150, L * s, T * s, W * s, faces)
    x0, y0 = 78, 150
    b = [f'<ellipse cx="{x0 + L * s / 2 + dx / 2:.1f}" cy="{y0 + 6}" rx="{L * s / 2 + 26:.1f}" ry="6" fill="#dde2e8"/>', shape,
         dim(x0, y0 + 20, x0 + L * s, y0 + 20, f"{L} mm", x0 + L * s / 2, y0 + 38),
         dim(x0 - 14, y0, x0 - 14, y0 - T * s, f"{T} mm", x0 - 20, y0 - T * s / 2 + 4, "end"),
         dim(x0 + L * s + 10, y0 + 4, x0 + L * s + 10 + dx, y0 + 4 + dy, f"{W} mm", x0 + L * s + 16 + dx, y0 + dy + 2, "start")]
    return svg(320, 210, "".join(b), name)


# ---------- ArUco markers: corner marker ID 23 (DICT_4X4_250) and the calibration tag ----------
def markers():
    def grid(img, x, y, size):
        n = img.shape[0]
        c = size / n
        s = f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="#0f1217"/>'
        for i in range(n):
            for k in range(n):
                if img[i, k] > 127:
                    s += f'<rect x="{x + k * c:.2f}" y="{y + i * c:.2f}" width="{c + 0.3:.2f}" height="{c + 0.3:.2f}" fill="#fff"/>'
        return s
    d = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_250)
    m23 = cv2.aruco.generateImageMarker(d, 23, 6)
    big = cv2.aruco.generateImageMarker(d, 7, 6)
    b = [f'<rect x="28" y="30" width="150" height="150" rx="6" fill="#fff" stroke="#d5dbe2"/>', grid(big, 43, 45, 120),
         dim(43, 196, 163, 196, "150 mm", 103, 190),
         f'<rect x="206" y="94" width="70" height="70" rx="4" fill="#fff" stroke="#d5dbe2"/>', grid(m23, 216, 104, 50),
         dim(216, 180, 266, 180, "≈50 mm", 241, 196 - 2)]
    return svg(300, 210, "".join(b), "ArUco markers")


# ---------- top view of the table ----------
CELL = {"zh": {"robot": "机械臂底座", "supply": "积木区", "supply_s": "约 20–30 cm，散放积木", "build": "搭建区",
               "build_s": "240 × 200 mm", "marker": "角点标记", "x": "x", "y": "y", "dist": "0.5 m"},
        "en": {"robot": "Robot base", "supply": "Supply area", "supply_s": "about 20–30 cm, loose blocks", "build": "Build area",
               "build_s": "240 × 200 mm", "marker": "Corner marker", "x": "x", "y": "y", "dist": "0.5 m"}}


def cell(lang):
    L = CELL[lang]
    s = 620          # px per metre
    bx, by = 80, 286  # robot base on screen
    P = lambda x, y: (bx + x * s, by - y * s)  # noqa: E731
    b = [f'<rect x="20" y="20" width="520" height="540" rx="18" fill="#f4f1ec"/>']
    # robot base and reach hint
    b.append(f'<path d="M{bx},{by - 0.22 * s} A{0.22 * s},{0.22 * s} 0 0 1 {bx},{by + 0.22 * s}" fill="none" stroke="{RULE}" stroke-dasharray="3 4"/>')
    b.append(f'<circle cx="{bx}" cy="{by}" r="30" fill="{JOINT}"/><circle cx="{bx}" cy="{by}" r="19" fill="{CAP}"/>')
    b.append(t(bx, by + 52, L["robot"], c=INK, fs=14, w=600))
    # supply area (scattered blocks)
    sx, sy = P(0.50, -0.19)
    w = 0.27 * s
    b.append(f'<rect x="{sx - w / 2:.1f}" y="{sy - w / 2:.1f}" width="{w:.1f}" height="{w:.1f}" rx="14" fill="#fff" stroke="{TAPE}" stroke-width="1.5" stroke-dasharray="6 5"/>')
    rng = np.random.default_rng(3)
    for i in range(11):
        x, y = sx + rng.uniform(-0.4, 0.4) * w, sy + rng.uniform(-0.38, 0.38) * w
        thin = i % 3 != 0
        a = rng.uniform(0, 180)
        lw, ww = 50 * s / 1000, (10 if thin else 20) * s / 1000
        b.append(f'<rect x="{x - lw / 2:.1f}" y="{y - ww / 2:.1f}" width="{lw:.1f}" height="{ww:.1f}" rx="1.5" '
                 f'fill="{THIN[1] if thin else THICK[1]}" transform="rotate({a:.0f} {x:.1f} {y:.1f})"/>')
    b.append(t(sx, sy + w / 2 + 24, L["supply"], c=INK, fs=14, w=600))
    b.append(t(sx, sy + w / 2 + 42, L["supply_s"], fs=12))
    # build area (240 along robot y, 200 along robot x)
    cx, cy = P(0.50, 0.19)
    ww, hh = 0.20 * s, 0.24 * s
    b.append(f'<rect x="{cx - ww / 2:.1f}" y="{cy - hh / 2:.1f}" width="{ww:.1f}" height="{hh:.1f}" rx="10" fill="#fff" stroke="{INK}" stroke-width="1.5"/>')
    for k in range(1, 8):
        gx = cx - ww / 2 + k * ww / 8
        b.append(f'<line x1="{gx:.1f}" y1="{cy - hh / 2 + 4:.1f}" x2="{gx:.1f}" y2="{cy + hh / 2 - 4:.1f}" stroke="#e8ebef"/>')
    for k in range(1, 10):
        gy = cy - hh / 2 + k * hh / 10
        b.append(f'<line x1="{cx - ww / 2 + 4:.1f}" y1="{gy:.1f}" x2="{cx + ww / 2 - 4:.1f}" y2="{gy:.1f}" stroke="#e8ebef"/>')
    m = 0.047 * s
    mx, my = cx + ww / 2 + 6, cy - hh / 2 - m - 6
    b.append(f'<rect x="{mx:.1f}" y="{my:.1f}" width="{m:.1f}" height="{m:.1f}" fill="#0f1217"/>'
             f'<rect x="{mx + m * 0.3:.1f}" y="{my + m * 0.3:.1f}" width="{m * 0.4:.1f}" height="{m * 0.4:.1f}" fill="#fff"/>')
    b.append(t(mx + m + 6, my + m / 2 + 4, L["marker"], "start", fs=12))
    b.append(t(cx, cy - hh / 2 - 34, L["build"], c=INK, fs=14, w=600))
    b.append(t(cx, cy - hh / 2 - 16, L["build_s"], fs=12))
    # axes
    b.append(f'<line x1="{bx}" y1="{by}" x2="{bx + 70}" y2="{by}" stroke="{BRONZE}" stroke-width="1.6" marker-end="url(#ax)"/>'
             f'<line x1="{bx}" y1="{by}" x2="{bx}" y2="{by - 70}" stroke="{BRONZE}" stroke-width="1.6" marker-end="url(#ax)"/>')
    b.append(t(bx + 80, by + 4, L["x"], "start", BRONZE, 13, 600) + t(bx, by - 78, L["y"], "middle", BRONZE, 13, 600))
    b.append(dim(bx + 34, by + 14, P(0.5, 0)[0], by + 14, L["dist"], (bx + P(0.5, 0)[0]) / 2 + 20, by + 8))
    body = "".join(b).replace("</defs>", "")
    extra = (f'<defs><marker id="ax" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
             f'<path d="M0,0 L10,5 L0,10 z" fill="{BRONZE}"/></marker></defs>')
    return svg(560, 580, extra + body, "work cell")


# ---------- three resting poses of both block types ----------
POSES = {"zh": {"upright": "立放", "side": "侧放", "flat": "平放", "thin": "薄块", "thick": "厚块", "h": "高"},
         "en": {"upright": "Upright", "side": "On edge", "flat": "Flat", "thin": "Thin", "thick": "Thick", "h": "height"}}


def poses(lang):
    L = POSES[lang]
    s = 2.0
    b = []
    cols = [("upright", 70), ("side", 230), ("flat", 400)]
    rows = [("thin", 10, THIN, 150), ("thick", 20, THICK, 300)]
    for name, Tm, faces, base in rows:
        b.append(t(18, base - 30, L[name], "start", INK, 14, 650))
        for pose, x in cols:
            if pose == "upright":
                w, h, d = 25 * s, 50 * s, Tm * s
            elif pose == "side":
                w, h, d = 50 * s, 25 * s, Tm * s
            else:
                w, h, d = 50 * s, Tm * s, 25 * s
            b.append(f'<ellipse cx="{x + w / 2 + 8:.1f}" cy="{base + 4}" rx="{w / 2 + 16:.1f}" ry="4" fill="#e1e5ea"/>')
            shape, dx, dy = box(x, base, w, h, d, faces)
            b.append(shape)
            hh = 50 if pose == "upright" else 25 if pose == "side" else Tm
            b.append(t(x + w / 2, base + 24, f"{hh} mm", c=TAPE, fs=13, w=650))
    for (pose, x), cxo in zip(cols, (25, 50, 50)):
        b.append(t(x + cxo * s / 2 + 8, 26, L[pose], c=INK, fs=14, w=650))
    return svg(560, 340, "".join(b), "resting poses")


write("hw_ur7e.svg", ur7e())
write("hw_hande.svg", hande())
write("hw_d435i.svg", d435i())
write("hw_thin.svg", block(50, 25, 10, THIN, "thin block"))
write("hw_thick.svg", block(50, 25, 20, THICK, "thick block"))
write("hw_markers.svg", markers())
for lang in ("zh", "en"):
    write(f"{lang}_cell.svg", cell(lang))
    write(f"{lang}_poses.svg", poses(lang))
print("ok")
