# Bilingual Engineering Notes Agent (LaTeX + TikZ v3.3.7)

An Antigravity plugin providing the **`latex-tikz-builder`** subagent and **`latex-tikz-booklet`** skill (v3.3.7) for building bilingual Persian/English LaTeX engineering lecture notes with **100% pure TikZ vector graphics** compiled via `XeLaTeX` (`latexmk -xelatex`).

## What's New in v3.3.7
- **`mode=cheatsheet` Bento Box Collision & Overflow Fixes (`styles.tex`, `rules/mode-cheatsheet.md`):** Hardened `bentocard` (`breakable=false, before skip=5pt, after skip=5pt`, natural auto-sizing without fixed heights) and `cheatsheetstrip` (`before skip=8pt, after skip=4pt, top=6pt, bottom=6pt, fontupper=\scriptsize`) to prevent card bottom overflow and bottom-strip clipping while preserving adaptive page size and unconstrained page count.
- **Specific TikZ Diagram Collision Guardrails (`rules/mode-konkur.md`, `rules/mech-konkur.md`):** Added explicit placement rules for constrained-motion pulleys (`y_C`/`y_D` with `halo label=dangerRed`), relative-motion translating axes (callout box clear of moving $y$-axis/$\mathbf{j}$), polar marker `A` (`below right`/`below left`), circular motion ($\theta$ inside wedge, $a_n = v^2/r = r\dot{\theta}^2$ in open exterior/lower-right with `halo label`, $a_t = r\ddot{\theta}$ `above right`), and inflection point `B (\rho \to \infty, a_n = 0)` separated from `C`'s single $\mathbf{e}_n(a_n)$ arrow (no stray arrows).
- **Visual Verification:** Verified with `tests/test-v337-collisions.tex`.

## What's New in v3.3.6
- **Scientific QA & Zero-Overlap Upgrades (`mode=konkur`, `mech-konkur.md`):** Expanded `rules/mode-konkur.md` exclusively (other modes untouched) with double-dot derivative audits ($\ddot{s}, \ddot{x}, \ddot{y}, \ddot{\theta}, \ddot{\mathbf{r}}$), vector/derivative consistency across stacked $s\text{-}t$/$v\text{-}t$/$a\text{-}t$ plots, $v\text{-}s$ equal-scale notes, projectile apex normal-acceleration vectors, shaded signed integration areas, unit-conversion callouts, and `halo label` white halos.
- **Plot & Mind Map Macro Fixes (`styles.tex`, `circuits.md`):** Added `bodeplot` (log Bode stacks), `rlocusplot` (4-quadrant `axis lines=middle`), `pole marker`/`zero marker`, `halo label`, and `\smartLeaf` (`smart leaf left`/`right` with colored underlines).
- **Converter & Linter Bug Fixes (`tex_to_onenote.py`, `lint_tex.py`):** Preserved literal `%` characters inside `codeblock`/`lstlisting`/`verbatim`, switched `\algostep` parsing to balanced-brace scanning, honored `\includeonly{...}` in HTML export, and added comma-separated `\ref{a,b}` + `نمی` ZWNJ support in `lint_tex.py`.

## What's New in v3.3.5
- **New `mode=cheatsheet` (Visual Bento Grid):** Added strictly isolated `rules/mode-cheatsheet.md`, `bentocard`, `cheatsheetstrip`, and color-coded equation/diagram tokens (`bentoNavy`, `bentoCrimson`, `bentoGreen`, `bentoAmber`) with adaptive page size and unconstrained page count for zero-example visual summaries.
- **Intelligent Mind Map Architecture (`smart_mindmap`):** Added tapered Bezier connectors, 4-level hierarchical nodes (`smart hub`/`branch`/`subbranch`/`leaf`/`crosslink`), and adaptive Radial/Bilateral tree guidance in `rules/circuits.md` + `styles.tex`.
- **Multi-Chapter Book Architecture, Code & Pseudocode:** Added `\enableChapterNumbering` (`شکل ۲-۱` / `(۳-۴)`), footer Back-to-TOC `↑ فهرست` link, `\includeonly` chapter support, `listings`-powered LTR `codeblock`, and bilingual `pseudocodebox` (`\algostep`).
- **DX, Pre-Flight Linting & Web Export:** Added `tools/check_prereqs.py` (Windows/MiKTeX & Linux/macOS font/binary/package verifier), `tools/lint_tex.py` (pre-compile Persian/BiDi/ZWNJ/label linter), `tex_to_onenote.py --web` (interactive browser HTML5 reader with sidebar TOC & light/dark toggle), and tag/sample CI triggers in `.github/workflows/ci.yml`.

