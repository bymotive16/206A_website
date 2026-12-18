"""Architecture diagrams for the System Architecture page, drawn as inline SVG.

Two figures, in Chinese (draft) or English:
  flow    what happens during one build: the steps before the arm moves, then the loop per block
  layers  which program talks to which, from the browser down to the lab's ROS 2 drivers
"""
import sys

INK, MUTED, RULE, TAPE, BRONZE, PLATE = "#1b1d21", "#5a606b", "#c9d0d8", "#2a5ea6", "#8a5b3b", "#f4f6f8"
FONT = "'Inter','Helvetica Neue',Arial,'Microsoft YaHei','PingFang SC','Noto Sans SC','Noto Sans CJK SC',sans-serif"

T = {
    "en": {
        "before": "Preparation: once per structure", "setup": ("Setup", "once per table and hardware"), "loop": "Repeated for every block",
        "design": ("Design", "3D editor in the browser"), "check": ("Check design", "rules · order · physics"),
        "calib": ("Calibrate", "camera, table, fingers"), "scan": ("Scan supply", "overview + close views"),
        "order": ("Check stock", "asks for missing blocks"), "once": "one-time",
        "route": ("Choose a block", "5 pick routes"), "pick": ("Close-up", "confirm the pose"),
        "plan": ("Plan the cycle", "IK · collision · RRT"), "exec": ("Execute", "slow, close release"),
        "verify": ("Check placement", "depth + rendering"),
        "ok": "placed", "bad": "off or fallen", "repair": ("Repair", "re-place, stand up, swap"),
        "next": "Next block", "done": "all placed", "final": ("Final check", "whole structure"),
    },
    "zh": {
        "before": "准备阶段：每个结构做一次",
        "setup": ("标定", "同一桌面和设备只做一次"),
        "loop": "每一块积木重复一次",
        "design": ("设计结构", "网页 3D 编辑器"),
        "check": ("可行性检查", "规则 · 搭建顺序 · 物理"),
        "calib": ("相机标定", "手眼 · 桌面 · 指尖长度"),
        "scan": ("扫描积木区", "总览 + 近景"),
        "order": ("核对库存", "缺少时提示补充"),
        "route": ("选积木和取法", "5 种取法"),
        "pick": ("抓取前特写", "确认这块的位姿"),
        "plan": ("规划整个循环", "IK · 碰撞 · RRT-Connect"),
        "exec": ("执行", "减速贴近后松开"),
        "verify": ("放置检查", "深度 + 渲染比对"),
        "ok": "在位",
        "bad": "偏了 / 倒了",
        "repair": ("修复", "重放 · 扶正 · 换备用块 · 问人"),
        "next": "下一块",
        "done": "全部放完",
        "final": ("最终检查", "整个结构对比设计高度图"),
        "once": "一次性",
        "browser": ("浏览器", "设计 · 仿真 · 真机 三个标签页"),
        "server": ("Web 服务器", "FastAPI，一次只跑一个后台任务"),
        "checker": ("结构检查", "规则 → 顺序 → 物理"),
        "executor": ("执行器", "仿真和真机用同一份代码"),
        "shared": "共用模块",
        "world": ("规划世界", "机器人对场景的“认知”"),
        "kin": ("UR 运动学", "闭式 IK"),
        "perc": ("感知", "高度图"),
        "cal": ("标定", "手眼 · 深度"),
        "sim": ("仿真后端", "MuJoCo 物理 + 渲染 RGB-D"),
        "ros": ("真机后端", "本地 TCP 连接"),
        "bridge": ("ROS 2 桥接进程", "rclpy，只做收发"),
        "lab": "实验室已有的驱动",
        "drivers": ["UR 驱动：关节状态、轨迹控制器", "夹爪：开 / 合", "RealSense：彩色 + 深度", "腕部力传感器"],
        "ours": "我们写的",
        "theirs": "实验室 / 现成库",
        "http": "HTTP / JSON，相机画面 MJPEG",
        "noros": "这条线以上的程序不需要 ROS",
        "supply_area": "积木区", "build_area": "搭建区", "robot": "机械臂",
        "v_over": "总览", "v_close": "近景", "v_build": "搭建区", "v_pick": "特写",
        "w_title": "规划世界",
        "w_items": ["机械臂、夹爪、相机支架", "测量得到的桌面", "每块积木的估计位姿", "认不出的占用空间"],
        "w_write": "更新它的模块", "w_read": "使用它的模块",
        "w_writers": ["感知（扫描、特写）", "放置检查", "执行（拿起 / 放下）"],
        "w_readers": ["逆运动学", "碰撞检测", "路径规划", "搭建顺序检查"],
    },
}


