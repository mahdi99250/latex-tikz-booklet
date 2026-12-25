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

## 3. Infographics & Mind Maps
- **Mind Maps (`eng mindmap`):** Use `branch blue|teal|amber|red|purple|indigo` for hierarchical concept summaries and classification trees. Wrap Persian node text in `\rl{...}` (never `\textpersian{...}`) and wrap the entire `tikzpicture` in `\begin{latin}...\end{latin}`.
- **Infographics:** Combine `info step`, `info badge num`, `kpi card`, `comparison col`, `flow arrow`, `callout note`, and `icons.tex` `\pic`s inside `diagramcard` / `endiagramcard`.
