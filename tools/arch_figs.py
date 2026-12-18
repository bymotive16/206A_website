"""Architecture diagrams for the System Architecture page, drawn as inline SVG.

Two figures, in Chinese (draft) or English:
  flow    what happens during one build: the steps before the arm moves, then the loop per block
  layers  which program talks to which, from the browser down to the lab's ROS 2 drivers
"""
import sys

INK, MUTED, RULE, TAPE, BRONZE, PLATE = "#1b1d21", "#5a606b", "#c9d0d8", "#2a5ea6", "#8a5b3b", "#f4f6f8"
FONT = "'Schibsted Grotesk','Microsoft YaHei','PingFang SC','Noto Sans SC','Noto Sans CJK SC',sans-serif"

T = {
    "zh": {
        "before": "动手之前：每次搭建做一次",
        "loop": "每一块积木重复一次",
        "design": ("设计结构", "网页 3D 编辑器"),
        "check": ("可行性检查", "规则 · 搭建顺序 · 物理"),
        "calib": ("相机标定", "手眼 · 桌面 · 指尖长度"),
        "scan": ("扫描积木区", "总览 + 两张近景"),
        "order": ("按实际库存排顺序", "缺什么提前告诉人"),
        "route": ("选路线", "5 种取块方式"),
        "pick": ("选一块并特写确认", "两个视角要一致"),
        "plan": ("规划整个取放循环", "IK · 碰撞 · RRT-Connect"),
        "exec": ("执行", "接触到支撑面再松手"),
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
        "noros": "这一层以上完全不依赖 ROS",
    },
}


def box(x, y, w, h, title, sub=None, fill="#fff", stroke=INK, sw=1.5, tcol=INK, rx=3):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    cy = y + h / 2 + (-6 if sub else 6)
    s += f'<text x="{x + w / 2}" y="{cy}" text-anchor="middle" font-size="17" font-weight="600" fill="{tcol}">{title}</text>'
    if sub:
        s += f'<text x="{x + w / 2}" y="{cy + 22}" text-anchor="middle" font-size="14" fill="{MUTED}">{sub}</text>'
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
    # band 1: before the arm moves for blocks
    b.append(f'<rect x="0" y="0" width="{W}" height="150" fill="{PLATE}" rx="4"/>')
    b.append(f'<text x="20" y="32" font-size="15" font-weight="600" fill="{TAPE}">{t["before"]}</text>')
    xs = [20, 218, 416, 614, 812]
    keys = ["design", "check", "calib", "scan", "order"]
    for i, (x, k) in enumerate(zip(xs, keys)):
        dash = k == "calib"
        b.append(box(x, 52, 168, 72, *t[k], stroke=MUTED if dash else INK))
        if k == "calib":
            b.append(f'<text x="{x + 160}" y="70" text-anchor="end" font-size="12" fill="{MUTED}">{t["once"]}</text>')
        if i:
            b.append(arrow(xs[i - 1] + 168, 88, x - 4, 88))
    # into the loop
    b.append(path(f"M{812 + 84},124 L{812 + 84},176 L{100},176 L{100},212"))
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


if __name__ == "__main__":
    lang, which = sys.argv[1], sys.argv[2]
    sys.stdout.write({"flow": flow, "layers": layers}[which](T[lang]))