## What's New in v3.3.4
- **Konkoor Study-Guide Upgrade & Bug Fixes (`rules/mode-konkur.md`, `rules/mech-konkur.md`):** Updated `mode=konkur` exclusively (other modes untouched) to enforce standalone teaching depth (2–3 line physical intuition before formulas, step-by-step prose in solved examples, ultra-compression isolated to end-of-chapter Cheat Sheets), strict BiDi/RTL–LTR isolation, pre-output second-derivative `\ddot{...}` audits, and overlap-free `TikZ`/`pgfplots` diagrams; added `rules/mech-konkur.md` for Mechanical Engineering Konkoor guides (Dynamics, Vibrations, Automatic Control).
- **Konkoor & FBD/KD Styles (`styles.tex`, `tex_to_onenote.py`):** Added theme-compatible `formulabox`, `examplebox` (`\tcblower`), `rigidbody`/`force`/`inertia`/`axisline`/`dim` TikZ styles, and `konkoorplot` `pgfplots` style (with generous `enlarge x/y limits`), plus OneNote HTML5 mappings for `formulabox` and `examplebox`.

## What's New in v3.3.3
- **Phase 1 Publishing Suite (`styles.tex`, `rules/publishing.md`):** Added theme-aware `\makeBookletCover`, `hyperref` + `bookmark` PDF sidebar navigation (`\setBookletMeta`), `\makeBookletTOC`, `\makeBookletLOF`, RTL `nomenclature` environment, and outer-edge `\setSectionTab` thumb index.
- **Tooling & Converter Fixes (`build.sh`, `tex_to_onenote.py`, `tools/lint_plugin.py`):** Added `cygpath -m` `TEXINPUTS` conversion for Windows Git Bash + MiKTeX; added `verbatim`/`lstlisting`, `figure`/`table`/`\caption`, `\href`/`\url`, `\footnote`, `\ref`/`\eqref`, and `nomenclature` support in `tex_to_onenote.py`; expanded `lint_plugin.py` to check `README.md`, `agents/latex-tikz-builder.md`, and `build.sh` LF line endings.

## What's New in v3.3.2
- **Low-Token Modular Rules (`AGENT_RULES.md` + `rules/*.md` + `CHANGELOG.md`):** Extracted full release history into `CHANGELOG.md` and split heavy mode/domain specs into on-demand `skills/latex-tikz-booklet/resources/rules/` (`mode-faithful.md`, `mode-selfstudy.md`, `mode-konkur.md`, `3d-tikz.md`, `circuits.md`), shrinking core `AGENT_RULES.md` from ~55.8 KB to ≤ 15 KB.
- **Repo Hygiene, Linter & CI (`tools/lint_plugin.py`, `.github/workflows/ci.yml`):** Renamed `examples/Test_v3_Infographic_Mindmap/` to `examples/infographic_mindmap_demo/`, updated stale test comments, losslessly compressed `assets/logo.png` (~89.5 KB), and added zero-dependency `lint_plugin.py` + GitHub Actions CI.

