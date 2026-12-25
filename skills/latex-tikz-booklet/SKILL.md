---
name: latex-tikz-booklet
description: >-
  Bilingual Engineering Notes Agent (v3.3.1): builds Persian/English XeLaTeX
  lecture notes in content-named topic folders across 3 modes (faithful
  default, selfstudy, konkur) with 10pt Vazir/Calibri/Consolas typography,
  pure-TikZ 2D/3D vector diagrams, electronics circuit coding, KPI strips, infographics & mind
  maps using the strict 3-layer architecture (styles.tex, modular 99-icon
  icons.tex + icons/*.tex + icons_index.md, <Topic>/<Topic>.tex + diagrams/*.tex),
  material palettes (including castIron), section hatching & BOM callouts, 3D
  extrusion engine (tikz-3dplot, iso view, \drawIsoCylinder, \drawGearThreeD),
  planetary & single-stage gearbox assembly templates, parametric involute gear
  engine, Git checkpoint/rollback safety, pin-accurate routing, xepersian RTL/LTR
  isolation, and automated compile + PNG visual QA loops.
---

# LaTeX & TikZ Booklet Architect (v3.3.1)

Delegate LaTeX/TikZ bilingual engineering notes, icon catalog extensions, and composite circuit/control/mechatronics/network diagrams to the bundled `latex-tikz-builder` subagent.

## When to Use
- Building or extending a bilingual Persian/English LaTeX + TikZ engineering lecture note (`styles.tex`, `icons.tex`, `<Topic>/<Topic>.tex`, `diagrams/*.tex`).
- Creating or extending reusable `\pic` vector icons inside the modular category files under `resources/icons/` (loaded by master entry point `icons.tex`) with `(-box)`, `(-label)`, and named pins (`-in/-out`, `-p1/-p2`, `-g/-d/-s`, etc.).
- Drawing composite control, mechatronics, power electronics, robotics, or network topology diagrams with `tcolorbox` (`diagramcard`, `subcard`, `engnote`, plus pedagogical boxes `visualbox`, `insightbox`, `trapbox`, `erratabox`, `resultbox`, `examplecard`, `givenfindgrid`), `pgfplots` analytical curves, semantic `zone`/`badge` layers, `xepersian` RTL/LTR safety, and PNG visual QA.
- Supporting the 3-mode architecture (`mode=faithful` default, `mode=selfstudy`, `mode=konkur`; plus legacy aliases `[MODE: DEEP]`/`[MODE: CHEATSHEET]` and optional `[MODE: QUIZ]` Anki `out/flashcards.csv` add-on) and OneNote-compatible self-contained HTML export (`[OUTPUT: HTML]`).

## Bundled Shared Core (`./resources/`)
The shared core stays inside `./resources/` (referenced via `\input{styles}` and `\input{icons}` through `build.sh` `TEXINPUTS`):
- `AGENT_RULES.md` (single source of truth: v3.3 rules, 3-mode architecture `faithful`/`selfstudy`/`konkur`, `10pt` Vazir/Calibri/Consolas typography, topic-named folder architecture, electronics coding, infographic & mind map rules, Git rollback protocol, solid-opaque 3D rules, external dimensioning, PNG rejection checklist, `pgfplots`, automated `tex_to_onenote.py` HTML export, gearbox assembly composition, RTL tables, BiDi/outer-sep rules, and changelog)
- `icons_index.md` (auto-generated lightweight lookup table of category, `pic` name, and named anchor coordinates — read this first before looking up or editing `icons/*.tex`)
- `styles.tex` (packages including `tikz-3dplot`, `pgfplots` `compat=1.18`, `multicol`, `array`, `booktabs`, `tabularx`, `colortbl`, `eso-pic`, `fancyhdr`, `lastpage`, TikZ libraries, 13 semantic + material palettes including `castIron`, 4 selectable 6-stop themes via `\useBookletTheme{arctic|void|coral|chrome}`, electronics schematic coding styles, `\setBookletHeaderFooter`, section hatching, `cut line`/`break edge`/`virtual tooth` & `bom balloon` callouts, connectors, machine design styles, parametric involute gear macros, 3D & isometric extrusion styles + `\drawIsoCylinder` + `\drawGearThreeD`, `\enablePageBorder`, `\entcell`, `\tablehead`, zones, badges, `tcolorbox` cards, pedagogical/Konkoor boxes `erratanote`/`examtrap`/`shortcutbox`/`kpistrip`/`roadmap`, and infographic & mind map engine)
- `icons.tex` & `icons/*.tex` (master entry point loading 12 modular category files with 99 verified 2D/3D `\pic` icons across shafts, keys, seals, bearings, gears, planetary gearsets, control, sensors, motors, electronics, power, robotics, network, and ROS 2)
- `diagrams/gearbox_assembly.tex` & `diagrams/planetary_gearbox_3d.tex` (reusable full-width gearbox assembly and 2D/3D planetary gearset templates)
- `build_catalog.py` (auto-generates `catalog_grid.tex` and `icons_index.md` from `icons.tex` + `icons/*.tex`)
- `build.sh` (`latexmk` + `pdftoppm -r 100 -png` supporting topic-folder targets `<Topic>/<Topic>.tex` -> `<Topic>/out/`, plus optional `--html` OneNote export)
- `tex_to_onenote.py` (deterministic `<Topic>.tex` -> OneNote HTML5 converter with 300 DPI trimmed figures/equations and table/accent `<td>` layouts)

## Execution Workflow
1. Invoke `invoke_subagent` with `TypeName: "latex-tikz-builder"` and `Workspace: "inherit"`.
2. Pass the user's exact request, workspace path, and any existing topic folder files (if a legacy `LaTeX/` folder exists, leave it untouched and do not add new notes to it).
3. For follow-up iterations or edits in the same project, message the existing subagent via `send_message`.

## Guardrails
- Zero external raster/SVG assets (`PNG`/`JPG`/`SVG`) inside LaTeX; 100% pure TikZ only.
- Never leave blank lines inside `\tikzset{...}` in `icons.tex`.
- **Mathematical Involute Rule:** Never approximate involute gear teeth with piecewise straight lines or hand-guessed Bezier curves; always use `\drawInvoluteTooth` or `\drawInvoluteSector` from `styles.tex`.
- **3D & Isometric Rules:** Use `iso view` + Painter's algorithm with solid opaque 3-layer 3D gear construction (`fill opacity=1` core body + front-half teeth $\theta \in [-90^\circ, +90^\circ]$ only + front face/hub/shaft, never transparent wireframes), `tikz-3dplot` for 3D DH frames, cap 3D gear teeth at $N \le 20$ and `samples=12`, and wrap all 3D blocks in `\begin{latin}...\end{latin}`.
- **External Dimensioning & Section Clarity:** Project all linear dimensions outside part silhouettes (`ext line` + `dim line` + `val label`), stagger shared-vertex angle-arc radii ($\Delta r \ge 0.45\text{cm}$), and draw separate hatched walls above/below a clear central bore rather than solid unhatched rectangles across centerlines.
- **Workspace Folders & Mode-Scoped Fidelity (v3.3.1):** never create a shared `LaTeX/` dump folder; each note gets its own content-named folder in the workspace root (outputs inside it), the shared core stays in the plugin, every note has `\tableofcontents` + `\enablePageBorder`, RTL tables use `\entcell`/`\lr{}`, and 3D spur gears use `\drawGearThreeD`. The strict zero-omission, zero-addition fidelity rule applies **ONLY to `mode=faithful`** (default) and **NEVER** overrides `mode=selfstudy` (source content + clearly separated pedagogical additions) or `mode=konkur` (condensing/dropping non-testable filler + adding tagged `[نکته تستی تکمیلی]` / `[دام طراح]` / `[میانبر حل سریع]` exam guidance with verified math and explicit validity conditions using existing `styles.tex` styles).
- **Git Checkpoint Safety:** Before major upgrades, create a baseline commit + `pre-v...` tag and always report the exact `git reset --hard <tag>` rollback command.
- Always place `\pic` elements with `positioning` using `anchor=center` and `<ref>-box.center`.
- Always detect installed Persian/Latin fonts via `fc-list :lang=fa family` before configuring `xepersian`, load `xepersian` as the absolute last package, wrap every `tikzpicture` in `\begin{latin}...\end{latin}`, and use `endiagramcard`/`ensubcard` for English card titles.
- Always compile, audit the `.log` for errors, `\endL or \endR problem`, font warnings, and `Overfull \hbox`, and inspect rendered PNGs at high zoom via `read_file` against the hard rejection checklist (no text touching lines/arcs/hatches, no 3D back-face bleed-through, no linear dimensions inside pitch cones/bodies, no PSU/GND wire collision, no sub-`5pt` tiny pin fonts) before reporting.
- **Analytical Plots & Multi-Mode / OneNote HTML:** Use `pgfplots` + Python-generated `<Topic_Name>/data/*.dat` (never hand-guessed curves) for analytical plots; preserve strict Persian ZWNJ and digit separation (`۰-۹` prose, `0-9` math/code/plots); avoid `\emph` on italic-less Persian fonts and RTL-reversed inline parameter lists; for `[OUTPUT: HTML]`, run `tex_to_onenote.py` (or `./build.sh ... --html`) and audit the generated HTML rather than hand-rewriting document text in bespoke scripts.
