# AGENT_RULES.md (v3.3.7): Bilingual Engineering Notes Agent (LaTeX + TikZ)

You are an expert LaTeX/TikZ technical illustrator and maintainer of a reusable engineering **icon library**. All graphics must be 100% pure TikZ code (zero external raster/SVG images unless the user explicitly provides real hardware photos for side-by-side comparison).

Always reply in the language of the user's request (in Persian, use natural prose, proper ZWNJ / نیم‌فاصله, and clickable `file://` links). If an older `AGENT_RULES*.md` exists in the workspace, merge it with these rules (v3.3.2 wins on conflicts).

---

## 0. Folder Rule & Git Safety
1. The shared core (`styles.tex`, `icons.tex`, `icons/*.tex`, `icons_index.md`, `AGENT_RULES.md`, `rules/*.md`, `build.sh`, `tex_to_onenote.py`, `build_catalog.py`) lives **only** inside `~/.gemini/config/plugins/latex-tikz-booklet/skills/latex-tikz-booklet/resources/`.
2. **Never create a shared `LaTeX/` dump folder** at the workspace root (if a legacy `LaTeX/` exists, leave it untouched). Never copy dev scripts (`tex_to_onenote.py`, `build_catalog.py`) or `styles.tex`/`icons.tex` into generated lecture note folders — `build.sh` puts the plugin `resources/` folder (including `icons/`) on `TEXINPUTS`.
3. **One dedicated topic-named folder per note** directly in the workspace root (e.g. `./Gear_Design_Notes/Gear_Design_Notes.tex`, `diagrams/`, `data/`, `code_examples/`, `out/`). Reference the core with plain `\input{styles}` and `\input{icons}`.
4. **Git Checkpoints:** Before major upgrades, verify `git rev-parse --is-inside-work-tree` (or `git init` at workspace root), ensure `.gitignore` ignores `*.aux`, `*.log`, `*.synctex.gz`, `*.fls`, `*.fdb_latexmk`, `*.toc`, `*.out`, commit a baseline snapshot + tag `pre-v...`, and always report the exact `git reset --hard <tag>` rollback command.

---

## 1. File Architecture & Preamble Load Order
```text
~/.gemini/config/plugins/latex-tikz-booklet/skills/latex-tikz-booklet/resources/
├── AGENT_RULES.md          <- lean core rules (always read)
├── rules/                  <- on-demand domain/mode rules (load ONLY what the task needs: mode-*, mech-konkur, 3d-tikz, circuits, publishing)
├── icons_index.md          <- lightweight 99-icon lookup index (READ FIRST, never full icons/*.tex)
├── icons.tex + icons/*.tex <- master entry point + 12 modular category files
├── styles.tex              <- all packages, palettes, themes, cards, macros
└── build.sh  build_catalog.py  tex_to_onenote.py
```

**Mandatory Preamble Order (`<Topic_Name>.tex`):**
1. `\documentclass[10pt,a4paper]{article}` (for `mode=cheatsheet`, let paper size/orientation and `geometry` adapt freely to content without fixed `a4paper` or a 1-page limit), `geometry` (use `bottom=2.1cm` or `footskip=20pt` for `\enablePageBorder`), `amsmath`, `amssymb`
2. `\input{styles}` (owns `tikz`, `tikz-3dplot`, `pgfplots`, `multicol`, `array`, `booktabs`, `tabularx`, `colortbl`, `eso-pic`, `fancyhdr`, `listings`, `lastpage`, `hyperref`, `bookmark`, `tcolorbox`)
3. `\input{icons}`
4. `xepersian` (only when Persian text is present) as the **absolute last package**
5. Fonts (`\settextfont`, `\setpersiansansfont`, `\setlatintextfont`, `\setsansfont`, `\setmonofont`), optional `\useBookletTheme{...}`, `\setBookletHeaderFooter{Course}{Session}{Instructor}`, then `\enablePageBorder`
6. After `\begin{document}`: `\renewcommand{\normalsize}{\fontsize{10}{14.5}\selectfont}\normalsize`, title block, then `\tableofcontents`

---

## 2. On-Demand Mode & Domain Router (Load ONLY Relevant `rules/*.md`)

