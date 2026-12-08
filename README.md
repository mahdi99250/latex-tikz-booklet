# Bilingual Engineering Notes Agent (LaTeX + TikZ v2.5)

An Antigravity plugin providing the **`latex-tikz-builder`** subagent and **`latex-tikz-booklet`** skill (v2.5.0) for building bilingual Persian/English LaTeX engineering lecture notes with **100% pure TikZ vector graphics** compiled via `XeLaTeX` (`latexmk -xelatex`).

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
- `agents/latex-tikz-builder.md` — Dedicated subagent implementing `AGENT_RULES.md` v2.5.
- `skills/latex-tikz-booklet/SKILL.md` — Skill entry point and workflow guardrails.
- `skills/latex-tikz-booklet/resources/` — Verified v2.5 starter templates (`.gitignore`, `AGENT_RULES.md`, `styles.tex`, `icons.tex`, `build.sh`, `build_catalog.py`, `diagrams/gearbox_assembly.tex`, `diagrams/planetary_gearbox_3d.tex`, `tests/test-icon.tex`, `tests/test-3d-bearings-gears.tex`, `tests/test-v25-gearbox.tex`).
- `plugin.json` — Plugin manifest (v2.5.0).
