# Mode: `mode=konkur` (M.Sc. Entrance Exam / Konkoor Study Guide Mode)

Activated when the user requests **Konkoor Arshad (کنکور ارشد)** preparation, exam study guide, or rapid review (`mode=konkur`, `[MODE: KONKUR]`). For **Mechanical Engineering** Konkoor courses (Dynamics, Mechanical Vibrations, Automatic Control), also read `rules/mech-konkur.md`.

> **CRITICAL SCOPE:** Every structural and depth-level adjustment in this file applies **EXCLUSIVELY to `mode=konkur`**. Do **NOT** modify or apply these depth rules to `mode=faithful`, `mode=selfstudy`, or `mode=cheatsheet` (general scientific `\ddot` accuracy still applies universally).

---

## 1. Anti-Over-Summarization & Teaching Depth Rules
`mode=konkur` must function as a **standalone high-speed learning & problem-solving study guide**, NOT a bare last-night cheat sheet:
1. **Do NOT Over-Summarize the Main Body:** Compress *only* lengthy algebraic derivations—**never** omit physical/geometric intuition, governing assumptions, sign conventions, coordinate setup steps, or edge-case reasoning.
2. **2–3 Line Intuition Before Core Formulas:** Before every boxed master formula (`formulabox`), provide a concise 2–3 line physical or geometric explanation of where the formula comes from and why it works (e.g., showing how $d\mathbf{v} = d\mathbf{v}_n + d\mathbf{v}_t$ and $\dot{\mathbf{e}}_t = \dot{\beta}\mathbf{e}_n$ produce $a_n = v^2/\rho$ and $a_t = \dot{v}$).
3. **Full Step-by-Step Prose in Sample Problems (`examplebox` / `examplecard` with `\tcblower`):** Between mathematical lines in solved examples, include brief prose explaining:
   - *Why* the chosen coordinate system or governing equation is optimal (**Solution Strategy**).
   - *How* angles and vector components are resolved/projected.
   - *Why* extraneous roots (e.g., negative time) are discarded.
   - Never skip intermediate algebraic steps.
4. **Preserve Key Helpful Hints:** Integrate practical hints from source textbooks (e.g., passenger COM height offset assumptions, splitting integration intervals cleanly) directly into solution notes or `trapbox` / `examtrap` callouts.
5. **Isolate Extreme Compression to Chapter End:** Reserve one-line formulas, rapid tables, and ultra-condensed bullets **strictly** for the final **0.5–1 page Cheat Sheet & Pre-Exam Checklist** at the end of each chapter (Three-Pass Usability: *Pass 1* full learning, *Pass 2* mid-term boxed formulas & traps, *Pass 3* final-month Cheat Sheets only).

---

## 2. Universal Chapter Progression & 6 Structured Components
1. **Chapter Roadmap & Weighting (Page 1):** Exam weighting (% of questions), high-yield subtopics, and Concept Map (`smart_mindmap` / `roadmap`).
2. **Conceptual Summary & Governing Assumptions:** Skip multi-page proofs; emphasize **governing assumptions** (rigid body, small-angle, steady-state, incompressible, LTI) and define every variable with its **SI unit**.
3. **Key Insight, Speed Shortcuts & Trap Boxes:** `formulabox` for master formulas, `shortcutbox` for mental-math/dimensional tricks (e.g., $V / \mathrm{k}\Omega = \mathrm{mA}$), and `trapbox` / `examtrap` for limiting behaviors ($r \to 0$, $\omega \to \infty$, $\zeta \to 1$) and traps.
4. **Rapid Comparison Tables:** Side-by-side tables with `↑` / `↓` / `≈ 1` indicators and `\entcell{...}` / `\lr{...}` BiDi cells.
5. **Categorized Examples (Problem Archetypes):** One standard example + one past-exam archetype per pattern (`examplebox` + `\tcblower`), highlighting **Solution Strategy** and **Elimination / Sanity-Check Heuristics**.
6. **End-of-Chapter Cheat Sheet & 4-Line Pre-Exam Checklist:** Compact `multicols` (`\begin{multicols}{2}`) summary + 4 critical mistakes + `kpistrip` / `\kpimetric`.

---

## 3. Mandatory Attribution & Accuracy Guardrail
- **Explicit source attribution:** Every tip, shortcut, trap, or extra note added beyond the professor's original source MUST be explicitly tagged (`[نکته تستی تکمیلی]`, `[دام طراح]`, or `[میانبر حل سریع]`) using existing `styles.tex` boxes/badges (never invent undefined macros).
- **No unverified math:** Never invent unsubstantiated formulas or rules of thumb. Every added shortcut must state exact validity conditions and assumptions.

---

