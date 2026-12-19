// Builds the static site: src/<path>.html -> <path>.html
// Each source file starts with a JSON header in an HTML comment:
//   <!--{"title": "...", "section": "implementation", "page": "perception", "lede": "...", "toc": [...]}-->
// Math: \( ... \) inline and \[ ... \] display, rendered to static HTML with KaTeX at build time.
// Tags: a flat list of strings, or groups [[label, [tools...]], ...] shown in pipeline order.
function tagsHtml(tags, zh) {
  if (!tags) return "";
  const aria = zh ? "本页涉及的工具" : "Tools used on this page";
  if (!Array.isArray(tags[0])) return `<ul class="tags flat" aria-label="${aria}">${tags.map(t => `<li>${t}</li>`).join("")}</ul>`;
  return `<dl class="tags grouped" aria-label="${aria}">` + tags.map(([g, items, opt], k) =>
    `<div class="tg tg${k}${opt === "row" ? " tg-row" : ""}"><dt>${g}</dt><dd>${items.map(t => `<span>${t}</span>`).join("")}</dd></div>`).join("") + `</dl>`;
}

const fs = require("fs");
const path = require("path");
const katex = require(process.env.KATEX || "katex");

const ROOT = path.resolve(__dirname, "..");
const SRC = path.join(ROOT, "src");

const SITE = "Domino Builder";
const SECTIONS = [
  { id: "intro", name: "Introduction", pages: [{ id: "index", name: "Introduction", href: "index.html" }] },
  { id: "demos", name: "Demos", pages: [{ id: "demos", name: "Demonstrations", href: "guide/demos.html" }] },
  { id: "design", name: "Design", pages: [
    { id: "architecture", name: "System Architecture", href: "design/architecture.html" },
    { id: "hardware", name: "Hardware", href: "design/hardware.html" },
    { id: "decisions", name: "Design Decisions", href: "design/decisions.html" } ] },
  { id: "implementation", name: "Implementation", pages: [
    { id: "calibration", name: "Calibration", href: "implementation/calibration.html" },
    { id: "perception", name: "Perception", href: "implementation/perception.html" },
    { id: "planning", name: "Planning", href: "implementation/planning.html" },
    { id: "simulation", name: "Simulation", href: "implementation/simulation.html" },
    { id: "execution", name: "Execution & Recovery", href: "implementation/execution.html" } ] },
  { id: "results", name: "Results & Discussion", pages: [
    { id: "results", name: "Results", href: "results/results.html" },
    { id: "challenges", name: "Challenges", href: "results/challenges.html" },
    { id: "future-work", name: "Future Work", href: "results/future-work.html" } ] },
  { id: "guide", name: "User Guide", pages: [{ id: "user-guide", name: "User Guide", href: "guide/user-guide.html" }] },
  { id: "team", name: "Team", pages: [{ id: "team", name: "Team", href: "team.html" }] },
];
// cache busting: browsers keep site.css for a while; a content hash in the URL forces a fresh copy
const crypto = require("crypto");
const ver = f => crypto.createHash("md5").update(fs.readFileSync(path.join(ROOT, f))).digest("hex").slice(0, 8);
const ORDER = SECTIONS.flatMap(s => s.pages.map(p => ({ ...p, section: s })));
// Chinese draft: same pages under zh/, labels below
const ZH = { "Introduction": "项目介绍", "Demos": "演示", "User Guide": "使用指南", "Demonstrations": "演示",
  "Design": "系统设计", "System Architecture": "系统架构", "Hardware": "硬件", "Design Decisions": "设计取舍",
  "Implementation": "实现", "Calibration": "标定", "Perception": "感知", "Planning": "规划", "Simulation": "仿真",
  "Execution & Recovery": "执行与恢复", "Results & Discussion": "结果与讨论", "Results": "结果", "Challenges": "困难与解决",
  "Future Work": "未来工作", "Team": "团队" };