## What's New in v3.3.1
- **Mode-Scoped Fidelity Rule (`AGENT_RULES.md` Sections 1.2, 10, 12 + `latex-tikz-builder.md` + `SKILL.md`):** Restricted strict zero-omission/zero-addition fidelity solely to `mode=faithful` (single default) with an explicit precedence clause so it never overrides `mode=selfstudy` or `mode=konkur`; added mandatory attribution tags (`[نکته تستی تکمیلی]`, `[دام طراح]`, `[میانبر حل سریع]`) and no-unverified-math guardrails for `mode=konkur`; harmonized legacy `[MODE: DEEP]`/`[MODE: CHEATSHEET]`/`[MODE: QUIZ]` aliases.
- **OneNote HTML Exporter Fixes (`tex_to_onenote.py`):** Fixed Greek single-token subscript/superscript bug (`r_\pi` → `r<sub>&pi;</sub>`), added `ensubcard`/`subcard`, `kpistrip`/`\kpimetric`, `roadmap`/`\roadmapstep`, and `\textbackslash` support, and updated inline typography to `10pt`.
- **Cross-Platform Build & Style Fixes (`build.sh`, `styles.tex`, `icons.tex`):** Converted `build.sh` to Unix `LF` (plus `.gitattributes`) with automatic `2x` engine fallback when `latexmk`/`perl` is unavailable; narrowed `\kpimetric` (`2.50cm`) so 5 KPI cards fit cleanly; guarded `lastpage` on `standalone` documents; darkened `coral` `primaryBlue` to `sunsetCoral2` for WCAG contrast; fixed stale `81 icons` / `LaTeX/` references.

## What's New in v3.3
- **3-Mode Engine (`AGENT_RULES.md` Section 1.2):** `mode=faithful` (default 100% reconstruction), `mode=selfstudy` (Chapter Compass, 7-Step Workshop with separate per-stage schematics, 6-Part Figure Anatomy), and `mode=konkur` (Konkoor Arshad high-yield mode with `shortcutbox`, `examtrap`, elimination heuristics, rapid comparison tables, and 4-line pre-exam checklist).
- **`10pt` Typography & Centralized Header/Footer (`styles.tex`, `AGENT_RULES.md` Section 5):** Base `10pt` (`\fontsize{10}{14.5}`) with `\setBookletHeaderFooter{Course}{Session}{Instructor}` (`fancyhdr` + `lastpage`: `صفحه X از Y`), plus Section 5.2 `outer sep=2pt` and inline BiDi safety rules.
- **4 Curated 6-Stop Themes (`styles.tex`):** Added **Void Purple**, **Arctic Ice**, **Sunset Coral**, and **Chrome Storm** plus `\useBookletTheme{arctic|void|coral|chrome|default}`.
- **Electronics Schematic Coding, Boxes & 18 New Icons (`styles.tex`, `icons/electronics.tex`, `icons/power.tex`):** Added `state on`/`state off`/`coupling cap`/`feedback elem`/`rail pos`/`rail neg`/`isolation line`/`wrong x`/`node volt ...`/`pin circle`/`imp arrow`/`kvl loop`, `erratanote`/`examtrap`/`shortcutbox`/`kpistrip`/`roadmap`, and 18 new electronics & power icons (**99 verified icons** total in `icons_index.md`).

## What's New in v3.2
- **Topic-only workspace folders & strict fidelity (`AGENT_RULES.md` Sections 0, 1, 12, `build.sh`):** no shared `LaTeX/` dump folder; every note lives in its own content-named workspace folder with all outputs inside it, the shared core stays in the plugin, and user content is preserved 100% with zero unsolicited additions. `build.sh` now builds a `.tex` from any folder.
- **Mandatory TOC, page border & RTL tables (`styles.tex`):** `\enablePageBorder` (`eso-pic` double frame on every page), `array`/`booktabs`/`tabularx`/`colortbl`, `\entcell`, `\tablehead`, plus rules that keep English terms/units in Persian cells un-inverted.
- **Fixed 3D spur gear (`styles.tex`, `icons.tex`):** new `\drawGearThreeD` (radial hierarchy, back-to-front painter order, visible-arc-only extruded teeth, hub/keyway/shaft after the front face) now drives `spur gear 3d`; `W`/`\omega` arrow placement rules added.

## What's New in v3.1
- **OneNote HTML Exporter Fixes (`tex_to_onenote.py`):** Properly strips `\fontsize{...}{...}\selectfont`, `\renewcommand`, and font-family switches (preventing raw `11.516` leaks), filters `../styles` / `../core/styles` / `../icons` in `resolve_inputs` and expands `TEXINPUTS` to parent/core folders, stops misclassifying pre-section `colback=mutedBg` code boxes as Hero Banners, and distinguishes unary negative exponents (`10^{-3}`) from binary subtraction (`a - b`).
- **Build & Core Library Fixes (`build.sh`, `styles.tex`, `icons.tex`, `AGENT_RULES.md`):** Fixes relative `--html` output paths and `core/` `TEXINPUTS` resolution in `build.sh`; adds dynamic projection-aware silhouette tangents in `\drawIsoCylinder`, `acos` domain guards in `\drawInvoluteTooth`/`\drawInvoluteSector`, and English fallbacks on callout boxes when `xepersian` is absent; replaces all 7 remaining non-neutral color mixes in `icons.tex`; updates `AGENT_RULES.md` to redefine `\normalsize` for persistent `11.5pt` sizing and `<Topic_Name>/out/flashcards.csv`.

