# Domain Rules: Electronics Circuits, Analytical Plots & Infographics

Load this file when building electronics/power schematics, `pgfplots` analytical curves, or mind maps/infographics.

## 1. Electronics & Power Schematic Coding (`styles.tex`)
- **Circuit State & Signal Coding:**
  - `state on`: conducting diode/switch, active bypass short (`safeGreen`, `1.25pt`).
  - `state off`: open/blocking branch (`softSteel`, dashed — place hollow circles `o` at open terminals).
  - `coupling cap`: series coupling capacitor (`copperOrange`, distinct from teal/green bypass cap).
  - `feedback elem`: feedback resistor $R_B$, AC/PWM signals (`tunnelPurple`).
  - `rail pos` / `rail neg`: `+V_CC` / `-V_EE` supply rails (`dangerRed`, `1.3pt`).
  - `isolation line`: vertical galvanic isolation boundary (`dangerRed`, dashed).
  - `wrong x`: overlay red `X` for invalid/incorrect replacement circuits.
- **Node Capsules, Pins & Arrows:**
  - `node volt red|blue|green|amber`: compact rounded voltage/signal pills.
  - `pin circle`: circled `b`, `c`, `e` markers for hybrid-model mapping.
  - `imp arrow`: L-shaped `R_i`, `R_o`, `R_th` look-in impedance arrows.
  - `kvl loop`: curved dashed KVL loop / mesh current arrow.
- **Wire Crossings & Power Supply Clearance:**
  - Use `wire jump` (`\draw[signal wire] (A) to[wire jump] (B);`, optional `jump pos=<t>`) or `\wirejump[style]{A}{X}{B}` for non-connecting wire crossings.
  - For `power supply` blocks, NEVER share the same X column for `+V` (`-vout`) and `GND` (`-gnd`); separate their horizontal routing by $\ge 0.55\text{cm}$.
  - Respect $\ge 5.5\text{pt}$ (`\tiny` minimum) for pin labels so glyphs stay crisp at `100 DPI`.

## 2. Analytical Curves (`pgfplots`) & Companion Code
- For mathematical and analytical plots (Root Locus, Bode, step responses, $V$-$M$ diagrams, Mohr's circle, $S$-$N$ curves, $T(x)$), NEVER hand-guess curve coordinates in raw TikZ. Generate exact tables via Python (`NumPy`/`SciPy`) into `<Topic_Name>/data/*.dat` and plot with `\begin{axis} ... \addplot table {data/...}; \end{axis}` inside `\begin{latin} ... \end{latin}`.
- Keep runnable companion scripts (`simulation.py`, `main.cpp`, `main.rs`) in `<Topic_Name>/code_examples/`.

## 3. Infographics & Intelligent Mind Maps (`smart_mindmap`)
- **Legacy Mind Maps (`eng mindmap`):** Use `branch blue|teal|amber|red|purple|indigo` for quick cyclic mind maps inside `diagramcard` / `endiagramcard`.
- **Intelligent Mind Map (`smart_mindmap` styles in `styles.tex`):** For publication-grade bilateral horizontal trees or balanced radial hubs across 4 levels (Level 0 central `smart hub` -> Level 1 balanced `smart branch` clusters -> Level 2 `smart subbranch` junctions -> Level 3 high-signal `smart leaf left` / `smart leaf right` or `\smartLeaf[color]{east|west}{node}{pos}{payload}` helper with automatic colored underlines, max 1–2 short lines per leaf, zero prose paragraphs):
  - **Tapered Organic Bezier Connectors & Uniformity:** Use uniform connectors across all sibling branches (either all smooth S-curves `to[out=0, in=180]` right / `to[out=180, in=0]` left, or all braces — never mix randomly) with progressive tapering (`smart conn 1` `2.0pt` -> `smart conn 2` `1.2pt` -> `smart conn 3` `0.7pt`) plus optional dashed `smart crosslink` edges connecting related branches.
  - **Multi-Quadrant & Log Plots (`styles.tex`):** Use `pgfplots` styles `bodeplot` (log Bode stacks), `rlocusplot` (4-quadrant `axis lines=middle` + `pole marker`/`zero marker`), or `konkoorplot` (1-quadrant analytical plots), plus `halo label` (`fill=cardBg, inner sep=1.5pt`) on any label near/crossing lines.
  - **6 Muted Engineering Branch Colors:** Assign distinct accents (`primaryBlue`, `accentTeal`, `dangerRed`, `safeGreen`, `accentAmber`, `tunnelPurple`) with lighter child tints.
  - **Adaptive Switching & Auto-Scaling:** Pick *Radial Hub* (4–6 light branches) for overviews, and *Bilateral Horizontal Tree* (5–8 formula-heavy branches) for deep technical chapters (calculating explicit `yshift` from leaf counts and wrapping in `\resizebox{\linewidth}{!}{...}` so the map fits crisply on 1 page).
  - **Safety:** Always wrap the `tikzpicture` in `\begin{latin}...\end{latin}`, wrap Persian labels in `\rl{...}`, and verify `\ddot{...}` on all second-order accelerations.
- **Infographics:** Combine `info step`, `info badge num`, `kpi card`, `comparison col`, `flow arrow`, `callout note`, and `icons.tex` `\pic`s inside `diagramcard` / `endiagramcard`.
