"""Hardware page figure: side view of the wrist with the Hand-E gripper and the camera bracket, to scale.

usage: python hw_figs.py zh|en > assets/fig/<lang>_wrist.svg
Dimensions (mm) from config/default.yaml: flange -> fingertip 146, gripper body 100.5, fingers 45.5 x 8.2,
bracket plate ~7 thick at the collar, outer edge of the holder ~150 from the flange axis, holder hangs ~30 toward
the tool, collision envelope 170.
"""
import sys

INK, MUTED, RULE, TAPE, BRONZE = "#16181d", "#5b616b", "#c9d0d8", "#2a5ea6", "#8a5b3b"
FONT = "'Inter','Helvetica Neue',Arial,'Microsoft YaHei','PingFang SC','Noto Sans SC',sans-serif"
T = {
    "zh": {"wrist": "腕部 3 号关节", "flange": "法兰", "body": "Hand-E 夹爪", "fingers": "手指（行程 50 mm）",
           "plate": "支架板（约 7 mm）", "cam": "RealSense D435i", "env": "碰撞包络 170 mm",
           "d146": "146 mm", "d150": "约 150 mm", "d120": "约 12 cm", "axis": "法兰轴线", "view": "相机视场"},
    "en": {"wrist": "Wrist 3", "flange": "Flange", "body": "Hand-E gripper", "fingers": "Fingers (50 mm stroke)",
           "plate": "Bracket plate (~7 mm)", "cam": "RealSense D435i", "env": "Collision envelope 170 mm",
           "d146": "146 mm", "d150": "~150 mm", "d120": "~12 cm", "axis": "Flange axis", "view": "Camera view"},
}


def svg(t):
    s = 1.75                      # px per mm
    ox, oy = 300, 160             # flange axis x, flange plane y
    X = lambda mm: ox + mm * s    # noqa: E731
    Y = lambda mm: oy + mm * s    # noqa: E731
    b = []
    txt = lambda x, y, v, a="start", c=MUTED, w=500, fs=14: b.append(  # noqa: E731
        f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" font-size="{fs}" font-weight="{w}" fill="{c}">{v}</text>')
    # wrist link above the flange
    b.append(f'<rect x="{X(-45):.1f}" y="{Y(-62):.1f}" width="{90 * s:.1f}" height="{60 * s:.1f}" rx="10" fill="#e4e7eb"/>')
    b.append(f'<rect x="{X(-45):.1f}" y="{Y(-62):.1f}" width="{90 * s:.1f}" height="{14 * s:.1f}" rx="10" fill="#a9c3dd"/>')
    txt(X(-52), Y(-30), t["wrist"], "end")
    # flange plane and axis
    b.append(f'<line x1="{X(-70):.1f}" y1="{oy}" x2="{X(190):.1f}" y2="{oy}" stroke="{RULE}" stroke-width="1" stroke-dasharray="4 4"/>')
    txt(X(-72), oy + 5, t["flange"], "end")
    b.append(f'<line x1="{ox}" y1="{Y(-75):.1f}" x2="{ox}" y2="{Y(170):.1f}" stroke="{RULE}" stroke-width="1" stroke-dasharray="2 4"/>')
    txt(ox, Y(176), t["axis"], "middle")
    # gripper body and fingers
    b.append(f'<rect x="{X(-37.5):.1f}" y="{Y(0):.1f}" width="{75 * s:.1f}" height="{100.5 * s:.1f}" rx="6" fill="#2b2f36"/>')
    for sx in (-1, 1):
        x0 = 6 * sx - (8.2 if sx < 0 else 0)
        b.append(f'<rect x="{X(x0):.1f}" y="{Y(100.5):.1f}" width="{8.2 * s:.1f}" height="{45.5 * s:.1f}" rx="2" fill="#9aa1ab"/>')
    txt(X(-70), Y(55), t["body"], "end", INK, 600)
    txt(X(-70), Y(128), t["fingers"], "end")
    # bracket plate and camera holder
    b.append(f'<rect x="{X(30):.1f}" y="{Y(1):.1f}" width="{120 * s:.1f}" height="{7 * s:.1f}" rx="3" fill="{BRONZE}" opacity="0.85"/>')
    b.append(f'<rect x="{X(110):.1f}" y="{Y(1):.1f}" width="{40 * s:.1f}" height="{34 * s:.1f}" rx="6" fill="#3a3f47"/>')
    b.append(f'<rect x="{X(114):.1f}" y="{Y(30):.1f}" width="{32 * s:.1f}" height="{7 * s:.1f}" rx="3" fill="#c6ccd4"/>')
    lx, ly = X(134), Y(37)
    b.append(f'<path d="M{lx:.1f},{ly:.1f} L{X(104):.1f},{Y(150):.1f} M{lx:.1f},{ly:.1f} L{X(164):.1f},{Y(150):.1f}" '
             f'stroke="{TAPE}" stroke-width="1.2" stroke-dasharray="5 4" fill="none"/>')
    txt(X(134), Y(158), t["view"], "middle", TAPE)
    txt(X(86), Y(-12), t["plate"], "middle", BRONZE, 600)
    txt(X(156), Y(22), t["cam"], "start", INK, 600)
    # collision envelope
    b.append(f'<rect x="{X(100):.1f}" y="{Y(-8):.1f}" width="{70 * s:.1f}" height="{52 * s:.1f}" rx="10" fill="none" '
             f'stroke="{MUTED}" stroke-width="1" stroke-dasharray="3 3"/>')
    txt(X(172), Y(48), t["env"], "start")

    def dim(x1, y1, x2, y2, label, lx, ly, anchor="middle", col=TAPE):
        b.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="1.4" '
                 'marker-start="url(#d)" marker-end="url(#d)"/>')
        txt(lx, ly, label, anchor, col, 650, 15)
    # 146 mm flange -> fingertip (left of the gripper)
    dim(X(-62), Y(0), X(-62), Y(146), t["d146"], X(-68), Y(150), "end")
    b.append(f'<line x1="{X(-66):.1f}" y1="{Y(146):.1f}" x2="{X(-4):.1f}" y2="{Y(146):.1f}" stroke="{RULE}" stroke-width="1"/>')
    # ~150 mm axis -> outer edge (above)
    dim(ox, Y(-72), X(150), Y(-72), t["d150"], X(75), Y(-77))
    b.append(f'<line x1="{X(150):.1f}" y1="{Y(-76):.1f}" x2="{X(150):.1f}" y2="{Y(0):.1f}" stroke="{RULE}" stroke-width="1"/>')
    # ~12 cm lens -> fingertip level (right)
    dim(X(186), Y(30), X(186), Y(146), t["d120"], X(192), Y(92), "start")
    b.append(f'<line x1="{X(150):.1f}" y1="{Y(30):.1f}" x2="{X(190):.1f}" y2="{Y(30):.1f}" stroke="{RULE}" stroke-width="1"/>')
    b.append(f'<line x1="{X(8):.1f}" y1="{Y(146):.1f}" x2="{X(190):.1f}" y2="{Y(146):.1f}" stroke="{RULE}" stroke-width="1" stroke-dasharray="2 3"/>')
    W, H = X(290), Y(186)
    return (f'<svg viewBox="0 0 {W:.0f} {H:.0f}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="wrist" font-family="{FONT}">'
            f'<defs><marker id="d" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M1,1 L9,5 L1,9" fill="none" stroke="{TAPE}" stroke-width="1.6"/></marker></defs>{"".join(b)}</svg>')


if __name__ == "__main__":
    sys.stdout.write(svg(T[sys.argv[1]]))