## What's New in v3.0
- **Typography & Font Standards (`AGENT_RULES.md` Section 5):** Enforces `11.5pt` base size (`\fontsize{11.5}{16}\selectfont`), **Vazir** (`Vazirmatn` fallback) Persian body, **Calibri** (`Carlito`/`DejaVu Sans` fallback) with `[Scale=MatchLowercase]` for inline Latin text, and **Consolas** (`DejaVu Sans Mono` fallback) with `[Scale=MatchLowercase]` for code/commands, verified via `fc-list` before compiling.
- **Content-Driven Project Folder Architecture (`AGENT_RULES.md` Sections 0–1 & `build.sh`):** Keeps master libraries (`styles.tex`, `icons.tex`, `AGENT_RULES.md`, `build.sh`, `tex_to_onenote.py`) centralized while placing each new document inside a dedicated topic-named folder (`<Topic_Name>/<Topic_Name>.tex` + topic `diagrams/`, `data/`, `out/`), with `./build.sh xelatex <Topic_Name>/<Topic_Name>.tex` compiling and rendering PNGs directly into `<Topic_Name>/out/`.
- **Infographics & Mind Map Engine (`styles.tex` Section 10 & `AGENT_RULES.md` Section 3.3):** Loads `mindmap`, `trees`, `chains`, and `shapes.callouts` and adds `eng mindmap`, `branch blue|teal|amber|red|purple|indigo`, `info step`, `info badge num`, `kpi card`, `comparison col`, `flow arrow`, and `callout note` verified by `Test_v3_Infographic_Mindmap/Test_v3_Infographic_Mindmap.tex`.

## What's New in v2.9
- **Deterministic OneNote HTML5 Exporter (`tex_to_onenote.py` + `build.sh --html`):** Parses `main.tex` directly (eliminating manual HTML rewrites and dropped text/equations), compiles all diagrams (`icons.tex` `\pic`, `endiagramcard`/`diagramcard`, `pgfplots`), numbered display equations, and complex inline formulas (`\frac`, `\sqrt`, `\xrightarrow`) in one 300 DPI XeLaTeX batch without `PIL`/`Pillow`, and renders callouts with dedicated accent `<td>` strips (instead of `<table>` `border-right`) for faithful copy-paste into Microsoft OneNote.
- **`xepersian` RTL & Card Alignment Fixes (`styles.tex`):** Replaced `sidebyside` inside `givenfindgrid` with a clean dual-`minipage` layout (eliminating `\endL or \endR problem`), added `\SepMark{-}` at document begin so subsections render cleanly as `۲-۱` instead of `۱.۲`, and fixed physical-left title alignment on `endiagramcard`.
- **Hardened Drafting, Font & QA Rules (`AGENT_RULES.md`, `latex-tikz-builder.md`, `SKILL.md`):** Enforces PSU/GND wire horizontal separation ($\ge 0.55\text{cm}$), $\ge 8$-slice smooth 3D helical extrusion, `\engiconstroke` + $\ge 5.5\text{pt}$ legible pin labels in new icons, no `\emph` on italic-less Persian fonts (`Vazirmatn`), LTR grouping of inline parameter lists, and strict log + HTML validation gates.

