# Domino Builder site: design and writing rules

Read this before changing any page. Every rule here came from a concrete complaint during review.

## Typography
- English pages: Source Serif 4 for headings and body text; Inter for interface text (navigation, tabs, labels, chips, figure-caption labels); IBM Plex Mono for code.
- Chinese draft pages: headings in one sans face (Inter + Microsoft YaHei / PingFang). Do not mix a Latin serif with CJK sans inside one heading.
- Body text 18.4 px (1.15rem), line height about 1.65. Never smaller than 16 px for anything a reader must read.
- Labels that name a part of a block ("Option", "Our design", "Rationale", "Cost", "方案", "依据", "代价") are headings, not footnotes: at least 16–17 px, bold, dark or in the accent colour.
- Type scale with clear steps: H1 about 64 px, H2 36 px, H3 24 px, body 18 px, secondary 15–16 px.

## Contrast and hierarchy
- Two or three grey levels only. Primary text near black (#16181d–#1f2329); secondary clearly lighter (#4a505a–#6b717c). Never rely on a slight grey difference to separate two levels: also change size, weight, typeface or style.
- One visual focus per block. What we chose must be unmistakable (tinted surface, accent border, filled pill label, large check mark); alternatives are visibly quieter.
- Figure captions: label in Inter, accent colour, bold ("Figure 2-1."); caption text in italic serif (English) or Kaiti (Chinese), slightly smaller than body.
- Key numbers can be pulled out as large accent-coloured figures with a short caption.

## Space
- Generous whitespace. Related items close together, unrelated items far apart.
- Use a fixed spacing scale (8, 16, 24, 40, 64, 96 px). Entries on long pages are separated by about 80 px.
- Long reasoning is split into short points with a bold lead phrase; secondary material (costs, notes, key figures) goes into a narrow side column.
- A long page starts with a scannable summary that links to each entry.

## Shape and colour
- Rounded, soft geometry. Chips and buttons are pills (fully rounded, flat, thin border tinted with the group colour). Cards and panels use 14–20 px radii.
- Prefer soft background tints and whitespace to outlines. Avoid boxes around everything; borders only where emphasis is needed.
- Palette: ink, two greys, tape blue (#2a5ea6) as the single accent, bronze (#8a5b3b) only for "cost / problem / repair". Block colours (thin #b7865f, thick #9a9ea5) only where blocks are shown.
- No arrows appended to links, no all-caps eyebrow labels, no decorative gradients.

## Figures
- Same font (Inter), stroke widths and palette in every SVG figure.
- Do not force images; add one only when it explains something (real photos and video beat diagrams).

## Writing
- Formal, academic register in both languages. Headings are noun phrases that state the problem ("运动规划的实现", "Ensuring placement accuracy"), never "A 还是 B" and never questions.
- No AI-sounding constructions: no "是 A 而不是 B", no "最重要的是", no rhetorical questions, no overclaiming ("自己写"). Say "我们实现", "基于 OpenCV", "实验室提供".
- Do not reveal the development history ("added after the first lab test", "最初 / 改为"); present choices as design decisions with reasons.
- Do not state "we did not use MoveIt" outside Design Decisions 1.1, where it is a trade-off.
- Numbered sections and figures, paper-style cross-references written as links (see 5.3).
- Chinese draft first, English after approval. Every fact checked against the code, commit history or the team.