## 4. Scientific QA, Vector Alignment & Diagram Precision (`mode=konkur`)
1. **Mandatory Double-Dot Derivative Audit (`\ddot` vs. `\dot`):** Never write first derivatives for acceleration terms anywhere in text, tables, mind maps, or cheat sheets:
   - Rectilinear acceleration: $a = \dot{v} = \ddot{s}$ (NOT $\dot{s}$).
   - Cartesian acceleration: $\mathbf{a} = \ddot{x}\mathbf{i} + \ddot{y}\mathbf{j}$ (NOT $\dot{x}, \dot{y}$).
   - Circular tangential acceleration: $a_t = r\ddot{\theta}$ (NOT $r\dot{\theta}$).
   - Vector acceleration: $\mathbf{a} = \dot{\mathbf{v}} = \ddot{\mathbf{r}}$ (NOT $\dot{\mathbf{r}}$).
2. **Vector Alignment & Physical Consistency:**
   - **Velocity-change diagrams ($\Delta\mathbf{v}$):** Acceleration $\mathbf{a}$ drawn at point $A$ must point in the **same direction** as $d\mathbf{v}$ / $\Delta\mathbf{v}$.
   - **Stacked $s\text{-}t$, $v\text{-}t$, $a\text{-}t$ plots:** Align vertical dashed guide lines for key times ($t_1, t_2$) continuously across **all three** plots; wherever $v(t)$ hits a local extremum ($a(t)=0$), the $s\text{-}t$ curve **must** show a clear inflection point at that exact $t$.
   - **$v\text{-}s$ subnormal construction ($CB = a$):** Explicitly note in the caption/annotation that **both axes share equal numerical scales**.
   - **Circular motion:** When $v$ and $a_t$ align, label as accelerating ($\ddot{\theta} > 0$) or state the sign convention.
   - **Projectile apex:** Draw normal acceleration $a_n = g$ straight down **directly from the apex point** ($\rho_{\text{apex}} = v_{\min}^2 / g$).
   - **Road-profile inflection points:** Draw a faint dashed tangent line along the curve at the inflection marker (e.g., $B$) so $\mathbf{a} = \mathbf{a}_t$ is geometrically grounded.
3. **Specific Plot & Zero-Overlap TikZ Rules:**
   - **Shaded Integration Areas & Ticks (`v-t`):** Shade/hatch signed areas between limits (e.g., $t=1\text{ to }2\text{ s}$, $t=2\text{ to }4\text{ s}$) with explicit key y-axis ticks rather than floating area text.
   - **Unit Conversion Annotations:** Whenever plot axis units (e.g., `t (min)`) differ from formula variables (`t (hr)`), annotate the conversion ($t_{\mathrm{hr}} = t_{\min}/60$) directly on the plot or caption.
   - **White Halo & Label Clearance:** Add `halo label` (`fill=cardBg, inner sep=1.5pt`) whenever a label (`CB=a`, `\Delta\mathbf{r}`, `v_0`) crosses or sits near a line/vector; offset labels away from arrowheads/dashed lines; place inflection labels (`B (\rho \to \infty)`) right beside the inflection marker (never hitting an adjacent $\mathbf{n}$ vector).
   - **Differential Triangles ($d\mathbf{v} = d\mathbf{v}_n + d\mathbf{v}_t$):** Draw $d\mathbf{v}_n \perp \mathbf{v}$ and $d\mathbf{v}_t$ visibly collinear with $\mathbf{v}$ / $\mathbf{v}'$.
   - **No Dangling Arrows & Uniform Mind Map Connectors:** Never leave trailing dangling arrows after final RTL step boxes (`\roadmapstep`); use uniform connectors (all Bézier or all braces) across sibling mind-map branches.

---

## 5. Final Verification Checklist Before Output
- [ ] Were depth/structural adjustments applied **only** to `mode=konkur` (other modes untouched)?
- [ ] Are **all** inline math expressions, English phrases, units, and single variables (`$v$`, `$s$`, `\lr{n-t}`, `\lr{US to ft/s}`, `\lr{knots}`) BiDi-isolated and equation orders unscrambled (`$v = v_0 + at$`)?
- [ ] Are **all** second-order accelerations (`\ddot{x}`, `\ddot{y}`, `\ddot{s}`, `\ddot{\theta}`, `\ddot{\mathbf{r}}`) written with **double dots**?
- [ ] Are stacked plots derivative-consistent ($s\text{-}t$ inflection aligned with $a(t)=0$), signed areas shaded, unit conversions noted, and `halo label` used without overlapping labels?
- [ ] Does the main body explain the *why*, 2–3 line formula intuition, and intermediate algebraic steps, reserving ultra-compression strictly for the end-of-chapter Cheat Sheet?