## What's New in v2.8
- **`pgfplots`, `multicol` & Pedagogical Callout Boxes (`styles.tex`):** Added `pgfplots` (`compat=1.18`), `multicol`, 5 domain-aware Persian/bilingual `tcolorbox` environments (`visualbox`, `insightbox`, `trapbox`, `erratabox`, `resultbox`), and 5-step solved-example helpers (`examplecard`, `givenfindgrid`) verified by `tests/test-v28-styles.tex`.
- **Analytical Data Curves & Persian Orthography (`AGENT_RULES.md` Sections 1.1 & 5.1):** Mandates Python-generated `LaTeX/data/*.dat` tables with `pgfplots` instead of hand-guessed analytical curves, `LaTeX/code_examples/` for companion scripts, strict Persian ZWNJ orthography, and Persian/English digit separation (`۰-۹` prose, `0-9` math/code/plots).
- **Multi-Mode Output Profiles & OneNote-Compatible HTML Export (`AGENT_RULES.md` Sections 10 & 11):** Added `[MODE: DEEP]` (5-step solved examples + Golden Exam Summary), `[MODE: CHEATSHEET]` (2-column compact reference), `[MODE: QUIZ]` (Anki-ready `out/flashcards.csv`), and `[OUTPUT: HTML]` (self-contained OneNote-safe HTML5 with inline CSS, `<table>` layouts, 300 DPI base64 PNG figures, and isolated LTR math).

## What's New in v2.7
- **Section-Cut, Broken-Edge & Virtual-Tooth Helpers (`styles.tex`):** Added `cut line` (cutting planes `A-A`, `B-B`), `break edge` (wavy broken cylinder/shaft ends), and `virtual tooth` (Tredgold back-cone virtual teeth).
- **Solid Opaque 3D Body & Back-Face Culling Rule (`AGENT_RULES.md`, `latex-tikz-builder.md`, `SKILL.md`):** Prohibits transparent wireframes (`fill opacity < 1`) on solid 3D mechanical bodies and mandates 3-layer opaque construction (shaded core body + front-half teeth $\theta \in [-90^\circ, +90^\circ]$ only + front rim/web/hub/shaft).
- **External Orthographic Dimensioning, Staggered Arcs & Hard PNG Rejection Checklist:** Reserves interior pitch cones/sectors strictly for angle arcs (staggered by $\Delta r \ge 0.45\text{cm}$), projects all linear dimensions externally via `ext line`/`dim line`/`val label`, mandates separate hatched walls around clear central bores, and enforces a strict high-zoom PNG rejection gate before reporting.

## What's New in v2.6
- **`xepersian` & Persian Card Title Shaping (`styles.tex` + docs):** Replaced undefined `\textpersian{...}` references with `\rl{...}` and added `\cardtitlefamily` (`\persiansffamily`) to `diagramcard` and `subcard` so Persian card titles render with properly connected glyphs.
- **Unified Build & Test Paths (`build.sh` + `tests/`):** Added `TEXINPUTS` root resolution and `latexmk`/`pdftoppm` availability checks in `build.sh`, kept all PDF/PNG outputs strictly inside `out/`, and normalized `tests/*.tex` to root-relative `\input` paths.
- **Dynamic Catalog Row Spacing (`build_catalog.py`):** Added `label_lines()` greedy word-wrap estimation so tall multi-line icon labels (e.g. `angular contact bearing`) never overlap the next row.
- **Robust `engicon` Key-Value Parser & Full-Library Support (`icons.tex`):** Replaced the fragile delimited macro parser with an `expl3` `\regex_match:nVTF` parser (matching only leading `label=`, `color=`, or `scale=`) and rolled out `label=`/`scale=` support across all 81 `.pic` icons.
- **Pin Completeness & Gearbox/Planetary Geometry Fixes (`icons.tex` + `diagrams/`):** Added missing `(-top)`/`(-bottom)` pins on 5 bearings and `revolute joint 3d`, corrected `internal ring gear` `(-pinionCenter)`, fixed `planetary gearset` tooth count/phasing ($N_R=26$) and `planetary gearset 3d` painter Z-order, resolved housing/bearing/seal clearances and `OMS/lmss` BOM legend font warning in `diagrams/gearbox_assembly.tex`, and updated `diagrams/planetary_gearbox_3d.tex` to assemblable $N_S=12, N_P=9, N_R=30$ with complete 3D flank extrusion.
- **Helper Robustness & Docs Sync (`styles.tex` + `AGENT_RULES.md`):** Added `jump pos` positioning key to `wire jump`, made `\drawIsoCylinder` independent of `z_start`/`z_end` argument order, and synchronized `AGENT_RULES.md`, `latex-tikz-builder.md`, and `README.md`.

