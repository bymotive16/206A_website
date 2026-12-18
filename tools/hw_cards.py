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


# ---------- UR7e: side view of the arm in a working pose ----------
def ur7e():
    b = ['<ellipse cx="70" cy="196" rx="52" ry="7" fill="#d9dee5"/>',
         f'<rect x="42" y="150" width="56" height="44" rx="6" fill="{LINK}" stroke="#cfd5dc"/>',
         f'<ellipse cx="70" cy="150" rx="28" ry="6" fill="#f3f5f7" stroke="#cfd5dc"/>']
    j = lambda x, y, r: (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{JOINT}"/>'  # noqa: E731
                         f'<circle cx="{x}" cy="{y}" r="{r * 0.62:.1f}" fill="{CAP}"/>')
    link = lambda x1, y1, x2, y2, wd: (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{LINK}" '  # noqa: E731
                                       f'stroke-width="{wd}" stroke-linecap="round"/>'
                                       f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#cfd5dc" stroke-width="{wd}" '
                                       f'stroke-linecap="round" stroke-opacity="0.35" fill="none"/>')
    b += [link(70, 140, 70, 118, 26), link(70, 104, 150, 54, 22), link(150, 54, 218, 92, 18),
          j(70, 110, 17), j(150, 54, 15), j(218, 92, 13),
          f'<rect x="210" y="102" width="16" height="22" rx="3" fill="{JOINT}"/>',
          f'<rect x="206" y="124" width="24" height="20" rx="3" fill="#3a3f47"/>',
          f'<rect x="209" y="144" width="5" height="16" rx="1" fill="#9aa1ab"/><rect x="222" y="144" width="5" height="16" rx="1" fill="#9aa1ab"/>',
          f'<rect x="228" y="118" width="38" height="8" rx="2" fill="{BRONZE}" opacity="0.85"/>',
          f'<rect x="258" y="116" width="16" height="16" rx="3" fill="#3a3f47"/>',
          f'<line x1="18" y1="203" x2="292" y2="203" stroke="{RULE}" stroke-dasharray="3 4"/>']
    return svg(300, 212, "".join(b), "UR7e")


# ---------- Robotiq Hand-E: front view, fingers open ----------
def hande():
    b = [f'<rect x="108" y="18" width="84" height="16" rx="5" fill="#c8ced6"/>',
         f'<rect x="96" y="34" width="108" height="98" rx="10" fill="#2b2f36"/>',
         f'<rect x="96" y="120" width="108" height="12" fill="#3a3f47"/>',
         f'<rect x="106" y="132" width="88" height="10" rx="2" fill="#5b616b"/>',
         f'<rect x="108" y="142" width="14" height="44" rx="2" fill="#aab1ba"/>',
         f'<rect x="178" y="142" width="14" height="44" rx="2" fill="#aab1ba"/>',
         dim(122, 196, 178, 196, "50 mm", 150, 216),
         dim(232, 18, 232, 186, "146 mm", 240, 106, "start"),
         f'<line x1="196" y1="186" x2="236" y2="186" stroke="{RULE}"/><line x1="196" y1="18" x2="236" y2="18" stroke="{RULE}"/>']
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
