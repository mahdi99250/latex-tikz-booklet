---
name: latex-tikz-booklet
description: >-
  Bilingual Engineering Notes Agent (v2.3): builds Persian/English XeLaTeX
  lecture notes and pure-TikZ vector diagrams using the strict 3-layer
  architecture (styles.tex, single-file 58-icon icons.tex, main.tex +
  diagrams/*.tex), parametric involute gear engine, pin-accurate routing,
  xepersian RTL/LTR isolation, and automated compile + PNG visual QA loops.
---

# LaTeX & TikZ Booklet Architect (v2.3)

Delegate LaTeX/TikZ bilingual engineering notes, icon catalog extensions, and composite circuit/control/mechatronics/network diagrams to the bundled `latex-tikz-builder` subagent.

## When to Use
- Building or extending a bilingual Persian/English LaTeX + TikZ engineering lecture note (`LaTeX/styles.tex`, `LaTeX/icons.tex`, `LaTeX/main.tex`, `LaTeX/diagrams/*.tex`).
- Creating or extending reusable `\pic` vector icons inside the single master library `icons.tex` with `(-box)`, `(-label)`, and named pins (`-in/-out`, `-p1/-p2`, `-g/-d/-s`, etc.).
- Drawing composite control, mechatronics, power electronics, robotics, or network topology diagrams with `tcolorbox` (`diagramcard`, `subcard`, `engnote`), semantic `zone`/`badge` layers, `xepersian` RTL/LTR safety, and PNG visual QA.

## Bundled Starter Kit (`./resources/`)
When a workspace does not yet contain a `LaTeX/` (or existing `latex/`) folder, seed it from `./resources/`:
- `AGENT_RULES.md` (v2.3 rules and changelog)
- `styles.tex` (packages, TikZ libraries including `patterns`, semantic palette, connectors, machine design styles, parametric involute gear macros, zones, badges, `tcolorbox` cards)
- `icons.tex` (single-file master library with 58 verified `\pic` icons across 11 categories)
- `build_catalog.py` (auto-generates `catalog_grid.tex` from `icons.tex` using `ensubcard`)
- `build.sh` (`latexmk` + `pdftoppm -r 100 -png`)
- `tests/test-icon.tex` (standalone single-icon test harness)

## Execution Workflow
1. Invoke `invoke_subagent` with `TypeName: "latex-tikz-builder"` and `Workspace: "inherit"`.
2. Pass the user's exact request, workspace path, and any existing `LaTeX/` or `latex/` files (do not recreate or delete pre-existing folders/files).
3. For follow-up iterations or edits in the same project, message the existing subagent via `send_message`.

## Guardrails
- Zero external raster/SVG assets (`PNG`/`JPG`/`SVG`) inside LaTeX; 100% pure TikZ only.
- Never leave blank lines inside `\tikzset{...}` in `icons.tex`.
- **Mathematical Involute Rule:** Never approximate involute gear teeth with piecewise straight lines or hand-guessed Bezier curves; always use `\drawInvoluteTooth` or `\drawInvoluteSector` from `styles.tex`.
- Always place `\pic` elements with `positioning` using `anchor=center` and `<ref>-box.center`.
- Always detect installed Persian/Latin fonts via `fc-list :lang=fa family` before configuring `xepersian`, load `xepersian` as the absolute last package, wrap every `tikzpicture` in `\begin{latin}...\end{latin}`, and use `endiagramcard`/`ensubcard` for English card titles.
- Always compile, audit the `.log` for errors and `Overfull \hbox`, and inspect rendered PNGs via `read_file` before reporting.
