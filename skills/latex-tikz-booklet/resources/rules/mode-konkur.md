# Mode: `mode=konkur` (M.Sc. Entrance Exam / Konkoor Study Guide Mode)

Activated when the user requests **Konkoor Arshad (کنکور ارشد)** preparation, exam study guide, or rapid review (also maps legacy `[MODE: CHEATSHEET]`). For **Mechanical Engineering** Konkoor courses (Dynamics, Mechanical Vibrations, Automatic Control), also read `rules/mech-konkur.md`.

> **CRITICAL SCOPE:** Every rule in this file applies **EXCLUSIVELY to `mode=konkur`**. Do not apply these compression or pedagogical rules to `mode=faithful` or `mode=selfstudy`.

---

## 1. Anti-Over-Summarization & Teaching Depth Rules
`mode=konkur` must function as a **standalone high-speed learning & problem-solving study guide**, NOT a bare last-night cheat sheet:
1. **Do NOT Over-Summarize the Main Body:** Compress *only* lengthy algebraic derivations—**never** omit physical/geometric intuition, governing assumptions, sign conventions, coordinate setup steps, or edge-case reasoning.
2. **2–3 Line Intuition Before Core Formulas:** Before every boxed master formula (`formulabox`), provide a concise 2–3 line physical or geometric explanation of where the formula comes from and why it works (e.g., showing how $d\mathbf{v} = d\mathbf{v}_n + d\mathbf{v}_t$ and $\dot{\mathbf{e}}_t = \dot{\beta}\mathbf{e}_n$ yield $a_n = v^2/\rho$ and $a_t = \dot{v}$).
3. **Full Step-by-Step Prose in Sample Problems (`examplebox` / `examplecard` with `\tcblower`):** Between mathematical lines in solved examples, include brief prose explaining:
   - *Why* the chosen coordinate system or governing equation is optimal (**Solution Strategy**).
   - *How* angles and vector components are resolved/projected.
   - *Why* extraneous roots (e.g., negative time) are discarded.
   - Never skip intermediate algebraic steps.
4. **Preserve Key Helpful Hints:** Integrate practical hints from source textbooks (e.g., center-of-mass offset assumptions, splitting integration intervals) directly into solution notes or `trapbox` / `examtrap` callouts.
5. **Isolate Extreme Compression to Chapter End:** Reserve one-line formulas, rapid tables, and ultra-condensed bullets **strictly** for the final **0.5–1 page Cheat Sheet & Pre-Exam Checklist** at the end of each chapter (Three-Pass Usability: *Pass 1* full learning, *Pass 2* mid-term boxed formulas & traps, *Pass 3* final-month Cheat Sheets only).

---

## 2. Universal Chapter Progression & 6 Structured Components
Organize each chapter from **Rapid Comprehension** to **Test-Taking Mastery**:
1. **Chapter Roadmap & Weighting (Page 1):** Exam weighting (% of questions), high-yield subtopics, and a Concept Map (`eng mindmap` / `roadmap`).
2. **Conceptual Summary & Governing Assumptions:** Skip multi-page proofs; emphasize **governing assumptions** (rigid body, small-angle, steady-state, incompressible, LTI) and define every variable with its **SI unit**.
3. **Key Insight, Speed Shortcuts & Trap Boxes:** Use `formulabox` for master formulas, `shortcutbox` for mental-math/dimensional tricks (e.g., $V / \mathrm{k}\Omega = \mathrm{mA}$), and `trapbox` / `examtrap` for limiting behaviors ($r \to 0$, $\omega \to \infty$, $\zeta \to 1$) and common exam traps.
4. **Rapid Comparison Tables:** Scannable side-by-side tables with `↑` / `↓` / `≈ 1` indicators and `\entcell{...}` / `\lr{...}` BiDi cells.
5. **Categorized Examples (Problem Archetypes):** One standard example + one past-exam archetype per pattern using `examplebox` (`\tcblower` separates question from solution), highlighting **Solution Strategy** and **Elimination / Sanity-Check Heuristics**.
6. **End-of-Chapter Cheat Sheet & 4-Line Pre-Exam Checklist:** Compact `multicols` (`\begin{multicols}{2}`) summary + 4 critical mistakes to avoid + `kpistrip` / `\kpimetric{label}{value}`.

---

## 3. Mandatory Attribution & Accuracy Guardrail
- **Explicit source attribution:** Every tip, shortcut, trap, heuristic, or extra note added beyond the professor's original source MUST be explicitly tagged inline or with a label/badge using existing `styles.tex` styles (`shortcutbox`, `examtrap`, `trapbox`, `engnote`, `badge ...`, `val label` — never invent undefined macros), e.g., `[نکته تستی تکمیلی]`, `[دام طراح]`, or `[میانبر حل سریع]`.
- **No unverified math:** Never invent or guess unsubstantiated formulas, rules of thumb, or numerical claims. Every added shortcut or approximation must be mathematically valid, state its exact validity conditions/assumptions, and never claim universal applicability when conditions apply.

---

## 4. Technical, BiDi & Derivative Pre-Output Audit (`mode=konkur`)
Before finishing any `mode=konkur` output, verify all four gates:
- [ ] **Strict BiDi / RTL–LTR Isolation:** Wrap **every** inline math expression, English phrase, unit, and alphanumeric coordinate label (even single variables like `$v$`, `$s$`, `\lr{n-t}`, `\lr{knots}`, `\lr{US to ft/s}`) cleanly so RTL punctuation never reverses equations (`$v = v_0 + at$`) or misplaces parentheses. Explicitly align RTL table columns with `\entcell{...}` / `\lr{...}`.
- [ ] **Second-Order Derivative Audit:** Verify that every acceleration / second-order time derivative term ($\ddot{x}, \ddot{y}, \ddot{s}, \ddot{\theta}$) uses `\ddot{...}` and **never** `\dot{...}` (e.g., $\mathbf{a} = \ddot{x}\mathbf{i} + \ddot{y}\mathbf{j}$, $a_t = r\ddot{\theta}$).
- [ ] **Diagram Overlap & Clipping Prevention:** Use `konkoorplot` (which sets generous `enlarge x limits=0.08`, `enlarge y limits=0.10`), explicit `anchor`/`above`/`below`/`left`/`right` offsets on all `TikZ` and `pgfplots` nodes, wrap every `tikzpicture` in `\begin{latin}...\end{latin}`, and use `\rl{...}` **only** for short Persian labels inside figures.
- [ ] **Depth Balance:** Main body explains the *why*, physical intuition, and intermediate algebraic steps; ultra-compression appears **only** in the end-of-chapter Cheat Sheet.
