# Mode: `mode=cheatsheet` (Visual Bento Grid Summary)

Activated ONLY when the user explicitly requests a **visual Bento Grid summary / cheatsheet** (`mode=cheatsheet`, `[MODE: BENTO]`, `[MODE: POSTER]`, «بنتو» / «خلاصه تصویری»).

> **CRITICAL ISOLATION:** `mode=cheatsheet` is a **separate mode** from `mode=konkur`, `mode=selfstudy`, and `mode=faithful`. Keep all four modes strictly isolated.

---

## 1. Adaptive-Size & Multi-Page Bento Grid Architecture
- **No Hardcoded Page Size & No 1-Page Limit:** Do **NOT** fix a rigid paper size (`a4paper`, `a3paper`, etc.) and do **NOT** restrict the output to 1 single page. Choose whatever paper dimensions, orientation (portrait or landscape), and page count the chapter or topic naturally requires so diagrams and equations stay spacious, legible, and free of overcrowding. (If choosing tight custom poster geometry instead of standard A4, either match `bottom >= 2.1cm` for `\enablePageBorder` or omit `\enablePageBorder` so frames never clip content.)
- **Modular Bento Cards:** Use `bentocard` (`styles.tex`) inside `multicols` (`\begin{multicols}{2}...\end{multicols}`) or side-by-side `\begin{minipage}[t]{0.488\linewidth} ... \end{minipage}\hfill\begin{minipage}[t]{0.488\linewidth} ... \end{minipage}` directly in RTL flow (do NOT wrap Persian `bentocard` text inside `\begin{latin}` as that disconnects Persian glyph shaping; wrap only inner `tikzpicture`/`pgfplots` blocks in `\begin{latin}...\end{latin}`!). Every card gets thin rounded borders (`0.6pt`), crisp titles, and soft light backgrounds (`cardBg` / `lightSlate`).
- **One Atomic Concept per Card:** e.g., *Definitions*, *Core Governing Equation*, *Special Case*, *Coordinate Selection*, *Limiting Cases*.

### Box Overflow & Collision Prevention (v3.3.7)
- **Eliminate Fixed Heights:** Never hardcode fixed card heights (`height=...`) smaller than rendered text/math content. Let every `bentocard` auto-size naturally (`breakable=false`), including nested warning/trap pills (e.g., `trapbox` / shaded callout bars inside a card), so inner text never overflows the bottom border into the next section header.
- **Explicit Vertical Clearance:** Maintain mandatory vertical gaps (`before skip=5pt, after skip=5pt` on `bentocard`, or explicit `\par\vspace{6pt}` between stacked `minipage` rows) and at least `8pt` above `cheatsheetstrip`.
- **Non-Overlapping Bottom Reference Strip:** Place `cheatsheetstrip` in a dedicated full-width flow row *after* the Bento grid ends (never using negative `\vspace`, fragile `\vfill` pulls, or overlapping `overlay` TikZ anchors). Use `\scriptsize` (default on `cheatsheetstrip`) or `\tiny` when dense so all text sits cleanly inside its border.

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

- **ZERO WORKED EXAMPLES:** Do **NOT** include any worked examples, numerical problems, or micro-calculations anywhere in the cheatsheet. Use that space for larger vector schematics, extra special-case cards, mini comparison tables, and limiting-case rules.

## 4. Mandatory Bottom Reference Strip (`cheatsheetstrip`)
End the cheatsheet (or each major sheet/chapter) with a full-width `cheatsheetstrip` 3-column mini-bar:
1. **`SYMBOLS`:** Quick lookup of all variables and SI units.
2. **`ASSUMPTIONS`:** Key idealizations (e.g., planar motion, negligible drag, $g > 0$, rigid body).
3. **`REMEMBER`:** 1–2 sentence core physical takeaway or method-selection rule.

## 5. BiDi, Derivative Audit & Verification Checklist
- Wrap every `tikzpicture`/`pgfplots` in `\begin{latin}...\end{latin}` with `\rl{...}` for Persian labels inside graphics; isolate all inline math and Latin terms cleanly.
- Audit every second-order acceleration derivative ($\ddot{x}, \ddot{y}, \ddot{s}, \ddot{\theta}, \ddot{\mathbf{r}}$) — strictly `\ddot{...}`, never `\dot{...}`.
- Confirm before delivery: (1) adaptive page size & natural page count without artificial crowding or clipping, (2) **zero** fixed-height card overflow, border collisions, or bottom-strip clipping (clean vertical gaps between every row and above `cheatsheetstrip`), (3) **zero** examples/numerical calculations, (4) equation colors match diagram colors, (5) bottom `SYMBOLS | ASSUMPTIONS | REMEMBER` strip present.
