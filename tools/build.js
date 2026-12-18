// Builds the static site: src/<path>.html -> <path>.html
// Each source file starts with a JSON header in an HTML comment:
//   <!--{"title": "...", "section": "implementation", "page": "perception", "lede": "...", "toc": [...]}-->
// Math: \( ... \) inline and \[ ... \] display, rendered to static HTML with KaTeX at build time.
// Tags: a flat list of strings, or groups [[label, [tools...]], ...] shown in pipeline order.
function tagsHtml(tags, zh) {
  if (!tags) return "";
  const aria = zh ? "本页涉及的工具" : "Tools used on this page";
  if (!Array.isArray(tags[0])) return `<ul class="tags flat" aria-label="${aria}">${tags.map(t => `<li>${t}</li>`).join("")}</ul>`;
  return `<dl class="tags grouped" aria-label="${aria}">` + tags.map(([g, items], k) =>
    `<div class="tg tg${k}"><dt>${g}</dt><dd>${items.map(t => `<span>${t}</span>`).join("")}</dd></div>`).join("") + `</dl>`;
}

const fs = require("fs");
const path = require("path");
const katex = require(process.env.KATEX || "katex");

const ROOT = path.resolve(__dirname, "..");
const SRC = path.join(ROOT, "src");

const SITE = "Domino Builder";
const SECTIONS = [
  { id: "intro", name: "Introduction", pages: [{ id: "index", name: "Introduction", href: "index.html" }] },
  { id: "guide", name: "Guide & Demos", pages: [
    { id: "user-guide", name: "User Guide", href: "guide/user-guide.html" },
    { id: "demos", name: "Demonstrations", href: "guide/demos.html" } ] },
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
  { id: "team", name: "Team", pages: [{ id: "team", name: "Team", href: "team.html" }] },
];
// cache busting: browsers keep site.css for a while; a content hash in the URL forces a fresh copy
const crypto = require("crypto");
const ver = f => crypto.createHash("md5").update(fs.readFileSync(path.join(ROOT, f))).digest("hex").slice(0, 8);
const ORDER = SECTIONS.flatMap(s => s.pages.map(p => ({ ...p, section: s })));
// Chinese draft: same pages under zh/, labels below
const ZH = { "Introduction": "项目介绍", "Guide & Demos": "使用与演示", "User Guide": "使用指南", "Demonstrations": "演示",
  "Design": "系统设计", "System Architecture": "系统架构", "Hardware": "硬件", "Design Decisions": "设计取舍",
  "Implementation": "实现", "Calibration": "标定", "Perception": "感知", "Planning": "规划", "Simulation": "仿真",
  "Execution & Recovery": "执行与恢复", "Results & Discussion": "结果与讨论", "Results": "结果", "Challenges": "困难与解决",
  "Future Work": "未来工作", "Team": "团队" };

const mark = `<svg viewBox="0 0 26 18" aria-hidden="true"><rect x="0.75" y="0.75" width="7" height="16.5" fill="#9a9ea5" stroke="#1b1d21" stroke-width="1.5"/><rect x="9.5" y="6" width="15.75" height="5.5" fill="#b7865f" stroke="#1b1d21" stroke-width="1.5"/></svg>`;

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
  const pager = meta.home ? "" : `<nav class="pager" aria-label="Previous and next page">` +
    (prev ? `<a class="prev" href="${href(prev.href)}"><span>${zh ? "上一页" : "Previous"}</span><b>${L(prev.name)}</b></a>` : "") +
    (next ? `<a class="next" href="${href(next.href)}"><span>${zh ? "下一页" : "Next"}</span><b>${L(next.name)}</b></a>` : "") + `</nav>`;

  let main;
  if (meta.home) {
    main = body;
  } else {
    // sub-page tabs come first, so the page title reads as the selected tab
    const head = `${tabs || `<div class="tabs-gap"></div>`}<header class="sec-head"><h1>${meta.title}</h1>${meta.lede ? `<p class="lede">${meta.lede}</p>` : ""}${tagsHtml(meta.tags, zh)}</header>`;
    const toc = meta.toc ? `<aside class="toc" aria-label="On this page"><p>${zh ? "本页内容" : "On this page"}</p><ol>${meta.toc.map(([id, t]) => `<li><a href="#${id}">${t}</a></li>`).join("")}</ol></aside>` : "<div></div>";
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
<footer class="foot"><div class="foot-in">
<span>EECS 206A, Fall 2026, Team 24. University of California, Berkeley</span>
<a href="https://github.com/Peihao2021/eecs206a-final-project">Code on GitHub</a>
</div></footer>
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