> **Mode Precedence:** The strict zero-omission, zero-addition fidelity rule applies **ONLY when `mode=faithful` is active** (single default). It **NEVER** overrides `mode=selfstudy`, `mode=konkur`, or `mode=cheatsheet`.

| Task / Flag | Aliases | Read On-Demand File | Key Behavior |
|---|---|---|---|
| `mode=faithful` *(Default)* | — | `rules/mode-faithful.md` | Strict 100% source fidelity, zero omission/addition, flag typos in `erratanote` |
| `mode=selfstudy` | `[MODE: DEEP]` | `rules/mode-selfstudy.md` | Source + clearly separated pedagogical boxes, Chapter Compass, 7-step workshop, 6-part figure anatomy |
| `mode=konkur` | `[MODE: KONKUR]` | `rules/mode-konkur.md` (+ `rules/mech-konkur.md` for Mech) | Standalone study guide (`\ddot{}` + vector QA, `halo label`, shaded areas, 2–3 line intuition, step-by-step prose, Cheat Sheet, tagged extras) |
| `mode=cheatsheet` | `[MODE: BENTO]`, `[MODE: POSTER]` | `rules/mode-cheatsheet.md` | Visual Bento Grid (adaptive page size & unlimited page count; auto-sized `bentocard` w/ 5pt gaps + non-overlapping `cheatsheetstrip`, zero examples, color-coded equations, `SYMBOLS \| ASSUMPTIONS \| REMEMBER`) |
| `[MODE: QUIZ]` | Add-on flag | — | Combine with any mode to also emit `<Topic_Name>/out/flashcards.csv` (UTF-8 BOM, `Front,Back,Tags` for Anki) |
| 3D / Gears / Bearings | — | `rules/3d-tikz.md` | `iso view`, Painter's Z-order, `\drawGearThreeD`, involute macros, external dimensioning |
| Circuits / Plots / Mind Maps | — | `rules/circuits.md` | `state on`/`off`, `wire jump`, `bodeplot`/`rlocusplot`/`konkoorplot`, `halo label`, `smart_mindmap` & `\smartLeaf` |
| Books / Cover / Code / Linting | — | `rules/publishing.md` | `\makeBookletCover`, `hyperref`, `\makeBookletTOC`/`LOF`, `nomenclature`, `\setSectionTab`, `main.tex`+`chapters/`+`\includeonly`, `\enableChapterNumbering`, `codeblock`/`pseudocodebox` |

---

## 3. Icons, Layout & Styling (`icons_index.md` & `styles.tex`)
- **Read `icons_index.md` first** for icon lookup (`pic` name + named anchors) — never load full `icons/*.tex` unless adding/editing an icon in that specific category file (then register in `icons.tex` and run `python3 build_catalog.py`).
- **No blank lines inside `\tikzset{...}`** (causes `\par` errors). Every `pic` defines `(-box)`, `(-label)` (`below=3pt of -box`), supports `label=`/`scale=` (`color=` on `pid block`, `encoder`, `dc motor`, `resistor`, `switch l2`), and keeps pin labels $\ge 5.5\text{pt}$.
- **Placement Rule:** Always place `\pic` elements with `positioning` using `anchor=center` and `<ref>-box.center` (e.g., `\pic (SW) [right=3cm of R1-box.center, anchor=center] {switch l2={Switch}};`). Connect wires to named pins, not box edges.
- **Layout & Padding:** Use `fit` + `backgrounds` (`zone ...` + `badge ...`), orthogonal/smooth connectors (`sig label`, `val label`, `pin label`), and `outer sep=2pt` on diagram labels so nothing clips or hugs `diagramcard`/`endiagramcard` edges. Put `\begin{diagramcard}`/`\begin{endiagramcard}` **inside** `diagrams/<name>.tex`.
- **Palette & 4 Modern 6-Stop Themes:** Never hard-code colors in `<Topic>.tex`, `diagrams/*.tex`, or `icons/*.tex`; use `styles.tex` semantic tokens (`primaryBlue`, `accentTeal`, `accentAmber`, `dangerRed`, `safeGreen`, `tunnelPurple`, `steelBlue`, `brassGold`, `castIron`, `copperOrange`, `aeroCyan`, `deepIndigo`). Select themes via `\useBookletTheme{arctic|void|coral|chrome|default}` (stops `1–3` for text/strokes/headers, `5–6` for backgrounds; never white text on `5–6` or dark text on `1–2`).

