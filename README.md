# Bilingual Engineering Notes Agent (LaTeX + TikZ v2.3)

An Antigravity plugin providing the **`latex-tikz-builder`** subagent and **`latex-tikz-booklet`** skill (v2.3.0) for building bilingual Persian/English LaTeX engineering lecture notes with **100% pure TikZ vector graphics** compiled via `XeLaTeX` (`latexmk -xelatex`).

## What's New in v2.3
- **Parametric Involute Gear Engine & Machine Design Styles (`styles.tex`):** Added `patterns` TikZ library, 12 Machine Design line/hatch styles (`center line`, `pitch circle`, `base circle`, `addendum circle`, `dedendum circle`, `clearance circle`, `pressure line`, `dim line`, `ext line`, `rot arrow`, `hatch ring`, `hatch ring alt`), and parametric macros (`invdeg`, `\drawInvoluteTooth`, `\drawInvoluteSector`) computing true involute profiles from $r_b = r_p \cos\phi$ with smooth root fillets.
- **11 New Gear & Rolling-Element Bearing Icons (`icons.tex`):** Added Categories 10 (`spur gear side`, `helical gear rh`, `helical gear lh`, `bevel gear side`, `worm screw`) and 11 (`ball bearing`, `angular contact bearing`, `cylindrical roller bearing`, `tapered roller bearing`, `thrust ball bearing`, `bearing symbol`) for **58 verified `\pic` icons across 11 categories**.
- **Mathematical Involute Rule (`AGENT_RULES.md`):** Prohibits piecewise linear or hand-guessed Bezier gear tooth approximations; enforces `\drawInvoluteTooth` / `\drawInvoluteSector`.

## What's New in v2.2
- **Strict 3-Layer Architecture:** `styles.tex` (packages, TikZ libraries, semantic palette, connectors, zones, badges, `diagramcard`/`subcard`/`engnote`) → `icons.tex` (single-file master library with 47 verified `\pic` icons across 9 categories) → `main.tex` & `diagrams/*.tex`.
- **Bundled Starter Kit (`skills/latex-tikz-booklet/resources/`):** Seeds new `LaTeX/` projects directly with `AGENT_RULES.md`, `styles.tex`, `icons.tex`, `build.sh`, and `tests/test-icon.tex` without rewriting from scratch.
- **Pin-Accurate Wiring & Placement Guardrails:** Enforces named pin anchors (`-in/-out`, `-p1/-p2`, `-g/-d/-s`, `-a/-k`, `-vout/-gnd`, `-c1/-c2/-nc/-no/-com`, `-shaft`), no blank lines inside `\tikzset{...}`, and mandatory `anchor=center` with `<ref>-box.center` when using `positioning`.
- **XePersian RTL/LTR Safety:** Enforces `fc-list :lang=fa family` font detection, `xepersian` as the absolute last package, `\begin{latin}...\end{latin}` around every `tikzpicture`, `\lr{...}` for English card titles, and `\textpersian{...}` inside TikZ nodes.
- **Automated Log + PNG Visual QA Loop:** Runs `./build.sh` (`latexmk` + `pdftoppm -r 100 -png`), inspects logs for errors/`Overfull \hbox`, and visually reviews rendered PNGs via `read_file` up to 5 rounds.

## Components
- `agents/latex-tikz-builder.md` — Dedicated subagent implementing `AGENT_RULES.md` v2.3.
- `skills/latex-tikz-booklet/SKILL.md` — Skill entry point and workflow guardrails.
- `skills/latex-tikz-booklet/resources/` — Verified v2.3 starter templates (`AGENT_RULES.md`, `styles.tex`, `icons.tex`, `build.sh`, `tests/test-icon.tex`).
- `plugin.json` — Plugin manifest (v2.3.0).