def box(x, y, w, h, title, sub=None, fill="#fff", stroke=INK, sw=1.5, tcol=INK, rx=3):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    cy = y + h / 2 + (-6 if sub else 6)
    s += f'<text x="{x + w / 2}" y="{cy}" text-anchor="middle" font-size="17" font-weight="600" fill="{tcol}">{title}</text>'
    if sub:
        s += f'<text x="{x + w / 2}" y="{cy + 22}" text-anchor="middle" font-size="13" fill="{MUTED}">{sub}</text>'
    return s


def arrow(x1, y1, x2, y2, col=INK, dash=False, label=None, lx=None, ly=None, anchor="middle"):
    d = ' stroke-dasharray="5 4"' if dash else ""
    s = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="1.6" marker-end="url(#ah)"{d}/>'
    if label:
        s += f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" font-size="14" fill="{col}">{label}</text>'
    return s


def path(dpath, col=INK, label=None, lx=None, ly=None, anchor="middle"):
    s = f'<path d="{dpath}" fill="none" stroke="{col}" stroke-width="1.6" marker-end="url(#ah)"/>'
    if label:
        s += f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" font-size="14" fill="{col}">{label}</text>'
    return s


def svg(w, h, body, title):
    return (f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{title}" '
            f'font-family="{FONT}">'
            '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>{body}</svg>')


def flow(t):
    W = 1000
    b = []
    # band 0: calibration, once per table and hardware; band 1: preparation, once per structure
    SW = 210
    b.append(f'<rect x="0" y="0" width="{SW}" height="150" fill="#fff" stroke="{RULE}" stroke-dasharray="5 4" rx="4"/>')
    b.append(f'<text x="16" y="28" font-size="15" font-weight="600" fill="{MUTED}">{t["setup"][0]}</text>')
    b.append(f'<text x="16" y="47" font-size="13" fill="{MUTED}">{t["setup"][1]}</text>')
    b.append(box(21, 62, 168, 72, *t["calib"], stroke=MUTED))
    b.append(f'<rect x="{SW + 16}" y="0" width="{W - SW - 16}" height="150" fill="{PLATE}" rx="4"/>')
    b.append(f'<text x="{SW + 32}" y="28" font-size="15" font-weight="600" fill="{TAPE}">{t["before"]}</text>')
    xs = [240, 434, 628, 822]
    keys = ["design", "check", "scan", "order"]
    for i, (x, k) in enumerate(zip(xs, keys)):
        b.append(box(x, 62, 164, 72, *t[k]))
        if i:
            b.append(arrow(xs[i - 1] + 164, 98, x - 4, 98))
    b.append(arrow(189, 98, 236, 98, col=MUTED, dash=True))
    # into the loop
    b.append(path(f"M{822 + 82},134 L{822 + 82},176 L{100},176 L{100},212"))
    # band 2: per block loop
    y0 = 196
    ly = y0 + 48
    H2 = 340
    b.append(f'<rect x="0" y="{y0}" width="{W}" height="{H2}" fill="#fff" stroke="{RULE}" rx="4"/>')
    b.append(f'<text x="{W - 20}" y="{y0 + 30}" text-anchor="end" font-size="15" font-weight="600" fill="{BRONZE}">{t["loop"]}</text>')
    lx = [20, 218, 416, 614, 812]
    lk = ["route", "pick", "plan", "exec", "verify"]
    for i, (x, k) in enumerate(zip(lx, lk)):
        b.append(box(x, ly, 168, 72, *t[k], stroke=TAPE if k == "verify" else INK, sw=2 if k == "verify" else 1.5))
        if i:
            b.append(arrow(lx[i - 1] + 168, ly + 36, x - 4, ly + 36))
    # placed: down to "next block"
    b.append(path(f"M940,{ly + 72} L940,{ly + 126}", label=t["ok"], lx=948, ly=ly + 104, anchor="start"))
    b.append(box(880, ly + 130, 100, 48, t["next"], fill=PLATE))
    # off or fallen: down and left into repair, then back to "route"
    b.append(path(f"M850,{ly + 72} L850,{ly + 156} L{612},{ly + 156}", col=BRONZE, label=t["bad"], lx=842, ly=ly + 104, anchor="end"))
    b.append(box(372, ly + 124, 236, 64, *t["repair"], stroke=BRONZE, tcol=BRONZE))
    b.append(path(f"M372,{ly + 156} L104,{ly + 156} L104,{ly + 76}", col=BRONZE))
    # next block: around the right edge back to the start of the loop
    b.append(path(f"M980,{ly + 154} L990,{ly + 154} L990,{y0 + 14} L60,{y0 + 14} L60,{ly - 4}", col=MUTED))
    # all placed: final check
    b.append(path(f"M930,{ly + 178} L930,{ly + 222}", label=t["done"], lx=922, ly=ly + 206, anchor="end"))
    b.append(box(812, ly + 226, 168, 60, *t["final"], fill=PLATE))
    return svg(W, y0 + H2 + 4, "".join(b), "flow")


