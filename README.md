# Bilingual Engineering Notes Agent (LaTeX + TikZ v2.2)

An Antigravity plugin providing the **`latex-tikz-builder`** subagent and **`latex-tikz-booklet`** skill (v2.2.0) for building bilingual Persian/English LaTeX engineering lecture notes with **100% pure TikZ vector graphics** compiled via `XeLaTeX` (`latexmk -xelatex`).

## What's New in v2.2
- **Strict 3-Layer Architecture:** `styles.tex` (packages, TikZ libraries, semantic palette, connectors, zones, badges, `diagramcard`/`subcard`/`engnote`) → `icons.tex` (single-file master library with 47 verified `\pic` icons across 9 categories) → `main.tex` & `diagrams/*.tex`.
- **Bundled Starter Kit (`skills/latex-tikz-booklet/resources/`):** Seeds new `LaTeX/` projects directly with `AGENT_RULES.md`, `styles.tex`, `icons.tex`, `build.sh`, and `tests/test-icon.tex` without rewriting from scratch.
- **Pin-Accurate Wiring & Placement Guardrails:** Enforces named pin anchors (`-in/-out`, `-p1/-p2`, `-g/-d/-s`, `-a/-k`, `-vout/-gnd`, `-c1/-c2/-nc/-no/-com`, `-shaft`), no blank lines inside `\tikzset{...}`, and mandatory `anchor=center` with `<ref>-box.center` when using `positioning`.
- **XePersian RTL/LTR Safety:** Enforces `fc-list :lang=fa family` font detection, `xepersian` as the absolute last package, `\begin{latin}...\end{latin}` around every `tikzpicture`, `\lr{...}` for English card titles, and `\textpersian{...}` inside TikZ nodes.
- **Automated Log + PNG Visual QA Loop:** Runs `./build.sh` (`latexmk` + `pdftoppm -r 100 -png`), inspects logs for errors/`Overfull \hbox`, and visually reviews rendered PNGs via `read_file` up to 5 rounds.

## Components
- `agents/latex-tikz-builder.md` — Dedicated subagent implementing `AGENT_RULES.md` v2.2.
- `skills/latex-tikz-booklet/SKILL.md` — Skill entry point and workflow guardrails.
- `skills/latex-tikz-booklet/resources/` — Verified v2.2 starter templates (`AGENT_RULES.md`, `styles.tex`, `icons.tex`, `build.sh`, `tests/test-icon.tex`).
- `plugin.json` — Plugin manifest (v2.2.0).