// one line per page for the previous / next cards
const BLURB = {
  "index": ["Project overview and the built structures", "项目概览与搭建成果"],
  "user-guide": ["Setting up the cell and running a build", "布置工作单元并运行一次搭建"],
  "demos": ["Videos of designs built by the robot", "机器人搭建设计的视频"],
  "architecture": ["Modules, data flow and the build timeline", "模块、数据流与搭建流程"],
  "hardware": ["Arm, gripper, camera, blocks and markers", "机械臂、夹爪、相机、积木与标记"],
  "decisions": ["The trade-offs behind each design choice", "每项设计选择背后的取舍"],
  "calibration": ["Camera, fingertips, table and work areas", "相机、指尖、桌面与工作区域"],
  "perception": ["Finding every block in one RGB-D frame", "从一帧 RGB-D 图像中找出每块积木"],
  "planning": ["Build order, inverse kinematics and paths", "搭建顺序、逆运动学与路径"],
  "simulation": ["The digital twin, rehearsals and batch tests", "数字孪生、预演与批量测试"],
  "execution": ["Placing, checking and repairing", "放置、检查与修复"],
  "results": ["What the system achieved, in numbers", "系统实际达到的效果"],
  "challenges": ["Problems met and how they were solved", "遇到的问题与解决方法"],
  "future-work": ["What we would do next", "下一步的工作"],
  "team": ["Who built what", "成员与分工"],
};
// a small block character for the cards: an upright block with eyes, wobbling on its base, beside a flat block
const critter = side => `<svg class="critter ${side}" viewBox="0 0 64 56" aria-hidden="true">
<rect class="cr-flat" x="${side === "next" ? 4 : 36}" y="42" width="24" height="10" rx="2.5"/>
<g class="cr-body"><g class="cr-hop"><rect x="${side === "next" ? 34 : 6}" y="6" width="22" height="46" rx="4"/>
<g class="cr-eyes"><circle cx="${side === "next" ? 41 : 13}" cy="20" r="2.4"/><circle cx="${side === "next" ? 49 : 21}" cy="20" r="2.4"/></g>
<path class="cr-mouth" d="M${side === "next" ? 42 : 14} 27 q3 2.6 6 0" fill="none"/></g></g>
<path class="cr-shadow" d="M${side === "next" ? 33 : 5} 53.5 h24" /></svg>`;

const mark = `<svg viewBox="0 0 26 18" aria-hidden="true"><rect x="0.75" y="0.75" width="7" height="16.5" fill="#9a9ea5" stroke="#1b1d21" stroke-width="1.5"/><rect x="9.5" y="6" width="15.75" height="5.5" fill="#b7865f" stroke="#1b1d21" stroke-width="1.5"/></svg>`;


// wide footer on every page
const GH = `<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>`;
const TEAM = ["Xin Wen", "Peihao Li", "Zichao Liang", "Shane Guo", "Hao Jiang"];
function dominoRow() {
  // a row of blocks toppling to the right; the first one still stands and looks on
  const blocks = [0, 0, 4, 12, 24, 40, 58, 72];
  let x = 18, out = "";
  blocks.forEach((a, i) => {
    out += `<rect x="${x}" y="22" width="13" height="58" rx="2.5" transform="rotate(${a} ${x + 13} 80)" class="${i === 0 ? "lead" : ""}"/>`;
    x += 30;
  });
  return `<svg class="foot-dom" viewBox="0 0 270 96" aria-hidden="true">${out}<circle cx="23" cy="40" r="1.8" class="eye"/><circle cx="28.5" cy="40" r="1.8" class="eye"/><path d="M22.5 46 q2.8 2.6 6 0" class="mouth"/><line x1="4" y1="80.75" x2="266" y2="80.75"/></svg>`;
}
function footer(zh, href) {
  const T = zh
    ? { tag: "一台 UR7e 机械臂，自主搭建用户在浏览器中设计的三维积木结构。", src: "GitHub 源代码", course: "课程", hw: "硬件", sw: "软件",
        c: ["EECS 206A，2026 秋季", "第 24 组", "加州大学伯克利分校"], h: ["UR7e 机械臂", "Robotiq Hand-E 夹爪", "腕部 RealSense 深度相机", "3D 打印 PLA 积木"], uni: "加州大学伯克利分校" }
    : { tag: "A UR7e arm that autonomously builds 3D block structures designed by its user in the browser.", src: "Source on GitHub", course: "Course", hw: "Hardware", sw: "Software",
        c: ["EECS 206A, Fall 2026", "Team 24", "UC Berkeley"], h: ["UR7e arm", "Robotiq Hand-E gripper", "Wrist RealSense depth camera", "3D-printed PLA blocks"], uni: "University of California, Berkeley" };
  const sw = ["Python", "MuJoCo", "OpenCV", "ROS 2", "FastAPI, three.js"];
  const col = (h, items) => `<div class="fcol"><h3>${h}</h3><ul>${items.map(t => `<li>${t}</li>`).join("")}</ul></div>`;
  return `<footer class="foot"><div class="foot-in">
<div class="foot-top">
<div class="fbrand"><a class="fmark" href="${href("index.html")}">${mark}<span>${SITE}</span></a><p>${T.tag}</p>
<a class="fgh" href="https://github.com/Peihao2021/eecs206a-final-project">${GH}<span>${T.src}</span></a></div>
${col(T.course, T.c)}${col(T.hw, T.h)}${col(T.sw, sw)}
</div>
${dominoRow()}
<div class="foot-bot"><span>${T.uni}</span><span class="fnames">${TEAM.map(n => `<span>${n}</span>`).join("")}</span></div>
</div></footer>`;
}