def layers(t):
    W = 1000
    b = []
    b.append(box(300, 10, 400, 64, *t["browser"]))
    b.append(arrow(500, 74, 500, 116, label=t["http"], lx=512, ly=100, anchor="start"))
    b.append(box(300, 120, 400, 64, *t["server"]))
    b.append(arrow(420, 184, 190, 228))
    b.append(arrow(530, 184, 530, 228))
    b.append(box(40, 232, 300, 64, *t["checker"]))
    b.append(box(380, 232, 300, 64, *t["executor"], stroke=TAPE, sw=2))
    # shared modules: a column on the right, used by the executor (and the checker)
    b.append(f'<rect x="724" y="196" width="256" height="262" rx="4" fill="none" stroke="{RULE}" stroke-dasharray="4 4"/>')
    b.append(f'<text x="738" y="218" font-size="14" fill="{MUTED}">{t["shared"]}</text>')
    for i, k in enumerate(["world", "kin", "perc", "cal"]):
        b.append(box(740, 228 + i * 56, 224, 48, t[k][0] + "  " + f'<tspan font-size="13" font-weight="400" fill="{MUTED}">{t[k][1]}</tspan>'))
    b.append(arrow(680, 264, 720, 264, dash=True))
    # backends
    b.append(arrow(470, 296, 250, 470))
    b.append(arrow(590, 296, 650, 470))
    b.append(box(90, 474, 320, 64, *t["sim"]))
    b.append(box(500, 474, 320, 64, *t["ros"]))
    # ROS boundary
    b.append(f'<line x1="20" y1="566" x2="{W - 20}" y2="566" stroke="{BRONZE}" stroke-width="1.5" stroke-dasharray="7 5"/>')
    b.append(f'<text x="34" y="558" font-size="14" fill="{BRONZE}">{t["noros"]}</text>')
    b.append(arrow(660, 538, 660, 590))
    b.append(box(500, 594, 320, 64, *t["bridge"]))
    b.append(arrow(660, 658, 660, 700))
    b.append(f'<rect x="440" y="704" width="540" height="150" rx="4" fill="{PLATE}" stroke="{MUTED}"/>')
    b.append(f'<text x="460" y="732" font-size="15" font-weight="600" fill="{INK}">{t["lab"]}</text>')
    for i, line in enumerate(t["drivers"]):
        b.append(f'<text x="460" y="{762 + i * 24}" font-size="15" fill="{INK}">{line}</text>')
    b.append(f'<rect x="20" y="760" width="22" height="16" fill="#fff" stroke="{INK}"/>'
             f'<text x="50" y="773" font-size="14" fill="{INK}">{t["ours"]}</text>'
             f'<rect x="20" y="788" width="22" height="16" fill="{PLATE}" stroke="{MUTED}"/>'
             f'<text x="50" y="801" font-size="14" fill="{INK}">{t["theirs"]}</text>')
    return svg(W, 870, "".join(b), "layers")


