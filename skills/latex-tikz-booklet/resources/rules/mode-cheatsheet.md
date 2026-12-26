# Mode: `mode=cheatsheet` (Visual One-Page Bento Grid Summary)

Activated ONLY when the user explicitly requests a **1-page visual Bento Grid summary / cheatsheet poster** (`mode=cheatsheet`, `[MODE: BENTO]`, `[MODE: POSTER]`, «بنتو» / «خلاصه تک‌صفحه‌ای تصویری»).

> **CRITICAL ISOLATION:** `mode=cheatsheet` is a **separate mode** from `mode=konkur`, `mode=selfstudy`, and `mode=faithful`. Keep all four modes strictly isolated.

---

## 1. Strict 1-Page Bento Grid Architecture
- **Exact 1-Page Budget:** The entire chapter summary MUST fit cleanly on **1 single page** (A4 or A3 portrait/landscape via tight margins, e.g., `top=0.9cm, bottom=1.4cm, left=0.9cm, right=0.9cm`).
- **Modular Bento Cards:** Use `bentocard` (`styles.tex`) inside `multicols` (`\begin{multicols}{2}...\end{multicols}`) or side-by-side `\begin{minipage}[t]{0.488\linewidth} ... \end{minipage}\hfill\begin{minipage}[t]{0.488\linewidth} ... \end{minipage}` directly in RTL flow (do NOT wrap Persian `bentocard` text inside `\begin{latin}` as that disconnects Persian glyph shaping; wrap only inner `tikzpicture`/`pgfplots` blocks in `\begin{latin}...\end{latin}`!). Every card gets thin rounded borders (`0.6pt`), crisp titles, and soft light backgrounds (`cardBg` / `lightSlate`).
- **One Atomic Concept per Card:** e.g., *Definitions*, *Core Governing Equation*, *Special Case*, *Coordinate Selection*, *Limiting Cases*.

## 2. Color-Coded Equations & Diagrams (Semantic Linking)
Use the 4 consistent semantic linking colors (`styles.tex`: `bentoNavy`, `bentoCrimson`, `bentoGreen`, `bentoAmber`) across **both** the hero equation terms and the matching `TikZ` schematic labels/vectors:
- **`bentoNavy` (`#1B365D`):** Primary/base vectors, velocity, coordinate axes.
- **`bentoCrimson` (`#C0392B`):** Normal/inertial terms, warnings, exam traps.
- **`bentoGreen` (`#2E7D32`):** Tangential, geometric, or potential terms.
- **`bentoAmber` (`#D97706`):** Angles, curvature, special parameters, unit conversions.

## 3. Card Micro-Structure & STRICT ZERO-EXAMPLE POLICY
Each formula card contains **only**:
1. Short bold title.
2. Boxed core equation (color-coded).
3. Compact inline variable definitions with **SI units**.
4. A clean, spacious `TikZ` diagram/FBD/curve **OR** a 1-line shaded callout pill explaining *when it applies / key warning*.

- **ZERO WORKED EXAMPLES:** Do **NOT** include any worked examples, numerical problems, or micro-calculations anywhere on the poster. Reclaim that space for larger vector schematics, extra special-case cards, mini comparison tables, and limiting-case rules.

## 4. Mandatory Bottom Reference Strip (`cheatsheetstrip`)
End the single page with a full-width `cheatsheetstrip` 3-column mini-bar:
1. **`SYMBOLS`:** Quick lookup of all variables and SI units.
2. **`ASSUMPTIONS`:** Key idealizations (e.g., planar motion, negligible drag, $g > 0$, rigid body).
3. **`REMEMBER`:** 1–2 sentence core physical takeaway or method-selection rule.

## 5. BiDi, Derivative Audit & Verification Checklist
- Wrap every `tikzpicture`/`pgfplots` in `\begin{latin}...\end{latin}` with `\rl{...}` for Persian labels inside graphics; isolate all inline math and Latin terms cleanly.
- Audit every second-order acceleration derivative ($\ddot{x}, \ddot{y}, \ddot{s}, \ddot{\theta}$) — strictly `\ddot{...}`, never `\dot{...}`.
- Confirm before delivery: (1) fits **exact 1 page**, (2) **zero** examples/numerical calculations, (3) equation colors match diagram colors, (4) bottom `SYMBOLS | ASSUMPTIONS | REMEMBER` strip present.