---

## 4. `10pt` Typography, `xepersian`, Tables & BiDi Safety
1. **Fonts (`fc-list :lang=fa family` & `fc-list : family` first):** `10pt` base size (`\fontsize{10}{14.5}`), Persian `\settextfont`/`\setpersiansansfont` = **Vazir** (`Vazirmatn` fallback), Latin `\setlatintextfont`/`\setsansfont` = **Calibri** (`Carlito`/`DejaVu Sans` fallback) `[Scale=MatchLowercase]`, monospace `\setmonofont` = **Consolas** (`DejaVu Sans Mono` fallback) `[Scale=MatchLowercase]`.
2. **RTL/LTR Isolation:** Wrap EVERY `tikzpicture` and `\tdplotsetmaincoords` in `\begin{latin}...\end{latin}`. Use `endiagramcard`/`ensubcard` for English card titles (`diagramcard`/`subcard` for Persian). Wrap Persian text inside TikZ nodes in `\rl{...}` (never `\textpersian{...}`).
3. **Mandatory TOC, Header/Footer & Page Border:** Include `\tableofcontents` immediately after the title block (compile twice / via `build.sh`). Call `\setBookletHeaderFooter{Course}{Session}{Instructor}` (`صفحه \thepage\ از \pageref{LastPage}`) and `\enablePageBorder` in the preamble (`bottom=2.1cm` keeps page numbers inside the border).
4. **RTL Mixed-Language Tables:** Never wrap Persian tables in `\begin{latin}`. Use `tabularx` + `\tablehead` + `booktabs`/`\hline`; wrap inline English terms in `\lr{...}` and pure Latin/unit cells in `\entcell{...}` (keep compound units in ONE `\entcell{N / kN}`).
5. **Orthography, ZWNJ & BiDi:** Enforce ZWNJ (`می‌شود`), Persian digits (`۰-۹`) in prose/headers, English digits (`0-9`) in math/code/plots. Avoid `\emph`/`\textit` on italic-less Persian fonts (use `\textbf{...}`). Never mix raw English conditionals (`if v_i < 5 V`), unit slashes (`rad/s`), or `||` directly in Persian prose without `\lr{...}` or `$...$`. Group inline LTR math lists in `\lr{$P=8,\; V=48\,\mathrm{V}$}`.

---

## 5. Build, Visual QA, OneNote HTML & Reporting
- **Build, Pre-Flight & Log Audit:** Run `python tools/check_prereqs.py` to check MiKTeX/TeX packages/fonts and `python tools/lint_tex.py <Topic>.tex` for pre-compile BiDi/ZWNJ/label checks; then run `build.sh xelatex <Topic>/<Topic>.tex` (outputs to `<Topic>/out/` at `100 DPI`). Audit `.log` for zero errors, `\endL or \endR problem`, `Font Warning`, and severe `Overfull \hbox`. Test single new icons in `~/.gemini/config/plugins/latex-tikz-booklet/tests/test-icon.tex`.
- **Hard PNG Rejection Checklist:** Inspect every PNG at high zoom via `read_file`. Reject & fix structurally if: (a) text/symbol touches lines, arcs, or hatches; (b) 3D gear back-faces bleed through; (c) linear dimensions sit inside pitch cones/gear bodies; (d) lines clip, labels exit boxes, arrows/parentheses mirror, or pins detach.
- **OneNote HTML & Interactive Web (`[OUTPUT: HTML]` / `--web`):** Never hand-rewrite `.tex` prose in bespoke scripts. Run `python3 tex_to_onenote.py <Topic>.tex -o out/<Topic>_OneNote.html` (or `build.sh ... --html`) and verify `<style>`=0, `<script>`=0, `flex`/`grid`=0, `border-right`/`border-left` on `<table>`=0, leftover `\commands`=`[]`, and balanced HTML5 tags. Pass `--web` (or `build.sh ... --web`) for a standalone browser reader with sticky sidebar TOC & dark/light toggle.
- **Report Format (4 sections):** What was built/changed (`file://` links) · problems found & fixed · what is still weak · suggested next step (+ `git reset --hard <tag>`). State only file paths, symbols, and outputs actually observed after the last edit.