## What's New in v2.5
- **Cast-Iron Palette, Section Hatching & BOM Balloons (`styles.tex`):** Added `castIron`/`softIron`/`lightIron`, `iso iron`, `hatch steel`, `hatch hub`, `hatch housing`, and `bom balloon` callout styles.
- **10 New Shaft, Key, Seal & Planetary Gearbox Icons (`icons.tex`):** Added `internal ring gear`, `planetary gearset`, `planetary gearset 3d`, and `gearbox assembly` (Category 10) plus new Category 12 (`SHAFT & KEY ELEMENTS`: `stepped shaft`, `parallel key`, `woodruff key`, `splined shaft`, `retaining ring`, `oil seal`) for **81 verified `\pic` icons across 12 categories**.
- **Reusable Gearbox Assembly & Planetary Diagrams (`diagrams/` + `tests/test-v25-gearbox.tex`):** Added `diagrams/gearbox_assembly.tex` (complete single-stage gearbox cross-section with BOM balloons `1..10`) and `diagrams/planetary_gearbox_3d.tex` (2D kinematic vs. 3D isometric planetary + keyed spur gear), plus Section 3.2 rules in `AGENT_RULES.md`.

## What's New in v2.4
- **Git Checkpoint & Rollback Protocol (`AGENT_RULES.md` Section 0.1 + `.gitignore`):** Mandates a baseline Git snapshot + `pre-v...` tag before major upgrades, excludes transient TeX artifacts via `.gitignore`, and always reports the exact `git reset --hard <tag>` command.
- **Expanded Material Palettes & 3D Shading Engine (`styles.tex`):** Added `tikz-3dplot`, TikZ libraries `3d` and `shadings`, 5 new semantic material palettes (`steelBlue`, `brassGold`, `copperOrange`, `aeroCyan`, `deepIndigo` with `soft...`/`light...` variants), 3D projection/shading/axis styles (`iso view`, `axon view`, `iso steel`, `iso brass`, `iso copper`, `iso cyan`, `iso indigo`, `hidden edge`, `callout line`, `callout dot`, `axis x/y/z`, `rot arc 3d`), and `\drawIsoCylinder{z_start}{z_end}{radius}{style}`.
- **13 New 2D & 3D Bearings & Gear Icons (`icons.tex`):** Added `self aligning ball bearing`, `double row ball bearing`, `ball bearing 3d`, `spherical roller bearing`, `needle roller bearing`, `thrust roller bearing`, `roller bearing 3d`, `herringbone gear`, `rack and pinion`, `internal gear`, `worm and wheel`, `spur gear 3d`, and `bevel gear 3d` for **71 verified `\pic` icons across 11 categories**.
- **3D & Isometric Rules + Visual Test (`AGENT_RULES.md` Section 3.1 + `tests/test-3d-bearings-gears.tex`):** Enforces Painter's algorithm Z-order, 3D involute extrusion via `\drawInvoluteSector`, $N \le 20$ / `samples=12` TeX memory caps, and `xepersian` `\begin{latin}` isolation.

## What's New in v2.3
- **Parametric Involute Gear Engine & Machine Design Styles (`styles.tex`):** Added `patterns` TikZ library, 12 Machine Design line/hatch styles (`center line`, `pitch circle`, `base circle`, `addendum circle`, `dedendum circle`, `clearance circle`, `pressure line`, `dim line`, `ext line`, `rot arrow`, `hatch ring`, `hatch ring alt`), and parametric macros (`invdeg`, `\drawInvoluteTooth`, `\drawInvoluteSector`) computing true involute profiles from $r_b = r_p \cos\phi$ with smooth root fillets.
- **11 New Gear & Rolling-Element Bearing Icons (`icons.tex`):** Added Categories 10 (`spur gear side`, `helical gear rh`, `helical gear lh`, `bevel gear side`, `worm screw`) and 11 (`ball bearing`, `angular contact bearing`, `cylindrical roller bearing`, `tapered roller bearing`, `thrust ball bearing`, `bearing symbol`) for **58 verified `\pic` icons across 11 categories**.
- **Mathematical Involute Rule (`AGENT_RULES.md`):** Prohibits piecewise linear or hand-guessed Bezier gear tooth approximations; enforces `\drawInvoluteTooth` / `\drawInvoluteSector`.

