"""Diagrams for the System Architecture page (inline SVG), second version.

Visual language
  * two phase tints: cool grey-blue for things done once, warm bronze for the per-block loop
  * white tiles with a block-shaped step badge and a small line pictogram drawn for this project
  * arrows in one muted ink, repairs in bronze
usage: python diagrams.py zh flow|layers|scan|world
"""
import math
import sys

INK, MUTED, LINE = "#1b1d21", "#5a606b", "#c4cbd3"
TAPE, BRONZE, THIN, THICK = "#2a5ea6", "#8a5b3b", "#b7865f", "#9a9ea5"
COOL, WARM, WHITE = "#eef2f7", "#f6efe8", "#ffffff"
FONT = "'Inter','Helvetica Neue',Arial,'Microsoft YaHei','PingFang SC','Noto Sans SC','Noto Sans CJK SC',sans-serif"

T = {"en": {
    "band_ui": "UI", "band_srv": "Server", "band_core": "Logic", "band_be": "Backends", "band_ros": "ROS 2",
    "browser": ("Browser", "Design, Simulate and Real robot tabs"), "server": ("Web server", "FastAPI, one background job at a time"),
    "checker": ("Structure check", "rules, order, physics"), "executor": ("Executor", "same code for simulation and robot"),
    "shared": "Shared", "mods": ["Planning world", "UR kinematics", "Perception", "Calibration"],
    "sim": ("Simulation backend", "MuJoCo physics, rendered camera"), "real": ("Robot backend", "local TCP link"),
    "bridge": ("ROS 2 bridge", "rclpy, relays messages only"),
    "drivers": ["UR driver", "Gripper service", "RealSense", "Force sensor"], "lab": "From the lab",
    "ours": "Ours", "theirs": "From the lab", "http": "HTTP / JSON",
    "supply_area": "supply area", "build_area": "build area", "robot": "robot base",
    "v1": "Overview", "v23": "Close view", "v4": "Build area", "v5": "Close-up",
    "top": "Top view", "side": "Side view: camera (lens) height",
    "h1": "Overview 42–46 cm", "h23": "Close views 33–36 cm", "h5": "Close-up 33 cm", "tipnote": "Fingertips hang about 12 cm below the lens", "table": "table", "temple_h": "Temple 15.5 cm",
    "w_title": "Planning world", "w_sub": "what the robot believes is on the table",
    "w_items": ["Arm, gripper, camera mount", "Measured table plane", "Estimated pose of each block", "Unrecognised occupied space"],
    "w_write": "Updates it", "w_read": "Uses it",
    "w_writers": ["Perception", "Placement check", "Execution"], "w_writers_sub": ["scans, close-ups", "views after release", "pick, release"],
    "w_readers": ["Inverse kinematics", "Collision checking", "Motion planning", "Build-order check"],
}, "zh": {
    "prep": "准备阶段　每次搭建一次",
    "loop": "每一块积木　重复直到全部放完",
    "s_design": ("设计结构", "网页 3D 编辑器"),
    "s_check": ("可行性检查", "规则、顺序、物理"),
    "s_calib": ("相机标定", "换机器人时重做"),
    "s_scan": ("扫描积木区", "多角度确认"),
    "s_stock": ("核对库存", "缺少时提示补充"),
    "l_select": ("选积木和取法", "5 种取法"),
    "l_close": ("抓取前特写", "确认位姿"),
    "l_plan": ("规划整个循环", "先算后动"),
    "l_exec": ("执行", "感到接触再松开"),
    "l_verify": ("放置检查", "多视角比对"),
    "repair": ("修复", "重放、扶正、换块、问人"),
    "final": ("最终检查", "对比设计高度图"),
    "ok": "在位，下一块", "bad": "偏了或倒了", "done": "全部放完",
    # layers
    "band_ui": "界面", "band_srv": "服务", "band_core": "决策", "band_be": "后端", "band_ros": "ROS 2",
    "browser": ("浏览器", "设计、仿真、真机三个标签页"),
    "server": ("Web 服务器", "FastAPI，一次运行一个后台任务"),
    "checker": ("结构检查", "规则、顺序、物理"),
    "executor": ("执行器", "仿真和真机共用同一份代码"),
    "shared": "共享模块",
    "mods": ["规划世界", "UR 运动学", "感知", "标定"],
    "sim": ("仿真后端", "MuJoCo 物理和渲染相机"),
    "real": ("真机后端", "本地 TCP 连接"),
    "bridge": ("ROS 2 桥接进程", "rclpy，只负责收发"),
    "drivers": ["UR 驱动", "夹爪服务", "RealSense", "力传感器"],
    "lab": "实验室提供",
    "ours": "我们的程序", "theirs": "实验室提供",
    "http": "HTTP / JSON",
    # scan
    "supply_area": "积木区", "build_area": "搭建区", "robot": "机械臂底座",
    "v1": "总览", "v23": "近景", "v4": "搭建区", "v5": "特写",
    "top": "俯视", "side": "侧视：相机镜头高度",
    "h1": "总览 42–46 cm", "h23": "近景 33–36 cm", "h5": "特写 33 cm", "tipnote": "夹爪指尖比镜头低约 12 cm", "table": "桌面", "temple_h": "Temple 15.5 cm",
    # world
    "w_title": "规划世界", "w_sub": "机器人对场景的认识",
    "w_items": ["机械臂、夹爪、相机支架", "测量得到的桌面", "每块积木的估计位姿", "认不出的占用空间"],
    "w_write": "更新", "w_read": "使用",
    "w_writers": ["感知", "放置检查", "执行"],
    "w_writers_sub": ["扫描、特写", "放下后的观测", "拿起、放下"],
    "w_readers": ["逆运动学", "碰撞检测", "路径规划", "搭建顺序检查"],
}}