def scanviews(t):
    """Top view of the table: where the wrist camera looks during a build (positions from config/code)."""
    W, H = 900, 520
    sx = lambda y: 450 + y * 1000           # world y -> screen x
    sy = lambda x: 1000 * (0.74 - x) + 20    # world x -> screen y (robot below)
    b = []
    def rect(x0, x1, y0, y1, **kw):
        a = f'<rect x="{sx(y0):.0f}" y="{sy(x1):.0f}" width="{(y1 - y0) * 1000:.0f}" height="{(x1 - x0) * 1000:.0f}"'
        return a + "".join(f' {k.replace("_", "-")}="{v}"' for k, v in kw.items()) + "/>"
    b.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="{PLATE}" rx="4"/>')
    # supply (x 0.31..0.69, y -0.35..-0.03) and build (x 0.40..0.60, y 0.07..0.31)
    b.append(rect(0.31, 0.69, -0.35, -0.03, fill="#fff", stroke=MUTED, stroke_width=1.5))
    b.append(rect(0.40, 0.60, 0.07, 0.31, fill="#fff", stroke=TAPE, stroke_width=1.5))
    b.append(f'<text x="{sx(-0.19)}" y="{sy(0.69) - 10}" text-anchor="middle" font-size="21" fill="{MUTED}">{t["supply_area"]}</text>')
    b.append(f'<text x="{sx(0.19)}" y="{sy(0.60) - 10}" text-anchor="middle" font-size="21" fill="{TAPE}">{t["build_area"]}</text>')
    import random
    rnd = random.Random(3)
    for k in range(14):
        cx, cy = 0.35 + (k % 4) * 0.095 + rnd.uniform(-0.01, 0.01), -0.31 + (k // 4) * 0.085 + rnd.uniform(-0.01, 0.01)
        if cy > -0.06: continue
        ang = rnd.uniform(0, 180)
        w, h = (25, 10) if k % 3 else (25, 20)
        col = "#b7865f" if k % 3 else "#9a9ea5"
        b.append(f'<rect x="{sx(cy) - w / 2:.0f}" y="{sy(cx) - h / 2:.0f}" width="{w}" height="{h}" fill="{col}" stroke="{INK}" '
                 f'stroke-width="1" transform="rotate({ang:.0f} {sx(cy):.0f} {sy(cx):.0f})"/>')
    # camera footprints
    def foot(x0, x1, y0, y1, col, dash, label, lx, ly):
        return (rect(x0, x1, y0, y1, fill="none", stroke=col, stroke_width=2, stroke_dasharray=dash) +
                f'<text x="{lx}" y="{ly}" font-size="21" font-weight="600" fill="{col}">{label}</text>')
    b.append(foot(0.28, 0.72, -0.38, 0.00, INK, "2 0", "① " + t["v_over"], sx(-0.38) + 8, sy(0.28) - 10))
    b.append(foot(0.30, 0.70, -0.36, -0.15, TAPE, "6 4", "② " + t["v_close"], sx(-0.36) + 8, sy(0.70) + 22))
    b.append(foot(0.30, 0.70, -0.23, -0.02, TAPE, "6 4", "③", sx(-0.06) - 10, sy(0.70) + 22))
    b.append(foot(0.37, 0.63, 0.04, 0.34, "#5e6269", "6 4", "④ " + t["v_build"], sx(0.04) + 6, sy(0.37) - 8))
    # close-up before a pick
    b.append(foot(0.46, 0.54, -0.31, -0.23, BRONZE, "2 0", "", 0, 0))
    b.append(f'<text x="{sx(-0.23) + 6:.0f}" y="{sy(0.50) + 5:.0f}" font-size="21" font-weight="600" fill="{BRONZE}">⑤ {t["v_pick"]}</text>')
    # robot
    b.append(f'<circle cx="{sx(0)}" cy="{H - 4}" r="52" fill="#fff" stroke="{INK}" stroke-width="1.5"/>')
    b.append(f'<text x="{sx(0)}" y="{H - 14}" text-anchor="middle" font-size="20" fill="{INK}">{t["robot"]}</text>')
    return svg(W, H, "".join(b), "camera views")


def world(t):
    W, H = 900, 300
    b = []
    b.append(f'<rect x="320" y="40" width="260" height="220" rx="3" fill="{PLATE}" stroke="{TAPE}" stroke-width="2"/>')
    b.append(f'<text x="450" y="76" text-anchor="middle" font-size="18" font-weight="600" fill="{TAPE}">{t["w_title"]}</text>')
    for i, line in enumerate(t["w_items"]):
        b.append(f'<text x="344" y="{118 + i * 32}" font-size="15" fill="{INK}">· {line}</text>')
    b.append(f'<text x="160" y="32" text-anchor="middle" font-size="14" fill="{MUTED}">{t["w_write"]}</text>')
    b.append(f'<text x="740" y="32" text-anchor="middle" font-size="14" fill="{MUTED}">{t["w_read"]}</text>')
    for i, w in enumerate(t["w_writers"]):
        y = 60 + i * 80
        b.append(box(40, y, 240, 56, w))
        b.append(arrow(280, y + 28, 316, 150 + (i - 1) * 30))
    for i, r in enumerate(t["w_readers"]):
        y = 44 + i * 62
        b.append(box(620, y, 240, 48, r))
        b.append(arrow(584, 150 + (i - 1.5) * 26, 616, y + 24))
    return svg(W, H, "".join(b), "planning world")


if __name__ == "__main__":
    lang, which = sys.argv[1], sys.argv[2]
    sys.stdout.write({"flow": flow, "layers": layers, "scan": scanviews, "world": world}[which](T[lang]))
