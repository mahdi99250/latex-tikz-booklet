---
name: latex-tikz-booklet
description: >-
  Bilingual Engineering Notes Agent (v3.2): builds Persian/English XeLaTeX
  lecture notes in content-named topic folders with 11.5pt Vazir/Calibri/Consolas
  typography, pure-TikZ 2D/3D vector diagrams, infographics & mind maps using
  the strict 3-layer architecture (styles.tex, single-file 81-icon icons.tex,
  <Topic>/<Topic>.tex + diagrams/*.tex), expanded material palettes (including
  castIron), section hatching & BOM callouts, 3D extrusion engine (tikz-3dplot,
  iso view, \drawIsoCylinder), planetary & single-stage gearbox assembly
  templates, parametric involute gear engine, Git checkpoint/rollback safety,
  pin-accurate routing, xepersian RTL/LTR isolation, and automated compile + PNG
  visual QA loops.
---

# LaTeX & TikZ Booklet Architect (v3.2)

Delegate LaTeX/TikZ bilingual engineering notes, icon catalog extensions, and composite circuit/control/mechatronics/network diagrams to the bundled `latex-tikz-builder` subagent.

## When to Use
- Building or extending a bilingual Persian/English LaTeX + TikZ engineering lecture note (`LaTeX/styles.tex`, `LaTeX/icons.tex`, `LaTeX/main.tex`, `LaTeX/diagrams/*.tex`).
- Creating or extending reusable `\pic` vector icons inside the single master library `icons.tex` with `(-box)`, `(-label)`, and named pins (`-in/-out`, `-p1/-p2`, `-g/-d/-s`, etc.).
- Drawing composite control, mechatronics, power electronics, robotics, or network topology diagrams with `tcolorbox` (`diagramcard`, `subcard`, `engnote`, plus pedagogical boxes `visualbox`, `insightbox`, `trapbox`, `erratabox`, `resultbox`, `examplecard`, `givenfindgrid`), `pgfplots` analytical curves, semantic `zone`/`badge` layers, `xepersian` RTL/LTR safety, and PNG visual QA.
- Supporting multi-mode study profiles (`[MODE: DEEP]`, `[MODE: CHEATSHEET]`, `[MODE: QUIZ]` with `out/flashcards.csv`) and OneNote-compatible self-contained HTML export (`[OUTPUT: HTML]`).

## Bundled Starter Kit (`./resources/`)
When a workspace does not yet contain a `LaTeX/` (or existing `latex/`) folder, seed it from `./resources/`:
- `.gitignore` (excludes transient TeX build artifacts)
- `AGENT_RULES.md` (v3.0 rules, `11.5pt` Vazir/Calibri/Consolas typography, topic-named folder architecture, infographic & mind map rules, Git rollback protocol, solid-opaque 3D rules, external dimensioning, PNG rejection checklist, `pgfplots`, multi-mode profiles, automated `tex_to_onenote.py` HTML export, gearbox assembly composition, and changelog)
- `styles.tex` (packages including `tikz-3dplot`, `pgfplots` `compat=1.18`, `multicol`, TikZ libraries `patterns`, `3d`, `shadings`, `mindmap`, `trees`, `chains`, `shapes.callouts`, 13 semantic + material palettes including `castIron`, section hatching, `cut line`/`break edge`/`virtual tooth` & `bom balloon` callouts, connectors, machine design styles, parametric involute gear macros, 3D & isometric extrusion styles + `\drawIsoCylinder`, zones, badges, `tcolorbox` cards, v2.8 pedagogical callout/example boxes, and v3.0 `eng mindmap`/`branch ...`/`info step`/`kpi card` infographic & mind map engine)
- `icons.tex` (single-file master library with 81 verified 2D/3D `\pic` icons across 12 categories, including shafts, keys, seals, bearings, gears & planetary gearsets)
- `diagrams/gearbox_assembly.tex` & `diagrams/planetary_gearbox_3d.tex` (reusable full-width gearbox assembly and 2D/3D planetary gearset templates)
- `build_catalog.py` (auto-generates `catalog_grid.tex` from `icons.tex` using `ensubcard`)
- `build.sh` (`latexmk` + `pdftoppm -r 100 -png` supporting topic-folder targets `<Topic>/<Topic>.tex` -> `<Topic>/out/`, plus optional `--html` OneNote export)
- `tex_to_onenote.py` (deterministic `main.tex` -> OneNote HTML5 converter with 300 DPI trimmed figures/equations and table/accent `<td>` layouts)
- `tests/test-icon.tex`, `tests/test-3d-bearings-gears.tex`, `tests/test-v25-gearbox.tex`, and `tests/test-v28-styles.tex` (standalone verification harnesses)

## Execution Workflow
1. Invoke `invoke_subagent` with `TypeName: "latex-tikz-builder"` and `Workspace: "inherit"`.
2. Pass the user's exact request, workspace path, and any existing `LaTeX/` or `latex/` files (do not recreate or delete pre-existing folders/files).
3. For follow-up iterations or edits in the same project, message the existing subagent via `send_message`.

## Guardrails
- Zero external raster/SVG assets (`PNG`/`JPG`/`SVG`) inside LaTeX; 100% pure TikZ only.
- Never leave blank lines inside `\tikzset{...}` in `icons.tex`.
- **Mathematical Involute Rule:** Never approximate involute gear teeth with piecewise straight lines or hand-guessed Bezier curves; always use `\drawInvoluteTooth` or `\drawInvoluteSector` from `styles.tex`.
- **3D & Isometric Rules:** Use `iso view` + Painter's algorithm with solid opaque 3-layer 3D gear construction (`fill opacity=1` core body + front-half teeth $\theta \in [-90^\circ, +90^\circ]$ only + front face/hub/shaft, never transparent wireframes), `tikz-3dplot` for 3D DH frames, cap 3D gear teeth at $N \le 20$ and `samples=12`, and wrap all 3D blocks in `\begin{latin}...\end{latin}`.
- **External Dimensioning & Section Clarity:** Project all linear dimensions outside part silhouettes (`ext line` + `dim line` + `val label`), stagger shared-vertex angle-arc radii ($\Delta r \ge 0.45\text{cm}$), and draw separate hatched walls above/below a clear central bore rather than solid unhatched rectangles across centerlines.
- **Workspace Folders & Fidelity (v3.2):** never create a shared `LaTeX/` dump folder; each note gets its own content-named folder in the workspace root (outputs inside it), the shared core stays in the plugin, every note has `\tableofcontents` + `\enablePageBorder`, RTL tables use `\entcell`/`\lr{}`, 3D spur gears use `\drawGearThreeD`, and user content is preserved 100% with zero unsolicited additions.
- **Git Checkpoint Safety:** Before major upgrades, create a baseline commit + `pre-v...` tag and always report the exact `git reset --hard <tag>` rollback command.
- Always place `\pic` elements with `positioning` using `anchor=center` and `<ref>-box.center`.
- Always detect installed Persian/Latin fonts via `fc-list :lang=fa family` before configuring `xepersian`, load `xepersian` as the absolute last package, wrap every `tikzpicture` in `\begin{latin}...\end{latin}`, and use `endiagramcard`/`ensubcard` for English card titles.
- Always compile, audit the `.log` for errors, `\endL or \endR problem`, font warnings, and `Overfull \hbox`, and inspect rendered PNGs at high zoom via `read_file` against the hard rejection checklist (no text touching lines/arcs/hatches, no 3D back-face bleed-through, no linear dimensions inside pitch cones/bodies, no PSU/GND wire collision, no sub-`5pt` tiny pin fonts) before reporting.
- **Analytical Plots & Multi-Mode / OneNote HTML:** Use `pgfplots` + Python-generated `LaTeX/data/*.dat` (never hand-guessed curves) for analytical plots; preserve strict Persian ZWNJ and digit separation (`۰-۹` prose, `0-9` math/code/plots); avoid `\emph` on italic-less Persian fonts and RTL-reversed inline parameter lists; for `[OUTPUT: HTML]`, run `tex_to_onenote.py` (or `./build.sh ... --html`) and audit the generated HTML rather than hand-rewriting document text in bespoke scripts.