## What's New in v2.2
- **Strict 3-Layer Architecture:** `styles.tex` (packages, TikZ libraries, semantic palette, connectors, zones, badges, `diagramcard`/`subcard`/`engnote`) → `icons.tex` (single-file master library with 47 verified `\pic` icons across 9 categories) → `main.tex` & `diagrams/*.tex`.
- **Bundled Starter Kit (`skills/latex-tikz-booklet/resources/`):** Seeds new `LaTeX/` projects directly with `AGENT_RULES.md`, `styles.tex`, `icons.tex`, `build.sh`, and `tests/test-icon.tex` without rewriting from scratch.
- **Pin-Accurate Wiring & Placement Guardrails:** Enforces named pin anchors (`-in/-out`, `-p1/-p2`, `-g/-d/-s`, `-a/-k`, `-vout/-gnd`, `-c1/-c2/-nc/-no/-com`, `-shaft`), no blank lines inside `\tikzset{...}`, and mandatory `anchor=center` with `<ref>-box.center` when using `positioning`.
- **XePersian RTL/LTR Safety:** Enforces `fc-list :lang=fa family` font detection, `xepersian` as the absolute last package, `\begin{latin}...\end{latin}` around every `tikzpicture`, `endiagramcard`/`ensubcard` for English card titles, and `\rl{...}` inside TikZ nodes.
- **Automated Log + PNG Visual QA Loop:** Runs `./build.sh` (`latexmk` + `pdftoppm -r 100 -png`), inspects logs for errors/`Overfull \hbox`, and visually reviews rendered PNGs via `read_file` up to 5 rounds.

## Components
- `agents/latex-tikz-builder.md` — Dedicated subagent referencing `AGENT_RULES.md` and `icons_index.md`.
- `skills/latex-tikz-booklet/SKILL.md` — Skill entry point and workflow guardrails (v3.3.3).
- `skills/latex-tikz-booklet/resources/` — Verified v3.3.3 shared core (`AGENT_RULES.md`, `rules/*.md`, `icons_index.md`, `styles.tex`, `icons.tex`, `icons/*.tex` [99 icons], `build.sh`, `build_catalog.py`, `tex_to_onenote.py`, `diagrams/gearbox_assembly.tex`, `diagrams/planetary_gearbox_3d.tex`).
- `tests/`, `examples/`, `tools/`, `.github/workflows/ci.yml` — Verification suites (`tests/test_tex_to_onenote.py`, `tests/test-*.tex`), `examples/infographic_mindmap_demo/`, and zero-dependency linter/CI.
- `assets/logo.png` & `plugin.json` — Plugin manifest (v3.3.3) and logo.

## Installation

### Global installation (available across all Antigravity workspaces)
```bash
git clone https://github.com/mahdi99250/latex-tikz-booklet.git ~/.gemini/config/plugins/latex-tikz-booklet
```

Or clone anywhere and install via the Antigravity CLI (`agy`):
```bash
git clone https://github.com/mahdi99250/latex-tikz-booklet.git
agy plugin install ./latex-tikz-booklet
```

### Project-scoped installation (shared with a team via Git)
Place or clone this plugin under `.agents/plugins/latex-tikz-booklet/` inside your project repository.

## Prerequisites
- **TeX & PDF tools** (checked by `build.sh`): `latexmk`, `xelatex` (`texlive-xetex`), `xepersian` (`texlive-lang-arabic`), and `pdftoppm` (`poppler-utils`).
  ```bash
  # Debian / Ubuntu
  sudo apt install latexmk poppler-utils texlive-xetex texlive-lang-arabic texlive-science texlive-pictures
  ```
- **Python 3**: Used by `build_catalog.py` and `tex_to_onenote.py` (standard library only; no external `pip` packages required).
- **Fonts**:
  - Persian body: **Vazir** (falls back to **Vazirmatn**).
  - Inline Latin sans-serif: **Calibri** (falls back to **Carlito** / **DejaVu Sans**).
  - Code/commands monospace: **Consolas** (falls back to **DejaVu Sans Mono**).
