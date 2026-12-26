# Domain: Mechanical Engineering Konkoor (`mode=konkur` Only)

Load this file alongside `rules/mode-konkur.md` when generating M.Sc. Entrance Exam (`mode=konkur`) study guides for **Dynamics**, **Mechanical Vibrations**, or **Automatic Control**.

---

## 1. Subject-Specific Content Requirements

### A. Dynamics (Motion Geometry & FBD/KD)
- **Coordinate Systems Matrix:** 1-page comparison table for Cartesian ($x\text{-}y$), Normal-Tangential ($n\text{-}t$), and Polar ($r\text{-}\theta$) listing position, velocity, acceleration vectors (verify `\ddot{x}`, `\ddot{y}`, `\ddot{s}`, `\ddot{\theta}`!), and **keyword triggers** for when to choose each.
- **Kinetics Method Flowchart:**
  - *Instantaneous acceleration / force* $\rightarrow$ Newton-Euler ($\sum \mathbf{F} = m\mathbf{a}$, $\sum M_G = I_G \alpha$).
  - *Velocity change between two positions* $\rightarrow$ Work-Energy ($T_1 + U_{1\to 2} = T_2$).
  - *Velocity change over a time interval / impact* $\rightarrow$ Impulse-Momentum ($\int \mathbf{F}\,dt = \Delta \mathbf{L}$).
- **Mandatory Dual Diagrams (FBD + KD):** Every solved kinetics example must include side-by-side **FBD** (external forces using `force` style) and **KD** (kinetic diagram with $m\mathbf{a}$ and $I\alpha$ using `inertia` dashed red style) on `rigidbody` silhouettes.
- **Dynamics Traps (`trapbox`):** Rolling without slipping vs. slipping, valid moment reference points ($G$, fixed point $O$, or a point whose acceleration points toward $G$), and relative motion / Coriolis sign conventions.
- **Kinematics Diagram Collision Guardrails (v3.3.7):** Offset pulley datum labels (`y_C`, `y_D`) with `halo label=dangerRed` and widen spacing from slanted ropes; keep translating-axes callout boxes clear of moving $y$-axis/$\mathbf{j}$; place polar marker `A` at `below right`/`below left` of its dot; keep circular-motion $a_n = v^2/r = r\dot{\theta}^2$ in open exterior/lower-right with `halo label`, $\theta$ inside its arc wedge, and $a_t = r\ddot{\theta}$ `above right`; separate inflection label `B (\rho \to \infty, a_n = 0)` from `C`'s single $\mathbf{e}_n(a_n)$ arrow (no stray disconnected arrows beneath `C`).

### B. Mechanical Vibrations (Equations of Motion & Frequency)
- **Equivalent Springs & Dampers Table:** Visual diagrams and $k_{\mathrm{eq}}$ formulas for series, parallel, levers, cantilever/fixed-fixed beams (transverse & axial loads), and torsional shafts.
- **Triad of Equation Derivation:** Side-by-side comparison of *Newton-Euler*, *Energy (Conservation / Rayleigh)*, and *Lagrange's equations* on a unified example to show which is fastest for pulleys and compound bars.
- **Analytical Plots (`konkoorplot`):**
  - *Free Response:* Overdamped ($\zeta > 1$), critically damped ($\zeta = 1$), and underdamped ($\zeta < 1$) plotted together.
  - *Forced Response:* Magnification factor ($M$) and phase ($\phi$) vs. frequency ratio ($r = \omega/\omega_n$), marking $r = 1$ and $r = \sqrt{2}$ (vibration isolation).
- **2-DOF Ready Formulas:** Fast standard matrices/formulas for symmetric systems, Dynamic Vibration Absorbers, and modal analysis shortcuts to avoid slow $3\times 3$ determinants.

### C. Automatic Control (Analytical Plots & Stability)
- **Time-Domain Dictionary:** Quick-reference table for $G(s) = \frac{\omega_n^2}{s^2 + 2\zeta\omega_n s + \omega_n^2}$ detailing $\%OS$, $t_r$, $t_p$, $t_s$ (2% and 5% criteria), and pole-location geometry.
- **Algorithmic Checklists:**
  - *Routh-Hurwitz:* Two-step algorithm focusing on special cases (zero first-column element, full row of zeros & auxiliary polynomial).
  - *Root Locus:* Concise 7–8 step sketching rules + 2–3 high-frequency exam templates (effect of adding a pole or zero). Open-loop poles: `×`; zeros: hollow `○`; branches: thick solid `1.2pt` with directional arrows for increasing $K$; asymptotes: thin dashed gray with angles; breakaway & $j\omega$-crossings labeled with gain $K$.
  - *Bode & Nyquist (`konkoorplot`):* Straight-line asymptotic approximations (`1.2pt` solid) vs. exact curves (thinner/dashed) on vertically stacked, horizontally aligned Magnitude (`dB`) and Phase (`deg`) log-grid plots with $GM$ and $PM$ linked by dashed vertical lines.
- **Compensator & Controller Card:** Table comparing *Lead*, *Lag*, *Lead-Lag*, and *PID* across transfer function, pole/zero placement, transient speed, steady-state error, and stability impact.

---

## 2. Built-in `styles.tex` Macros & Styles for Mech Konkoor
Use the theme-compatible styles already provided in `styles.tex` (never redefine them locally):
- **Boxes:** `formulabox`, `trapbox` / `examtrap`, `shortcutbox`, `examplebox` (`\tcblower` separates question & solution).
- **TikZ FBD/KD Styles:** `rigidbody`, `force`, `inertia`, `axisline`, `dim` (always inside `\begin{latin}...\end{latin}` with `\rl{...}` only for short Persian labels).
- **`pgfplots` Styles (`styles.tex`):**
  - `\begin{axis}[konkoorplot, ...]` for general 1-quadrant curves (`grid=both`, `enlarge x limits=0.08`, `enlarge y limits=0.10`); remember stacked $s\text{-}t$/$v\text{-}t$/$a\text{-}t$ inflection & $t_1, t_2$ vertical guide alignment and shaded signed areas.
  - `\begin{semilogxaxis}[bodeplot, ...]` for stacked Magnitude (`dB`) + Phase (`deg`) Bode plots with dashed vertical `GM`/`PM` links.
  - `\begin{axis}[rlocusplot, ...]` for 4-quadrant complex-plane Root Locus (`axis lines=middle`), paired with `pole marker` (`×`) and `zero marker` (`○`).
- **Labels Near Vectors/Lines:** Use `halo label` (`fill=cardBg, inner sep=1.5pt`) on crossing annotations (`CB=a`, `\Delta\mathbf{r}`, `v_0`).