function math(html) {
  html = html.replace(/\\\[([\s\S]+?)\\\]/g, (_, t) => katex.renderToString(t.trim(), { displayMode: true, throwOnError: true }));
  html = html.replace(/\\\(([\s\S]+?)\\\)/g, (_, t) => katex.renderToString(t.trim(), { displayMode: false, throwOnError: true }));
  return html;
}

function build(file) {
  const rel = path.relative(SRC, file);
  const raw = fs.readFileSync(file, "utf8");
  const m = raw.match(/^<!--(\{[\s\S]*?\})-->\s*/);
  if (!m) throw new Error(`${rel}: missing JSON header`);
  const meta = JSON.parse(m[1]);
  let body = raw.slice(m[0].length).replace(/<!--#include "([^"]+)"-->/g, (_, f) => fs.readFileSync(path.join(ROOT, f), "utf8"));
  body = math(body);
  const zh = rel.startsWith("zh" + path.sep);
  const L = t => (zh ? ZH[t] || t : t);
  const depth = rel.split(path.sep).length - 1;
  const up = depth ? "../".repeat(depth) : "";
  const sec = SECTIONS.find(s => s.id === meta.section);
  const href = h => up + (zh ? "zh/" : "") + h;

  const nav = SECTIONS.map(s => `<a href="${href(s.pages[0].href)}"${s.id === sec.id ? ' aria-current="page"' : ""}>${L(s.name)}</a>`).join("");
  const tabs = sec.pages.length > 1
    ? `<nav class="tabs" aria-label="${L(sec.name)}"><span class="tabs-sec">${L(sec.name)}</span>` + sec.pages.map(p => `<a href="${href(p.href)}"${p.id === meta.page ? ' aria-current="page"' : ""}>${L(p.name)}</a>`).join("") + `</nav>`
    : "";
  const i = ORDER.findIndex(p => p.id === meta.page && p.section.id === sec.id);
  const prev = ORDER[i - 1], next = ORDER[i + 1];
  const card = (p, side) => {
    const b = BLURB[p.id] ? BLURB[p.id][zh ? 1 : 0] : "";
    const label = side === "next" ? (zh ? "下一页" : "Next") : (zh ? "上一页" : "Previous");
    const where = p.section.id !== sec.id ? `${L(p.section.name)} · ` : "";
    return `<a class="pcard ${side}" href="${href(p.href)}">${critter(side)}<span class="pc-text"><span class="pc-label">${label}</span><b>${L(p.name)}</b><small>${where}${b}</small></span></a>`;
  };
  const pager = meta.home ? "" : `<nav class="pager" aria-label="${zh ? "上一页与下一页" : "Previous and next page"}">` +
    (prev ? card(prev, "prev") : "<span></span>") + (next ? card(next, "next") : "") + `</nav>`;

  let main;
  if (meta.home) {
    main = body;
  } else {
    // sub-page tabs come first, so the page title reads as the selected tab
    const head = `${tabs || `<div class="tabs-gap"></div>`}<header class="sec-head"><h1>${meta.title}</h1>${meta.lede ? `<p class="lede">${meta.lede}</p>` : ""}${tagsHtml(meta.tags, zh)}</header>`;
    const k = sec.pages.findIndex(p => p.id === meta.page);
    const sp = sec.pages[k - 1], sn = sec.pages[k + 1];
    const where = sec.pages.length > 1 ? `<div class="where">
<span class="wh-sec">${L(sec.name)} <em>${k + 1} / ${sec.pages.length}</em></span>
<div class="wh-row"><details class="wh-pick"><summary>${L(sec.pages[k].name)}</summary><ol>${sec.pages.map((p, j) => `<li><a href="${href(p.href)}"${j === k ? ' aria-current="page"' : ""}><i>${j + 1}</i>${L(p.name)}</a></li>`).join("")}</ol></details>
<span class="wh-step">${sp ? `<a href="${href(sp.href)}" title="${L(sp.name)}" aria-label="${L(sp.name)}">‹</a>` : `<span>‹</span>`}${sn ? `<a href="${href(sn.href)}" title="${L(sn.name)}" aria-label="${L(sn.name)}">›</a>` : `<span>›</span>`}</span></div></div>` : "";
    const toc = meta.toc ? `<aside class="toc" aria-label="On this page">${where}<p>${zh ? "本页内容" : "On this page"}</p><ol>${meta.toc.map(([id, t]) => `<li><a href="#${id}">${t}</a></li>`).join("")}</ol></aside>` : "<div></div>";
    main = `${head}<div class="doc">${toc}<article class="prose">${body}</article></div>${pager}`;
  }

  const relUrl = rel.split(path.sep).join("/");
  const other = zh ? relUrl.slice(3) : "zh/" + relUrl;
  const otherHref = fs.existsSync(path.join(SRC, other)) ? up + other : (zh ? up + "index.html" : up + "zh/design/architecture.html");
  const draft = process.env.DRAFT ? `<div class="draft">${zh ? `中文讨论稿：内容定稿后再翻译成英文。 <a href="${otherHref}">英文版</a>` : `Draft for discussion. Placeholder media and text are marked in the page. <a href="${otherHref}">中文稿</a>`}</div>` : "";
  const out = `<!DOCTYPE html>
<html lang="${zh ? "zh-CN" : "en"}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${meta.home ? SITE + " · Autonomous construction of user-designed block structures" : meta.title + " · " + SITE}</title>
${process.env.DRAFT ? `<meta name="claude:search" content="Draft project website for a Berkeley robotics course project in which a UR7e arm builds user-designed structures from 3D-printed blocks. Light, academic page with a 3D build animation, method pages with equations, figures and code excerpts.">\n` : ""}<meta name="color-scheme" content="light">
<link rel="stylesheet" href="${up}assets/katex/katex.min.css">
<link rel="stylesheet" href="${up}assets/css/site.css?v=${ver("assets/css/site.css")}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
${draft}
<header class="bar"><div class="bar-in">
<a class="mark" href="${href("index.html")}">${mark}${SITE}</a>
<button class="nav-toggle" aria-expanded="false" onclick="var b=this.closest('.bar');b.classList.toggle('open');this.setAttribute('aria-expanded',b.classList.contains('open'))">Menu</button>
<nav class="nav" aria-label="Sections">${nav}</nav>
</div></header>
<main id="main">
${main}
</main>
${footer(zh, href)}
<script>
// highlight the section being read in the sidebar
(function(){var links=[].slice.call(document.querySelectorAll('.toc ol a[href^="#"]'));if(!links.length||!('IntersectionObserver' in window))return;
var map={};links.forEach(function(a){var el=document.getElementById(a.getAttribute('href').slice(1));if(el)map[el.id]=a;});
var secs=Object.keys(map).map(function(id){return document.getElementById(id);});
function set(id){links.forEach(function(a){a.classList.toggle('on',a===map[id]);});}
function pick(){var y=window.innerHeight*0.3,cur=secs[0].id;secs.forEach(function(s){if(s.getBoundingClientRect().top<y)cur=s.id;});set(cur);}
var t=0;window.addEventListener('scroll',function(){if(!t){t=requestAnimationFrame(function(){t=0;pick();});}},{passive:true});pick();
document.addEventListener('click',function(e){var d=document.querySelector('.wh-pick[open]');if(d&&!d.contains(e.target))d.removeAttribute('open');});})();
</script>
</body>
</html>
`;
  const dest = path.join(ROOT, rel);
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.writeFileSync(dest, out.replace(/\{\{up\}\}/g, up));
  console.log("built", rel);
}

function walk(d) {
  for (const f of fs.readdirSync(d)) {
    const p = path.join(d, f);
    if (fs.statSync(p).isDirectory()) walk(p);
    else if (f.endsWith(".html")) build(p);
  }
}
walk(SRC);