# ------------------------------------------------------------------ primitives
def svg(w, h, body, label):
    return (f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{label}" font-family="{FONT}">'
            '<defs>'
            f'<marker id="a" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
            f'<path d="M1,1 L9,5 L1,9" fill="none" stroke="{MUTED}" stroke-width="1.6" stroke-linejoin="round"/></marker>'
            f'<marker id="ab" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">'
            f'<path d="M1,1 L9,5 L1,9" fill="none" stroke="{BRONZE}" stroke-width="1.6" stroke-linejoin="round"/></marker>'
            f'<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="1.2" stdDeviation="1.4" flood-color="#1b1d21" flood-opacity="0.10"/></filter>'
            '<pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<line x1="0" y1="0" x2="0" y2="7" stroke="{TAPE}" stroke-width="1.2" stroke-opacity="0.35"/></pattern>'
            f'</defs>{body}</svg>')


def text(x, y, s, size=15, weight=400, fill=INK, anchor="middle"):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


def arrow(d, bronze=False, dash=False):
    col, mk = (BRONZE, "ab") if bronze else (MUTED, "a")
    da = ' stroke-dasharray="5 4"' if dash else ""
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" marker-end="url(#{mk})"{da}/>'


def badge(x, y, n, kind):
    fill, tc = {"thick": (THICK, INK), "thin": (THIN, WHITE), "ink": (INK, WHITE)}[kind]
    w = 26 if len(str(n)) == 1 else 32
    return (f'<rect x="{x}" y="{y}" width="{w}" height="17" fill="{fill}" stroke="{INK}" stroke-width="1.3"/>'
            + text(x + w / 2, y + 13, n, 12, 700, tc))


def tile(x, y, w, h, title, sub, icon=None, n=None, kind="thick", stroke=LINE, tcol=INK, fill=WHITE):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{fill}" stroke="{stroke}" stroke-width="1.3" filter="url(#sh)"/>'
    if n is not None:
        s += badge(x + 12, y + 12, n, kind)
    if icon:
        s += icon(x + w / 2, y + 44)
    ty = y + (h - 34 if icon else h / 2 - 4)
    s += text(x + w / 2, ty, title, 16, 700, tcol)
    if sub:
        s += text(x + w / 2, ty + 20, sub, 13, 400, MUTED)
    return s


# ------------------------------------------------------------------ pictograms (36 x 36, centred on cx, cy)
def g(body, cx, cy):
    return f'<g transform="translate({cx - 22.5:.1f},{cy - 22.5:.1f}) scale(1.25)" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round">{body}</g>'


def ic_design(cx, cy):
    return g(f'<rect x="3" y="27" width="30" height="5" fill="#e3e8ee"/><rect x="8" y="12" width="5" height="15" fill="{THIN}"/>'
             f'<rect x="23" y="12" width="5" height="15" fill="{THIN}"/><rect x="5" y="6" width="26" height="6" fill="{THICK}"/>', cx, cy)


def ic_check(cx, cy):
    return g(f'<rect x="4" y="18" width="5" height="14" fill="{THIN}"/><rect x="15" y="18" width="5" height="14" fill="{THIN}"/>'
             f'<rect x="2" y="12" width="20" height="6" fill="{THICK}"/><path d="M22 22 l4 5 l8 -12" fill="none" stroke="{TAPE}" stroke-width="2.4"/>', cx, cy)


def ic_calib(cx, cy):
    cells = [(0, 0), (2, 0), (1, 1), (3, 1), (0, 2), (2, 2), (3, 3), (1, 3)]
    sq = "".join(f'<rect x="{9 + c * 4.5}" y="{9 + r * 4.5}" width="4.5" height="4.5" fill="{INK}" stroke="none"/>' for c, r in cells)
    return g(f'<rect x="4" y="4" width="28" height="28" fill="#fff"/><rect x="8" y="8" width="20" height="20" fill="none"/>{sq}', cx, cy)


def ic_scan(cx, cy):
    return g(f'<rect x="12" y="2" width="12" height="7" fill="{INK}"/><path d="M14 9 L4 30 M22 9 L32 30" fill="none" stroke="{TAPE}" stroke-dasharray="2.5 2.5"/>'
             f'<rect x="8" y="26" width="7" height="5" fill="{THIN}"/><rect x="20" y="25" width="5" height="6" fill="{THICK}"/>', cx, cy)


def ic_stock(cx, cy):
    return g(f'<rect x="3" y="20" width="7" height="12" fill="{THIN}"/><rect x="14" y="26" width="10" height="6" fill="{THICK}"/>'
             f'<rect x="27" y="22" width="6" height="10" fill="{THIN}"/><path d="M4 8 h28 M4 14 h18" fill="none" stroke="{MUTED}"/>', cx, cy)


def ic_select(cx, cy):
    return g(f'<rect x="12" y="11" width="12" height="18" fill="{THIN}"/>'
             f'<path d="M5 9 v-5 h5 M26 4 h5 v5 M31 27 v5 h-5 M10 32 h-5 v-5" fill="none" stroke="{TAPE}" stroke-width="2"/>', cx, cy)


def ic_close(cx, cy):
    return g(f'<rect x="12" y="2" width="12" height="7" fill="{INK}"/><path d="M14 9 L11 24 M22 9 L25 24" fill="none" stroke="{TAPE}" stroke-dasharray="2.5 2.5"/>'
             f'<rect x="13" y="22" width="10" height="10" fill="{THIN}"/>', cx, cy)


def ic_plan(cx, cy):
    return g(f'<circle cx="6" cy="29" r="3" fill="{INK}"/><circle cx="30" cy="7" r="3" fill="#fff"/>'
             f'<path d="M8 27 C 12 8, 22 30, 28 9" fill="none" stroke="{TAPE}" stroke-width="2" stroke-dasharray="3 3"/>', cx, cy)


def ic_exec(cx, cy):
    return g(f'<path d="M18 1 v6" fill="none"/><path d="M9 7 h18 v6 h-4 v10 h-2 M9 7 v6 h4 v10 h2" fill="#e3e8ee"/>'
             f'<rect x="14" y="14" width="8" height="12" fill="{THIN}"/><path d="M4 33 h28" fill="none" stroke="{MUTED}"/>', cx, cy)


def ic_verify(cx, cy):
    return g(f'<rect x="1" y="3" width="9" height="6" fill="{INK}" transform="rotate(25 5 6)"/><rect x="26" y="3" width="9" height="6" fill="{INK}" transform="rotate(-25 30 6)"/>'
             f'<path d="M8 10 L15 24 M28 10 L21 24" fill="none" stroke="{TAPE}" stroke-dasharray="2.5 2.5"/><rect x="13" y="22" width="10" height="10" fill="{THIN}"/>', cx, cy)


def ic_repair(cx, cy):
    return g(f'<rect x="13" y="13" width="10" height="10" fill="{THIN}" transform="rotate(18 18 18)"/>'
             f'<path d="M6 18 a12 12 0 1 1 4 9" fill="none" stroke="{BRONZE}" stroke-width="2"/><path d="M4 23 l6 4 l2 -7" fill="none" stroke="{BRONZE}" stroke-width="2"/>', cx, cy)


def ic_final(cx, cy):
    return g(f'<rect x="7" y="18" width="5" height="14" fill="{THIN}"/><rect x="24" y="18" width="5" height="14" fill="{THIN}"/>'
             f'<rect x="5" y="12" width="26" height="6" fill="{THICK}"/><rect x="13" y="4" width="10" height="8" fill="{THIN}"/>', cx, cy)


# ------------------------------------------------------------------ figure 2-1: one build
def flow(t):
    W, H = 1000, 640
    b = []
    # phase 1 panel
    b.append(f'<rect x="0" y="0" width="{W}" height="214" rx="12" fill="{COOL}"/>')
    b.append(text(22, 32, t["prep"], 15, 700, TAPE, "start"))
    tw, gap, x0, y0 = 162, 34, 26, 50
    prep = [("s_design", ic_design), ("s_check", ic_check), ("s_calib", ic_calib), ("s_scan", ic_scan), ("s_stock", ic_stock)]
    for i, (k, ic) in enumerate(prep):
        x = x0 + i * (tw + gap)
        b.append(tile(x, y0, tw, 140, *t[k], icon=ic, n=i + 1, kind="thick"))
        if i:
            b.append(arrow(f"M{x - gap + 6},{y0 + 70} L{x - 6},{y0 + 70}"))
    # phase 2 panel
    py = 238
    b.append(f'<rect x="0" y="{py}" width="{W}" height="{H - py}" rx="12" fill="{WARM}"/>')
    b.append(text(22, py + 32, t["loop"], 15, 700, BRONZE, "start"))
    # hand-over from the last prep tile into the loop
    lx = x0 + 4 * (tw + gap) + tw / 2
    b.append(arrow(f"M{lx},{y0 + 142} L{lx},{py - 6} Q{lx},{py + 8} {lx - 14},{py + 8} L{x0 + tw / 2 + 14},{py + 8} Q{x0 + tw / 2},{py + 8} {x0 + tw / 2},{py + 22} L{x0 + tw / 2},{py + 44}"))
    ly = py + 50
    loop = [("l_select", ic_select), ("l_close", ic_close), ("l_plan", ic_plan), ("l_exec", ic_exec), ("l_verify", ic_verify)]
    for i, (k, ic) in enumerate(loop):
        x = x0 + i * (tw + gap)
        b.append(tile(x, ly, tw, 140, *t[k], icon=ic, n=i + 1, kind="thin",
                      stroke=TAPE if k == "l_verify" else LINE))
        if i:
            b.append(arrow(f"M{x - gap + 6},{ly + 70} L{x - 6},{ly + 70}"))
    vx = x0 + 4 * (tw + gap)                      # verify tile x
    # placed: back along the lower lane into step 1
    lane = ly + 172
    b.append(arrow(f"M{vx + 40},{ly + 142} L{vx + 40},{lane - 10} Q{vx + 40},{lane} {vx + 30},{lane} L{x0 + 52},{lane} Q{x0 + 42},{lane} {x0 + 42},{lane - 10} L{x0 + 42},{ly + 146}"))
    b.append(f'<rect x="{(x0 + vx) / 2 - 64}" y="{lane - 13}" width="128" height="24" rx="12" fill="{WARM}"/>')
    b.append(text((x0 + vx) / 2, lane + 5, t["ok"], 14, 600, MUTED))
    # off or fallen: repair, then back into step 1
    ry = lane + 26
    b.append(arrow(f"M{vx + 100},{ly + 142} L{vx + 100},{ry + 30} L{x0 + 2 * (tw + gap) + tw + 8},{ry + 30}", bronze=True))
    b.append(text(vx + 92, ly + 200, t["bad"], 14, 600, BRONZE, "end"))
    rx = x0 + 2 * (tw + gap)
    b.append(tile(rx, ry, tw, 64, *t["repair"], stroke=BRONZE, tcol=BRONZE))
    b.append(arrow(f"M{rx - 6},{ry + 30} L{x0 + 22},{ry + 30} Q{x0 + 12},{ry + 30} {x0 + 12},{ry + 20} L{x0 + 12},{ly + 146}", bronze=True))
    # all placed: final check
    fx = x0 + 3 * (tw + gap)
    b.append(arrow(f"M{vx + 140},{ly + 142} L{vx + 140},{ry + 80} L{fx + tw + 8},{ry + 80}"))
    b.append(text(vx + 132, ry + 72, t["done"], 14, 600, MUTED, "end"))
    b.append(tile(fx, ry + 46, tw, 64, *t["final"], stroke=INK))
    return svg(W, H, "".join(b), "build flow")


# ------------------------------------------------------------------ figure 2-4: software layers
def layers(t):
    W = 1000
    bands = [("band_ui", 0, 92, WHITE), ("band_srv", 100, 92, WHITE), ("band_core", 200, 152, COOL),
             ("band_be", 360, 92, WHITE), ("band_ros", 466, 160, WARM)]
    b = []
    for key, y, h, fill in bands:
        b.append(f'<rect x="0" y="{y}" width="{W}" height="{h}" rx="10" fill="{fill if fill != WHITE else "#f7f8fa"}"/>')
        b.append(text(24, y + h / 2 + 5, t[key], 15, 700, BRONZE if key == "band_ros" else MUTED, "start"))
    X = 150
    def box(x, y, w, h, title, sub, stroke=LINE, sw=1.3):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#fff" stroke="{stroke}" stroke-width="{sw}" filter="url(#sh)"/>'
                + text(x + w / 2, y + h / 2 - (3 if sub else -5), title, 16, 700) + (text(x + w / 2, y + h / 2 + 17, sub, 13, 400, MUTED) if sub else ""))
    b.append(box(X + 230, 16, 360, 60, *t["browser"]))
    b.append(arrow(f"M{X + 410},{78} L{X + 410},{114}"))
    b.append(text(X + 420, 101, t["http"], 13, 400, MUTED, "start"))
    b.append(box(X + 230, 116, 360, 60, *t["server"]))
    b.append(arrow(f"M{X + 330},{178} L{X + 160},{224}"))
    b.append(arrow(f"M{X + 470},{178} L{X + 470},{224}"))
    b.append(box(X + 40, 228, 250, 60, *t["checker"]))
    b.append(box(X + 330, 228, 280, 60, *t["executor"], stroke=TAPE, sw=2))
    # shared modules as chips, used by both
    b.append(text(X + 346, 325, t["shared"], 13, 600, MUTED, "end"))
    for i, m in enumerate(t["mods"]):
        cx = X + 412 + i * 118
        b.append(f'<rect x="{cx - 55}" y="{306}" width="110" height="28" rx="14" fill="#fff" stroke="{LINE}"/>' + text(cx, 325, m, 13, 600))
    b.append(arrow(f"M{X + 400},{290} L{X + 400},{302}", dash=True))
    # backends
    b.append(arrow(f"M{X + 420},{342} L{X + 230},{374}"))
    b.append(arrow(f"M{X + 520},{342} L{X + 570},{374}"))
    b.append(box(X + 90, 376, 280, 60, *t["sim"]))
    b.append(box(X + 440, 376, 280, 60, *t["real"]))
    b.append(arrow(f"M{X + 580},{438} L{X + 580},{486}"))
    b.append(box(X + 440, 488, 280, 60, *t["bridge"]))
    b.append(arrow(f"M{X + 580},{550} L{X + 580},{568}"))
    for i, d in enumerate(t["drivers"]):
        x = X + 300 + i * 140
        b.append(f'<rect x="{x}" y="{572}" width="128" height="38" rx="6" fill="#efe4d8" stroke="#d7c3ad"/>' + text(x + 64, 596, d, 14, 600))
    b.append(text(X + 290, 596, t["lab"], 13, 400, BRONZE, "end"))
    return svg(W, 630, "".join(b), "software layers")


# ------------------------------------------------------------------ figure 2-3: camera views (top and side)
def scanviews(t):
    W, H = 1000, 470
    b = [f'<rect x="0" y="0" width="{W}" height="{H}" rx="12" fill="#f7f8fa"/>']
    b.append(text(440, 34, t["top"], 15, 700, MUTED, "start"))
    s = 860  # px per metre
    ox, oy = 40, 60
    sx = lambda y: ox + (y + 0.40) * s
    sy = lambda x: oy + (0.72 - x) * s
    def rect(x0, x1, y0, y1, **kw):
        a = f'<rect x="{sx(y0):.1f}" y="{sy(x1):.1f}" width="{(y1 - y0) * s:.1f}" height="{(x1 - x0) * s:.1f}"'
        return a + "".join(f' {k.replace("_", "-")}="{v}"' for k, v in kw.items()) + "/>"
    # areas
    b.append(rect(0.31, 0.69, -0.35, -0.03, fill="#fff", stroke=LINE, stroke_width=1.3, rx=4))
    b.append(rect(0.40, 0.60, 0.07, 0.31, fill="#fff", stroke=LINE, stroke_width=1.3, rx=4))
    b.append(text(sx(-0.03) - 8, sy(0.31) - 10, t["supply_area"], 13, 600, MUTED, "end"))
    # 2 and 3: closer views, two tints, overlap hatched
    b.append(rect(0.305, 0.695, -0.355, -0.135, fill=TAPE, fill_opacity=0.10, stroke=TAPE, stroke_width=1.6, rx=4))
    b.append(rect(0.305, 0.695, -0.255, -0.025, fill="#2f8f83", fill_opacity=0.10, stroke="#2f8f83", stroke_width=1.6, rx=4))
    b.append(rect(0.305, 0.695, -0.255, -0.135, fill="url(#hatch)"))
    # blocks
    import random
    rnd = random.Random(5)
    for k in range(12):
        x, y = 0.36 + (k % 4) * 0.095, -0.31 + (k // 4) * 0.10
        ang = rnd.uniform(0, 180)
        w, h = (21, 9) if k % 3 else (21, 17)
        col = THIN if k % 3 else THICK
        b.append(f'<rect x="{sx(y) - w / 2:.1f}" y="{sy(x) - h / 2:.1f}" width="{w}" height="{h}" fill="{col}" stroke="{INK}" stroke-width="1" '
                 f'transform="rotate({ang:.0f} {sx(y):.1f} {sy(x):.1f})"/>')
    # 1: overview, the whole supply area
    b.append(rect(0.285, 0.715, -0.375, -0.005, fill="none", stroke=INK, stroke_width=2.2, rx=6))
    # 4: build area look
    b.append(rect(0.375, 0.625, 0.045, 0.335, fill="#5e6269", fill_opacity=0.06, stroke="#5e6269", stroke_width=1.6, stroke_dasharray="6 4", rx=4))
    # 5: close-up over one block
    cxb, cyb = 0.455, -0.215
    b.append(rect(cxb - 0.035, cxb + 0.035, cyb - 0.035, cyb + 0.035, fill="none", stroke=BRONZE, stroke_width=2.2, rx=3))
    # labels as tags
    def tag(x, y, n, label, col):
        w = 32 + sum(14 if ord(c) > 255 else 7.6 for c in label)
        return (f'<rect x="{x}" y="{y}" width="{w}" height="24" rx="12" fill="{col}"/>'
                + text(x + 12, y + 17, n, 13, 700, WHITE, "start") + text(x + 26, y + 17, label, 13, 600, WHITE, "start"))
    b.append(tag(sx(-0.375), sy(0.715) - 32, "①", t["v1"], INK))
    b.append(tag(sx(-0.355) + 6, sy(0.695) + 8, "②", t["v23"], TAPE))
    b.append(tag(sx(-0.025) - 72, sy(0.695) + 8, "③", t["v23"], "#2f8f83"))
    b.append(tag(sx(0.045), sy(0.625) - 32, "④", t["v4"], "#5e6269"))
    b.append(tag(sx(cyb - 0.035) - 2, sy(cxb - 0.035) + 6, "⑤", t["v5"], BRONZE))
    # robot base
    b.append(f'<path d="M{sx(-0.06):.1f},{H - 22} A{0.06 * s:.1f},{0.06 * s:.1f} 0 0 1 {sx(0.06):.1f},{H - 22}" fill="#fff" stroke="{INK}" stroke-width="1.3"/>')
    b.append(text(sx(0), H - 30, t["robot"], 12, 400, MUTED))
    # side view: camera heights above the table, to scale, with a ruler
    X0 = 690
    b.append(f'<line x1="{X0 - 10}" y1="20" x2="{X0 - 10}" y2="{H - 20}" stroke="{LINE}"/>')
    b.append(text(X0 + 10, 34, t["side"], 15, 700, MUTED, "start"))
    base, k = H - 58, 690            # px per metre
    rx = X0 + 26
    b.append(f'<line x1="{rx}" y1="{base}" x2="{rx}" y2="{base - 0.5 * k}" stroke="{MUTED}" stroke-width="1"/>')
    for cm in range(0, 51, 10):
        y = base - cm / 100 * k
        b.append(f'<line x1="{rx - 5}" y1="{y:.1f}" x2="{rx}" y2="{y:.1f}" stroke="{MUTED}"/>' + text(rx - 9, y + 4, f"{cm}", 11, 400, MUTED, "end"))
    b.append(text(rx - 9, base - 0.5 * k - 14, "cm", 11, 400, MUTED, "end"))
    b.append(f'<line x1="{rx}" y1="{base}" x2="{W - 24}" y2="{base}" stroke="{INK}" stroke-width="1.5"/>')
    b.append(text(W - 26, base + 20, t["table"], 13, 400, MUTED, "end"))
    # a standing block (50 mm) and the finished Temple (155 mm), to scale
    b.append(f'<rect x="{X0 + 210}" y="{base - 0.05 * k:.1f}" width="{0.01 * k:.1f}" height="{0.05 * k:.1f}" fill="{THIN}" stroke="{INK}"/>')
    tx = X0 + 248
    for (dx, z0, w, h, col) in [(0, 0, 0.01, 0.05, THIN), (0.04, 0, 0.01, 0.05, THIN), (-0.005, 0.05, 0.055, 0.02, THICK),
                                (0.012, 0.07, 0.01, 0.05, THIN), (0.03, 0.07, 0.01, 0.05, THIN), (0.005, 0.12, 0.045, 0.01, THIN), (0.0075, 0.13, 0.04, 0.025, THICK)]:
        b.append(f'<rect x="{tx + dx * k:.1f}" y="{base - (z0 + h) * k:.1f}" width="{w * k:.1f}" height="{h * k:.1f}" fill="{col}" stroke="{INK}" stroke-width="1"/>')
    b.append(text(tx + 0.025 * k, base - 0.155 * k - 8, t["temple_h"], 11, 400, MUTED))
    cams = [(0.44, t["h1"], INK, X0 + 80), (0.345, t["h23"], TAPE, X0 + 150), (0.33, t["h5"], BRONZE, X0 + 215)]
    for (hgt, label, col, cx) in cams:
        yy = base - hgt * k
        # the gripper hangs about 11.6 cm below the camera lens (fingertips at 146 mm, camera 30 mm from the flange)
        gy = yy + 0.116 * k
        b.append(f'<rect x="{cx - 26}" y="{yy - 10:.1f}" width="14" height="{0.116 * k - 14:.1f}" rx="2" fill="#e3e8ee" stroke="{MUTED}"/>')
        b.append(f'<path d="M{cx - 25},{gy - 14:.1f} v14 M{cx - 13},{gy - 14:.1f} v14" stroke="{MUTED}" stroke-width="2.5"/>')
        b.append(f'<rect x="{cx - 12}" y="{yy - 8:.1f}" width="24" height="10" fill="{col}"/>')
        b.append(f'<path d="M{cx - 6},{yy + 2:.1f} L{cx - 32},{base} M{cx + 6},{yy + 2:.1f} L{cx + 32},{base}" stroke="{col}" stroke-opacity="0.4" stroke-dasharray="3 3" fill="none"/>')
    b.append(text(W - 26, base - 0.44 * k - 6, t["h1"], 13, 600, INK, "end"))
    b.append(text(W - 26, base - 0.345 * k - 16, t["h23"], 13, 600, TAPE, "end"))
    b.append(text(W - 26, base - 0.33 * k + 24, t["h5"], 13, 600, BRONZE, "end"))
    b.append(text(X0 + 10, H - 14, t["tipnote"], 12, 400, MUTED, "start"))
    return svg(W, H, "".join(b), "camera views")


# ------------------------------------------------------------------ figure 2-5: planning world
def world(t):
    W, H = 1000, 330
    b = [f'<rect x="0" y="0" width="{W}" height="{H}" rx="12" fill="#f7f8fa"/>']
    hx, hy, hw, hh = 350, 40, 300, 250
    b.append(f'<rect x="{hx}" y="{hy}" width="{hw}" height="{hh}" rx="12" fill="{COOL}" stroke="{TAPE}" stroke-width="1.8"/>')
    b.append(text(hx + hw / 2, hy + 36, t["w_title"], 19, 700, TAPE))
    b.append(text(hx + hw / 2, hy + 58, t["w_sub"], 13, 400, MUTED))
    for i, line in enumerate(t["w_items"]):
        y = hy + 96 + i * 36
        b.append(f'<rect x="{hx + 20}" y="{y - 20}" width="{hw - 40}" height="28" rx="6" fill="#fff" stroke="#d6dde6"/>' + text(hx + 34, y - 1, line, 14, 400, INK, "start"))
    b.append(text(150, 32, t["w_write"], 13, 700, MUTED))
    b.append(text(850, 32, t["w_read"], 13, 700, MUTED))
    for i, (w, sub) in enumerate(zip(t["w_writers"], t["w_writers_sub"])):
        y = 52 + i * 88
        b.append(f'<rect x="40" y="{y}" width="220" height="64" rx="9" fill="#fff" stroke="{LINE}" filter="url(#sh)"/>' + text(150, y + 29, w, 16, 700) + text(150, y + 49, sub, 13, 400, MUTED))
        b.append(arrow(f"M262,{y + 32} C 310,{y + 32} 320,{hy + hh / 2} {hx - 8},{hy + hh / 2 + (i - 1) * 18}"))
    for i, r in enumerate(t["w_readers"]):
        y = 50 + i * 66
        b.append(f'<rect x="740" y="{y}" width="220" height="48" rx="9" fill="#fff" stroke="{LINE}" filter="url(#sh)"/>' + text(850, y + 30, r, 16, 700))
        b.append(arrow(f"M{hx + hw + 8},{hy + hh / 2 + (i - 1.5) * 16} C 700,{hy + hh / 2} 700,{y + 24} 734,{y + 24}"))
    return svg(W, H, "".join(b), "planning world")


if __name__ == "__main__":
    lang, which = sys.argv[1], sys.argv[2]
    sys.stdout.write({"flow": flow, "layers": layers, "scan": scanviews, "world": world}[which](T[lang]))
